#!/usr/bin/env python3
"""Make the timers concurrency series' records from the run files of
run-timers.py: one record per board and configuration,
records/timers-isr/<bundle>/<board>/<adapter>.json, schema "timers-isr/1",
as kinds/pools-isr/isrrecords.py makes the pools' (whose checks it follows).
Usage: python3 -I records.py [--check] [--out DIR] [--images DIR] RUNDIR...
  RUNDIR    output directories of run-timers.py (build.json, bundle<N>.json,
            options.json and the run files)
  --out     where the records go (default: records/timers-isr of this tree)
  --images  the built images (default build/b400), for the coverage (needs
            arm-none-eabi-objdump)
  --check   write nothing, only check and print the summary
A record is made only if:
  - its run file is whole, of this series' schema, of a commit that can be
    rebuilt, and of the build next to it (the same commit, toolchain image and
    board; the image's checksum the bundle manifest's);
  - its run directory holds the board's option registers (options.json, read
    zero-write by lab/tools/read-options.py before the job), checked as
    kinds/pools/bench/poolrecords.py options_of checks them;
  - every control of the board (an adapter with a scenario classed "control")
    has a run, and was caught in every such scenario: otherwise no record of
    that board is made.
The record keeps the run as it was and adds the option registers and the
coverage per function of the configuration's own code: every .text input
section of the image's link map that is neither the harness (main.o,
startup.o, the calibration's ref.o but in the reference's own image) nor the
C library, libgcc or Rust's compiler_builtins. A smoke's records (mode
"smoke") are made the same way and are for the smoke check only.
Exit: 0 every run found gave a record, 1 not.
"""
import glob
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
ROOT = os.path.normpath(os.path.join(KIND, "../.."))
sys.path.insert(0, os.path.join(ROOT, "kinds/pools/bench"))
import poolrecords   # noqa: E402  (options_of)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


covmap = _load("isr_covmap", os.path.join(ROOT, "kinds/pools-isr/covmap.py"))   # instructions(), parse()

SCHEMA = "timers-isr/1"
RUN_SCHEMA = "timers-isr-run/1"
NEED = ("board", "adapter", "class", "mode", "bench_commit", "toolchain_image", "toolchain", "libs_pinned", "clock_hz",
        "image_base", "image_sha256", "bundle", "bundle_sha256", "time", "run_number", "verdict", "result")
HARNESS = ("main.o", "startup.o")
NOT_OWN = re.compile(r"lib_a-|libc_nano|libgcc|libnosys|crt|compiler_builtins")


def sections(mapfile, adapter):
    """[(name, address, size, object)] of the configuration's .text input sections (as covmap.sections)"""
    out, pend = [], None
    for ln in open(mapfile):
        if pend:
            m = re.match(r"^\s+(0x[0-9a-f]+)\s+(0x[0-9a-f]+)\s+(\S+)", ln)
            if m:
                out.append((pend, int(m.group(1), 16), int(m.group(2), 16), m.group(3)))
            pend = None
            continue
        m = re.match(r"^ (\.text\S*)\s+(0x[0-9a-f]+)\s+(0x[0-9a-f]+)\s+(\S+)", ln)
        if m:
            out.append((m.group(1), int(m.group(2), 16), int(m.group(3), 16), m.group(4)))
        elif re.match(r"^ (\.text\S*)$", ln.rstrip()):
            pend = ln.strip()
    own = []
    for name, addr, size, obj in out:
        base = obj.rsplit("(", 1)[-1].rstrip(")") if "(" in obj else os.path.basename(obj)
        if not size or not addr or base in HARNESS or NOT_OWN.search(obj):
            continue
        if base == "ref.o" and adapter != "adapter_ref":
            continue
        own.append((name, addr, size, base))
    return own


def cover(image_dir, bitmap, base, adapter):
    elf = os.path.join(image_dir, "fw.elf")
    per = {}
    for _name, addr, size, _obj in sections(os.path.join(image_dir, "fw.map"), adapter):
        for a, fn in covmap.instructions(elf, addr, addr + size):
            off = (a - base) >> 1
            hit = 0 <= off < 32 * len(bitmap) and bitmap[off >> 5] >> (off & 31) & 1
            f = per.setdefault(fn, {"reached": 0, "instructions": 0, "unreached": []})
            f["instructions"] += 1
            if hit:
                f["reached"] += 1
            else:
                f["unreached"].append(f"{a:#x}")
    return per


def collect(dirs, problems):
    out = {}
    for d in dirs:
        bpath = os.path.join(d, "build.json")
        mans = glob.glob(os.path.join(d, "bundle*.json"))
        if not os.path.exists(bpath) or len(mans) != 1:
            problems.append(f"{d}: no build.json or not one bundle manifest")
            continue
        built, man = json.load(open(bpath)), json.load(open(mans[0]))
        imgs = {im["adapter"]: im for im in man["images"]}
        opts, why = poolrecords.options_of(d, built["board"])
        if why or opts is None:
            problems.append(why or f"{d}: no options.json (read before the job)")
            continue
        for f in sorted(glob.glob(os.path.join(d, "adapter_*.json"))):
            r = json.load(open(f))
            miss = [k for k in NEED if r.get(k) is None]
            if r.get("schema") != RUN_SCHEMA or miss:
                problems.append(f"{f}: not a whole run file ({r.get('schema')}; without {miss})")
                continue
            if r["bench_commit"].endswith("+dirty") or r["bench_commit"] in ("", "unknown"):
                problems.append(f"{f}: commit {r['bench_commit']!r} cannot be rebuilt")
                continue
            if (r["bench_commit"], r["toolchain_image"], r["board"]) != (built["bench_commit"], built["toolchain_image"], built["board"]):
                problems.append(f"{f}: not of the build next to it")
                continue
            im = imgs.get(r["adapter"])
            if im is None or im["image_sha256"] != r["image_sha256"] or man["bundle_sha256"] != r["bundle_sha256"]:
                problems.append(f"{f}: its image is not the bundle's")
                continue
            r["_options"], r["_dir"], r["_controls"] = opts, d, [i["adapter"] for i in man["images"]
                                                                   if 2 in (i["s1_class"], i["s2_class"])]
            out.setdefault(r["board"], []).append(r)
    return out


def make(runs, images, problems):
    board = runs[0]["board"]
    by = {}
    for r in sorted(runs, key=lambda r: r["time"]):
        by[r["adapter"]] = r
    controls = runs[0]["_controls"]
    missing = [a for a in controls if a not in by]
    not_caught = [a for a in controls if a in by and
                  any(by[a]["class"][s] == "control" and v != "caught" for s, v in by[a]["verdict"].items())]
    if missing or not_caught:
        problems.append(f"{board}: no record: controls without a run {missing}, not caught {not_caught}")
        return []
    out = []
    for a, r in sorted(by.items()):
        d = os.path.join(images, board, "img", a)
        if not os.path.exists(os.path.join(d, "fw.elf")):
            problems.append(f"{board} {a}: no built image in {d} for the coverage")
            continue
        per = cover(d, r["result"]["cov_bitmap"], int(r["image_base"], 16), a)
        rec = {k: v for k, v in r.items() if not k.startswith("_")}
        rec["schema"] = SCHEMA
        rec["option_registers"] = [r["_options"]]
        res = dict(rec["result"])
        res.pop("cov_bitmap")
        rec["result"] = res
        rec["coverage"] = {"instructions": sum(f["instructions"] for f in per.values()),
                           "reached": sum(f["reached"] for f in per.values()),
                           "per_function": {fn: {"reached": f["reached"], "instructions": f["instructions"],
                                                 "unreached": f["unreached"]} for fn, f in sorted(per.items())}}
        out.append((board, a, rec))
    return out


def main():
    args = sys.argv[1:]
    check = "--check" in args
    args = [a for a in args if a != "--check"]
    out, images = os.path.join(ROOT, "records/timers-isr"), os.path.join(KIND, "build/b400")
    while args[:1] in (["--out"], ["--images"]) and len(args) >= 2:
        if args[0] == "--out":
            out = args[1]
        else:
            images = args[1]
        args = args[2:]
    if not args or any(a.startswith("-") for a in args):
        sys.exit(__doc__)
    problems, written = [], 0
    for board, runs in sorted(collect(args, problems).items()):
        for b, a, rec in make(runs, images, problems):
            written += 1
            v = "; ".join(f"{s}: {x}" for s, x in rec["verdict"].items())
            print(f"{b} {a} ({rec['mode']}): {v}; coverage {rec['coverage']['reached']} of "
                  f"{rec['coverage']['instructions']} instructions")
            if not check:
                p = os.path.join(out, str(rec["bundle"]), b, a + ".json")
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w") as fh:
                    json.dump(rec, fh, indent=1)
                    fh.write("\n")
    for p in problems:
        print("problem:", p)
    print(f"{written} records, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
