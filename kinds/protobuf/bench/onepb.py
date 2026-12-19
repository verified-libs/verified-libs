#!/usr/bin/env python3
"""Build the Protocol Buffers kind's board images, one per configuration and placement, each linked for its own slot
in flash, the bundles written to a board, and the configurations' sizes (lab/plans/2026-11-29-protobuf-kind.md,
sections 5, 6 and 11, step B): the timers kind's kinds/timers/bench/onetimer.py with the kind's own parts changed. The
boot stub, the bundle's ELF and its manifest are made by onebundle.py's own functions, unchanged; the board support
(firmware/common/<board>) is used unchanged. Runs inside the toolchain image verified-libs/toolchain:2026-11-29 with the
repository at /work, the libraries at LIBS and the generated code (gen/gen-all.sh) at PBGEN (pbbuild.sh does that). No
board is touched.

Usage: python3 -I onepb.py sizes BOARD [--out DIR]
       python3 -I onepb.py table BOARD [--bundle N[,N...]] [--out DIR]

An image: the fixed part (vector table, harness and time_call, the C library's memory functions with memcpy on a
32-byte boundary, main (pbmain.c), our reference (../ref_codec.c), the null codec, the boards' checksum of the values (bsum.c),
the board's inputs (vectors.c, from vectors.py), the stack painting (../stackpaint.c), start-up code); then the
placement bytes; then our adapter's objects (adapter_*.o: the adapter, and for a header-only C++ library the library's
and the generated code instantiated in it); then FAR bytes; then the library's objects compiled apart (lib_*.o), the
generated code compiled apart (gen_*.o, nanopb) and the Rust library.

The guards (pbmain.c): the slot linker script puts 16 bytes before and after every RAM input section of the image's
objects, and a table of their addresses in flash (__vl_guards_start to __vl_guards_end).

Sizes (sizes_of): the input sections of a configuration's link map against those of a null image (the null codec as
the configuration, linked once per board, never written to a board), by object and section; the same at every
placement, or the build stops. Each section is classed by its object: ours (adapter_*: our adapter, and for a
header-only library its library and generated code with it), library (lib_*, a Rust dependency's objects), generated
(gen_*), our Rust crate (vl_<crate>: our adapter glue and the generated code together), the Rust core (core,
compiler_builtins) and the toolchain's libraries (libgcc, the C and C++ libraries: what the configuration pulls in).
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
REPO = os.path.normpath(os.path.join(KIND, "../.."))
sys.path.insert(0, os.path.join(REPO, "kinds", "pools", "bench"))
import onepool as op   # noqa: E402  (Board, map_sections, words_of, MEMSYMS, RUST_TARGET; onebundle as op.ob)

ob = op.ob
UNIT, BOOT_LEN, SEG = ob.UNIT, ob.BOOT_LEN, ob.SEG
SIZES_PLACE = ob.SIZES_PLACE
FAR = op.FAR
OPT = "-O2"
LIBS = os.environ.get("LIBS", "/libs")
GEN = os.environ.get("PBGEN", os.path.join(KIND, "build", "gen"))
LAYOUT = "fixed, placement, adapter, far, library"
NMSG, NOPS = 7, 2
# struct results in pbmain.c: the header (13), two struct libres (176 each), null_stack (14), the tail (6)
LIBRES_WORDS = 2 * NMSG * NOPS * 5 + 2 + 1 + NMSG + NMSG * NOPS + 2 + 2 + 1 + 3 + 1 + 1 + 2
RESULT_WORDS = 13 + 2 * LIBRES_WORDS + NMSG * NOPS + 6
GUARD_BYTES = 16
FIXED_OBJS = ("main.o", "ref_codec.o", "null_codec.o", "bsum.o", "vectors.o", "stackpaint.o")
FIXED_NAMES = ("memcpy", "memmove", "memset", "memcmp", "memchr", "time_call", "main", "pb_ref", "pb_null", "vl_bsum",
               "vl_stack_run", "vl_valid")
FIXED = (". = ALIGN(32); *libc_a-memcpy.o(.text*) *libc_a-memcpy-stub.o(.text*) *libc_a-memmove.o(.text*) "
         "*libc_a-memset.o(.text*) *libc_a-memcmp.o(.text*) *libc_a-memchr.o(.text*) *libc_a-memchr-stub.o(.text*) "
         "*libc_a-aeabi_mem*.o(.text*) "
         + " ".join(f"*{o}(.text*) *{o}(.rodata .rodata.[!s]*)" for o in FIXED_OBJS)
         + " *startup.o(.text*) *startup.o(.rodata .rodata.[!s]*) _bench_fixed_end = .;")
NEAR = "KEEP(*(.bench_place)) _bench_near_start = .; *adapter_*.o(.text*) _bench_near_end = .;"
OUT = "build/p1"
# kept in every image whether or not its configuration calls them, so that the fixed part is the same everywhere
KEEP = ["pb_ref", "pb_null", "abort", "__assert_func", "vl_bsum", "vl_stack_run", "memchr"]   # memchr: the
# read check's (pbmain.c); newlib's is 16-byte aligned, so behind the gap it would move the library by placement
RUST_SUPPORTED = {"pbview": "0x1fu"}   # as host/fuzz.sh and the step A tests (a held crate's: in held/recipes.py)
# The held configurations (lab/plans/2026-11-29-protobuf-kind.md, section 12): their adapters, crates, generators, table
# lines and verdicts are in ../held/, which the export leaves out. When it is there, its recipes.py, configs.txt and
# slots.txt are read beside this directory's; a held crate is built from its own workspace (held/rust) into the same
# target directory. Without it, the shown configurations build alone, to the same bytes.
HELD = os.path.join(KIND, "held")
RUST_WS = {"pbview": os.path.join(KIND, "rust")}   # crate -> its workspace
# per configuration: the directories of the generated code it compiles (gen/gen-all.sh's OUT), for its own gen_sha256
GEN_DIRS = {
    "pb_nanopb": ["nanopb"],
    "pb_micropb_cpp": ["micropb_cpp"],
    "pb_roo_pb": ["roo/out"],
}
# Soft float everywhere, as the C side's -mfloat-abi=soft: no image uses the FPU, and no board's start-up enables it.
# rustc's target-cpu turns the FPU on for code generation on the eabi targets ("support is enabled by default with this
# target-cpu"; "disable support using the -fpregs target-feature (eabi only)", rustc's platform pages for
# thumbv7em-none-eabi and thumbv8m.main-none-eabi), so the cores with an FPU get -fpregs. Found 2026-11-30: a Rust
# library's float code took a UsageFault (NOCP) on the NUCLEO-G474RE. vfp_check() refuses any object that still holds one.
FPU_CPUS = ("cortex-m4", "cortex-m7", "cortex-m33")
VFP = re.compile(r"^\s*[0-9a-f]+:\s+(?:[0-9a-f]{4}\s?)+\s+(v[a-z0-9]+(?:\.[a-z0-9.]+)*)\s", re.M)


def rust_flags(cpu):
    return f"-C target-cpu={cpu}" + (" -C target-feature=-fpregs" if cpu in FPU_CPUS else "") + " --cap-lints warn"


def vfp_check(paths):
    """Exit if an object or library holds a floating-point (VFP/FPU) instruction: the images run soft float."""
    for p in paths:
        r = subprocess.run(["arm-none-eabi-objdump", "-d", p], capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"{p}: objdump failed: {r.stderr[-300:]}")
        found = VFP.findall(r.stdout)
        if found:
            sys.exit(f"{p}: {len(found)} floating-point instructions ({', '.join(sorted(set(found))[:6])}); the images "
                     "run soft float (FPU_CPUS, rust_flags)")


def recipes():
    """{adapter: (objects, Rust crate or None)}: objects as (language, source, object name, extra flags). The language
    is c or c++NN; the object name's prefix says where it goes in an image and how its bytes are classed."""
    L, G = LIBS, GEN
    nanopb = [f"-I{G}/nanopb", f"-I{L}/nanopb"]
    roo = [f"-I{G}/roo/out"] + [f"-I{L}/{d}/src" for d in ("roo_pb", "roo_io", "roo_logging", "roo_backport",
                                                           "roo_time", "roo_threads", "roo_flags")]
    out = {
        "pb_nanopb": ([("c", f"{KIND}/adapter_nanopb.c", "adapter_nanopb", nanopb),
                       ("c", f"{G}/nanopb/vl.pb.c", "gen_nanopb_vl", nanopb),
                       ("c", f"{G}/nanopb/vl_table.pb.c", "gen_nanopb_vl_table", nanopb),
                       ("c", f"{G}/nanopb/vl2.pb.c", "gen_nanopb_vl2", nanopb),
                       ("c", f"{L}/nanopb/pb_common.c", "lib_nanopb_common", nanopb),
                       ("c", f"{L}/nanopb/pb_decode.c", "lib_nanopb_decode", nanopb),
                       ("c", f"{L}/nanopb/pb_encode.c", "lib_nanopb_encode", nanopb)], None),
        "pb_micropb_cpp": ([("c++23", f"{KIND}/adapter_micropb_cpp.cpp", "adapter_micropb_cpp",
                             [f"-I{G}/micropb_cpp", f"-I{L}/micropb_cpp/src"])], None),
        "pb_roo_pb": ([("c++17", f"{KIND}/adapter_roo_pb.cpp", "adapter_roo_pb", roo),
                       ("c++17", f"{L}/roo_pb/src/roo_pb/wire.cpp", "lib_roo_wire", roo),
                       ("c++17", f"{L}/roo_io/src/roo_io/text/unicode.cpp", "lib_roo_unicode", roo)], None),
        "pb_ctl1": ([("c", f"{KIND}/ref_codec.c", "adapter_ctl1", ["-DREF_BROKEN=1", "-DREF_CODEC=pb_ctl1"])], None),
        "pb_ctl2": ([("c", f"{KIND}/ref_codec.c", "adapter_ctl2", ["-DREF_BROKEN=2", "-DREF_CODEC=pb_ctl2"])], None),
    }
    for c, sup in RUST_SUPPORTED.items():
        out[f"pb_{c}"] = rust_recipe(c, sup)
    if os.path.isdir(HELD):
        out.update(held_module().recipes(L, G, KIND, rust_recipe))
    return out


def rust_recipe(c, sup):
    return ([("c", f"{KIND}/adapter_rust.c", f"adapter_rust_{c}",
              [f"-DRUST_LIB={c}", f'-DRUST_NAME="{c}"', f"-DRUST_SUPPORTED={sup}"])], f"vl_{c}")


_held = []


def held_module():
    """../held/recipes.py, loaded once: recipes(), RUST_WS and GEN_DIRS of the held configurations."""
    if not _held:
        import importlib.util
        spec = importlib.util.spec_from_file_location("held_recipes", os.path.join(HELD, "recipes.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        RUST_WS.update(m.RUST_WS(KIND))
        GEN_DIRS.update(m.GEN_DIRS)
        _held.append(m)
    return _held[0]


def tables(name):
    """This directory's table and, when there, the held one of the same name."""
    return [os.path.join(KIND, name)] + ([os.path.join(HELD, name)] if os.path.isfile(os.path.join(HELD, name)) else [])


def lock_closure(lock, root):
    """The packages of a Cargo.lock that a root package needs, itself included: ["name version source checksum"],
    sorted (a configuration's own pins: its crate and every crate it builds with)."""
    head, *blocks = open(lock).read().split("\n[[package]]\n")
    pk = {}
    for b in blocks:
        f = dict(re.findall(r'^(name|version|source|checksum) = "([^"]*)"', b, re.M))
        deps = re.findall(r'^ "([^"]+)",?$', b.split("dependencies = [", 1)[1].split("]", 1)[0], re.M) \
            if "dependencies = [" in b else []
        pk.setdefault(f["name"], []).append((f, deps))
    keep, todo = {}, [(root, None)]
    while todo:
        n, v = todo.pop()
        for f, deps in pk[n]:
            if v not in (None, f["version"]) or (n, f["version"]) in keep:
                continue
            keep[(n, f["version"])] = " ".join(x for x in (n, f["version"], f.get("source", "path"), f.get("checksum")) if x)
            todo += [(d.split(" ")[0], d.split(" ")[1] if " " in d else None) for d in deps]
    return sorted(keep.values())


def provenance_py():
    """The sha256 over gen.sha256's lines of the host reference's modules (py/): what the board's inputs are made with."""
    return hashlib.sha256("".join(ln + "\n" for ln in open(os.path.join(GEN, "gen.sha256")).read().splitlines()
                                  if ln.split("  ", 1)[1].startswith("py/")).encode()).hexdigest()


def provenance(configs, gen):
    """{adapter: what is its own}: its libraries (libs.lock names), the generated code it compiles (gen_dirs and the
    sha256 over their lines of gen.sha256, or its Rust crate's generated files), and its Rust crate's closure in its
    workspace's Cargo.lock. The records carry these, not the whole build's (a held configuration's are its own too)."""
    lines = open(os.path.join(GEN, "gen.sha256")).read().splitlines()
    rec = recipes()
    out = {}
    for a, _k, libs, _n in configs:
        crate = rec[a][1]
        dirs = GEN_DIRS.get(a, [])
        mine = [ln for ln in lines if any(ln.split("  ", 1)[1].startswith(d + "/") for d in dirs)]
        e = {"libs": libs, "gen_dirs": dirs,
             "gen_sha256": hashlib.sha256("".join(ln + "\n" for ln in mine).encode()).hexdigest() if dirs else None}
        if crate:
            e["crate"] = crate
            e["rust_generated"] = gen["rust_generated"][crate]
            e["gen_sha256"] = hashlib.sha256("".join(f"{f} {h}\n" for f, h in sorted(e["rust_generated"].items()))
                                             .encode()).hexdigest()
            e["crates"] = lock_closure(os.path.join(RUST_WS[crate[len("vl_"):]], "Cargo.lock"), crate)
        out[a] = e
    return out


def sh(cmd, cwd=KIND, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, env=env)
    if r.returncode:
        sys.exit(" ".join(cmd)[:600] + "\n" + r.stdout[-2000:] + r.stderr[-4000:])
    return r.stdout


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def read_configs(with_libs=False):
    """[(adapter, kind, name)] of configs.txt (and the held one); with_libs: [(adapter, kind, libraries, name)]."""
    out = []
    for path in tables("configs.txt"):
        for n, ln in enumerate(open(path), 1):
            f = ln.split("#")[0].split(None, 3)
            if not f:
                continue
            if len(f) != 4 or f[1] not in ("c", "cxx", "rust", "control"):
                sys.exit(f"{path}:{n}: adapter, kind (c, cxx, rust or control), libraries (of libs.lock, or -) and name "
                         "expected")
            libs = [] if f[2] == "-" else f[2].split(",")
            out.append((f[0], f[1], libs, f[3].strip()) if with_libs else (f[0], f[1], f[3].strip()))
    if len({c[0] for c in out}) != len(out):
        sys.exit("configs.txt: an adapter is listed twice")
    missing = [c[0] for c in out if c[0] not in recipes()]
    if missing:
        sys.exit(f"configs.txt: no recipe for {', '.join(missing)} (onepb.py RECIPES)")
    return out


def read_slots():
    out = []
    for path in tables("slots.txt"):
        for n, ln in enumerate(open(path), 1):
            f = ln.split("#")[0].split()
            if f:
                if len(f) != 5:
                    sys.exit(f"{path}:{n}: five fields expected")
                out.append((f[0], int(f[1]), int(f[2]), int(f[3], 0), int(f[4], 0)))
    return out


def flags(board):
    inc = [f"-I{HERE}", f"-I{KIND}", f"-I{board.common}", f"-I{op.FW}/common"]
    # the flags of the version 2 benchmark (firmware/nrf5340-rb-bench/Makefile COMMONF), as the pools kind's
    common = board.arch.split() + [OPT, "-g", "-MD", "-Wall", "-Wextra", "-Wno-missing-field-initializers",
                                   "-Wno-unused-function", "-Wno-unused-parameter", "-DNDEBUG", "-DVL_BOARD", "-ffunction-sections",
                                   "-fdata-sections"] + inc
    cflags = common + ["-ffreestanding", "-std=c11"]
    cxxflags = common + ["-fno-exceptions", "-fno-rtti", "-fno-threadsafe-statics"]
    return cflags, cxxflags


def compile_cmd(board, lang, src, obj, extra):
    cflags, cxxflags = flags(board)
    if lang == "c":
        return ["arm-none-eabi-gcc"] + cflags + extra + ["-c", src, "-o", obj]
    return ["arm-none-eabi-g++"] + cxxflags + [f"-std={lang}"] + extra + ["-c", src, "-o", obj]


def objects(board, work, configs):
    """Everything an image links but main.o, once per board: startup.o, the fixed part's objects, each
    configuration's objects (recipes()), the Rust libraries; and the board's vectors.c (vectors.py, checked on the
    host by vectors_check.c before it is used)."""
    gen_py = os.path.join(GEN, "py")
    sh(["python3", "-I", f"{HERE}/vectors.py", gen_py, f"{work}/vectors.c"])
    sh(["gcc", "-std=c11", "-O1", "-Wall", "-Wextra", "-Werror", f"-I{KIND}", f"-I{HERE}", f"{work}/vectors.c",
        f"{KIND}/values.c", f"{HERE}/bsum.c", f"{KIND}/ref_codec.c", f"{HERE}/vectors_check.c", "-o", f"{work}/vectors_check"])
    print(sh([f"{work}/vectors_check"]).strip().splitlines()[-1], flush=True)
    jobs = [compile_cmd(board, "c", f"{board.common}/startup.c", f"{work}/startup.o", ["-fno-tree-loop-distribute-patterns"]),
            compile_cmd(board, "c", f"{KIND}/ref_codec.c", f"{work}/ref_codec.o", []),
            compile_cmd(board, "c", f"{HERE}/null_codec.c", f"{work}/null_codec.o", []),
            compile_cmd(board, "c", f"{HERE}/bsum.c", f"{work}/bsum.o", []),
            compile_cmd(board, "c", f"{work}/vectors.c", f"{work}/vectors.o", []),
            compile_cmd(board, "c", f"{KIND}/stackpaint.c", f"{work}/stackpaint.o", [])]
    rec = recipes()
    per, crates = {}, {}
    for a, _k, _n in configs:
        objs, crate = rec[a]
        per[a] = []
        for lang, src, name, extra in objs:
            o = f"{work}/{name}.o"
            if any(o in v for v in per.values()):
                sys.exit(f"{a}: object {o} twice")
            jobs.append(compile_cmd(board, lang, src, o, extra))
            per[a].append(o)
        if crate:
            crates[a] = crate
    with ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 2)) as pool:
        list(pool.map(sh, jobs))
    rt = op.RUST_TARGET[board.cpu]
    rust = {}
    if crates:
        env = dict(os.environ, RUSTFLAGS=rust_flags(board.cpu), CARGO_HOME=f"{work}/cargo-home")
        cmd = ["cargo", "build", "-q", "-j4", "--offline", "--locked", "--release", "--target", rt, "--target-dir",
               f"{work}/rust"]
        ws = {}
        for c in sorted(set(crates.values())):
            ws.setdefault(RUST_WS[c[len("vl_"):]], []).append(c)
        for d, cs in sorted(ws.items()):   # each workspace once, into the one target directory
            sh(cmd + [a for c in cs for a in ("-p", c)], cwd=d, env=env)
        for a, c in crates.items():
            lib = f"{work}/rust/{rt}/release/lib{c}.a"
            if not os.path.exists(lib):
                sys.exit(f"{a}: no {lib}")
            rust[a] = lib
    vfp_check([f"{work}/{o}" for o in ("startup.o", "ref_codec.o", "null_codec.o", "bsum.o", "vectors.o", "stackpaint.o")]
              + sorted({o for objs in per.values() for o in objs}) + sorted(set(rust.values())))
    return {"per": per, "rust": rust, "work": work, "rust_gen": rust_generated(f"{work}/rust/{rt}/release", crates)}


def rust_generated(rel, crates):
    """{crate: {file: sha256}} of the code each crate's build.rs generated (its OUT_DIR, the .rs files)."""
    out = {}
    for c in sorted(set(crates.values())):
        dirs = [d for d in sorted(os.listdir(f"{rel}/build")) if d.startswith(c + "-")
                and os.path.isdir(f"{rel}/build/{d}/out")] if os.path.isdir(f"{rel}/build") else []
        files = {}
        for d in dirs:
            for f in sorted(os.listdir(f"{rel}/build/{d}/out")):
                if f.endswith(".rs"):
                    files[f] = sha256(f"{rel}/build/{d}/out/{f}")
        if not files:
            sys.exit(f"{c}: no generated code in {rel}/build/{c}-*/out")
        out[c] = files
    return out


def ram_sections(paths):
    """[(linker script pattern, input section)] of every RAM input section with bytes in the objects and archives:
    the sections the guards go around."""
    out = []
    for p in paths:
        member = None
        for ln in sh(["arm-none-eabi-objdump", "-h", p]).splitlines():
            m = re.match(r"^(\S+):\s+file format", ln)
            if m:
                member = os.path.basename(m.group(1))
                continue
            f = ln.split()
            if len(f) >= 3 and f[0].isdigit() and (f[1].startswith(".data") or f[1].startswith(".bss")):
                if int(f[2], 16) == 0:
                    continue
                who = f"*{os.path.basename(p)}:{member}" if p.endswith(".a") else f"*{os.path.basename(p)}"
                out.append((who, f[1]))
    return out


def guarded_ld(board, j, objs, od):
    """The board's flash linker script for the image's slot, the fixed part and the adapter placed, and the guards."""
    ld = open(board.ld).read()
    ld, n1 = re.subn(r"^(\s*FLASH\s+\(rx\)\s*:\s*)ORIGIN = [^,]+, LENGTH = \S+",
                     lambda m: f"{m.group(1)}ORIGIN = {j['base']:#x}, LENGTH = {j['slot_bytes']}", ld, flags=re.M)
    ld, n2 = re.subn(re.escape("*(.text.time_call) *(.text.bench_adapter*)"), f"*(.text.time_call) {FIXED} {NEAR}", ld)
    work = objs["work"]
    mine = objs["per"].get(j["adapter"], [])
    paths = [f"{od}/main.o"] + [f"{work}/{o}" for o in FIXED_OBJS[1:]] + mine + (
        [objs["rust"][j["adapter"]]] if j["adapter"] in objs["rust"] else [])
    secs = ram_sections(paths)
    k = 0

    def guard():
        nonlocal k
        k += 1
        return f". = ALIGN(4); __vl_g{k - 1} = .; . = . + {GUARD_BYTES}; "

    data = "".join(guard() + f"{w}({s}) " for w, s in secs if s.startswith(".data")) + guard() + "*(.data*) " + guard()
    bss = "".join(guard() + f"{w}({s}) " for w, s in secs if s.startswith(".bss")) + guard() + "*(.bss*) *(COMMON) " + guard()
    ld, n3 = re.subn(re.escape("*(.data*)"), lambda m: data, ld)
    ld, n4 = re.subn(re.escape("*(.bss*) *(COMMON)"), lambda m: bss, ld)
    table = ("    .vl_guards : { . = ALIGN(4); __vl_guards_start = .; "
             + " ".join(f"LONG(__vl_g{i})" for i in range(k)) + " __vl_guards_end = .; } > FLASH\n\n")
    ld, n5 = re.subn(r"^(\s*\.results \(NOLOAD\))", lambda m: table + m.group(1), ld, flags=re.M)
    if (n1, n2, n3, n4, n5) != (1, 1, 1, 1, 1):
        sys.exit(f"{board.ld}: not the expected FLASH region, fixed part, .data, .bss and .results ({n1}{n2}{n3}{n4}{n5})")
    with open(f"{od}/slot.ld", "w") as fh:
        fh.write(ld)
    return k


def link_one(board, objs, j):
    work = objs["work"]
    od = f"{work}/one/{j['adapter']}-p{j['place']}-{j['base']:#x}"
    os.makedirs(od, exist_ok=True)
    sh(compile_cmd(board, "c", f"{HERE}/pbmain.c", f"{od}/main.o",
                   [f"-DBENCH_CODEC={j['adapter']}", f"-DBENCH_PLACE={j['place']}", f"-DBENCH_SHIFT={FAR}"]))
    j["guards"] = guarded_ld(board, j, objs, od)
    mine = objs["per"].get(j["adapter"], [])
    us = [f"-Wl,-u,{s}" for s in op.MEMSYMS + KEEP]
    sh(["arm-none-eabi-g++"] + board.arch.split() + [OPT, "-nostartfiles", "--specs=nano.specs",
        "--specs=nosys.specs", "-Wl,--gc-sections", "-Wl,-n", "-T", f"{od}/slot.ld", f"-Wl,-Map={od}/fw.map"] + us +
       [f"{od}/main.o", f"{work}/startup.o"] + [f"{work}/{o}" for o in FIXED_OBJS[1:]] + mine + ["-Wl,-lc_nano"] +
       ([objs["rust"][j["adapter"]]] if j["adapter"] in objs["rust"] else []) + ["-o", f"{od}/fw.elf"])
    # the C library's memory functions before the Rust library's (compiler_builtins), as onepool.py
    return f"{od}/fw.elf"


def check(board, j, elf, syms, state):
    """onetimer.py check() with this kind's fixed part (FIXED_NAMES) and result block (RESULT_WORDS): the fixed part
    the same in every image; memcpy on 32 bytes; one result block of the right size at the start of RAM; the
    descriptor's functions between the placement bytes and the gap (a Rust configuration's may lie in its library,
    behind the gap: adapter_rust.c names the crate's functions); FAR bytes between the adapter and the library; and
    everything behind the fixed part at the same offsets at every placement."""
    end = [a for a, _, _, n in syms if n == "_bench_fixed_end"]
    start = [a for a, _, _, n in syms if n == "_bench_near_start"]
    near = [a for a, _, _, n in syms if n == "_bench_near_end"]
    if len(end) != 1 or len(start) != 1 or len(near) != 1:
        sys.exit(f"{elf}: no end of the fixed part or no start or end of the adapter's code")
    if start[0] - end[0] != j["place"]:
        sys.exit(f"{elf}: the adapter's code starts {start[0] - end[0]} bytes behind the fixed part, not {j['place']}")
    part = [(a - j["base"], s, n) for a, s, t, n in syms if j["base"] <= a < end[0] and s is not None and t in "tTrRdD"]
    part.append((end[0] - j["base"], 0, "_bench_fixed_end"))
    where = {n: a for a, s, n in part}
    # every symbol in the range for the names (an assembly function, newlib's memchr, has no size)
    where.update({n: a - j["base"] for a, s, t, n in syms if j["base"] <= a < end[0] and n not in where})
    for n in FIXED_NAMES:
        if n not in where:
            sys.exit(f"{elf}: {n} is not in the fixed part")
    if where["memcpy"] % 32:
        sys.exit(f"{elf}: memcpy at offset {where['memcpy']:#x}, not on a 32-byte boundary")
    if state.get("fixed") is None:
        state["fixed"], state["first"] = part, j
    elif part != state["fixed"]:
        f = state["first"]
        sys.exit(f"{elf}: its fixed part differs from that of {f['adapter']} p{f['place']}: "
                 + ", ".join(f"{a:#x} {n}" for a, s, n in sorted(set(part) ^ set(state["fixed"]))[:6]))
    sel = [a for a, _, _, n in syms if n == "vl_select"]
    if board.sel_fixed is not None:
        if sel:
            sys.exit(f"{elf}: selection words in RAM, the board keeps them at {board.sel_fixed:#x}")
        state["sel"] = board.sel_fixed
    elif len(sel) != 1 or state.get("sel") not in (None, sel[0]):
        sys.exit(f"{elf}: selection words at {sel}, other images {state.get('sel')}")
    else:
        state["sel"] = sel[0]
    res = [(a, s) for a, s, _, n in syms if n == "results"]
    if res != [(board.rbase, 4 * RESULT_WORDS)]:
        sys.exit(f"{elf}: the result block {res}, expected {4 * RESULT_WORDS} bytes at {board.rbase:#x}")
    gs = [a for a, _, _, n in syms if n in ("__vl_guards_start", "__vl_guards_end")]
    if len(gs) != 2 or (gs[1] - gs[0]) // 4 != j["guards"]:
        sys.exit(f"{elf}: the guard table is not {j['guards']} addresses")
    if j["adapter"] == "pb_null":
        return
    desc = [(a, s) for a, s, t, n in syms if n == j["adapter"] and s]
    if len(desc) != 1:
        sys.exit(f"{elf}: no descriptor {j['adapter']}")
    w = op.words_of(elf, desc[0][0], desc[0][1] // 4)
    funcs_at = {a for a, s, t, n in syms if t in "tTwW"}
    if w is None:
        sys.exit(f"{elf}: the descriptor {j['adapter']} is not in a loaded segment")
    fns = [x & ~1 for x in w if x & 1 and (x & ~1) in funcs_at]
    if len(fns) != 4:
        sys.exit(f"{elf}: the descriptor {j['adapter']} names {len(fns)} functions, not 4")
    late = [f for f in fns if not start[0] <= f < near[0] and not (j["kind"] == "rust" and f >= near[0] + FAR)]
    if late:
        sys.exit(f"{elf}: functions of the adapter not between the placement bytes and the gap: "
                 f"{', '.join(hex(f) for f in late)}")
    behind = [a for a, s, t, n in syms if t in "tTwW" and s and a >= near[0] and n != "bench_shift"]
    if behind and min(behind) - near[0] < FAR:
        sys.exit(f"{elf}: code {min(behind) - near[0]} bytes behind the adapter, less than {FAR}")
    top = j["base"] + j["slot_bytes"]
    moved = sorted((n, s, a - start[0], a < near[0]) for a, s, t, n in syms
                   if start[0] <= a < top and s and t in "tTwWrRdD" and n not in ("bench_place", "bench_shift"))
    first = state.setdefault("moved", {}).setdefault(j["adapter"], (moved, j["place"]))
    off = [(n, a, a0) for (n, s, a, nr), (n0, s0, a0, nr0) in zip(moved, first[0])
           if (n, s, nr) != (n0, s0, nr0) or abs(a - a0) >= (1 if nr else op.ALIGN_SLACK)]
    if len(moved) != len(first[0]) or off:
        sys.exit(f"{elf}: behind the fixed part not as at placement {first[1]} ({len(moved)} and {len(first[0])} "
                 "symbols): " + ", ".join(f"{n} {a:#x} {a0:#x}" for n, a, a0 in off[:6]))
    j["place_slack"] = max((abs(a - a0) for (_, _, a, _), (_, _, a0, _) in zip(moved, first[0])), default=0)
    j["far_code_bytes"] = (max(a + (s or 0) for a, s, t, n in syms if t in "tTwW" and a >= min(behind)) - min(behind)) if behind else 0


def classify(sec):
    if sec.startswith(".text"):
        return "code"
    if sec.startswith(".rodata"):
        return "const"
    if sec.startswith((".data", ".bss")):
        return "ram"
    return None


def owner(obj, crate):
    """Whose bytes an object's sections are (the module docstring)."""
    if obj.startswith("adapter_"):
        return "ours"
    if obj.startswith("lib_"):
        return "library"
    if obj.startswith("gen_"):
        return "generated"
    if crate and obj.startswith(crate + "-"):
        return "crate"
    if obj.startswith(("core-", "compiler_builtins-")):
        return "rust_core"
    if obj.endswith(".rcgu.o"):
        return "library"
    return "toolchain"


def sizes_of(mapfile, null, adapter, crate):
    """A configuration's sizes in its image, from the link map: the input sections the image has and the null image
    has not, by object and section, classed by owner(). Not counted: the descriptor (the section of that name), the
    placement and gap bytes, strings (.rodata.str*: names, which the linker merges across objects), the guards (no
    input section). flash = code + const."""
    by = {}
    syms = []
    for (obj, sec), size in sorted(op.map_sections(mapfile).items()):
        if ((obj, sec) in null or sec in (".bench_place", ".bench_shift") or sec.startswith(".rodata.str")
                or sec.rsplit(".", 1)[-1] == adapter):
            continue
        cls = classify(sec)
        if cls is None:
            continue
        who = owner(obj, crate)
        t = by.setdefault(who, {"code": 0, "const": 0, "ram": 0})
        t[cls] += size
        syms.append([obj, sec, size, who, cls])
    tot = {c: sum(t[c] for t in by.values()) for c in ("code", "const", "ram")}
    return {"code_bytes": tot["code"], "const_bytes": tot["const"], "flash_bytes": tot["code"] + tot["const"],
            "ram_static_bytes": tot["ram"],
            "by_owner": {w: dict(t, flash=t["code"] + t["const"]) for w, t in sorted(by.items())},
            "sections": syms}


def build(board, jobs, out, configs):
    work = os.path.join(KIND, "build", "p1work", board.name)
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    objs = objects(board, work, configs)
    crates = {a: c for a, (_o, c) in recipes().items() if c}
    with ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 2)) as pool:
        elfs = list(pool.map(lambda j: link_one(board, objs, j), jobs))
    j0 = jobs[0]
    null_job = {"adapter": "pb_null", "kind": "c", "place": j0["place"], "base": j0["base"], "slot_bytes": j0["slot_bytes"]}
    null_elf = link_one(board, objs, null_job)
    null_map = os.path.join(os.path.dirname(null_elf), "fw.map")
    check(board, null_job, null_elf, ob.symbols(null_elf), {})
    null = op.map_sections(null_map)
    state = {}
    for j, src in zip(jobs, elfs):
        j["_map"] = os.path.join(os.path.dirname(src), "fw.map")
        d = f"{out}/img/{j['adapter']}-p{j['place']}"
        os.makedirs(d, exist_ok=True)
        elf = f"{d}/fw.elf"
        shutil.copyfile(src, elf)
        shutil.copyfile(j["_map"], f"{d}/fw.map")
        img = ob.image(elf, j["base"])
        if len(img) > j["slot_bytes"]:
            sys.exit(f"{elf}: {len(img)} bytes, its slot has {j['slot_bytes']}")
        syms = ob.symbols(elf)
        check(board, j, elf, syms, state)
        mp = open(j["_map"]).read()
        for o in objs["per"][j["adapter"]]:   # every object of the configuration is in the link map
            if os.path.basename(o) not in mp:
                sys.exit(f"{elf}: {os.path.basename(o)} not in the link map")
        j["sizes"] = sizes_of(j.pop("_map"), null, j["adapter"], crates.get(j["adapter"]))
        first = state.setdefault("sizes", {}).setdefault(j["adapter"], (j["sizes"], j["place"]))
        if {k: v for k, v in first[0].items() if k != "sections"} != {k: v for k, v in j["sizes"].items() if k != "sections"}:
            sys.exit(f"{elf}: sizes {j['sizes']}, at placement {first[1]} {first[0]}")
        sh(["sh", "-c", f"arm-none-eabi-nm -S --size-sort -C {elf} > {d}/nm.txt"])
        j.update(bytes=len(img), elf=elf, sha256=ob.sha256(open(elf, "rb").read()), image_sha256=ob.sha256(img))
    nd = f"{out}/img/pb_null"
    os.makedirs(nd, exist_ok=True)
    shutil.copyfile(null_elf, f"{nd}/fw.elf")
    shutil.copyfile(null_map, f"{nd}/fw.map")
    with open(f"{out}/fixed.txt", "w") as fh:
        fh.write("".join(f"{a:#07x} {s:5d} {n}\n" for a, s, n in state["fixed"]))
    info = {"select_addr": state["sel"], "fixed_bytes": state["fixed"][-1][0],
            "fixed_sha256": ob.sha256(open(f"{out}/fixed.txt", "rb").read())}
    null_info = {"elf": f"{nd}/fw.elf", "sha256": ob.sha256(open(f"{nd}/fw.elf", "rb").read()),
                 "place": null_job["place"], "base": f"{null_job['base']:#010x}"}
    gen = {"gen_sha256": sha256(os.path.join(GEN, "gen.sha256")), "rust_generated": objs["rust_gen"],
           "vectors_sha256": sha256(f"{objs['work']}/vectors.c")}
    return info, null_info, gen


def main():
    args = sys.argv[1:]
    if len(args) < 2 or args[0] not in ("sizes", "table"):
        sys.exit(__doc__)
    mode, bname, args = args[0], args[1], args[2:]
    out, only = None, None
    while args:
        o = args.pop(0)
        if o == "--out" and args:
            out = args.pop(0)
        elif o == "--bundle" and args and mode == "table":
            only = [int(n) for n in args.pop(0).split(",")]
        else:
            sys.exit(__doc__)
    if not os.path.isdir(os.path.join(op.FW, "common", bname)):
        sys.exit(f"unknown board {bname}")
    if not os.path.exists(os.path.join(GEN, "gen.sha256")):
        sys.exit(f"no generated code in {GEN} (gen/gen-all.sh first)")
    board = op.Board(bname)
    out = out or os.path.join(KIND, OUT, bname)
    os.makedirs(out, exist_ok=True)
    configs = read_configs()
    kinds = {a: k for a, k, _ in configs}
    names = {a: n for a, _, n in configs}

    if mode == "sizes":
        jobs = [{"adapter": a, "kind": k, "name": n, "place": SIZES_PLACE, "base": board.fbase + BOOT_LEN,
                 "slot_bytes": min(board.flen, SEG) - BOOT_LEN} for a, k, n in configs]
        info, _null, gen = build(board, jobs, f"{out}/sizes", configs)
        with open(f"{out}/sizes.json", "w") as fh:
            json.dump({"board": bname, "flash_bytes": board.flen, "place": SIZES_PLACE, "far_bytes": FAR,
                       "fixed_bytes": info["fixed_bytes"], "bytes": {j["adapter"]: j["bytes"] for j in jobs},
                       "guards": {j["adapter"]: j["guards"] for j in jobs},
                       "sizes": {j["adapter"]: {k: v for k, v in j["sizes"].items() if k != "sections"} for j in jobs},
                       **gen}, fh, indent=1)
            fh.write("\n")
        shutil.rmtree(f"{out}/sizes")
        big = max(jobs, key=lambda j: j["bytes"])
        print(f"{bname}: {len(jobs)} configurations, fixed part {info['fixed_bytes']} bytes, images "
              f"{min(j['bytes'] for j in jobs)} to {big['bytes']} bytes ({big['adapter']}), {out}/sizes.json", flush=True)
        return

    numbered = {}
    for a, place, seg, off, length in read_slots():
        if a not in kinds:
            sys.exit(f"slots.txt: {a} is not in configs.txt")
        if off % UNIT or length % UNIT or off < BOOT_LEN or off + length > SEG:
            sys.exit(f"slots.txt: {a} p{place}: not a slot on {UNIT}-byte boundaries behind the first {BOOT_LEN} "
                     "bytes of a segment")
        b = seg // board.per_bundle
        if only is None or b in only:
            numbered.setdefault(b, []).append(
                {"adapter": a, "kind": kinds[a], "name": names[a], "place": place, "segment": seg, "offset": off,
                 "base": board.fbase + (seg % board.per_bundle) * SEG + off, "slot_bytes": length})
    if not numbered:
        sys.exit("no images in the slots asked for (pbslots.py assign first)")
    if only and set(only) - set(numbered):
        sys.exit(f"no images in bundle {sorted(set(only) - set(numbered))}")
    groups = {f"bundle{b}": numbered[b] for b in sorted(numbered)}
    alljobs = [j for g in groups.values() for j in g]
    if len({(j["adapter"], j["place"]) for j in alljobs}) != len(alljobs):
        sys.exit("an image (adapter and placement) is listed twice")
    for g in groups.values():
        end = board.fbase + BOOT_LEN
        for j in sorted(g, key=lambda j: j["base"]):
            if j["base"] < end or j["base"] + j["slot_bytes"] > board.fbase + board.flen:
                sys.exit(f"{j['adapter']} p{j['place']} at {j['base']:#x}: not a free slot in flash")
            end = j["base"] + j["slot_bytes"]
    for f in os.listdir(out):
        if re.fullmatch(r"bundle\d*\.(elf|json)", f) and (only is None or f.split(".")[0] in groups):
            os.remove(f"{out}/{f}")
    if only is None and os.path.isdir(f"{out}/img"):
        shutil.rmtree(f"{out}/img")

    info, null, gen = build(board, alljobs, out, configs)
    for name, jobs in groups.items():
        extra = {"kind": "protobuf", "far_bytes": FAR, "layout": LAYOUT, "result_bytes": 4 * RESULT_WORDS,
                 "results_addr": f"{board.rbase:#010x}", "bundle": int(name[6:]), "segment_bytes": SEG,
                 "segments_per_bundle": board.per_bundle, **gen}
        ob.bundle(board, [{k: v for k, v in j.items() if k != "sizes"} for j in jobs], info, out, name, extra)
    if only is None:
        sizes = {}
        for j in alljobs:
            s = sizes.setdefault(j["adapter"], {"name": j["name"], "kind": j["kind"], **j["sizes"], "images": []})
            s["images"].append({"place": j["place"], "base": f"{j['base']:#010x}", "sha256": j["sha256"],
                                "image_sha256": j["image_sha256"], "guards": j["guards"]})
        with open(f"{out}/sizes-p1.json", "w") as fh:
            json.dump({"board": bname, "cpu": board.cpu, "opt": OPT, "null": null, "fixed_bytes": info["fixed_bytes"],
                       "fixed_sha256": info["fixed_sha256"], **gen, "configurations": sizes}, fh, indent=1)
            fh.write("\n")
        with open(f"{out}/configs-p1.json", "w") as fh:
            json.dump({"board": bname, "gen_py_sha256": provenance_py(), "vectors_sha256": gen["vectors_sha256"],
                       "configurations": provenance(read_configs(with_libs=True), gen)}, fh, indent=1)
            fh.write("\n")


if __name__ == "__main__":
    main()
