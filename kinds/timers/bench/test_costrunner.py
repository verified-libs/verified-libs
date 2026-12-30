#!/usr/bin/env python3
"""A test of run-cost.py without a board, as test_runner.py for the concurrency runner: a stand-in for probe-rs
(written into a temporary directory and put first on PATH) answers the runner's calls as a board would. verify says
whether the bundle is on the board, download counts a write, write keeps the words written, and read gives a result
block (costdecode.encode) for the image and run number of the last selection, in the mode the run number asks for.
Cases:
  - "smoke": --smoke, one placement of each configuration in the bundle: one run file each, mode "smoke", N = 1
    only, the run number's low byte the smoke's, nothing written;
  - "series": the same placement without --smoke: mode "series", N = 1, 10 and 100;
  - "late": the image is not done at the first look: the run is repeated with a quarter more wait, one file;
  - "errors": the baseline had a call not as the contract says: NO RUN FILE, exit 1;
  - "mode": the image answers a smoke request with the series' header: NO RUN FILE, exit 1;
  - "absent": the bundle is not on the board and there is no --flash: STOPPED, exit 2, nothing written;
  - "flash": the bundle is not on the board, --flash: one write, counted in run.log, then the runs;
  - "maxwait": the image is not done at the first look and --max-wait is below the next wait: no second start,
    NO RUN FILE, exit 1;
  - "off16": a version 2 block, 16 calls per case with the cache off and 256 on: the run file says both, and no "runs".
Needs the built bundles of BOARD (bash bench/costbuild.sh table BOARD).
Usage: python3 -I bench/test_costrunner.py [BOARD [BUNDLE]]      exit 0: as expected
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
BUNDLE = sys.argv[2] if len(sys.argv) > 2 else None

FAKE = r'''#!/usr/bin/env python3
import importlib.util, json, os, sys
spec = importlib.util.spec_from_file_location("cd", os.path.join(os.environ["VL_TEST_HERE"], "costdecode.py"))
cd = importlib.util.module_from_spec(spec); spec.loader.exec_module(cd)
st_path = os.environ["VL_TEST_STATE"]
st = json.load(open(st_path)) if os.path.exists(st_path) else {"mem": {}, "calls": [], "looks": 0}
a = sys.argv[1:]
st["calls"].append(" ".join(a))
mode = os.environ.get("VL_TEST_MODE", "smoke")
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
if op == "verify":
    if mode in ("absent", "flash") and not st.get("download"):
        print("Verification failed: the flash differs"); save(); sys.exit(1)
    print("Verification successful"); save(); sys.exit(0)
if op == "download":
    st["download"] = st.get("download", 0) + 1
    print("Finished in 1.0s"); save(); sys.exit(0)
if op == "reset":
    st["looks"] = 0
    save(); sys.exit(0)
if op == "write":
    addr = int(rest[1], 16)
    for k, w in enumerate(rest[2:]):
        st["mem"][str(addr + 4 * k)] = int(w, 16)
    save(); sys.exit(0)
if op == "read":
    addr, n = int(rest[1], 16), int(rest[2])
    sel, res_addr = int(os.environ["VL_TEST_SEL"], 16), int(os.environ["VL_TEST_RES"], 16)
    if addr == res_addr and n == cd.words():
        base, nonce = st["mem"].get(str(sel + 4), 0), st["mem"].get(str(sel + 12), 0)
        st["looks"] += 1
        st["starts"] = st.get("starts", 0) + 1
        smoke = nonce & 0xFF == cd.SMOKE_MODE and mode != "mode"
        done = 0 if mode in ("late", "maxwait") and st["starts"] == 1 else 1
        w = cd.encode(done=done, image_base=base, nonce=nonce, n_count=1 if smoke else 3, runs=16 if smoke else 256,
                      errors=(2, 0) if mode == "errors" else (0, 0), off_calls=16 if mode == "off16" else None)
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


def main():
    src = os.path.join(KIND, "build/c1", BOARD)
    mans = sorted(glob.glob(os.path.join(src, "bundle*.json")))
    if not mans:
        sys.exit(f"{src}: no bundles (bash bench/costbuild.sh table {BOARD})")
    man_path = os.path.join(src, f"bundle{BUNDLE}.json") if BUNDLE else mans[0]
    man = json.load(open(man_path))
    place = min(im["place"] for im in man["images"])
    want_n = len({im["adapter"] for im in man["images"] if im["place"] == place})
    with tempfile.TemporaryDirectory() as t:
        bin_dir = os.path.join(t, "bin")
        os.makedirs(bin_dir)
        with open(os.path.join(bin_dir, "probe-rs"), "w") as fh:
            fh.write(FAKE)
        os.chmod(os.path.join(bin_dir, "probe-rs"), 0o755)
        built = os.path.join(t, "built")
        os.makedirs(built)
        shutil.copy(man_path, built)
        shutil.copy(os.path.join(src, os.path.basename(man["bundle_elf"])), built)
        with open(os.path.join(built, "build.json"), "w") as fh:
            json.dump({"board": BOARD, "kind": "timers", "bench_commit": "0" * 12, "toolchain_image": "test",
                       "toolchain": {}, "libs_pinned": []}, fh)
        for mode in ("smoke", "series", "late", "errors", "mode", "absent", "flash", "maxwait", "off16"):
            out = os.path.join(t, mode)
            state = os.path.join(t, f"state-{mode}.json")
            env = dict(os.environ, VL_WEAR_DIR=os.path.join(t, "wear"), PATH=bin_dir + os.pathsep + os.environ["PATH"], VL_TEST_HERE=HERE, VL_TEST_STATE=state,
                       VL_TEST_SEL=man["select_addr"], VL_TEST_RES=man["results_addr"], VL_TEST_MODE=mode, VL_BOARD_LOCKED="1")
            extra = ([] if mode in ("series", "late", "maxwait", "off16") else ["--smoke"]) + (["--flash"] if mode == "flash" else []) \
            + (["--max-wait", "0.012"] if mode == "maxwait" else [])
            p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "run-cost.py"), BOARD, out, "--from", built,
                                "--bundle", str(man["bundle"]), "--place", str(place), "--wait", "0.01"] + extra,
                               capture_output=True, text=True, env=env, timeout=300)
            log = open(os.path.join(out, "run.log")).read() if os.path.exists(os.path.join(out, "run.log")) else ""
            st = json.load(open(state)) if os.path.exists(state) else {}
            files = sorted(glob.glob(os.path.join(out, "adapter_*-p*-pass1.json")))
            if mode in ("smoke", "series", "late", "flash", "off16"):
                check(p.returncode == 0, f"{mode}: the runner ends with 0 ({p.returncode}) {p.stderr[-300:]}")
                writes = 1 if mode == "flash" else 0
                check(f"done: {want_n} runs, 0 without a file, {writes} flash writes" in log, f"{mode}: done line ({want_n} runs)")
                check(len(files) == want_n, f"{mode}: one run file per configuration at placement {place} ({len(files)})")
                recs = [json.load(open(f)) for f in files]
                m = "series" if mode in ("series", "late", "off16") else "smoke"
                off, on = 16 if mode == "off16" or m == "smoke" else 256, 16 if m == "smoke" else 256
                check(all(r["calls_per_case"] == {"off": off, "on": on} and r.get("runs") == (on if on == off else None)
                          and all(s["count"] == (on if k.endswith("cache_on") else off) for s_ in r["libs"]
                                  for k, s in s_["results"].items()) for r in recs),
                      f"{mode}: calls per case {off} with the cache off, {on} on" + ("" if on == off else "; no runs"))
                check(all(r["mode"] == m and r["ns"] == ([1] if m == "smoke" else [1, 10, 100]) and r["kind"] == "timers"
                          and r["schema"] == "timers-bench-run/1" and not r.get("invalid") for r in recs),
                      f"{mode}: run files of mode {m}")
                check(all((int(r["run_number"], 16) & 0xFF == 0x53) == (m == "smoke") for r in recs),
                      f"{mode}: the run number's low byte selects the mode")
                check(st.get("download", 0) == writes, f"{mode}: {writes} flash write(s)")
                if mode == "flash":
                    check("FLASH WRITE 1 of this run" in log, "flash: the write logged")
                if mode == "late":
                    check(sum(r["attempt"] == 2 and r["wait_s"] == 0.0125 for r in recs) == 1 and "not finished" in log,
                          "late: the first start repeated with a quarter more wait")
            elif mode == "maxwait":
                check(p.returncode == 1 and "NO RUN FILE" in log and len(files) == want_n - 1
                      and "waits 0.01 to 0.012 s" in log, f"maxwait: the first image gives no file, exit 1 ({p.returncode})")
            elif mode in ("errors", "mode"):
                check(p.returncode == 1 and "NO RUN FILE" in log and not files, f"{mode}: no run file, exit 1 ({p.returncode})")
                check(not st.get("download"), f"{mode}: nothing written")
            else:
                check(p.returncode == 2 and "STOPPED" in log and not files and not st.get("download"),
                      f"absent: STOPPED, exit 2, nothing written ({p.returncode})")

    print(f"{len(fails)} failed" if fails else "all as expected")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
