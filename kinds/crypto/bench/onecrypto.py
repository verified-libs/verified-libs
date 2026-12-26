#!/usr/bin/env python3
"""Build the cryptographic-primitives kind's benchmark images, one per configuration and placement, each
linked for its own slot in flash, and the bundles written to a board, by the method of version 2
(firmware/nrf5340-rb-bench/onebundle.py), from the kind skeleton's builder. Each configuration is built from its own
line of ../build.txt: its adapter (compiled with -DVL_ADAPTER=<adapter> -DVL_NAME="<name>" and its defines) and its
library's sources with the same defines, into an archive of its own, or its Rust crate as a static library for the
board's target (the vendored crates under LIBS/crates, offline); a library's configurations are often the same sources
with other defines, so they are never linked together. A configuration whose build.txt boards do not name the board is
not built for it. The boot stub, the bundle's ELF and its manifest are made by onebundle.py's own functions, unchanged;
the board support (firmware/common/<board>) is used unchanged. Runs inside the toolchain image with the repository at
/work and the libraries at LIBS (onebuild.sh does that). No board is touched.

Usage: python3 -I onecrypto.py sizes  BOARD [--out DIR]
       python3 -I onecrypto.py table  BOARD [--bundle N[,N...]] [--out DIR]

sizes   every configuration of ../configs.txt once, at the largest placement: DIR/sizes.json (cryptoslots.py assign).
table   the images of ../slots.txt and the bundles that hold them.

Output in DIR (default ../build/v2/<board>): img/<adapter>-p<placement>/fw.elf, nm.txt; bundle<N>.elf and
bundle<N>.json (onebundle.py's manifest, with result_bytes added); fixed.txt.

An image: the fixed part, the same code at the same offsets in every image of the board (vector table, harness and
time_call, the C library's memory functions with memcpy on a 32-byte boundary, main, the reference, the board's known
answers (kat.o, with the CAVP short messages), start-up code);
then the placement bytes (.bench_place); then the configuration's adapter code (every adapter_*.o); then FAR bytes
(.bench_shift); then the library's code and all constant data. Checked for every image: it fits its slot; the fixed
part is the same as in every other image of the board and holds memcpy (on a 32-byte boundary), memmove, memset,
memcmp, time_call, main and the reference; the selection words are where the stub reads them; the adapter's code
starts exactly the placement behind the fixed part; the adapter's functions (the descriptor's) lie before the gap
and other code at least FAR bytes behind it; everything behind the fixed part lies at the same offsets from the
adapter's start as in the configuration's other images (within ALIGN_SLACK behind the gap; constant data whose own
section asks for a larger alignment may be off by less than that alignment, and lies on it in every image: a library's
table stays on its boundary while the code moves, wolfCrypt's K on the Cortex-M0+); the result block lies at
the start of RAM and has the size the host reads (run-crypto.py).

An AEAD configuration (build.txt prim=) is built the same way, with main_aead.c and kat_aead.c in the place of main.c and
kat.c, so its images have a fixed part of their own, the same in every AEAD image of the board; a bundle holds images of
one family only (cryptoslots.py). An AEAD bundle also carries the vector block (gen-aead.py, build/gen/aead_block.bin)
BLOCK_OFFSET bytes from the start of the flash, outside the slots; the manifest says family "aead" and names the block
(data_parts). An AEAD image's RAM must leave the stack its painted depth and more.

Each image's sizes (map_sizes(): the bytes its adapter and library add, flash and RAM) go into the manifest.
A new kind: its scenario in main.c, RESULT_WORDS and FIXED_NAMES here, the reference's object in FIXED and objects(),
what its records claim of an image's sizes in map_sizes().
"""
import json
import os
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
REPO = os.path.normpath(os.path.join(KIND, "../.."))
FW = os.path.join(REPO, "firmware")
sys.path.insert(0, os.path.join(FW, "nrf5340-rb-bench"))
import onebundle as ob  # noqa: E402  (image, symbols, stub, bundle, region, sha256, sh)

LIBS = os.environ.get("LIBS", "/libs")
UNIT, BOOT_LEN, SEG = ob.UNIT, ob.BOOT_LEN, ob.SEG
SIZES_PLACE = ob.SIZES_PLACE
FAR = 6144            # as version 2 (firmware/nrf5340-rb-bench/Makefile FAR)
OPT = "-O2"           # as version 2
ALIGN_SLACK = 8       # check(): code behind the gap lies less than this off the placement; data too, but for data_off()
LAYOUT = "fixed, placement, adapter, far, library"   # the order in an image, in the manifest and the run files
# by family: SHA-256's images and the AEAD primitives'
RESULT_WORDS = {"sha256": 8 + 5 * 9 + 2 * (2 * 6 * 5 + 1) + 6 + 6,      # struct results in main.c
                "aead": 16 + 11 + 5 * 9 + 1 + 2 * 13 * 13 + 2 * 2 * 5 + 13 + 6}   # and in main_aead.c; with AEAD_LONG:
RESULT_WORDS["aead-long"] = RESULT_WORDS["aead"] + 2 * 13 + 2 * 2 + 2
SOURCES = {"sha256": ("main.c", "kat.c"), "aead": ("main_aead.c", "kat_aead.c"), "aead-long": ("main_aead.c", "kat_aead.c")}
FIXED_NAMES = {f: ("memcpy", "memmove", "memset", "memcmp", "time_call", "main", "ref_sha256", k)
               for f, k in (("sha256", "kat_run"), ("aead", "kat_aead_run"), ("aead-long", "kat_aead_run"))}
BLOCK_OFFSET = 224 * 1024     # the last 32 KB of a bundle's first segment (cryptoslots.py BLOCK_BYTES)
BLOCK = os.path.join(KIND, "build/gen/aead_block.bin")
STACK_ROOM = 8192 + 2048      # main_aead.c STACK_PAINT, and what is above it
RUST_TARGET = {"cortex-m0plus": "thumbv6m-none-eabi", "cortex-m4": "thumbv7em-none-eabi",
               "cortex-m7": "thumbv7em-none-eabi", "cortex-m33": "thumbv8m.main-none-eabi"}
MEMSYMS = ("memcpy memmove memset memcmp __aeabi_memcpy __aeabi_memcpy4 __aeabi_memcpy8 __aeabi_memmove "
           "__aeabi_memmove4 __aeabi_memmove8 __aeabi_memset __aeabi_memset4 __aeabi_memset8 __aeabi_memclr "
           "__aeabi_memclr4 __aeabi_memclr8").split()   # firmware/common/rust.mk RUST_MEMSYMS

FIXED = (". = ALIGN(32); *libc_a-memcpy.o(.text*) *libc_a-memcpy-stub.o(.text*) *libc_a-memmove.o(.text*) "
         "*libc_a-memset.o(.text*) *libc_a-memcmp.o(.text*) *libc_a-aeabi_mem*.o(.text*) "
         "*main.o(.text*) *main.o(.rodata .rodata.[!s]*) *ref_sha256.o(.text*) *ref_sha256.o(.rodata .rodata.[!s]*) "
         "*kat.o(.text*) *kat.o(.rodata .rodata.[!s]*) "
         "*startup.o(.text*) *startup.o(.rodata .rodata.[!s]*) _bench_fixed_end = .;")
NEAR = "KEEP(*(.bench_place)) _bench_near_start = .; *adapter_*.o(.text*) _bench_near_end = .;"


def read_configs():
    out = []
    for n, ln in enumerate(open(os.path.join(KIND, "configs.txt")), 1):
        f = ln.split("#")[0].split(None, 2)
        if not f:
            continue
        if len(f) != 3 or f[1] not in ("c", "rust"):
            sys.exit(f"configs.txt:{n}: adapter, kind (c or rust) and name expected")
        out.append((f[0], f[1], f[2].strip()))
    if len({c[0] for c in out}) != len(out):
        sys.exit("configs.txt: an adapter is listed twice")
    return out


def read_build():
    """build.txt: {adapter: {key: value}} (bench/hostbuild.py reads the same file)"""
    out = {}
    for n, ln in enumerate(open(os.path.join(KIND, "build.txt")), 1):
        ln = ln.split("#")[0].rstrip("\n")
        if not ln.strip():
            continue
        f = ln.split("\t")
        d = {}
        for kv in f[1:]:
            if kv.strip():
                k, _, v = kv.partition("=")
                d[k.strip()] = v.strip()
        if d.get("lang") not in ("c", "rust"):
            sys.exit(f"build.txt:{n}: lang=c or lang=rust")
        out[f[0].strip()] = d
    return out


def family(d):
    """which of the three kinds of images a configuration's build.txt line asks for"""
    return "sha256" if not d.get("prim") else "aead-long" if d["prim"].startswith("aes-") else "aead"


def applies(d, board):
    """whether a configuration's build.txt boards name the board (all, or firmware board names)"""
    b = d.get("boards", "all").split()
    return b == ["all"] or board.name in b


def read_slots():
    out = []
    for n, ln in enumerate(open(os.path.join(KIND, "slots.txt")), 1):
        f = ln.split("#")[0].split()
        if f:
            if len(f) != 5:
                sys.exit(f"slots.txt:{n}: five fields expected")
            out.append((f[0], int(f[1]), int(f[2]), int(f[3], 0), int(f[4], 0)))
    return out


class Board:
    """What onebundle.py's stub() and bundle() read of a board, from the board support under firmware/common."""

    def __init__(self, name):
        self.name = name
        self.common = os.path.join(FW, "common", name)
        mk = open(os.path.join(self.common, "board.mk")).read()
        self.arch = re.search(r"^ARCH\s*=\s*(.+)$", mk, re.M).group(1).strip()
        self.ld = os.path.join(self.common, re.search(r"^LD_FLASH\s*=\s*\$\(COMMON\)/(\S+)", mk, re.M).group(1))
        self.fbase, self.flen = ob.region(self.ld, "FLASH")
        self.rbase, self.rlen = ob.region(self.ld, "RAM")
        self.per_bundle = self.flen // SEG
        self.far = FAR
        m = re.search(r"^#define\s+BOARD_SELECT_ADDR\s+(0x[0-9A-Fa-f]+)",
                      open(os.path.join(self.common, "board_uart.h")).read(), re.M)
        self.sel_fixed = int(m.group(1), 16) if m else None
        self.cpu = re.search(r"-mcpu=(\S+)", self.arch).group(1)


def flags(board):
    inc = [
        f"-I{HERE}",
        f"-I{board.common}",
        f"-I{FW}/common",
        f"-I{KIND}",
        f"-I{KIND}/build/gen",
    ]
    common = board.arch.split() + [OPT, "-g", "-MD", "-Wall", "-Wextra", "-Wno-missing-field-initializers",
                                   "-Wno-unused-function", "-DNDEBUG", "-ffunction-sections", "-fdata-sections"] + inc
    cflags = common + ["-ffreestanding", "-std=c11"]
    # the libraries' sources and the adapters without it, as a user builds them (objects(); 2026-12-24): it also takes the
    # compiler's own memcpy and memset away, and a copy of 4 bytes is then a call. Our own files keep it
    cxxflags = common + ["-std=c++20", "-fno-exceptions", "-fno-rtti", "-fno-threadsafe-statics"]
    return cflags, cxxflags


def objects(board, work, adapters):
    """Everything an image links but main.o, once per board: startup.o, ref_sha256.o, kat.o; and per configuration
    (adapters: those of this build) an archive of its adapter (<adapter>.o, an adapter_*.o) and its library's sources
    (lib_<n>.o), or with its Rust crate's static library beside it."""
    cflags, _ = flags(board)
    libflags = [x for x in cflags if x != "-ffreestanding"]
    build = read_build()
    names = {a: n for a, _, n in read_configs()}
    jobs = [(["arm-none-eabi-gcc"] + cflags + ["-fno-tree-loop-distribute-patterns", "-c",
              f"{board.common}/startup.c", "-o", f"{work}/startup.o"]),
            (["arm-none-eabi-gcc"] + cflags + ["-c", f"{KIND}/ref_sha256.c", "-o", f"{work}/ref_sha256.o"]),
            ]
    for fam in sorted({family(build.get(a, {})) for a in adapters}):   # both named kat.o: the linker script knows it by that
        os.makedirs(f"{work}/{fam}", exist_ok=True)
        jobs.append(["arm-none-eabi-gcc"] + cflags + ["-c", f"{KIND}/{SOURCES[fam][1]}", "-o", f"{work}/{fam}/kat.o"])
    arch, rust = {}, {}
    for a in sorted(adapters):
        d = build.get(a)
        if d is None:
            sys.exit(f"build.txt: no line for {a}")
        o = f"{work}/o/{a}"
        os.makedirs(o, exist_ok=True)
        inc = [f"-I{KIND}/{i}" for i in d.get("kinc", "").split()] + [f"-I{LIBS}/{i}" for i in d.get("inc", "").split()]
        defs = d.get("defs", "").split()
        jobs.append(["arm-none-eabi-gcc"] + libflags + inc + defs + [f"-DVL_ADAPTER={a}", f'-DVL_NAME="{names[a]}"',
                     "-c", f"{KIND}/{d['adapter']}", "-o", f"{o}/{a}.o"])
        arch[a] = [f"{o}/{a}.o"]
        for i, src in enumerate(d.get("src", "").split()):
            jobs.append(["arm-none-eabi-gcc"] + libflags + inc + defs + ["-w", "-c", f"{LIBS}/{src}", "-o", f"{o}/lib_{i}.o"])
            arch[a].append(f"{o}/lib_{i}.o")
        if d["lang"] == "rust":
            rust[a] = d
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
        list(pool.map(ob.sh, jobs))
    libs = {}
    for a, members in arch.items():
        lib = f"{work}/o/{a}/objs.a"
        if os.path.exists(lib):
            os.remove(lib)
        ob.sh(["arm-none-eabi-ar", "rcs", lib] + members)
        libs[a] = [lib]
    for a, d in rust.items():
        libs[a].append(rust_lib(board, a, d, work))
    return {"libs": libs}


def rust_lib(board, a, d, work):
    """the configuration's crate as a static library for the board's target, with its cfg; LIBS/crates is the vendored
    registry (fetch.sh), cargo offline and locked"""
    target = RUST_TARGET[board.cpu]
    home = f"{work}/cargo-home"
    os.makedirs(home, exist_ok=True)
    with open(f"{home}/config.toml", "w") as fh:
        fh.write(f'[source.crates-io]\nreplace-with = "vl"\n[source.vl]\ndirectory = "{LIBS}/crates"\n[net]\noffline = true\n')
    tdir = f"{work}/rust/{a}"
    toks = d.get("cfg", "").split()   # "+name": a Cargo feature of the glue crate; else a rustc --cfg value
    env = dict(os.environ, CARGO_HOME=home, RUSTFLAGS=" ".join(f"--cfg {c}" for c in toks if not c.startswith("+")))
    feats = [c[1:] for c in toks if c.startswith("+")]
    import subprocess
    r = subprocess.run(["cargo", "build", "-q", "--offline", "--locked", "--release", "--target", target,
                        "--manifest-path", f"{KIND}/{d['crate']}/Cargo.toml", "--target-dir", tdir]
                       + (["--features", ",".join(feats)] if feats else []),
                       env=env, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{a}: the Rust crate does not build for {target}:\n{r.stdout}{r.stderr}")
    out = [f for f in os.listdir(f"{tdir}/{target}/release") if f.startswith("libvl_") and f.endswith(".a")]
    if len(out) != 1:
        sys.exit(f"{a}: {len(out)} static libraries libvl_*.a from its crate (one wanted)")
    return f"{tdir}/{target}/release/{out[0]}"


def link_one(board, objs, j, work):
    cflags, _ = flags(board)
    od = f"{work}/one/{j['adapter']}-p{j['place']}-{j['base']:#x}"
    os.makedirs(od, exist_ok=True)
    ld = open(board.ld).read()
    ld, n1 = re.subn(r"^(\s*FLASH\s+\(rx\)\s*:\s*)ORIGIN = [^,]+, LENGTH = \S+",
                     lambda m: f"{m.group(1)}ORIGIN = {j['base']:#x}, LENGTH = {j['slot_bytes']}", ld, flags=re.M)
    ld, n2 = re.subn(re.escape("*(.text.time_call) *(.text.bench_adapter*)"), f"*(.text.time_call) {FIXED} {NEAR}", ld)
    if n1 != 1 or n2 != 1:
        sys.exit(f"{board.ld}: no FLASH region or no place for the fixed part")
    with open(f"{od}/slot.ld", "w") as fh:
        fh.write(ld)
    ob.sh(["arm-none-eabi-gcc"] + cflags + [f"-DBENCH_ADAPTER={j['adapter']}", f"-DBENCH_PLACE={j['place']}",
           f"-DBENCH_SHIFT={FAR}"] + ([f"-DAEAD_BLOCK_ADDR={board.fbase + BLOCK_OFFSET:#x}u"] if j["family"] != "sha256" else []) + (["-DAEAD_LONG"] if j["family"] == "aead-long" else [])
          + ["-c", f"{HERE}/{SOURCES[j['family']][0]}", "-o", f"{od}/main.o"])
    us = [f"-Wl,-u,{s}" for s in MEMSYMS + (["adapter_ref"] if j["family"] == "sha256" else [])]
    ob.sh(["arm-none-eabi-g++"] + board.arch.split() + [OPT, "-nostartfiles", "--specs=nano.specs",
           "--specs=nosys.specs", "-Wl,--gc-sections", "-Wl,-n", "-T", f"{od}/slot.ld", f"-Wl,-Map={od}/fw.map"] + us +
          [f"{od}/main.o", f"{work}/startup.o", f"{work}/ref_sha256.o", f"{work}/{j['family']}/kat.o", "-Wl,--start-group",
           objs["libs"][j["adapter"]][0], "-lc_nano"] + objs["libs"][j["adapter"]][1:] + ["-Wl,--end-group",
           "-o", f"{od}/fw.elf"])
    return f"{od}/fw.elf"


def words_of(elf, addr, count):
    """count little-endian words at addr from the loaded segments of an ELF."""
    import struct
    data = open(elf, "rb").read()
    phoff, = struct.unpack_from("<I", data, 28)
    phentsize, phnum = struct.unpack_from("<HH", data, 42)
    for k in range(phnum):
        ptype, off, vaddr, _paddr, filesz = struct.unpack_from("<5I", data, phoff + k * phentsize)
        if ptype == 1 and vaddr <= addr and addr + 4 * count <= vaddr + filesz:
            return struct.unpack_from(f"<{count}I", data, off + addr - vaddr)
    return None


def data_symbols(elf):
    """{(name, address)} of the ELF's data symbols (type OBJECT); everything else counts as code in check()"""
    out = set()
    for ln in ob.sh(["arm-none-eabi-readelf", "-sW", elf]).splitlines():
        f = ln.split()
        if len(f) == 8 and f[3] == "OBJECT":
            out.add((f[7], int(f[1], 16)))
    return out


def data_aligns(archives):
    """{(name, size): {(alignment, offset)}} of the data symbols in a configuration's own object files: what the section
    that holds the symbol asks for (its section header's alignment), and where in the section the symbol lies"""
    out = {}
    for a in archives:
        sec = {}
        for ln in ob.sh(["arm-none-eabi-readelf", "-SsW", a]).splitlines():
            if ln.startswith("File: "):
                sec = {}
                continue
            m = re.match(r"^\s*\[\s*(\d+)\]\s.*\s(\d+)$", ln)
            if m:
                sec[m.group(1)] = int(m.group(2))
                continue
            f = ln.split()
            if len(f) == 8 and f[3] == "OBJECT" and f[6] in sec:
                out.setdefault((f[7], int(f[2], 0)), set()).add((sec[f[6]], int(f[1], 16)))
    return out


def data_off(elf, j, far, data, archives, state):
    """the displaced symbols that stay refused: far, [(name, size, displacement)] of those ALIGN_SLACK or more off the
    placement. One passes when it is data, its section asks for one alignment, the displacement is less than that, and
    its address keeps the alignment in every image of the configuration so far (data: per image {(name, size): addresses
    of data symbols}); the later images are held to it as well. The manifest gets the largest and its alignment."""
    st = state.setdefault("displaced", {}).setdefault(j["adapter"], {})
    refused = []
    for n, s, d in far:
        if (n, s) not in data[-1]:
            refused.append((n, d, "code"))
            continue
        al = state.setdefault("aligns", {})
        if j["adapter"] not in al:
            al[j["adapter"]] = data_aligns(archives)
        want = al[j["adapter"]].get((n, s), set())
        if len(want) != 1 or d >= next(iter(want))[0]:
            refused.append((n, d, f"data, alignment {sorted(want)}"))
            continue
        st[(n, s)] = next(iter(want))
    for (n, s), (a, v) in st.items():
        for at in data:
            if (n, s) not in at or any((x - v) % a for x in at[(n, s)]):
                refused.append((n, 0, f"data, not on its boundary of {a} in every image"))
                break
    mine = [(d, st[(n, s)][0]) for n, s, d in far if (n, s) in st]
    j["data_slack"], j["data_align"] = max(mine) if mine else (0, 0)
    return refused


def check(board, j, elf, syms, state, archives=()):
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
    for n in FIXED_NAMES[j["family"]]:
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
    words = RESULT_WORDS[j["family"]]
    if res != [(board.rbase, 4 * words)]:
        sys.exit(f"{elf}: the result block {res}, expected {4 * words} bytes at {board.rbase:#x}")
    if j["family"] != "sha256":
        top = max(a + (s or 0) for a, s, t, n in syms if t in "bBdD" and board.rbase <= a < board.rbase + board.rlen and n not in ("vl_select", "_estack"))
        room = [a for a, _, _, n in syms if n == "_estack"]
        if len(room) != 1 or room[0] - top < STACK_ROOM:
            sys.exit(f"{elf}: {room[0] - top if room else '?'} bytes of RAM left for the stack, {STACK_ROOM} wanted")
        j["stack_room"] = room[0] - top
    # the adapter's functions before the gap: the words of its descriptor (crypto_kind.h sha256_adapter) that point to
    # a function (ctx_size, oneshot, init, update, final)
    desc = [(a, s) for a, s, t, n in syms if n == j["adapter"] and s]
    if len(desc) != 1:
        sys.exit(f"{elf}: no descriptor {j['adapter']}")
    w = words_of(elf, desc[0][0], desc[0][1] // 4)
    funcs_at = {a for a, s, t, n in syms if t in "tTwW"}
    if w is None:
        sys.exit(f"{elf}: the descriptor {j['adapter']} is not in a loaded segment")
    fns = [x & ~1 for x in w if x & 1 and (x & ~1) in funcs_at]
    if not fns:
        sys.exit(f"{elf}: the descriptor {j['adapter']} names no function")
    j["adapter_functions"] = len(fns)
    late = [f for f in fns if not start[0] <= f < near[0]]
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
    pairs = list(zip(moved, first[0]))
    off = [(n, a, a0) for (n, s, a, nr), (n0, s0, a0, nr0) in pairs
           if (n, s, nr) != (n0, s0, nr0) or (nr and a != a0)]
    far = [(n, s, abs(a - a0)) for (n, s, a, nr), (_, _, a0, _) in pairs if not nr and abs(a - a0) >= ALIGN_SLACK]
    obj = data_symbols(elf)
    data = state.setdefault("data", {}).setdefault(j["adapter"], [])
    data.append({})
    for n, s, a, nr in moved:
        if not nr and (n, a + start[0]) in obj:
            data[-1].setdefault((n, s), set()).add(a + start[0])
    if not off and len(moved) == len(first[0]):
        bad = data_off(elf, j, far, data, archives, state)
        if bad:
            sys.exit(f"{elf}: behind the fixed part not as at placement {first[1]}: "
                     + ", ".join(f"{n} off by {d} ({why})" for n, d, why in bad[:6]))
    if len(moved) != len(first[0]) or off:
        sys.exit(f"{elf}: behind the fixed part not as at placement {first[1]} ({len(moved)} and {len(first[0])} "
                 "symbols): " + ", ".join(f"{n} {a:#x} {a0:#x}" for n, a, a0 in off[:6]))
    # place_slack: everything that follows the placement (to less than ALIGN_SLACK); data_slack, data_align: the largest
    # displacement of data that stays on its own boundary instead, and that boundary (0, 0: none)
    j["place_slack"] = max((abs(a - a0) for (_, _, a, _), (_, _, a0, _) in pairs if abs(a - a0) < ALIGN_SLACK), default=0)
    j["far_code_bytes"] = (max(a + (s or 0) for a, s, t, n in syms if t in "tTwW" and a >= min(behind)) - min(behind)) if behind else 0


def map_sizes(mapfile, adapter):
    """the bytes the configuration adds, from the image's link map: the input sections of its adapter's and its
    library's objects (archive members adapter_*.o and lib_*.o, and every member of a Rust crate's libvl_*.a): code
    and constant data (.text*, .rodata*) as flash,
    .data* as flash and RAM, .bss* as RAM. Only the map's linked part: before it the map lists, in the same form, the
    sections --gc-sections discarded. Not counted, as in the pools, timers and protobuf kinds: the descriptor (our
    adapter's own .rodata/.data section of that name) and strings (.rodata.str*: the linker merges those of every object
    into the first one's section, so they cannot be given to a library). A new kind counts what its records claim here."""
    flash = ram = 0
    lines = open(mapfile).read().split("\nLinker script and memory map\n", 1)[1].split("\n")
    for i, ln in enumerate(lines):
        m = re.match(r"^ (\.(?:text|rodata|data|bss)\S*)(?:\s+(0x[0-9a-f]+)\s+(0x[0-9a-f]+)\s+(\S+))?\s*$", ln)
        if not m:
            continue
        sec, addr, size, obj = m.groups()
        if addr is None:   # the name alone on its line: address, size and object on the next
            n = re.match(r"^\s+(0x[0-9a-f]+)\s+(0x[0-9a-f]+)\s+(\S+)\s*$", lines[i + 1] if i + 1 < len(lines) else "")
            if not n:
                continue
            addr, size, obj = n.groups()
        if not re.search(r"\((adapter_[^)]*|lib_[^)]*)\.o\)$", obj) and not re.search(r"libvl_[^/]*\.a\(", obj):
            continue
        if sec.startswith(".rodata.str") or sec.rsplit(".", 1)[-1] == adapter:
            continue
        z = int(size, 16)
        if sec.startswith((".text", ".rodata")):
            flash += z
        elif sec.startswith(".data"):
            flash += z
            ram += z
        else:
            ram += z
    return {"flash_bytes": flash, "ram_bytes": ram}


def build(board, jobs, out, work):
    """the jobs' images; {family: what a bundle's manifest says of its fixed part}"""
    kinds = read_build()
    for j in jobs:
        j["family"] = family(kinds.get(j["adapter"], {}))
    objs = objects(board, work, {j["adapter"] for j in jobs})
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
        elfs = list(pool.map(lambda j: link_one(board, objs, j, work), jobs))
    states = {}
    for j, src in zip(jobs, elfs):
        state = states.setdefault(j["family"], {})
        d = f"{out}/img/{j['adapter']}-p{j['place']}"
        os.makedirs(d, exist_ok=True)
        elf = f"{d}/fw.elf"
        shutil.copyfile(src, elf)
        img = ob.image(elf, j["base"])
        if len(img) > j["slot_bytes"]:
            sys.exit(f"{elf}: {len(img)} bytes, its slot has {j['slot_bytes']}")
        syms = ob.symbols(elf)
        check(board, j, elf, syms, state, objs["libs"][j["adapter"]])
        ob.sh(["sh", "-c", f"arm-none-eabi-nm -S --size-sort -C {elf} > {d}/nm.txt"])
        j.update(bytes=len(img), elf=elf, sha256=ob.sha256(open(elf, "rb").read()), image_sha256=ob.sha256(img),
                 sizes=map_sizes(os.path.join(os.path.dirname(src), "fw.map"), j["adapter"]))
    info = {}
    for fam, state in states.items():
        name = f"{out}/fixed.txt" if fam == "sha256" else f"{out}/fixed-{fam}.txt"
        with open(name, "w") as fh:
            fh.write("".join(f"{a:#07x} {s:5d} {n}\n" for a, s, n in state["fixed"]))
        info[fam] = {"select_addr": state["sel"], "fixed_bytes": state["fixed"][-1][0],
                     "fixed_sha256": ob.sha256(open(name, "rb").read())}
        for j in jobs:                 # a SHA-256 image's manifest entry stays as it was
            if j.get("family") == fam == "sha256":
                del j["family"]
    return info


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
    if not os.path.isdir(os.path.join(FW, "common", bname)):
        sys.exit(f"unknown board {bname}")
    board = Board(bname)
    out = out or os.path.join(KIND, "build/v2", bname)
    work = os.path.join(KIND, "build/one", bname)
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(out, exist_ok=True)
    build_txt = read_build()
    configs = [c for c in read_configs() if applies(build_txt.get(c[0], {}), board)]
    kinds = {a: k for a, k, _ in configs}
    names = {a: n for a, _, n in configs}

    if mode == "sizes":
        jobs = [{"adapter": a, "kind": k, "name": n, "place": SIZES_PLACE, "base": board.fbase + BOOT_LEN,
                 "slot_bytes": min(board.flen, SEG) - BOOT_LEN} for a, k, n in configs]
        info = build(board, jobs, f"{out}/sizes", work)
        with open(f"{out}/sizes.json", "w") as fh:
            json.dump({"board": bname, "flash_bytes": board.flen, "place": SIZES_PLACE, "far_bytes": FAR,
                       "fixed_bytes": next(iter(info.values()))["fixed_bytes"], "bytes": {j["adapter"]: j["bytes"] for j in jobs}}, fh, indent=1)
            fh.write("\n")
        shutil.rmtree(f"{out}/sizes")
        big = max(jobs, key=lambda j: j["bytes"])
        print(f"{bname}: {len(jobs)} configurations, fixed part {', '.join(str(i['fixed_bytes']) for i in info.values())} bytes, images "
              f"{min(j['bytes'] for j in jobs)} to {big['bytes']} bytes ({big['adapter']}), {out}/sizes.json")
        return

    numbered = {}
    every = {c[0] for c in read_configs()}
    for a, place, seg, off, length in read_slots():
        if a not in every:
            sys.exit(f"slots.txt: {a} is not in configs.txt")
        if a not in kinds:   # build.txt: not for this board
            continue
        if off % UNIT or length % UNIT or off < BOOT_LEN or off + length > SEG:
            sys.exit(f"slots.txt: {a} p{place}: not a slot on {UNIT}-byte boundaries behind the first "
                     f"{BOOT_LEN} bytes of a segment")
        b = seg // board.per_bundle
        if only is None or b in only:
            numbered.setdefault(b, []).append(
                {"adapter": a, "kind": kinds[a], "name": names[a], "place": place, "segment": seg, "offset": off,
                 "base": board.fbase + (seg % board.per_bundle) * SEG + off, "slot_bytes": length})
    if not numbered:
        sys.exit("no images in the slots asked for (cryptoslots.py assign first)")
    if only and set(only) - set(numbered):
        sys.exit(f"no images in bundle {sorted(set(only) - set(numbered))}")
    groups = {f"bundle{b}": numbered[b] for b in sorted(numbered)}

    alljobs = [j for g in groups.values() for j in g]
    if len({(j["adapter"], j["place"]) for j in alljobs}) != len(alljobs):
        sys.exit("an image (adapter and placement) is listed twice")
    for g in groups.values():
        end = board.fbase + BOOT_LEN
        for j in sorted(g, key=lambda j: j["base"]):
            if j["base"] % UNIT or j["slot_bytes"] % UNIT or j["base"] < end or j["base"] + j["slot_bytes"] > board.fbase + board.flen:
                sys.exit(f"{j['adapter']} p{j['place']} at {j['base']:#x}: not a free slot on a {UNIT}-byte boundary in flash")
            end = j["base"] + j["slot_bytes"]
    for f in os.listdir(out):
        if re.fullmatch(r"bundle\d*\.(elf|json)", f) and (only is None or f.split(".")[0] in groups):
            os.remove(f"{out}/{f}")
    if only is None and os.path.isdir(f"{out}/img"):
        keep = {f"{j['adapter']}-p{j['place']}" for j in alljobs}
        for d in os.listdir(f"{out}/img"):
            if d not in keep:
                shutil.rmtree(f"{out}/img/{d}")

    info = build(board, alljobs, out, work)
    for name, jobs in groups.items():
        fams = {j.get("family", "sha256") for j in jobs}
        if len(fams) != 1:
            sys.exit(f"{name}: images of two families in one bundle (cryptoslots.py)")
        fam = fams.pop()
        extra = {"kind": "crypto", "far_bytes": FAR, "layout": LAYOUT, "result_bytes": 4 * RESULT_WORDS[fam],
                 "results_addr": f"{board.rbase:#010x}", "bundle": int(name[6:]), "segment_bytes": SEG,
                 "segments_per_bundle": board.per_bundle}
        if fam == "sha256":
            ob.bundle(board, jobs, info[fam], out, name, extra)
        else:
            ob.bundle(board, jobs, info[fam], out, name, dict(extra, family=fam),
                      [("vectors", board.fbase + BLOCK_OFFSET, BLOCK)])


if __name__ == "__main__":
    main()
