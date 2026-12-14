#!/usr/bin/env python3
"""Build the timers kind's one-context images, one per configuration and placement, each linked for its own slot
in flash, the bundles written to a board, and the configurations' sizes (lab/plans/2026-11-28-timers-cost.md,
step A): the pools kind's kinds/pools/bench/onepool.py with the kind's own parts changed. The boot stub, the
bundle's ELF and its manifest are made by onebundle.py's own functions, unchanged; the checks of an image are
onepool.py's (check(), copied here with one change for the Rust rows); the board support (firmware/common/<board>) is used unchanged; each
configuration's objects are those of the concurrency series (build.py configs(), the same sources and flags as
bundle 400). Runs inside the toolchain image with the repository at /work and the libraries at LIBS (costbuild.sh
does that). No board is touched.

Usage: python3 -I onetimer.py sizes BOARD [--out DIR]
       python3 -I onetimer.py table BOARD [--bundle N[,N...]] [--out DIR]

An image: the fixed part (vector table, harness, time_call, the time source and verdict of ../trial.h in main.o,
the C library's memory functions with memcpy on a 32-byte boundary, the reference (../adapter_ref.c as
ref_timer.o), start-up code); then the placement bytes; then our adapter's objects (adapter_*.o: the adapter,
with the library's file where the adapter includes it, our port or driver); then FAR bytes; then the library's
objects compiled apart (lib_*.o) and the Rust library.

Sizes (sizes_of): the input sections of a configuration's link map against those of a null image (null_timer.c,
linked once per board, never written to a board), by object and section; the same at every placement, or the
build stops. What apart.txt names is counted apart: the library's alarm objects (per alarm), our adapter's
storage per alarm, the kernel stubs. The reference's own sizes are its object's sections in the null image.
"""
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
import onepool as op   # noqa: E402  (Board, map_sections, words_of, MEMSYMS; onebundle as op.ob)
sys.path.insert(0, HERE)
import build as tb     # noqa: E402  (configs(): the concurrency series' objects of each configuration)

ob = op.ob
UNIT, BOOT_LEN, SEG = ob.UNIT, ob.BOOT_LEN, ob.SEG
SIZES_PLACE = ob.SIZES_PLACE
FAR = op.FAR
OPT = tb.OPT
LAYOUT = "fixed, placement, adapter, far, library"
TIMER_N = int(re.search(r"^#define TIMER_N (\d+)u", open(os.path.join(KIND, "timer.h")).read(), re.M).group(1))
NN, OPS = 3, 10
RESULT_WORDS = 12 + 2 * (2 * NN * OPS * 5 + 2 + 2) + 4 + 2   # struct results in onemain.c
FIXED_NAMES = ("memcpy", "memmove", "memset", "memcmp", "time_call", "main", "adapter_ref", "ref_start", "ref_stop",
               "ref_init", "ref_expire", "vt_now", "timer_fired")
FIXED = (". = ALIGN(32); *libc_a-memcpy.o(.text*) *libc_a-memcpy-stub.o(.text*) *libc_a-memmove.o(.text*) "
         "*libc_a-memset.o(.text*) *libc_a-memcmp.o(.text*) *libc_a-aeabi_mem*.o(.text*) "
         "*main.o(.text*) *main.o(.rodata .rodata.[!s]*) *ref_timer.o(.text*) *ref_timer.o(.rodata .rodata.[!s]*) "
         "*startup.o(.text*) *startup.o(.rodata .rodata.[!s]*) _bench_fixed_end = .;")
NEAR = "KEEP(*(.bench_place)) _bench_near_start = .; *adapter_*.o(.text*) _bench_near_end = .;"
OUT = "build/c1"
# the time source and the platform's functions of main.o (../trial.h, onemain.c), kept in every image whether or not
# its library calls them, so that the fixed part is the same in every image of a board
KEEP = ["vt_now", "vt_set_alarm", "vt_pend", "vt_cancel", "timer_fired", "timer_irq_disable", "timer_irq_restore",
        "abort", "__assert_func"]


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


def read_apart():
    """apart.txt: {adapter: [(what, compiled pattern)]}."""
    out = {}
    for n, ln in enumerate(open(os.path.join(HERE, "apart.txt")), 1):
        f = ln.split("#")[0].split()
        if not f:
            continue
        if len(f) != 3 or f[1] not in ("alarm", "adapter", "stub"):
            sys.exit(f"apart.txt:{n}: configuration, what (alarm, adapter or stub) and a section pattern expected")
        out.setdefault(f[0], []).append((f[1], re.compile(f[2])))
    return out


def read_sizes_only():
    out = {}
    for ln in open(os.path.join(KIND, "sizes-only.txt")):
        f = ln.split("#")[0].split(None, 1)
        if f:
            out[f[0]] = f[1].strip() if len(f) > 1 else ""
    return out


def read_slots():
    out = []
    path = os.path.join(KIND, "slots.txt")
    for n, ln in enumerate(open(path), 1):
        f = ln.split("#")[0].split()
        if f:
            if len(f) != 5:
                sys.exit(f"slots.txt:{n}: five fields expected")
            out.append((f[0], int(f[1]), int(f[2]), int(f[3], 0), int(f[4], 0)))
    return out


def own_name(name, src):
    """The object's name in an image: ours (the adapter, our port, our ref build) adapter_*, a library's lib_*."""
    if name.startswith(("adapter_", "lib_")):
        return name
    return "adapter_" + name if not src.startswith("/") else "lib_" + name


def objects(board, work, configs):
    """Everything an image links but main.o, once per board: startup.o, ref_timer.o (the reference), each
    configuration's objects (build.py configs(), renamed by own_name), adapter_null.o, the Rust library."""
    base_flags = board.arch.split() + [OPT, "-g", "-MD", "-ffunction-sections", "-fdata-sections", "-I.", f"-I{HERE}",
                                       f"-I{board.common}", f"-I{op.FW}/common"]
    of = {a: objs for a, objs, _r in tb.configs()}
    missing = [a for a, _k, _n in configs if a not in of]
    if missing:
        sys.exit(f"configs.txt: {', '.join(missing)} not among build.py's configurations")
    jobs = [["arm-none-eabi-gcc"] + base_flags + ["-fno-tree-loop-distribute-patterns", "-c", f"{board.common}/startup.c",
             "-o", f"{work}/startup.o"],
            ["arm-none-eabi-gcc"] + base_flags + ["-c", "adapter_ref.c", "-o", f"{work}/ref_timer.o"],
            ["arm-none-eabi-gcc"] + base_flags + ["-c", f"{HERE}/null_timer.c", "-o", f"{work}/adapter_null.o"]]
    per, fixups = {}, []
    for a, _k, _n in configs:
        per[a] = []
        for name, src, extra in of[a]:
            o = f"{work}/{own_name(name, src)}.o"
            if o in fixups or any(o in v for v in per.values()):
                sys.exit(f"{a}: object {o} twice")
            full = o + ".full" if "-fvisibility=hidden" in extra else o
            jobs.append(["arm-none-eabi-gcc"] + base_flags + extra + ["-c", src, "-o", full])
            if full != o:
                fixups.append(o)
            per[a].append(o)
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
        list(pool.map(tb.sh, jobs))
    for o in fixups:   # one object per Zephyr backend: its own names local (as ../Makefile and build.py)
        tb.sh(["arm-none-eabi-objcopy", "--localize-hidden", o + ".full", o])
    rt = tb.RUST_TARGET[board.cpu]
    env = dict(os.environ, RUSTFLAGS=f"-C target-cpu={board.cpu} --cap-lints warn")
    tb.sh(["cargo", "build", "-q", "--offline", "--release", "--target", rt, "--target-dir", f"{work}/rust"],
          cwd=os.path.join(KIND, "rust"), env=env)
    return {"per": per, "rust": f"{work}/rust/{rt}/release/libvl_timers_rust.a", "work": work, "flags": base_flags}


def link_one(board, objs, j):
    work = objs["work"]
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
    tb.sh(["arm-none-eabi-gcc"] + objs["flags"] + [f"-DBENCH_TIMER={j['adapter']}", f"-DBENCH_PLACE={j['place']}",
           f"-DBENCH_SHIFT={FAR}", "-c", f"{HERE}/onemain.c", "-o", f"{od}/main.o"])
    mine = [f"{work}/adapter_null.o"] if j["adapter"] == "adapter_null" else objs["per"][j["adapter"]]
    us = [f"-Wl,-u,{s}" for s in op.MEMSYMS + ["adapter_ref"] + KEEP]
    tb.sh(["arm-none-eabi-gcc"] + board.arch.split() + [OPT, "-nostartfiles", "--specs=nano.specs",
           "--specs=nosys.specs", "-Wl,--gc-sections", "-Wl,-n", "-T", f"{od}/slot.ld", f"-Wl,-Map={od}/fw.map"] + us +
          [f"{od}/main.o", f"{work}/startup.o", f"{work}/ref_timer.o"] + mine + ["-Wl,-lc_nano"] +
          ([objs["rust"]] if j["kind"] == "rust" else []) + ["-o", f"{od}/fw.elf"])   # the C library's memory
    # functions before the Rust library's (compiler_builtins), as onepool.py
    return f"{od}/fw.elf"


def check(board, j, elf, syms, state):
    """onepool.py check() with this kind's fixed part (FIXED_NAMES) and result block (RESULT_WORDS), and one
    change: for a Rust configuration the descriptor may name functions of the Rust library, which lie behind the
    gap (adapter_embassy.c and adapter_rtic.c name vl_embassy_init and vl_rtic_init directly); its C functions must
    still lie between the placement bytes and the gap."""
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
    desc = [(a, s) for a, s, t, n in syms if n == j["adapter"] and s]
    if len(desc) != 1:
        sys.exit(f"{elf}: no descriptor {j['adapter']}")
    w = op.words_of(elf, desc[0][0], desc[0][1] // 4)
    funcs_at = {a for a, s, t, n in syms if t in "tTwW"}
    if w is None:
        sys.exit(f"{elf}: the descriptor {j['adapter']} is not in a loaded segment")
    fns = [x & ~1 for x in w if x & 1 and (x & ~1) in funcs_at]
    if not fns:
        sys.exit(f"{elf}: the descriptor {j['adapter']} names no function")
    j["adapter_functions"] = len(fns)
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


def sizes_of(mapfile, null, adapter, apart):
    """A configuration's sizes in its image, from the link map: the input sections the image has and the null
    image has not, by object and section. Not counted: the descriptor (the section of that name), the placement
    and gap bytes, strings (.rodata.str*: names, which the linker merges across objects). What apart.txt names is
    taken out of code, const and ram and given apart. flash = code + const; ram_static = ram less the alarms and
    the adapter's storage per alarm; ram_per_alarm = the alarms' bytes // TIMER_N, the remainder in ram_static."""
    tot = {"code": 0, "const": 0, "ram": 0}
    alarm = adapt = stub_code = stub_ram = 0
    hit = [0] * len(apart.get(adapter, []))
    syms = []
    for (obj, sec), size in sorted(op.map_sections(mapfile).items()):
        if ((obj, sec) in null or sec in (".bench_place", ".bench_shift") or sec.startswith(".rodata.str")
                or sec.rsplit(".", 1)[-1] == adapter):
            continue
        cls = classify(sec)
        if cls is None:
            continue
        what = None
        for k, (w, pat) in enumerate(apart.get(adapter, [])):
            if pat.fullmatch(sec):
                hit[k] += 1
                what = w
                break
        syms.append([obj, sec, size, what or cls])
        if what == "alarm":
            alarm += size
        elif what == "adapter":
            adapt += size
        elif what == "stub":
            if cls == "ram":
                stub_ram += size
            else:
                stub_code += size
        else:
            tot[cls] += size
    # a pattern that no linked section matches must match a section the linker discarded (--gc-sections: a stub
    # that nothing on the image's paths calls): it costs nothing, and the record names it; otherwise stop
    gone = discarded(mapfile)
    not_linked = []
    for k, h in enumerate(hit):
        if h:
            continue
        w, pat = apart[adapter][k]
        names = sorted(sec for sec in gone if pat.fullmatch(sec))
        if not names:
            sys.exit(f"{mapfile}: apart.txt: {adapter}: no section, linked or discarded, matches {pat.pattern}")
        not_linked += [[w, n] for n in names]
    per = alarm // TIMER_N
    return {"code_bytes": tot["code"], "const_bytes": tot["const"], "flash_bytes": tot["code"] + tot["const"],
            "ram_static_bytes": tot["ram"] + alarm - per * TIMER_N, "ram_per_alarm_bytes": per,
            "adapter_per_alarm_bytes": adapt // TIMER_N, "stub_code_bytes": stub_code, "stub_ram_bytes": stub_ram,
            "timer_n": TIMER_N, "sections": syms, "apart_not_linked": not_linked}


def discarded(mapfile):
    """The input section names of a link map's "Discarded input sections"."""
    text = open(mapfile).read()
    part = text.split("Discarded input sections", 1)[1].split("Memory Configuration", 1)[0]
    return {m.group(1) for m in re.finditer(r"^ (\.\S+)", part, re.M)}


def ref_sizes(null_map):
    """The reference's own sizes: the sections of its object (ref_timer.o) in the null image."""
    tot = {"code": 0, "const": 0, "ram": 0}
    alarm, syms = 0, []
    for (obj, sec), size in sorted(op.map_sections(null_map).items()):
        cls = classify(sec)
        if obj != "ref_timer.o" or cls is None or sec.startswith(".rodata.str") or sec.endswith(".adapter_ref"):
            continue
        if sec == ".bss.nodes":
            alarm += size
            syms.append([obj, sec, size, "alarm"])
        else:
            tot[cls] += size
            syms.append([obj, sec, size, cls])
    if not alarm:
        sys.exit(f"{null_map}: no .bss.nodes of ref_timer.o")
    per = alarm // TIMER_N
    return {"code_bytes": tot["code"], "const_bytes": tot["const"], "flash_bytes": tot["code"] + tot["const"],
            "ram_static_bytes": tot["ram"] + alarm - per * TIMER_N, "ram_per_alarm_bytes": per,
            "adapter_per_alarm_bytes": 0, "stub_code_bytes": 0, "stub_ram_bytes": 0, "timer_n": TIMER_N,
            "sections": syms}


def build(board, jobs, out, configs):
    work = os.path.join(KIND, "build", "c1work", board.name)
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    objs = objects(board, work, configs)
    apart = read_apart()
    for a in apart:
        if a not in {c[0] for c in configs}:
            sys.exit(f"apart.txt: {a} is not in configs.txt")
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
        elfs = list(pool.map(lambda j: link_one(board, objs, j), jobs))
    j0 = jobs[0]
    null_job = {"adapter": "adapter_null", "kind": "c", "place": j0["place"], "base": j0["base"], "slot_bytes": j0["slot_bytes"]}
    null_elf = link_one(board, objs, null_job)
    null_map = os.path.join(os.path.dirname(null_elf), "fw.map")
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
        j["sizes"] = sizes_of(j.pop("_map"), null, j["adapter"], apart)
        first = state.setdefault("sizes", {}).setdefault(j["adapter"], (j["sizes"], j["place"]))
        if {k: v for k, v in first[0].items() if k != "sections"} != {k: v for k, v in j["sizes"].items() if k != "sections"}:
            sys.exit(f"{elf}: sizes {j['sizes']}, at placement {first[1]} {first[0]}")
        tb.sh(["sh", "-c", f"arm-none-eabi-nm -S --size-sort -C {elf} > {d}/nm.txt"])
        j.update(bytes=len(img), elf=elf, sha256=ob.sha256(open(elf, "rb").read()), image_sha256=ob.sha256(img))
    nd = f"{out}/img/adapter_null"
    os.makedirs(nd, exist_ok=True)
    shutil.copyfile(null_elf, f"{nd}/fw.elf")
    shutil.copyfile(null_map, f"{nd}/fw.map")
    with open(f"{out}/fixed.txt", "w") as fh:
        fh.write("".join(f"{a:#07x} {s:5d} {n}\n" for a, s, n in state["fixed"]))
    info = {"select_addr": state["sel"], "fixed_bytes": state["fixed"][-1][0],
            "fixed_sha256": ob.sha256(open(f"{out}/fixed.txt", "rb").read())}
    null_info = {"elf": f"{nd}/fw.elf", "sha256": ob.sha256(open(f"{nd}/fw.elf", "rb").read()),
                 "place": null_job["place"], "base": f"{null_job['base']:#010x}",
                 "ref": ref_sizes(null_map)}
    return info, null_info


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
    board = op.Board(bname)
    out = out or os.path.join(KIND, OUT, bname)
    os.makedirs(out, exist_ok=True)
    configs = read_configs()
    kinds = {a: k for a, k, _ in configs}
    names = {a: n for a, _, n in configs}

    if mode == "sizes":
        jobs = [{"adapter": a, "kind": k, "name": n, "place": SIZES_PLACE, "base": board.fbase + BOOT_LEN,
                 "slot_bytes": min(board.flen, SEG) - BOOT_LEN} for a, k, n in configs]
        info, _null = build(board, jobs, f"{out}/sizes", configs)
        with open(f"{out}/sizes.json", "w") as fh:
            json.dump({"board": bname, "flash_bytes": board.flen, "place": SIZES_PLACE, "far_bytes": FAR,
                       "fixed_bytes": info["fixed_bytes"], "bytes": {j["adapter"]: j["bytes"] for j in jobs}}, fh, indent=1)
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
        sys.exit("no images in the slots asked for (timerslots.py assign first)")
    only_sizes = read_sizes_only()
    for a in only_sizes:
        if a not in kinds:
            sys.exit(f"sizes-only.txt: {a} is not in configs.txt")
        if any(j["adapter"] == a for g in numbered.values() for j in g):
            sys.exit(f"slots.txt: {a} of sizes-only.txt has slots")
    if only and set(only) - set(numbered):
        sys.exit(f"no images in bundle {sorted(set(only) - set(numbered))}")
    groups = {f"bundle{b}": numbered[b] for b in sorted(numbered)}
    alljobs = [j for g in groups.values() for j in g]
    # the configurations measured for their bytes only: one image each at the largest placement, linked for the
    # start of flash behind the boot stub's unit, in no bundle (sizes-c1.json says so)
    extra_jobs = [{"adapter": a, "kind": kinds[a], "name": names[a], "place": SIZES_PLACE, "base": board.fbase + BOOT_LEN,
                   "slot_bytes": min(board.flen, SEG) - BOOT_LEN, "sizes_only": only_sizes[a]}
                  for a in only_sizes if only is None]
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

    info, null = build(board, alljobs + extra_jobs, out, configs)
    for name, jobs in groups.items():
        extra = {"kind": "timers", "far_bytes": FAR, "layout": LAYOUT, "result_bytes": 4 * RESULT_WORDS,
                 "results_addr": f"{board.rbase:#010x}", "bundle": int(name[6:]), "segment_bytes": SEG,
                 "segments_per_bundle": board.per_bundle}
        ob.bundle(board, [{k: v for k, v in j.items() if k != "sizes"} for j in jobs], info, out, name, extra)
    if only is None:
        sizes = {}
        for j in alljobs + extra_jobs:
            s = sizes.setdefault(j["adapter"], {"name": j["name"], "kind": j["kind"], **j["sizes"], "images": []})
            if "sizes_only" in j:
                s["on_boards"] = False
                s["why_not_on_boards"] = j["sizes_only"]
            s["images"].append({"place": j["place"], "base": f"{j['base']:#010x}", "sha256": j["sha256"],
                                "image_sha256": j["image_sha256"]})
        with open(f"{out}/sizes-c1.json", "w") as fh:
            json.dump({"board": bname, "cpu": board.cpu, "opt": OPT, "timer_n": TIMER_N, "null": null,
                       "fixed_bytes": info["fixed_bytes"], "fixed_sha256": info["fixed_sha256"],
                       "configurations": sizes}, fh, indent=1)
            fh.write("\n")


if __name__ == "__main__":
    main()
