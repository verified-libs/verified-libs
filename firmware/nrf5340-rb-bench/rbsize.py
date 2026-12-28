#!/usr/bin/env python3
"""What one ring-buffer configuration adds to a firmware, in flash and in RAM (tools-v1.17, next-tools item 24).
Runs inside the toolchain image, in this directory (rbsize.sh does that). No board.

Usage: python3 -I rbsize.py --out DIR --prov FILE [--only ADAPTER[,ADAPTER...]] -- MAKEARGS...   (BOARD=... in MAKEARGS)

How, as the size records of 2026-11-30 were made (archive/size, firmware/nrf5340-rb-bench/size.sh), on the image of
version 2 (main.c BENCH_ONE): for each configuration of configs.txt (or --only) the benchmark's main is linked with
that one configuration beside the baseline, on the board's flash linker script (no slot, no placement gap), and so is
the same main with an empty entry (rbsize_none.c, adapter_none) and the same tail (the Rust archive for a Rust
configuration, Nordic's for Nordic's). The objects are built with SIZE=1 (no 32-byte alignment of the adapters'
functions, so no padding is counted). --gc-sections keeps what the configuration needs: the library's code, our
adapter, the buffer and whatever it pulls in.
    flash = text + data,  RAM = data + bss   (arm-none-eabi-size), each against the empty image
A configuration that allocates at start-up ("heap": true) links our bump allocator; its arena (BENCH_HEAP_SIZE) is
taken out of the RAM number. One that does not exist on the core (an empty adapter) is "available": false.
Output: DIR/<adapter>.json per configuration (schema rb-size/1), each with the build's provenance (--prov: a JSON
object, rbsize.sh writes it) and the empty image's numbers."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onebundle import read_configs, sh   # noqa: E402


def size(elf):
    t, d, b = sh(["arm-none-eabi-size", "-B", elf]).splitlines()[-1].split()[:3]
    return int(t), int(d), int(b)


def nm(elf):
    out = {}
    for ln in sh(["arm-none-eabi-nm", "-S", elf]).splitlines():
        f = ln.split()
        if len(f) == 4:
            out[f[3]] = int(f[1], 16)
        elif len(f) == 3:
            out[f[2]] = 0
    return out


def main(argv):
    if "--" not in argv:
        sys.exit(__doc__)
    i = argv.index("--")
    opts, makeargs = argv[1:i], argv[i + 1:]
    out = prov = None
    only = None
    while opts:
        o = opts.pop(0)
        if o == "--out":
            out = opts.pop(0)
        elif o == "--prov":
            prov = json.load(open(opts.pop(0)))
        elif o == "--only":
            only = opts.pop(0).split(",")
        else:
            sys.exit(f"rbsize: unknown option {o}")
    if not out or prov is None:
        sys.exit(__doc__)
    cfgs = [c for c in read_configs() if only is None or c[0] in only]
    if only is not None and len(cfgs) != len(set(only)):
        sys.exit(f"rbsize: not in configs.txt: {sorted(set(only) - {c[0] for c in cfgs})}")
    make = ["make", "-s"] + makeargs + ["SIZE=1", "ONE=x"]
    v = {k: sh(make + [f"print-{k}"]).strip() for k in ("BOARD", "LD_FLASH", "OWN_CFLAGS", "LDBASE", "ONE_U")}
    kinds = {k for _, k, _ in cfgs}
    tails = {k: sh(make + extra + ["print-ONE_TAIL"]).strip()
             for k, extra in (("c", []), ("nordic", ["ONE_NORDIC=1"])) if k in kinds}
    sh(make + ["build/one/objs.a", "build/startup.o"])
    # a Rust configuration's tail is its own crate's archive (one per library, ../rust-adapters/<crate>; the reviewer's
    # ruling of 2026-12-14), built once per crate: tails_of[adapter]
    tails_of = {}
    for a, k, _ in cfgs:
        if k == "rust":
            mk = make[:-1] + [f"ONE={a}"]   # make ends in ONE=x
            lib = sh(mk + ["print-RUST_LIB"]).strip()
            if not lib:
                sys.exit(f"rbsize: {a}: no crate in ../rust-adapters/crates.txt")
            if not os.path.exists(lib) or lib not in {t.split()[-1] for t in tails_of.values()}:
                sh(mk + ["ONE_RUST=1", lib])
            tails_of[a] = sh(mk + ["ONE_RUST=1", "print-ONE_TAIL"]).strip()
    if "nordic" in kinds:
        sh(make + ["ONE_NORDIC=1", "build/one/nordic.a"])
    w = "build/rbsize"
    os.makedirs(w, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    sh(["arm-none-eabi-gcc"] + v["OWN_CFLAGS"].split() + ["-c", "rbsize_none.c", "-o", f"{w}/none.o"])

    def tail_of(sym, kind):
        return tails_of[sym] if kind == "rust" else tails[kind]

    def link(sym, kind, tail, tag):
        sh(["arm-none-eabi-gcc"] + v["OWN_CFLAGS"].split() + [f"-DBENCH_ONE={sym}", "-c", "main.c", "-o", f"{w}/main_{sym}.o"])
        nord = ["build/one/nordic.a"] if kind == "nordic" else []
        elf = f"{w}/{sym}-{tag}.elf"
        sh(["arm-none-eabi-g++"] + v["LDBASE"].split() + ["-T", v["LD_FLASH"]] + v["ONE_U"].split()
           + [f"-Wl,-Map={w}/{sym}-{tag}.map", f"{w}/main_{sym}.o", "build/startup.o", f"{w}/none.o",
              "-Wl,--start-group", "build/one/objs.a"] + nord + ["-Wl,--end-group"] + tail.split() + ["-o", elf])
        return elf

    # the empty image of the same build: per kind, and for a Rust configuration with its own crate's archive
    none = {}
    for sym, kind, _ in cfgs:
        tail = tail_of(sym, kind)
        if tail not in none:
            e = link("adapter_none", kind, tail, f"{kind}{len(none)}")
            none[tail] = {"elf": e, "size": size(e), "nm": nm(e)}
    for sym, kind, name in cfgs:
        tail = tail_of(sym, kind)
        e = link(sym, kind, tail, kind)
        t, d, b = size(e)
        t0, d0, b0 = none[tail]["size"]
        syms = nm(e)
        arena = syms.get("arena", 0)
        rec = dict(prov)
        rec.update({"schema": "rb-size/1", "board": v["BOARD"], "adapter": sym, "name": name, "kind": kind,
                    "what": "the bytes this configuration adds to the empty image of the same build (rbsize.py): "
                            "flash = text + data, ram = data + bss less our allocator's arena",
                    "none": {"text": t0, "data": d0, "bss": b0},
                    "values": {"flash": t + d - t0 - d0, "ram": d + b - d0 - b0 - arena, "text": t - t0, "data": d - d0,
                               "bss": b - b0, "heap": "malloc" in syms, "available": t + d - t0 - d0 > 16}})
        with open(os.path.join(out, f"{sym}.json"), "w") as f:
            json.dump(rec, f, indent=1, sort_keys=True)
            f.write("\n")
        print(f"{sym:40} flash {rec['values']['flash']:6} ram {rec['values']['ram']:6}"
              f"{' + heap' if rec['values']['heap'] else ''}{'' if rec['values']['available'] else '  (not on this core)'}")


if __name__ == "__main__":
    main(sys.argv)
