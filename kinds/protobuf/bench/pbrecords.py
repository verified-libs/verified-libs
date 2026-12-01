#!/usr/bin/env python3
"""The records of the Protocol Buffers kind (lab/plans/2026-11-29-protobuf-kind.md, sections 5, 7 and 12): one record
per configuration and board, from the run files of run-pb.py, the board's sizes (onepb.py table's sizes-p1.json, of
the same build; or a sizes run's sizes.json) and step A's verdicts (expected-sets.json, from bench/hostrun.py). Every run file is judged first:

  - its build is the sizes' build (bench_commit), its image's sha256 one of the bundle the build made;
  - cycles: every timed set the run asked for (its msgs and the configuration's supported messages) has `runs` calls in
    both cache states, for the configuration and the reference; timed_err is 0 (run-pb.py writes no file otherwise);
  - the four sets: for each case of a message the run asked for, the configuration's bit is step A's verdict for it
    (expected-sets.json); the reference's bits are all clear;
  - the read check: a library's value is the host run's (expected-sets.json, readcheck), when the run asked for Config;
  - the stack: every operation the run timed has a depth, not 0xFFFFFFFF (ran past the painted stack);
  - the guards: no guard broken, for the configuration and the reference;
  - the controls (section 7): control 1 (pb_ctl1) must give the read check 2 (the marker read), control 2 (pb_ctl2)
    must break a guard in the capacity set (phase 6, the configuration). A control not caught is a problem, as a
    library's run not as expected is.

A run with a problem gives no record line for its placement; the summary line counts them.
In the series (not --smoke), the two passes of each placement must agree, as the pools kind's records do
(kinds/pools/bench/poolscompare.py): every mean of the configuration and of the reference within TOL_PCT (1 %) or
0.05 cycles of the other pass's, and every set's bits, the read check and the stack the same. On the Pico 2 with the
cache on, whose XIP cache replaces at random (RP2350 datasheet 4.4.1.2), a mean outside is judged by its fastest
call instead (the same within TOL_PCT); the agreement line counts those. A Pico 2 cache-on mean whose fastest call is
outside too is not a problem but flagged (the reviewer, 2026-11-30: the XIP cache's spread, 1 to 2 % on single cells;
the rule is not widened and no run replaces another): it is listed in the record's "pass_agreement" with both passes'
means and fastest calls, and the summary line ends ", <n> keys outside, flagged". Every series record has
"pass_agreement" (its "outside" empty when all agree); on every other board and cache state a mean outside is a
problem, as before.
What a record says it was built from is its configuration's own (the reviewer, 2026-11-30, held code): its libraries'
pins (libs_pinned: of libs.lock, and its Rust crate's closure in its workspace's Cargo.lock), its generated code
(gen_dirs and gen_sha256, or its crate's rust_generated), the host reference's modules the board's inputs are made with
(gen_py_sha256), beside the shared parts (vectors, fixed part, boot stub, toolchain). They come from the build whose
sizes are given (its configs-p1.json, bench/onepb.py), which must have built every run's image to the same flash bytes
and the same generated code and pins as the run's build; "rebuilt_at" names its commit when it is not the runs'. The
step A verdicts of a held configuration are read from ../held/expected-sets.json beside EXPECTED.json, and its records
go to DIR/held/<board>/ (the export leaves that directory out).
Usage:
  pbrecords.py [--smoke] --sizes SIZES.json --expected EXPECTED.json --out DIR RUNDIR...
Writes DIR/<board>/<adapter>.json (schema "protobuf-bench/1") and prints one line per problem and the summary:
  "<n> records of a smoke|of the series from <m> runs, <k> runs with a problem[, <f> keys outside, flagged]"
Exit 0 if no run has a problem.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HELD = os.path.join(os.path.dirname(HERE), "held")
sys.path.insert(0, HERE)
import pbdecode as pd   # noqa: E402

SCHEMA = "protobuf-bench/1"
SETS = (("valid_dec", "valid"), ("valid_enc", "valid"), ("accept", "accept"), ("malformed", "malformed"),
        ("capacity", "capacity"))
CAPACITY_PHASE = 6
TOL_PCT = 1.0
TOL_CYCLES = 0.05
LIMIT = {"pct": TOL_PCT, "cycles": TOL_CYCLES,
         "rp2350_cache_on": "a mean outside is judged by its fastest call; if that is outside too, the key is flagged here"}
# the same in every run of one record (the export's digest and protoverify.sh take them from the record)
SAME = ("bench_commit", "toolchain_image", "vectors_sha256", "gen_sha256", "fixed_sha256", "boot_image_sha256",
        "far_bytes", "layout")   # of the run files (gen_sha256 there: the whole build's generated code)
CONFIG = pd.MSGS.index("config")


def judge(r, exp):
    """The problems of one run file (a list of strings; empty: as expected)."""
    d, a, probs = r["result"], r["adapter"], []
    asked = d["msgs"] & d["supported"]
    for who in ("reference", "configuration"):
        lib = d[who]
        sup = asked if who == "configuration" else d["msgs"]   # our reference claims every message
        for m in range(pd.NMSG):
            if not sup >> m & 1:
                continue
            for cache in ("off", "on"):
                for op in pd.OPS:
                    s = lib["cycles"].get(f"{cache}/{pd.MSGS[m]}/{op}")
                    if not s or s["count"] != d["runs"]:
                        probs.append(f"{who}: {cache}/{pd.MSGS[m]}/{op}: {s['count'] if s else 0} calls, not {d['runs']}")
            for op in pd.OPS:
                st = lib["stack"][f"{pd.MSGS[m]}/{op}"]
                if st == 0xFFFFFFFF:
                    probs.append(f"{who}: {pd.MSGS[m]}/{op}: the stack ran past the painted one")
        if any(lib["timed_err"]):
            probs.append(f"{who}: timed_err {lib['timed_err']}")
    ref = d["reference"]
    for k, _ in SETS:
        if ref[k]:
            probs.append(f"reference: {k} bits set {ref[k]}")
    if ref["guard_broken"]:
        probs.append(f"reference: {ref['guard_broken']} guards broken (first {ref['guard_first']:#x})")
    c = d["configuration"]
    if a == "pb_ctl1":
        if not asked >> CONFIG & 1 or c["readcheck"] != 2:
            probs.append(f"control 1 not caught: read check {c['readcheck']}, not 2")
        if c["guard_broken"]:
            probs.append(f"control 1: {c['guard_broken']} guards broken (first {c['guard_first']:#x})")
        return probs
    if a == "pb_ctl2":
        phase, lib = c["guard_first"] & 0xFF, c["guard_first"] >> 8 & 0xFF
        if not c["guard_broken"] or phase != CAPACITY_PHASE or lib != 1:
            probs.append(f"control 2 not caught by the guards in the capacity set: {c['guard_broken']} broken, first "
                         f"{c['guard_first']:#x}")
        return probs
    want = exp["configs"].get(a)
    if want is None:
        return probs + [f"no expected verdicts for {a}"]
    for k, s in SETS:
        cases = [i for i, m in enumerate(exp["sets"][s]) if asked >> m & 1]
        got = sorted(set(c[k]) & set(cases))
        w = sorted(set(want[k]) & set(cases))
        extra = sorted(set(c[k]) - set(cases))
        if got != w or extra:
            probs.append(f"{k}: bits {got}{' and ' + str(extra) + ' outside the run' if extra else ''}, step A's {w}")
    if asked >> CONFIG & 1 and c["readcheck"] != want["readcheck"]:
        probs.append(f"read check {c['readcheck']}, the host run's {want['readcheck']}")
    if c["guard_broken"]:
        probs.append(f"{c['guard_broken']} guards broken (first {c['guard_first']:#x})")
    return probs


def cycles(lib, overhead):
    """The configuration's or the reference's timed sets, the counter-read overhead subtracted (version 2's rule)."""
    out = {}
    for k, s in lib["cycles"].items():
        n = s["count"]
        out[k] = {"min": s["min"] - overhead, "max": s["max"] - overhead, "first": s["first"] - overhead,
                  "mean": round(s["sum"] / n - overhead, 2), "count": n}
    return out


def close(x, y):
    return abs(x - y) <= TOL_CYCLES or (x and 100 * abs(x - y) / x <= TOL_PCT)


def agree(recs, board):
    """The series' two passes per placement: the problems (each printed), the agreement line, and each record's
    "pass_agreement" (the Pico 2's cache-on keys outside even by their fastest call, flagged). Returns (problems,
    flagged)."""
    n, by_fast, probs, flagged = 0, 0, 0, 0
    for key, rec in recs.items():
        rec["pass_agreement"] = {"limit": LIMIT, "outside": []}
        by = {}
        for im in rec["images"]:
            by.setdefault(im["place"], {})[im["pass"]] = im
        for place, ps in sorted(by.items()):
            if sorted(ps) != [1, 2]:
                print(f"{key} p{place}: passes {sorted(ps)}, not 1 and 2")
                probs += 1
                continue
            a, b = ps[1], ps[2]
            for part in ("cycles", "reference_cycles"):
                for k in sorted(set(a[part]) | set(b[part])):
                    x, y = a[part].get(k), b[part].get(k)
                    n += 1
                    if x is None or y is None:
                        print(f"{key} p{place} {part} {k}: in one pass only")
                        probs += 1
                    elif not close(x["mean"], y["mean"]):
                        if board == "rp2350" and k.startswith("on/") and close(x["min"], y["min"]):
                            by_fast += 1
                        elif board == "rp2350" and k.startswith("on/"):
                            print(f"{key} p{place} {part} {k}: means {x['mean']} and {y['mean']}, fastest {x['min']} and "
                                  f"{y['min']}, beyond {TOL_PCT:g} %: flagged")
                            rec["pass_agreement"]["outside"].append({
                                "place": place, "part": part, "key": k, "means": [x["mean"], y["mean"]],
                                "fastest": [x["min"], y["min"]]})
                            flagged += 1
                        else:
                            print(f"{key} p{place} {part} {k}: means {x['mean']} and {y['mean']}, beyond {TOL_PCT:g} %")
                            probs += 1
            for part in ("stack", "reference_stack", "enc_len"):
                if a[part] != b[part]:
                    print(f"{key} p{place} {part}: {a[part]} and {b[part]}")
                    probs += 1
    print(f"pass agreement: {n} means compared, {probs} problems, {by_fast} judged by the fastest call (Pico 2, cache on)"
          + (f", {flagged} outside, flagged (Pico 2, cache on)" if flagged else ""))
    return probs, flagged


def main():
    args, smoke, sizes, expected, out = sys.argv[1:], False, None, None, None
    dirs = []
    while args:
        a = args.pop(0)
        if a == "--smoke":
            smoke = True
        elif a == "--sizes" and args:
            sizes_path = args.pop(0)
            sizes = json.load(open(sizes_path))
        elif a == "--expected" and args:
            expected = json.load(open(args.pop(0)))
        elif a == "--out" and args:
            out = args.pop(0)
        elif a.startswith("-"):
            sys.exit(__doc__)
        else:
            dirs.append(a)
    if not (sizes and expected and out and dirs):
        sys.exit(__doc__)
    held_exp = os.path.join(HELD, "expected-sets.json")
    if os.path.exists(held_exp):
        expected["configs"].update(json.load(open(held_exp))["configs"])
    held = set()
    if os.path.exists(os.path.join(HELD, "configs.txt")):
        held = {ln.split()[0] for ln in open(os.path.join(HELD, "configs.txt")) if ln.split("#")[0].strip()}
    # the build the records take their provenance from: its images, generated code and pins must be the runs'
    bdir = os.path.dirname(os.path.abspath(sizes_path))
    bj = json.load(open(os.path.join(bdir, "build.json")))
    prov = json.load(open(os.path.join(bdir, "configs-p1.json")))
    built_ims = {(i["adapter"], i["place"]): i for m in glob.glob(os.path.join(bdir, "bundle*.json"))
                 for i in json.load(open(m))["images"]}
    built_rust = json.load(open(glob.glob(os.path.join(bdir, "bundle*.json"))[0]))["rust_generated"]
    first = {}   # adapter -> the SAME fields of its first run
    recs, bad, nruns = {}, 0, 0
    for d in dirs:
        built = json.load(open(os.path.join(d, "build.json")))
        if built["board"] != sizes["board"]:
            sys.exit(f"{d}: runs of {built['board']}, sizes of {sizes['board']}")
        if built["gen_sha256"] != bj["gen_sha256"] or sorted(built["libs_pinned"]) != sorted(bj["libs_pinned"]) \
                or built["toolchain"] != bj["toolchain"]:
            sys.exit(f"{d}: the build of the sizes ({bdir}) has other generated code, pins or toolchain than the runs'")
        for m in glob.glob(os.path.join(d, "bundle*.json")):
            if json.load(open(m))["rust_generated"] != built_rust:
                sys.exit(f"{d}: the build of the sizes ({bdir}) has other Rust generated code than the runs'")
        shas = {}
        for m in glob.glob(os.path.join(d, "bundle*.json")):
            for im in json.load(open(m))["images"]:
                shas[(im["adapter"], im["place"])] = im["sha256"]
        opts = os.path.join(d, "options.json")
        for f in sorted(glob.glob(os.path.join(d, "pb_*-p*-pass*.json"))):
            r = json.load(open(f))
            nruns += 1
            probs = []
            if r["schema"] != "protobuf-bench-run/1" or r.get("invalid"):
                probs.append(f"not a valid run file ({r.get('invalid', r['schema'])})")
            elif r["mode"] != ("smoke" if smoke else "series"):
                probs.append(f"mode {r['mode']}")
            elif shas.get((r["adapter"], r["place"])) != r["fw_sha256"]:
                probs.append("the image is not the bundle's")
            elif (built_ims.get((r["adapter"], r["place"])) or {}).get("image_sha256") != r["image_sha256"]:
                probs.append(f"the build of the sizes ({bdir}) has another image for it (flash bytes)")
            else:
                probs = judge(r, expected)
            if probs:
                bad += 1
                for p in probs:
                    print(f"{os.path.basename(f)}: {p}")
                continue
            res = r["result"]
            key = r["adapter"]
            same = first.setdefault(key, {k: r[k] for k in SAME})
            if any(same[k] != r[k] for k in SAME):
                bad += 1
                print(f"{os.path.basename(f)}: not the same {', '.join(k for k in SAME if same[k] != r[k])} as the "
                      f"configuration's other runs")
                continue
            pv = prov["configurations"][key]
            pins = [p for p in built["libs_pinned"] if p.split()[0] in pv["libs"]] + pv.get("crates", [])
            rec = recs.setdefault(key, {
                "schema": SCHEMA, "kind": "protobuf", "mode": r["mode"], "board": r["board"], "core": r["core"],
                "adapter": key, "name": r["name"], "lang": r["lang"], "bench_commit": r["bench_commit"],
                "toolchain_image": r["toolchain_image"], "toolchain": built["toolchain"], "libs_pinned": pins,
                "gen_dirs": pv["gen_dirs"], "gen_sha256": pv["gen_sha256"],
                **({"rust_generated": pv["rust_generated"]} if "rust_generated" in pv else {}),
                "gen_py_sha256": prov["gen_py_sha256"], "vectors_sha256": r["vectors_sha256"],
                **({"rebuilt_at": bj["bench_commit"]} if bj["bench_commit"] != r["bench_commit"] else {}),
                "far_bytes": r["far_bytes"], "layout": r["layout"],
                "fixed_sha256": r["fixed_sha256"], "boot_image_sha256": r["boot_image_sha256"],
                "sizes": (sizes.get("configurations") or sizes["sizes"]).get(key), "option_registers": json.load(open(opts)) if os.path.exists(opts) else None,
                "verdicts": {k: res["configuration"][k] for k, _ in SETS} | {"readcheck": res["configuration"]["readcheck"],
                                                                            "guard_broken": res["configuration"]["guard_broken"],
                                                                            "guard_first": res["configuration"]["guard_first"]},
                "msgs": res["msgs"], "supported": res["supported"], "runs": res["runs"], "images": []})
            rec["images"].append({
                "place": r["place"], "pass": r["pass"], "image_base": r["image_base"], "fw_sha256": r["fw_sha256"],
                "image_sha256": r["image_sha256"], "bundle": r["bundle"], "bundle_sha256": r["bundle_sha256"],
                "run_number": r["run_number"], "time": r["time"], "clock_hz": r["clock_hz"],
                "overhead_subtracted": r["read_overhead"],
                "cycles": cycles(res["configuration"], r["read_overhead"]),
                "reference_cycles": cycles(res["reference"], r["read_overhead"]),
                "stack": {k: v for k, v in res["configuration"]["stack"].items() if v},
                "reference_stack": {k: v for k, v in res["reference"]["stack"].items() if v},
                "enc_len": {k: v for k, v in res["configuration"]["enc_len"].items() if v}})
    board = sizes["board"]
    flagged = 0
    if not smoke:
        p, flagged = agree(recs, board)
        bad += p
    for key, rec in recs.items():
        rec["images"].sort(key=lambda i: (i["place"], i["pass"]))
        d = os.path.join(out, "held", board) if key in held else os.path.join(out, board)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f"{key}.json"), "w") as fh:
            json.dump(rec, fh, indent=1)
    print(f"{len(recs)} records {'of a smoke' if smoke else 'of the series'} from {nruns} runs, {bad} runs with a problem"
          + (f", {flagged} keys outside, flagged" if flagged else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
