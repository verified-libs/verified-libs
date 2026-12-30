#!/usr/bin/env python3
"""Build the board images of the timers kind's concurrency series (main.c) and
their bundle, for one or more boards, inside the toolchain image (onebuild.sh
runs it). Step 2a of lab/plans/2026-11-28-timers-step2-boards.md: no board is
touched and nothing is written to a board.

One image per configuration (main.c with TIMERS_ISR_ADAPTER and the classes
of S1 and S2 from ../contract.c TARGETS), each in a slot of SLOT bytes, all of
a board behind the first series' boot stub, by the first series' own code
(firmware/nrf5340-rb-bench/onebundle.py bundle(), through
kinds/pools/bench/onepool.py's Board), so that a runner selects and reads an
image as the pools concurrency series' does. Where a board's flash does not
hold every image in one bundle, the images are split over bundles BUNDLE,
BUNDLE + 1, ... (each its own write).

The configurations' objects are built here for the board's core with the
host build's sources, shims and ports (../Makefile), and the Rust library
(../rust) for the core's target.

Usage: python3 -I build.py [--bundle N] BOARD...   (nrf5340 stm32g0b1 stm32g474 stm32h723 samd20 rp2350; N: 400, the default, or 401, the SAM D20's second bundle)
Output: build/b<N>/<board>/ (one bundle per run): img/<adapter>/fw.elf, .bin, fw.map, nm.txt;
bundle<N>.elf and .json; sizes.json (per image: bytes, text, data, bss).
Exit 1 on any error.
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
import onepool as op   # noqa: E402  (Board; onebundle as op.ob)
sys.path.insert(0, HERE)
import decode          # noqa: E402

L = os.environ.get("LIBS", "/libs")
BUNDLE = 400
SLOT_UNIT = 16 * 1024


def isr_slots():
    """The fixed slots (tools-v1.2; ../isr-slots.txt): {(adapter, board, bundle): base} and {board: slot bytes}; the
    controls have one row per bundle of a board (the SAM D20: 400 and 401; the reviewer, 2026-12-17). A row's fifth
    column, if there is one, is that image's own slot bytes: {(adapter, board, bundle): slot bytes} (tools-v1.21.50)."""
    t, s, own = {}, {}, {}
    for line in open(os.path.join(KIND, "isr-slots.txt")):
        f = line.split()
        if not f or line.startswith("#"):
            continue
        if f[0] == "slot":
            s[f[1]] = int(f[3])
        else:
            t[(f[0], f[1], int(f[2]))] = int(f[3], 16)
            if len(f) > 4:
                own[(f[0], f[1], int(f[2]))] = int(f[4])
    return t, s, own


def check_slots(rows, first, end):
    """rows: (adapter, base, slot bytes) of one bundle. Stops at a slot that is not on whole units, begins before `first`
    (behind the stub and the pools series' bundle), runs past the flash's `end`, or overlaps another one."""
    last, before = first, "the start of the bundle's place"
    for a, base, n in sorted(rows, key=lambda r: r[1]):
        if n <= 0 or base % op.UNIT or n % op.UNIT:
            sys.exit(f"{a}: slot {base:#x}, {n} bytes: not on units of {op.UNIT} bytes (isr-slots.txt)")
        if base < last:
            sys.exit(f"{a}: slot {base:#x} begins before {last:#x}, the end of {before} (isr-slots.txt)")
        if base + n > end:
            sys.exit(f"{a}: slot {base:#x}, {n} bytes, runs past the end of flash {end:#x} (isr-slots.txt)")
        last, before = base + n, a
# Where the images begin, from the start of flash. Every board holds the pools concurrency series' bundle 301 now
# (its boot stub and five images up to 0x15000, 11 units of 4 KB); bundle 400 lies beside it, so that a repeat of
# a bundle 301 record stays zero-write. On the NUCLEO-H723ZG the flash is erased in sectors of 128 KB, and bundle 301
# is in the first, so bundle 400 begins at the second. The SAM D20's 256 KB do not hold both: there bundle 400
# begins right after the stub, in bundle 301's place (a later bundle 301 run is then one write again).
START = {"stm32h723": 0x20000, "samd20": 0x1000}
START_DEFAULT = 0x15000
OPT = "-O2"
CLS = {"WITHIN": 0, "OURS": 1, "CONTROL": 2, "OUTSIDE": 3, "NA": 4}
RUST_TARGET = {"cortex-m0plus": "thumbv6m-none-eabi", "cortex-m4": "thumbv7em-none-eabi",
               "cortex-m7": "thumbv7em-none-eabi", "cortex-m33": "thumbv8m.main-none-eabi"}



def rust_libs(board, work, adapters):
    """each Rust configuration's own crate (rust/<crate>, rust/crates.txt: adapter, crate; one crate per library, the
    reviewer's ruling of 2026-12-14), built for the core's target: {adapter: its static library}"""
    crate_of = {w[0]: w[1] for w in (l.split() for l in open(os.path.join(KIND, "rust", "crates.txt"))
                                     if not l.startswith("#")) if len(w) == 2}
    rt = RUST_TARGET[board.cpu]
    env = dict(os.environ, RUSTFLAGS=f"-C target-cpu={board.cpu} --cap-lints warn")
    for c in sorted({crate_of[a] for a in adapters}):
        sh(["cargo", "build", "-q", "--offline", "--release", "--target", rt, "--target-dir", f"{work}/rust/{c}"],
           cwd=os.path.join(KIND, "rust", c), env=env)
    return {a: f"{work}/rust/{crate_of[a]}/{rt}/release/libvl_timers_{crate_of[a].replace('-', '_')}.a" for a in adapters}
INC_LWIP = ["-Ishims/lwip", f"-I{L}/lwip/src/include"]

# the configurations in the order of the bundle: the controls and ours, then the libraries.
# (adapter symbol, objects: [(name, source, extra flags)], rust)
def configs():
    gcc_inc = subprocess.run(["arm-none-eabi-gcc", "-print-file-name=include"], capture_output=True, text=True,
                             check=True).stdout.strip()
    return [
        ("adapter_ref", [], False),
        ("adapter_broken_unmask", [("ref_broken_unmask", "adapter_ref.c", ["-DTIMER_BROKEN=5"])], False),
        ("adapter_ref_primask", [("ref_primask", "adapter_ref.c", ["-DTIMER_PRIMASK=1"])], False),
        ("adapter_coro_htimer", [("adapter_coro_htimer", "adapter_coro_htimer.c", [f"-I{L}/embedded-coro/inc"]),
                                 ("lib_co_htimer", f"{L}/embedded-coro/src/co_htimer.c", [f"-I{L}/embedded-coro/inc"])], False),
        ("adapter_coro_timer", [("adapter_coro_timer", "adapter_coro_timer.c", [f"-I{L}/embedded-coro/inc"])] + [(f"lib_{s}", f"{L}/embedded-coro/src/{s}.c", [f"-I{L}/embedded-coro/inc"])
                                 for s in ("co_timer", "coro", "co_sync")], False),
        ("adapter_mbed_ticker", [(n, s, ["-Ishims/mbed", f"-I{L}/mbed-ticker/hal/include", f"-I{L}/mbed-ticker/platform/include",
                                      "-DMBED_CONF_TARGET_CUSTOM_TICKERS=1", "-DNDEBUG"]) for n, s in (
            ("adapter_mbed_ticker", "adapter_mbed_ticker.c"),
            ("lib_mbed_ticker_api", f"{L}/mbed-ticker/hal/source/mbed_ticker_api.c"),
            ("lib_mbed_critical", f"{L}/mbed-ticker/platform/source/mbed_critical.c"))], False),
        ("adapter_wheel_machines", [("adapter_wheel_machines", "adapter_wheel_machines.c", [])], True),
        ("adapter_multitimer", [("adapter_multitimer", "adapter_multitimer.c", [f"-I{L}/multitimer"])], False),
        ("adapter_app_timer", [("adapter_app_timer", "adapter_app_timer.c", [f"-I{L}/app_timer"])], False),
        ("adapter_app_timer_cc", [("adapter_app_timer_cc", "adapter_app_timer_cc.c", [f"-I{L}/app_timer"])], False),
        ("adapter_app_timer_fr", [("adapter_app_timer_fr", "adapter_app_timer_fr.c", [f"-I{L}/app_timer"])], False),
        ("adapter_app_timer_rw", [("adapter_app_timer_rw", "adapter_app_timer_rw.c", [f"-I{L}/app_timer"])], False),
        ("adapter_equeue", [("adapter_equeue", "adapter_equeue.c", ["-DEQUEUE_PLATFORM_MBED", f"-I{L}/equeue"])], False),
        ("adapter_timeout", [("adapter_timeout", "adapter_timeout.c", [f"-I{L}/timeout"])], False),
        ("adapter_lwip", [("adapter_lwip", "adapter_lwip.c", INC_LWIP + [f"-I{L}/lwip/src"]),
                          ("lwip_port", "shims/lwip/sys_arch.c", INC_LWIP),
                          ("lib_memp", f"{L}/lwip/src/core/memp.c", ["-w"] + INC_LWIP)], False),
        ("adapter_threadx", [("adapter_threadx", "adapter_threadx.c",
                              ["-w", f"-I{L}/threadx", f"-I{L}/threadx/common/inc", "-Iports/host",
                               "-DTX_TIMER_PROCESS_IN_ISR", "-DTX_DISABLE_ERROR_CHECKING"])], False),
        ("adapter_embassy", [("adapter_embassy", "adapter_embassy.c", [])], True),
        ("adapter_rtic", [("adapter_rtic", "adapter_rtic.c", [])], True),
    ]


def sh(cmd, cwd=KIND, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, env=env)
    if r.returncode:
        sys.exit(" ".join(cmd)[:400] + "\n" + r.stdout[-2000:] + r.stderr[-3000:])
    return r.stdout


def classes():
    """S1 and S2 of each adapter, from contract.c TARGETS (the host check's classes)"""
    src = open(os.path.join(KIND, "contract.c")).read()
    return {a: (CLS[s1], CLS[s2]) for a, s1, s2 in re.findall(r"\{ &(adapter_\w+), (\w+), (\w+) \}", src)}


def build(bname, bundle=400):
    board = op.Board(bname)
    work = os.path.join(KIND, "build", f"b{bundle}work", bname)
    out = os.path.join(KIND, "build", f"b{bundle}", bname)
    shutil.rmtree(out, ignore_errors=True)
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(out)
    os.makedirs(work)
    cls = classes()
    base_flags = board.arch.split() + [OPT, "-g", "-MD", "-ffunction-sections", "-fdata-sections", "-I.", f"-I{HERE}",
                                       f"-I{board.common}", f"-I{op.FW}/common"]
    # the objects every image links: the board's startup, the reference (the latency's calibration)
    jobs = [["arm-none-eabi-gcc"] + base_flags + ["-fno-tree-loop-distribute-patterns", "-c", f"{board.common}/startup.c",
             "-o", f"{work}/startup.o"],
            ["arm-none-eabi-gcc"] + base_flags + ["-c", "adapter_ref.c", "-o", f"{work}/ref.o"]]
    cfgs = configs()
    for _a, objs, _r in cfgs:
        for name, src, extra in objs:
            jobs.append(["arm-none-eabi-gcc"] + base_flags + extra + ["-c", src, "-o", f"{work}/{name}.o.full"])
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
        list(pool.map(sh, jobs))
    for _a, objs, _r in cfgs:
        for name, _src, extra in objs:
            if "-fvisibility=hidden" in extra:   # one object per Zephyr backend: its own names local (as ../Makefile)
                sh(["arm-none-eabi-objcopy", "--localize-hidden", f"{work}/{name}.o.full", f"{work}/{name}.o"])
            else:
                os.replace(f"{work}/{name}.o.full", f"{work}/{name}.o")
    # the Rust libraries for the core's target (soft float, as the pools kind): each configuration its own crate
    rustlib = rust_libs(board, work, [a for a, _o, r in cfgs if r])

    # link each image at offset 0 first, to learn the sizes; the slot is the largest, in units of 16 KB
    imgs = []
    for a, objs, rust in cfgs:
        s1, s2 = cls[a]
        d = f"{out}/img/{a}"
        os.makedirs(d)
        sh(["arm-none-eabi-gcc"] + base_flags + [f"-DTIMERS_ISR_ADAPTER={a}", f"-DS1_CLASS={s1}", f"-DS2_CLASS={s2}",
            "-c", f"{HERE}/main.c", "-o", f"{d}/main.o"])
        imgs.append((a, d, [f"{work}/{n}.o" for n, _s, _e in objs], rust, s1, s2))

    def link(a, d, objs, rust, base, slot):
        ld = open(board.ld).read()
        ld, n = re.subn(r"^(\s*FLASH\s+\(rx\)\s*:\s*)ORIGIN = [^,]+, LENGTH = \S+",
                        lambda m: f"{m.group(1)}ORIGIN = {base:#x}, LENGTH = {slot}", ld, flags=re.M)
        if n != 1:
            sys.exit(f"{board.ld}: no FLASH region")
        with open(f"{d}/slot.ld", "w") as fh:
            fh.write(ld)
        elf = f"{d}/fw.elf"
        sh(["arm-none-eabi-gcc"] + board.arch.split() + [OPT, "-nostartfiles", "--specs=nano.specs", "--specs=nosys.specs",
            "-Wl,--gc-sections", "-Wl,-n", "-T", f"{d}/slot.ld", f"-Wl,-Map={d}/fw.map", f"{d}/main.o", f"{work}/startup.o",
            f"{work}/ref.o"] + objs + ([rustlib[a]] if rust else []) + ["-Wl,-lc_nano", "-o", elf])
        return elf

    sizes = {}
    big = board.flen   # a provisional slot to learn the sizes
    for a, d, objs, rust, _s1, _s2 in imgs:
        elf = link(a, d, objs, rust, board.fbase + op.BOOT_LEN, big - op.BOOT_LEN)
        sz = sh(["arm-none-eabi-size", "-A", elf])
        sec = {m.group(1): int(m.group(2)) for m in re.finditer(r"^(\.\S+)\s+(\d+)\s+\d+", sz, re.M)}
        sizes[a] = {"bytes": len(op.ob.image(elf, board.fbase + op.BOOT_LEN)),
                    "bss": sec.get(".bss", 0), "data": sec.get(".data", 0)}
    table, slot_of, own = isr_slots()
    if bname not in slot_of:
        sys.exit(f"{bname}: no slot size (isr-slots.txt)")
    slot = slot_of[bname]

    # the bundles: as many images as the flash holds behind the stub, in order
    start = START.get(bname, START_DEFAULT)
    per_bundle = (board.flen - start) // slot
    missing = [i[0] for i in imgs if not any(k[:2] == (i[0], bname) for k in table)]
    if missing:
        sys.exit(f"{bname}: no slot for {missing} (isr-slots.txt)")
    groups = [g for g in [[i for i in imgs if (i[0], bname, bundle) in table]] if g] or sys.exit(f"{bname}: no image in bundle {bundle} (isr-slots.txt)")
    manifests = []
    for g, group in enumerate(groups):
        jobs, sel = [], set()
        bno = bundle
        check_slots([(i[0], table[(i[0], bname, bundle)], own.get((i[0], bname, bundle), slot)) for i in group],
                    board.fbase + start, board.fbase + board.flen)
        for a, d, objs, rust, s1, s2 in group:
            base = table[(a, bname, bundle)]
            room = own.get((a, bname, bundle), slot)   # the image's own slot, or the board's
            elf = link(a, d, objs, rust, base, room)
            img = op.ob.image(elf, base)
            if len(img) > room:
                sys.exit(f"{elf}: {len(img)} bytes, its slot has {room}")
            syms = {name: (addr, size) for addr, size, _t, name in op.ob.symbols(elf)}
            missing = [s for s in (a, "results", "isr_sweep", "adapter_ref") if s not in syms]
            if missing:
                sys.exit(f"{elf}: symbols missing: {missing}")
            if syms["results"][1] != 4 * decode.words_needed():
                sys.exit(f"{elf}: results is {syms['results'][1]} bytes, decode.py reads {4 * decode.words_needed()}")
            if syms["results"][0] != board.rbase:
                sys.exit(f"{elf}: results at {syms['results'][0]:#x}, not at the start of RAM {board.rbase:#x}")
            mp = open(f"{d}/fw.map").read()
            for o in objs:   # the link map: every object of the configuration is linked
                if os.path.basename(o) not in mp:
                    sys.exit(f"{elf}: {os.path.basename(o)} not in the link map")
            sel.add(board.sel_fixed if board.sel_fixed is not None else syms.get("vl_select", (None,))[0])
            sh(["sh", "-c", f"arm-none-eabi-nm -S --size-sort -C {elf} > {d}/nm.txt"])
            jobs.append({"adapter": a, "kind": "rust" if rust else "c", "name": a, "place": 0, "base": base,
                         "slot_bytes": room, "elf": elf, "bytes": len(img), "sha256": op.ob.sha256(open(elf, "rb").read()),
                         "image_sha256": op.ob.sha256(img), "s1_class": s1, "s2_class": s2})
        if len(sel) != 1 or None in sel:
            sys.exit(f"{bname}: the selection words are not at one place in every image ({sel})")
        info = {"select_addr": sel.pop(), "fixed_bytes": 0, "fixed_sha256": op.ob.sha256(b"")}
        extra = {"kind": "timers-isr", "bundle": bno, "results_addr": f"{board.rbase:#010x}", "slot_bytes": slot,
                 "result_bytes": 4 * decode.words_needed()}
        bundle_images(board, jobs, info, out, f"bundle{bno}", extra)
        manifests.append(json.load(open(f"{out}/bundle{bno}.json")))
    summary = {"board": bname, "cpu": board.cpu, "flash_bytes": board.flen, "ram_bytes": board.rlen, "slot_bytes": slot,
               "start": f"{board.fbase + start:#010x}", "images_per_bundle": per_bundle, "bundles": [m["bundle"] for m in manifests],
               "pages_written": [m["flash_pages_written"] for m in manifests], "sizes": sizes}
    with open(f"{out}/sizes.json", "w") as fh:
        json.dump(summary, fh, indent=1)
        fh.write("\n")
    print(f"{bname}: {len(imgs)} images of {min(s['bytes'] for s in sizes.values())} to "
          f"{max(s['bytes'] for s in sizes.values())} bytes, slot {slot}, {len(groups)} bundle(s), "
          f"{sum(summary['pages_written'])} units of 4 KB", flush=True)


def bundle_images(board, jobs, info, out, name, extra):
    """As onebundle.py bundle(), but the bundle's ELF holds the images only, not the boot stub: the stub on the board
    is the first series' (the same bytes in every bundle), which a run verifies, zero-write, with the stub's own ELF
    (boot.elf, beside the bundle). So a write of this bundle touches no unit of another bundle."""
    boot, boot_img = op.ob.stub(board, info["select_addr"], out)
    work = f"{out}/{name}.parts"
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    objs, phdrs, lines, pages = [], [], [], 0
    for k, j in enumerate(jobs):
        data = open(j["elf"][:-4] + ".bin", "rb").read()
        data += b"\xff" * (-len(data) % op.UNIT)
        pages += len(data) // op.UNIT
        pname = f"i{k}"
        with open(f"{work}/{pname}.bin", "wb") as fh:
            fh.write(data)
        o = f"{work}/{pname}.o"
        sh(["arm-none-eabi-objcopy", "-I", "binary", "-O", "elf32-littlearm", "-B", "arm",
            "--rename-section", f".data=.part_{pname},alloc,load,readonly,data,contents", f"{work}/{pname}.bin", o])
        objs.append(o)
        phdrs.append(f"  p_{pname} PT_LOAD;")
        lines.append(f"  .part_{pname} {j['base']:#x} : {{ {o}(.part_{pname}) }} :p_{pname}")
    with open(f"{work}/bundle.ld", "w") as fh:
        fh.write("PHDRS {\n" + "\n".join(phdrs) + "\n}\nSECTIONS {\n" + "\n".join(lines) + "\n}\n")
    elf = f"{out}/{name}.elf"
    sh(["arm-none-eabi-ld", "-n", "-T", f"{work}/bundle.ld"] + objs + ["-o", elf])
    shutil.rmtree(work)
    images = [dict(j, base=f"{j['base']:#010x}") for j in jobs]
    manifest = {"board": board.name, "flash": [f"{board.fbase:#010x}", board.flen], "boot_len": op.BOOT_LEN,
                "unit": op.UNIT, **extra, "select_addr": f"{info['select_addr']:#010x}", "select_magic": "0x564c4253",
                "fixed_bytes": info["fixed_bytes"], "fixed_sha256": info["fixed_sha256"],
                "bundle_elf": elf, "bundle_sha256": op.ob.sha256(open(elf, "rb").read()),
                "boot_in_bundle": False, "boot_elf": boot, "boot_sha256": op.ob.sha256(open(boot, "rb").read()),
                "boot_image_sha256": op.ob.sha256(boot_img), "boot_bytes": len(boot_img),
                "flash_pages_written": pages, "images": images}
    with open(f"{out}/{name}.json", "w") as fh:
        json.dump(manifest, fh, indent=1)
        fh.write("\n")


def main():
    args, bundle = sys.argv[1:], 400
    if args[:1] == ["--bundle"] and len(args) >= 2:
        bundle, args = int(args[1]), args[2:]
    for b in args or ["nrf5340", "stm32g0b1", "stm32g474", "stm32h723", "samd20", "rp2350"]:
        build(b, bundle)


if __name__ == "__main__":
    main()
