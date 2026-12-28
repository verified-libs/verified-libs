#!/usr/bin/env python3
"""A test of run-pb.py and pbrecords.py without a board, as kinds/timers/bench/test_costrunner.py: a stand-in for
probe-rs (written into a temporary directory and put first on PATH) answers the runner's calls as a board would.
verify says whether the bundle is on the board, download counts a write, write keeps the words written, and read
gives a result block for the image and run number of the last selection. The blocks are real ones: the host run of the
board harness (bench/hostrun.py: OUT_DIR/<adapter>.words, the series, and <adapter>-smoke.words), each patched to the
image and the run number asked for (a control has no host run: nanopb's block stands in); a control gets the catch its fault gives on a board (control 1: the read check 2;
control 2: a guard broken in the capacity set).
Runner cases:
  - "smoke": --smoke: one run file per image, mode "smoke", the run number's low byte 0x53, nothing written;
  - "series": every image of the bundles, mode "series";
  - "late": an image not done at the first look: repeated with twice the wait, one file;
  - "errors": the reference had a timed call with a wrong result: NO RUN FILE, exit 1, the file kept as invalid-*;
  - "mode": the image answers a smoke request with the series' header: NO RUN FILE, exit 1;
  - "absent": the bundle is not on the board and there is no --flash: STOPPED, exit 2, nothing written;
  - "flash": the bundle is not on the board, --flash: one write per bundle, compared after, counted in run.log;
  - "badwrite": --flash, but the flash is not the bundle after the write: STOPPED, exit 2.
Records cases (pbrecords.py on the "series" runs, and on the "smoke" runs with --smoke): every run as expected, one
record per configuration, the two passes in agreement; smoke runs refused as the series'; then one fault
each in a copy, every one a problem: a valid case's bit flipped (nanopb), a guard broken (a library), control 1 not
caught (read check 0), control 2 not caught (no guard broken), a cycle count short, pass 2's mean 10 cycles off pass 1's.
Needs the built bundles of BOARD (bash bench/pbbuild.sh table BOARD) and a host run's output.
Usage: python3 -I bench/test_pbrunner.py HOSTRUN_DIR [BOARD [BUNDLE,BUNDLE...]]      exit 0: as expected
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
sys.path.insert(0, HERE)
import pbdecode as pd   # noqa: E402

HOSTRUN = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
BOARD = sys.argv[2] if len(sys.argv) > 2 else "stm32g474"
BUNDLES = sys.argv[3] if len(sys.argv) > 3 else "304,309,310"

FAKE = r'''#!/usr/bin/env python3
import json, os, sys
sys.path.insert(0, os.environ["VL_TEST_HERE"])
import pbdecode as pd
st_path = os.environ["VL_TEST_STATE"]
st = json.load(open(st_path)) if os.path.exists(st_path) else {"mem": {}, "calls": [], "starts": 0}
a = sys.argv[1:]
st["calls"].append(" ".join(a))
mode = os.environ.get("VL_TEST_MODE", "smoke")
images = json.load(open(os.environ["VL_TEST_IMAGES"]))   # bundle ELF name -> {base -> adapter}
def save():
    json.dump(st, open(st_path, "w"))
if a == ["--version"]:
    print("probe-rs 0.32.0 (test stand-in)"); save(); sys.exit(0)
op, rest, i = a[0], [], 1
while i < len(a):
    if a[i] in ("--chip", "--probe", "--binary-format"):
        i += 2
    elif a[i].startswith("--"):
        i += 1
    else:
        rest.append(a[i]); i += 1
if op == "verify":   # the bundles share addresses: the board holds the one compared last (the runner's order)
    elf = os.path.basename(rest[0])
    if mode in ("absent", "flash") and elf not in st.get("written", []) or mode == "badwrite":
        print("Verification failed: the flash differs"); save(); sys.exit(1)
    st["on_board"] = elf
    print("Verification successful"); save(); sys.exit(0)
if op == "download":
    st["download"] = st.get("download", 0) + 1
    st.setdefault("written", []).append(os.path.basename(rest[0]))
    st["on_board"] = os.path.basename(rest[0])
    print("Finished in 1.0s"); save(); sys.exit(0)
if op == "reset":
    save(); sys.exit(0)
if op == "write":
    addr = int(rest[1], 16)
    for k, w in enumerate(rest[2:]):
        st["mem"][str(addr + 4 * k)] = int(w, 16)
    save(); sys.exit(0)
if op == "read":
    addr, n = int(rest[1], 16), int(rest[2])
    sel, res_addr = int(os.environ["VL_TEST_SEL"], 16), int(os.environ["VL_TEST_RES"], 16)
    if addr == res_addr and n == pd.WORDS:
        base, nonce = st["mem"].get(str(sel + 4), 0), st["mem"].get(str(sel + 12), 0)
        st["starts"] += 1
        adapter = images[st["on_board"]][f"{base:#010x}"]
        smoke = nonce & 0xFF == pd.SMOKE_MODE and mode != "mode"
        sfx = "-smoke.words" if smoke else ".words"
        src = adapter if os.path.exists(os.path.join(os.environ["VL_TEST_HOSTRUN"], adapter + sfx)) else "pb_nanopb"
        w = [int(x, 16) for x in open(os.path.join(os.environ["VL_TEST_HOSTRUN"], src + sfx)).read().split()]
        f = {"done": 0 if mode == "late" and st["starts"] == 1 else 1, "image_base": base, "nonce": nonce}
        if mode == "errors":
            f["ref_timed_err"] = (0, 3)
        if adapter == "pb_ctl1":
            f["readcheck"] = 2
        if adapter == "pb_ctl2":
            f.update(guard_broken=1, guard_first=5 << 16 | 1 << 8 | 6)
        w = pd.patch(w, **f)
    else:
        w = [0] * n
    for i in range(0, n, 4):
        print(f"{addr + 4 * i:08x}: " + " ".join(f"{x:08x}" for x in w[i:i + 4]))
    save(); sys.exit(0)
print("unknown call", a, file=sys.stderr); save(); sys.exit(1)
'''

fails = []


def check(cond, what):
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        fails.append(what)


def records(t, rundir, name, edit=None, smoke=False):
    """pbrecords.py on a copy of rundir with edit(path of a run file -> None) applied to the files it picks."""
    d = os.path.join(t, "rec-" + name)
    shutil.copytree(rundir, d)
    if edit:
        edit(d)
    if not os.path.exists(sizes := os.path.join(KIND, "build/p1", BOARD, "sizes-p1.json")):
        sys.exit(f"{sizes}: none (bash bench/pbbuild.sh table {BOARD})")
    sizes = os.path.join(KIND, "build/p1", BOARD, "sizes-p1.json")   # the table build's, as smoke-pb.sh reads it
    p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "pbrecords.py")] + (["--smoke"] if smoke else []) + ["--sizes",
                        sizes, "--expected",
                        os.path.join(HOSTRUN, "expected-sets.json"), "--out", os.path.join(d, "out"), d],
                       capture_output=True, text=True, timeout=300)
    return p


def edit_one(pattern, fn):
    def e(d):
        f = sorted(glob.glob(os.path.join(d, pattern)))[0]
        r = json.load(open(f))
        fn(r["result"])
        json.dump(r, open(f, "w"))
    return e


def main():
    src = os.path.join(KIND, "build/p1", BOARD)
    bundles = [int(b) for b in BUNDLES.split(",")]
    mans = [json.load(open(os.path.join(src, f"bundle{b}.json"))) for b in bundles]
    nimg = sum(len(m["images"]) for m in mans)
    adapters = {im["adapter"] for m in mans for im in m["images"]}
    with tempfile.TemporaryDirectory(dir=os.path.expanduser("~/vl-scratch")) as t:
        bin_dir = os.path.join(t, "bin")
        os.makedirs(bin_dir)
        with open(os.path.join(bin_dir, "probe-rs"), "w") as fh:
            fh.write(FAKE)
        os.chmod(os.path.join(bin_dir, "probe-rs"), 0o755)
        with open(os.path.join(t, "images.json"), "w") as fh:
            json.dump({os.path.basename(m["bundle_elf"]): {f"{int(im['base'], 16):#010x}": im["adapter"] for im in m["images"]}
                       for m in mans}, fh)
        for mode in ("smoke", "series", "late", "errors", "mode", "absent", "flash", "badwrite"):
            out = os.path.join(t, mode)
            state = os.path.join(t, f"state-{mode}.json")
            env = dict(os.environ, VL_WEAR_DIR=os.path.join(t, "wear"), PATH=bin_dir + os.pathsep + os.environ["PATH"], VL_TEST_HERE=HERE, VL_TEST_STATE=state,
                       VL_TEST_SEL=mans[0]["select_addr"], VL_TEST_RES=mans[0]["results_addr"], VL_TEST_MODE=mode,
                       VL_TEST_HOSTRUN=HOSTRUN, VL_TEST_IMAGES=os.path.join(t, "images.json"), VL_BOARD_LOCKED="1")
            extra = (["--smoke"] if mode in ("smoke", "errors", "mode", "absent") else []) + \
                (["--flash"] if mode in ("flash", "badwrite") else []) + (["--passes", "2"] if mode == "series" else [])
            p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "run-pb.py"), BOARD, out, "--from", src,
                                "--bundle", BUNDLES, "--wait", "0.01"] + extra,
                               capture_output=True, text=True, env=env, timeout=600)
            log = open(os.path.join(out, "run.log")).read() if os.path.exists(os.path.join(out, "run.log")) else ""
            st = json.load(open(state)) if os.path.exists(state) else {}
            files = sorted(glob.glob(os.path.join(out, "pb_*-p*-pass1.json")))
            if mode in ("smoke", "series", "late", "flash"):
                check(p.returncode == 0, f"{mode}: the runner ends with 0 ({p.returncode}) {p.stderr[-300:]}")
                writes = len(bundles) if mode == "flash" else 0
                nruns = 2 * nimg if mode == "series" else nimg
                check(f"done: {nruns} runs, 0 without a file, {writes} flash writes" in log, f"{mode}: done line ({nruns} runs)")
                if mode == "series":
                    check(len(glob.glob(os.path.join(out, "pb_*-p*-pass2.json"))) == nimg, "series: a second pass of each image")
                check(len(files) == nimg, f"{mode}: one run file per image ({len(files)})")
                recs = [json.load(open(f)) for f in files]
                m = "series" if mode in ("series", "late", "flash") else "smoke"
                check(all(r["mode"] == m and r["kind"] == "protobuf" and r["schema"] == "protobuf-bench-run/1"
                          and not r.get("invalid") for r in recs), f"{mode}: run files of mode {m}")
                check(all((int(r["run_number"], 16) & 0xFF == 0x53) == (m == "smoke") for r in recs),
                      f"{mode}: the run number's low byte selects the mode")
                check(st.get("download", 0) == writes, f"{mode}: {writes} flash write(s)")
                if mode == "flash":
                    check(log.count("compared after: the bundle") == len(bundles), "flash: each write compared after")
                if mode == "late":
                    check(sum(r["attempt"] == 2 and r["wait_s"] == 0.02 for r in recs) == 1 and "not finished" in log,
                          "late: the first start repeated with twice the wait")
            elif mode in ("errors", "mode"):
                check(p.returncode == 1 and "NO RUN FILE" in log and not files, f"{mode}: no run file, exit 1 ({p.returncode})")
                check(not st.get("download"), f"{mode}: nothing written")
                if mode == "errors":
                    check(len(glob.glob(os.path.join(out, "invalid-pb_*.json"))) == nimg, "errors: the invalid runs kept apart")
            else:
                check(p.returncode == 2 and "STOPPED" in log and not files, f"{mode}: STOPPED, exit 2 ({p.returncode})")
                check(st.get("download", 0) == (1 if mode == "badwrite" else 0), f"{mode}: writes as expected")

        series = os.path.join(t, "series")
        p = records(t, series, "all")
        check(p.returncode == 0 and f"{len(adapters)} records of the series from {2 * nimg} runs, 0 runs with a problem" in p.stdout
              and "pass agreement:" in p.stdout and ", 0 problems," in p.stdout,
              f"records: every run as expected ({p.stdout.strip()[-300:]})")
        check(len(glob.glob(os.path.join(t, "rec-all", "out", BOARD, "pb_*.json"))
                  + glob.glob(os.path.join(t, "rec-all", "out", "held", BOARD, "pb_*.json"))) == len(adapters),
              "records: one record per configuration (a held one's under held/)")
        p = records(t, os.path.join(t, "smoke"), "smoke", smoke=True)
        check(p.returncode == 0 and f"{len(adapters)} records of a smoke from {nimg} runs, 0 runs with a problem" in p.stdout,
              f"records: the smoke's runs as expected ({p.stdout.strip()[-300:]})")
        p = records(t, os.path.join(t, "smoke"), "smoke-as-series")
        check(p.returncode == 1 and "mode smoke" in p.stdout, "records: smoke runs refused as the series'")

        def flip(res):
            res["configuration"]["valid_dec"] = sorted(set(res["configuration"]["valid_dec"]) ^ {0})

        def guard(res):
            res["configuration"]["guard_broken"], res["configuration"]["guard_first"] = 1, 3 << 16 | 1 << 8 | 2

        def ctl1(res):
            res["configuration"]["readcheck"] = 0

        def ctl2(res):
            res["configuration"]["guard_broken"], res["configuration"]["guard_first"] = 0, 0

        def short(res):
            res["configuration"]["cycles"]["on/reading/decode"]["count"] -= 1

        def slower(res):   # pass 2 only: its mean 10 cycles above pass 1's (the host run's blocks count 1 per call)
            s = res["configuration"]["cycles"]["off/config/encode"]
            s["sum"] += 10 * s["count"]
        cases = [("a valid case's bit flipped", "pb_nanopb-p0-pass1.json", flip, "valid_dec: bits"),
                 ("a guard broken", "pb_nanopb-p4-pass1.json", guard, "guards broken"),
                 ("control 1 not caught", "pb_ctl1-p0-pass1.json", ctl1, "control 1 not caught"),
                 ("control 2 not caught", "pb_ctl2-p0-pass1.json", ctl2, "control 2 not caught"),
                 ("a cycle count short", "pb_nanopb-p8-pass1.json", short, "calls, not"),
                 ("the passes disagree", "pb_nanopb-p12-pass2.json", slower, "beyond 1 %")]
        for name, pat, fn, want in cases:
            if not glob.glob(os.path.join(series, pat)):
                check(False, f"records: {name}: no {pat} in the bundles {BUNDLES}")
                continue
            p = records(t, series, name.replace(" ", "-"), edit_one(pat, fn))
            check(p.returncode == 1 and want in p.stdout and ("1 runs with a problem" in p.stdout or "1 problems" in p.stdout),
                  f"records: {name}: a problem ({p.stdout.strip()[-200:]})")

    # the pass agreement's verdicts by board and cache state (pbrecords.agree on made-up images, no run file): on the
    # Pico 2 with the cache on a mean outside is judged by its fastest call, and if that is outside too the key is
    # flagged in the record, not a problem; on another board, or with the cache off, a mean outside is a problem
    import contextlib
    import io
    import pbrecords as pr

    def two(key, means, fastest):
        ims = [{"place": 0, "pass": i + 1, "cycles": {key: {"mean": means[i], "min": fastest[i]}}, "reference_cycles": {},
                "stack": {}, "reference_stack": {}, "enc_len": {}} for i in range(2)]
        return {"pb_x": {"images": ims}}
    for name, board, key, means, fastest, want in (
            ("Pico 2, cache on, fastest calls agree", "rp2350", "on/m/decode", (100, 103), (90, 90), (0, 0, [])),
            ("Pico 2, cache on, fastest calls outside too", "rp2350", "on/m/decode", (100, 103), (90, 95), (0, 1, [0])),
            ("Pico 2, cache off", "rp2350", "off/m/decode", (100, 103), (90, 90), (1, 0, [])),
            ("G474, cache on", "stm32g474", "on/m/decode", (100, 103), (90, 95), (1, 0, []))):
        recs = two(key, means, fastest)
        with contextlib.redirect_stdout(io.StringIO()):
            got = pr.agree(recs, board)
        out = [o["place"] for o in recs["pb_x"]["pass_agreement"]["outside"]]
        check((*got, out) == want, f"pass agreement: {name}: problems, flagged, outside {(*got, out)}, not {want}")

    print(f"{len(fails)} failed" if fails else "all as expected")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
