#!/usr/bin/env python3
"""A test of costrecords.py without a board: run files are made by run-cost.py against test_costrunner.py's
stand-in for probe-rs (bundle 256 of the board: four configurations, three at all eight placements, one at five),
with an options.json as read-options.py writes it and a sizes record of the same build. Cases:
  - series, two passes: the three whole configurations give records, the one at five placements is left out
    (exit 1, named); each record's sizes are the sizes record's, its option registers are kept;
  - one pass only: every configuration left out (a series has passes 1 and 2);
  - an image whose sha256 is not the sizes record's: left out;
  - smoke (--smoke, placement 0, one pass): four records of mode "smoke"; the same run files are refused as a
    series, and the series' run files are refused as a smoke;
  - a sizes record of a commit with uncommitted changes is refused; one of a sizes-only configuration says why.
Usage: python3 -I bench/test_costrecords.py [BOARD]      exit 0: as expected
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
BOARD = sys.argv[1] if len(sys.argv) > 1 else "stm32g474"
sys.path.insert(0, HERE)
import test_costrunner as tcr   # noqa: E402  (FAKE; running it would run its cases: only FAKE is used)

fails = []


def check(cond, what):
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        fails.append(what)


def recs(args, env=None):
    p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "costrecords.py")] + args, capture_output=True,
                       text=True, env=env)
    return p.returncode, p.stdout + p.stderr


src = os.path.join(KIND, "build/c1", BOARD)
man_path = os.path.join(src, "bundle256.json")
man = json.load(open(man_path))
with tempfile.TemporaryDirectory() as t:
    bin_dir = os.path.join(t, "bin")
    os.makedirs(bin_dir)
    with open(os.path.join(bin_dir, "probe-rs"), "w") as fh:
        fh.write(tcr.FAKE)
    os.chmod(os.path.join(bin_dir, "probe-rs"), 0o755)
    built = os.path.join(t, "built")
    os.makedirs(built)
    shutil.copy(man_path, built)
    shutil.copy(os.path.join(src, os.path.basename(man["bundle_elf"])), built)
    commit = "0123456789ab"
    bj = {"board": BOARD, "kind": "timers", "bench_commit": commit, "toolchain_image": "test", "toolchain": {},
          "libs_pinned": ["x 1"]}
    json.dump(bj, open(os.path.join(built, "build.json"), "w"))
    # the sizes record of "this build": the tree's build with the test's commit
    b2 = os.path.join(t, "build-c1")
    os.makedirs(b2)
    shutil.copy(os.path.join(src, "sizes-c1.json"), b2)
    json.dump(bj, open(os.path.join(b2, "build.json"), "w"))
    rc, out = recs(["sizes", "--out", os.path.join(t, "sizes"), b2])
    check(rc == 0 and os.path.exists(os.path.join(t, "sizes", BOARD + ".json")), f"sizes: a record ({rc}) {out[-200:]}")
    srec = json.load(open(os.path.join(t, "sizes", BOARD + ".json")))
    check(srec["schema"] == "timers-sizes/1" and "reference" in srec and srec["rows"]["adapter_ref_primask"]["on_boards"] is False
          and srec["rows"]["adapter_ref_primask"].get("why_not_on_boards"), "sizes: the reference, and the sizes-only row says why")
    json.dump(dict(bj, bench_commit=commit + "+dirty"), open(os.path.join(b2, "build.json"), "w"))
    rc, out = recs(["sizes", "--check", b2])
    check(rc == 1 and "cannot be rebuilt" in out, "sizes: a dirty commit refused")

    def runs(name, extra, mode="smoke"):
        out = os.path.join(t, name)
        env = dict(os.environ, PATH=bin_dir + os.pathsep + os.environ["PATH"], VL_TEST_HERE=HERE,
                   VL_TEST_STATE=os.path.join(t, f"state-{name}.json"), VL_TEST_SEL=man["select_addr"],
                   VL_TEST_RES=man["results_addr"], VL_TEST_MODE=mode, VL_BOARD_LOCKED="1")
        p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "run-cost.py"), BOARD, out, "--from", built,
                            "--wait", "0.01"] + extra, capture_output=True, text=True, env=env, timeout=600)
        json.dump({"schema": "board-options/1", "board": BOARD, "time": "2026-11-29T00:00:00Z",
                   "regions": [{"name": "OPTR", "words": ["0xffeff8aa"]}]}, open(os.path.join(out, "options.json"), "w"))
        return out, p.returncode

    series, rc1 = runs("series", ["--passes", "2"])
    one, rc2 = runs("onepass", [])
    smoke, rc3 = runs("smoke", ["--smoke", "--place", "0"])
    check(rc1 == rc2 == rc3 == 0, f"run files made ({rc1} {rc2} {rc3})")
    S = ["--sizes", os.path.join(t, "sizes")]
    rc, out = recs(["--check"] + S + [series])
    whole = sorted({im["adapter"] for im in man["images"] if sum(i["adapter"] == im["adapter"] for i in man["images"]) == 8})
    part = sorted({im["adapter"] for im in man["images"]} - set(whole))
    check(rc == 1 and f"{len(whole)} records (not written: --check), {len(part)} configurations left out" in out
          and all(f"{a}: left out: placements" in out for a in part), f"series: {len(whole)} records, {part} left out")
    rc, out = recs(S + ["--out", os.path.join(t, "rec")] + [series])
    files = sorted(glob.glob(os.path.join(t, "rec", BOARD, "adapter_*.json")))
    rs = [json.load(open(f)) for f in files]
    check(len(rs) == len(whole) and all(r["mode"] == "series" and r["passes"] == 2 and len(r["images"]) == 8
                                         and r["sizes"]["flash_bytes"] == srec["rows"][r["adapter"]]["flash_bytes"]
                                         and r["calls_per_case"] == {"off": 256, "on": 256} and r["runs"] == 256
                                         and r["option_registers"][0]["board"] == BOARD for r in rs),
          "series: the records hold 8 images, 2 passes, the calls per case, the sizes and the option registers")
    off16, rc4 = runs("off16", ["--passes", "2"], "off16")
    rc, out = recs(S + ["--out", os.path.join(t, "rec16")] + [off16])
    rs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(t, "rec16", BOARD, "adapter_*.json")))]
    check(rc4 == 0 and len(rs) == len(whole) and all(r["calls_per_case"] == {"off": 16, "on": 256} and "runs" not in r for r in rs),
          "16 calls per case with the cache off: the records say both numbers, and no runs")
    rc, out = recs(["--check"] + S + [one])
    check(rc == 1 and "0 records" in out and "passes [1]" in out, "one pass: left out")
    rc, out = recs(["--check", "--smoke"] + S + [smoke])
    n_smoke = len({im["adapter"] for im in man["images"] if im["place"] == 0})
    check(rc == 0 and f"{n_smoke} records (not written: --check) of a smoke, 0 configurations left out, 0 other problems" in out,
          f"smoke: {n_smoke} records")
    rc, out = recs(["--check"] + S + [smoke])
    check(rc == 1 and "a run of mode smoke, not series" in out, "smoke run files refused as a series")
    rc, out = recs(["--check", "--smoke"] + S + [series])
    check(rc == 1 and "a run of mode series, not smoke" in out, "series run files refused as a smoke")
    bad = json.load(open(os.path.join(t, "sizes", BOARD + ".json")))
    bad["rows"][whole[0]]["images"][0]["image_sha256"] = "0" * 64
    os.makedirs(os.path.join(t, "badsizes"))
    json.dump(bad, open(os.path.join(t, "badsizes", BOARD + ".json"), "w"))
    rc, out = recs(["--check", "--sizes", os.path.join(t, "badsizes"), series])
    check(rc == 1 and f"{whole[0]}: left out: placement" in out and "not the one of the sizes record" in out,
          "an image not of the sizes record: left out")

print(f"{len(fails)} failed" if fails else "all as expected")
sys.exit(1 if fails else 0)
