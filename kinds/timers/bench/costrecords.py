#!/usr/bin/env python3
"""Make the timers kind's one-context records (lab/plans/2026-11-28-timers-cost.md, section 6), as the pools kind's
record writer (kinds/pools/bench/poolrecords.py), for this kind's run files and builds.

Usage: python3 -I costrecords.py sizes [--check] [--out DIR] [--per-config ADAPTERS] BUILDDIR...
       python3 -I costrecords.py [--check] [--smoke] [--sizes DIR] [--out DIR] RUNDIR...

sizes    one record per board from a build (bench/costbuild.sh table: build/c1/<board>/ with sizes-c1.json and
         build.json): records/timers/sizes/<board>.json, schema "timers-sizes/1". The bytes of each configuration
         and of the reference, every counted section, what was counted apart, and the images (placement, base,
         sha256) the numbers are of; a configuration measured for its bytes only (../sizes-only.txt) says so
         (on_boards false, why_not_on_boards). The reason is the text of ../sizes-only.txt in the tree this program
         runs in (a reason is not a measurement; the build's list of such configurations must be the same).
         Refused for a commit with uncommitted changes.
         --per-config ADAPTERS (a comma list; tools-v1.21.24, a library's update): instead, one record per
         configuration and board, written from the start: DIR/<board>/<adapter>.json, the board's record with its
         one row, the configuration's own pins (lab/tools/ownpins.py: the lock lines of its unit's repository) and
         no reference (ours, the tools' own); an adapter not in the build stops it
RUNDIR   output directories of run-cost.py (build.json, options.json, bundle<N>.json, the run files), of one board
         or of several: one record per board and configuration, records/timers/<board>/<adapter>.json, schema
         "timers-bench/1", holding its eight images (one per placement) and every run of each. A record is made
         only if the configuration is whole: all eight placements, each in exactly the passes of a series (1 and
         2), every run of mode "series", every run agreeing on what it ran, of the build next to it, both result
         sets without an error, and the board's option registers in the run directory (method version 3,
         options.json, as poolrecords.py). Each image's sha256 must be the one the board's sizes record names for
         that configuration and placement, so a cycle record and its bytes are of the same images; the sizes are
         copied into the record.
  --smoke  the records of a smoke (run-cost.py --smoke): every run of mode "smoke", any placements and passes, at
           least one; they are written with "mode": "smoke" and are never records of the series (they go outside
           the repository: smoke-cost.sh)
  --sizes  where the sizes records are (default: records/timers/sizes of this tree)
  --out    where the records go (default: records/timers of this tree; for sizes, records/timers/sizes)
  --check  write nothing, only check and print the summary
Exit: 0 every configuration found gave a record, 1 not.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
ROOT = os.path.normpath(os.path.join(KIND, "../.."))
SCHEMA = "timers-bench/1"
SIZES_SCHEMA = "timers-sizes/1"
RUN_SCHEMA = "timers-bench-run/1"
OPTIONS_SCHEMA = "board-options/1"
PLACES = (0, 4, 8, 12, 16, 20, 24, 28)   # as version 2 (oneslots.py PLACES)
PASSES = [1, 2]
COMMON = ("board", "core", "board_id", "board_decoded", "code_location", "kind", "mode", "adapter", "lang", "name",
          "bench_commit", "toolchain_image", "result_version", "clock_hz", "calls_per_case", "ns", "ops", "width", "periodic",
          "overhead_subtracted", "empty_call_raw_min", "fixed_sha256", "boot_image_sha256", "far_bytes", "layout")
OPTIONAL = ("runs",)   # one number of calls per case: only where calls_per_case has the same with the cache off and on
IMAGE = ("place", "slot", "image_base", "image_bytes", "fw_sha256", "image_sha256")
RUN = ("time", "host", "probe_rs", "pass", "attempt", "wait_s", "seconds", "run_number", "bundle", "bundle_sha256")
BOARD_DIR = {1: "nrf5340", 2: "stm32g0b1", 3: "stm32g474", 4: "stm32h723", 5: "samd20", 6: "rp2350"}
SIZE_FIELDS = ("flash_bytes", "code_bytes", "const_bytes", "ram_static_bytes", "ram_per_alarm_bytes",
               "adapter_per_alarm_bytes", "stub_code_bytes", "stub_ram_bytes", "timer_n")


def dirty(commit):
    return not commit or commit.endswith("+dirty") or commit == "unknown"


# ---- sizes ----

def sizes_only_here():
    """{adapter: reason} of ../sizes-only.txt in this tree."""
    out = {}
    for ln in open(os.path.join(KIND, "sizes-only.txt")):
        f = ln.split("#")[0].split(None, 1)
        if f:
            out[f[0]] = f[1].strip() if len(f) > 1 else ""
    return out


def sizes_record(d):
    """(record, None) or (None, why)."""
    try:
        built = json.load(open(os.path.join(d, "build.json")))
        s = json.load(open(os.path.join(d, "sizes-c1.json")))
    except OSError as e:
        return None, f"{d}: not a build of costbuild.sh table ({e})"
    if built.get("kind") != "timers" or built.get("board") != s.get("board"):
        return None, f"{d}: build.json is not of the timers kind or not of {s.get('board')}"
    if dirty(built.get("bench_commit")):
        return None, f"{d}: commit {built.get('bench_commit')!r} cannot be rebuilt (uncommitted changes, or unknown)"
    rows, reasons = {}, sizes_only_here()
    built_only = {a for a, c in s["configurations"].items() if not c.get("on_boards", True)}
    if built_only != set(reasons):
        return None, f"{d}: measured for bytes only in the build: {sorted(built_only)}; sizes-only.txt here: {sorted(reasons)}"
    for a, c in s["configurations"].items():
        on = c.get("on_boards", True)
        places = sorted(im["place"] for im in c["images"])
        if on and places != list(PLACES):
            return None, f"{d}: {a}: images at placements {places}, not the eight"
        if not on and (len(places) != 1 or not reasons.get(a)):
            return None, f"{d}: {a}: measured for its bytes only, but not one image with a reason"
        rows[a] = dict({k: c[k] for k in ("name", "kind")}, **{k: c[k] for k in SIZE_FIELDS},
                       apart_not_linked=c.get("apart_not_linked", []), sections=c["sections"], on_boards=on,
                       **({"why_not_on_boards": reasons[a]} if not on else {}), images=c["images"])
    ref = s["null"]["ref"]
    rec = {"schema": SIZES_SCHEMA, "kind": "timers", "board": s["board"], "cpu": s["cpu"], "opt": s["opt"],
           "timer_n": s["timer_n"], "bench_commit": built["bench_commit"], "toolchain_image": built["toolchain_image"],
           "toolchain": built.get("toolchain"), "libs_pinned": built["libs_pinned"], "fixed_bytes": s["fixed_bytes"],
           "fixed_sha256": s["fixed_sha256"],
           "null": {k: s["null"][k] for k in ("sha256", "place", "base")},
           "measure": ("each configuration's input sections in its image's link map that the null image "
                       "(bench/null_timer.c) has not, by object and section, at -O2; bench/apart.txt names what is "
                       "counted apart (alarms per alarm, our adapter's storage per alarm, kernel stubs)"),
           "reference": dict({k: ref[k] for k in SIZE_FIELDS}, sections=ref["sections"],
                             where="its object (ref_timer.o) in the fixed part of every image: the baseline"),
           "rows": rows}
    return rec, None


def per_config(rec, ads):
    """{adapter: its own record}: the board's record with the adapter's one row, its own pins, no reference"""
    sys.path.insert(0, os.path.join(ROOT, "lab", "tools"))
    import ownpins
    out = {}
    for a in ads:
        if a not in rec["rows"]:
            return None, f"{rec['board']}: {a} is not in the build"
        own = ownpins.own([ROOT], "timers", a, [os.path.join(KIND, "libs.lock")]) or set()
        r = {k: v for k, v in rec.items() if k != "reference"}
        r["rows"] = {a: rec["rows"][a]}
        r["libs_pinned"] = [p for p in rec["libs_pinned"] if p.split()[:1] and p.split()[0] in own]
        out[a] = r
    return out, None


def main_sizes(args):
    check = "--check" in args
    args = [a for a in args if a != "--check"]
    out = os.path.join(ROOT, "records/timers/sizes")
    ads = None
    while args[:1] in (["--out"], ["--per-config"]) and len(args) >= 2:
        if args[0] == "--out":
            out = args[1]
        else:
            ads = [a for a in args[1].split(",") if a]
        args = args[2:]
    if not args or any(a.startswith("-") for a in args):
        sys.exit(__doc__)
    bad = 0
    for d in args:
        rec, why = sizes_record(d)
        if why:
            print(why)
            bad += 1
            continue
        if ads is not None:
            pc, why = per_config(rec, ads)
            if why:
                print(why)
                bad += 1
                continue
            if not check:
                os.makedirs(os.path.join(out, rec["board"]), exist_ok=True)
                for a, r in sorted(pc.items()):
                    with open(os.path.join(out, rec["board"], a + ".json"), "w") as fh:
                        json.dump(r, fh, indent=1)
                        fh.write("\n")
            print(f"{rec['board']}: {len(pc)} configurations, one record each{'' if not check else ' (not written: --check)'}")
            continue
        if not check:
            os.makedirs(out, exist_ok=True)
            with open(os.path.join(out, rec["board"] + ".json"), "w") as fh:
                json.dump(rec, fh, indent=1)
                fh.write("\n")
        print(f"{rec['board']}: {len(rec['rows'])} configurations and the reference"
              f"{'' if not check else ' (not written: --check)'}")
    return 1 if bad else 0


# ---- cycles ----

def options_of(d, board):
    p = os.path.join(d, "options.json")
    if not os.path.exists(p):
        return None, f"{d}: no options.json (every timers series runs under method version 3)"
    o = json.load(open(p))
    if (o.get("schema") != OPTIONS_SCHEMA or o.get("board") != board or not o.get("regions")
            or any("error" in x or "words" not in x for x in o["regions"])):
        return None, f"{p}: not every option register of {board} read (schema {OPTIONS_SCHEMA})"
    return o, None


def collect(dirs, problems, mode):
    groups, builds = {}, {}
    for d in dirs:
        try:
            built = json.load(open(os.path.join(d, "build.json")))
        except OSError:
            sys.exit(f"{d}: no build.json (not an output directory of run-cost.py)")
        if built.get("kind") != "timers":
            sys.exit(f"{d}: build.json is not of the timers kind")
        opts, why = options_of(d, built.get("board"))
        if why:
            problems.append(why)
            continue
        for f in sorted(glob.glob(os.path.join(d, "adapter_*-p*-pass*.json"))):
            r = json.load(open(f))
            if r.get("schema") != RUN_SCHEMA or r.get("invalid"):
                problems.append(f"{f}: not a valid run file" + (f" ({r['invalid']})" if r.get("invalid") else ""))
                continue
            if r.get("mode") != mode:
                problems.append(f"{f}: a run of mode {r.get('mode')}, not {mode}")
                continue
            if (r.get("bench_commit") != built.get("bench_commit") or r.get("toolchain_image") != built.get("toolchain_image")
                    or BOARD_DIR.get(r.get("board_id")) != built.get("board")):
                problems.append(f"{f}: not of the build in {d}/build.json (commit, toolchain image or board)")
                continue
            libs = r.get("libs") or []
            if (len(libs) != 2 or libs[0].get("name") != "baseline" or libs[1].get("name") != r.get("name")
                    or any(lib.get("errors") != 0 for lib in libs)):
                problems.append(f"{f}: its results are not the baseline and {r.get('name')!r}, both without errors")
                continue
            key = (built["board"], r["adapter"])
            if key in builds and builds[key]["bench_commit"] != built["bench_commit"]:
                problems.append(f"{f}: runs of {r['adapter']} on {built['board']} from two builds")
                continue
            r["_options"] = opts
            groups.setdefault(key, []).append(r)
            builds[key] = built
    return groups, builds


def make(runs, built, sizes, smoke):
    if dirty(runs[0]["bench_commit"]):
        return None, f"commit {runs[0]['bench_commit']!r} cannot be rebuilt (uncommitted changes, or unknown)"
    for k in COMMON + IMAGE + RUN:
        if any(r.get(k) is None for r in runs):
            return None, f"a run without {k}"
    for k in COMMON + OPTIONAL:
        if any(r.get(k) != runs[0].get(k) for r in runs):
            return None, f"the runs differ in {k}"
    places = sorted({r["place"] for r in runs})
    passes = sorted({r["pass"] for r in runs})
    if smoke:
        if not set(places) <= set(PLACES) or not set(passes) <= set(PASSES):
            return None, f"placements {places} or passes {passes} not of the series"
    elif places != list(PLACES) or passes != PASSES:
        return None, f"placements {places}, passes {passes}: a series has the eight and passes {PASSES}"
    if sizes is None:
        return None, "no sizes record of the board"
    if sizes.get("bench_commit") != runs[0]["bench_commit"]:
        return None, f"the sizes record is of {sizes.get('bench_commit')}, the runs of {runs[0]['bench_commit']}"
    row = sizes["rows"].get(runs[0]["adapter"])
    if row is None or not row.get("on_boards", True):
        return None, "not a configuration of the board series in the sizes record"
    shas = {im["place"]: im["image_sha256"] for im in row["images"]}
    images = []
    for place in places:
        mine = sorted((r for r in runs if r["place"] == place), key=lambda r: (r["pass"], r["time"]))
        if not smoke and sorted(r["pass"] for r in mine) != passes:
            return None, f"placement {place}: passes {[r['pass'] for r in mine]} of {passes}"
        for k in IMAGE:
            if any(r.get(k) != mine[0].get(k) for r in mine):
                return None, f"placement {place}: the runs differ in {k}"
        if shas.get(place) != mine[0]["image_sha256"]:
            return None, f"placement {place}: the image is not the one of the sizes record"
        im = {k: mine[0].get(k) for k in IMAGE}
        im["runs"] = [dict({k: r.get(k) for k in RUN}, errors=r["libs"][1]["errors"],
                           baseline_errors=r["libs"][0]["errors"], results=r["libs"][1]["results"],
                           baseline=r["libs"][0]["results"]) for r in mine]
        images.append(im)
    rec = dict({"schema": SCHEMA}, **{k: runs[0].get(k) for k in COMMON + OPTIONAL if k in runs[0]})
    rec["toolchain"], rec["libs_pinned"] = built["toolchain"], built["libs_pinned"]
    rec["passes"] = len(passes)
    rec["sizes"] = dict({k: row[k] for k in SIZE_FIELDS}, apart_not_linked=row["apart_not_linked"])
    seen, opts = set(), []
    for o in sorted((r["_options"] for r in runs), key=lambda o: o["time"]):
        k = json.dumps(o, sort_keys=True)
        if k not in seen:
            seen.add(k)
            opts.append(o)
    rec["option_registers"] = opts
    rec["images"] = images
    return rec, None


def dump(rec):
    """JSON with one line per measured number set, as poolrecords.py dump()"""
    def stats(res):
        return "{" + ", ".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in res.items()) + "}"
    head = {k: v for k, v in rec.items() if k != "images"}
    text = json.dumps(head, indent=1)[:-2] + ',\n "images": [\n'
    ims = []
    for im in rec["images"]:
        runs = []
        for r in im["runs"]:
            meta = {k: v for k, v in r.items() if k not in ("results", "baseline")}
            runs.append("    {" + json.dumps(meta)[1:-1] + ',\n     "results": ' + stats(r["results"])
                        + ',\n     "baseline": ' + stats(r["baseline"]) + "}")
        meta = {k: v for k, v in im.items() if k != "runs"}
        ims.append("  {" + json.dumps(meta)[1:-1] + ',\n   "runs": [\n' + ",\n".join(runs) + "\n   ]}")
    return text + ",\n".join(ims) + "\n ]\n}\n"


def main():
    args = sys.argv[1:]
    if args[:1] == ["sizes"]:
        return main_sizes(args[1:])
    check, smoke = "--check" in args, "--smoke" in args
    args = [a for a in args if a not in ("--check", "--smoke")]
    out, sizes_dir = os.path.join(ROOT, "records/timers"), os.path.join(ROOT, "records/timers/sizes")
    while args[:1] in (["--out"], ["--sizes"]) and len(args) >= 2:
        if args[0] == "--out":
            out = args[1]
        else:
            sizes_dir = args[1]
        args = args[2:]
    if not args or any(a.startswith("-") for a in args):
        sys.exit(__doc__)
    problems = []
    groups, builds = collect(args, problems, "smoke" if smoke else "series")
    written, left = 0, 0
    for (board, adapter), runs in sorted(groups.items()):
        sp = os.path.join(sizes_dir, board + ".json")
        sizes = json.load(open(sp)) if os.path.exists(sp) else None
        rec, why = make(runs, builds[(board, adapter)], sizes, smoke)
        if why:
            left += 1
            problems.append(f"{board} {adapter}: left out: {why}")
            continue
        written += 1
        if not check:
            name = os.path.join(out, board, adapter + ".json")
            os.makedirs(os.path.dirname(name), exist_ok=True)
            with open(name, "w") as fh:
                fh.write(dump(rec))
    for p in problems:
        print(p)
    print(f"{written} records{'' if not check else ' (not written: --check)'}{' of a smoke' if smoke else ''}, "
          f"{left} configurations left out, {len(problems) - left} other problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
