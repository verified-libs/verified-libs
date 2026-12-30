#!/usr/bin/env python3
"""A test of run-timers.py without a board, as kinds/pools-isr/test_runner.py: a stand-in for probe-rs (written
into a temporary directory and put first on PATH) answers the runner's calls as a board would. verify says the
boot stub and the bundle are on the board, write keeps the words written (a write of DHCSR with C_HALT clear
resumes the core), reset sets DEMCR's VC_HARDERR as a probe's attach may, and read gives a result block
(decode.py's layout) for the image and run number of the last selection. Cases:
  - "done": a run that finishes: one run file, DEMCR's fault vector-catch bits cleared after the start;
  - "vcatch": the core is found halted by a vector catch (DHCSR.S_HALT, DFSR.VCATCH) at its first look and
    finishes only once resumed: the runner clears DEMCR and DFSR.VCATCH, resumes it, logs it once, counts it in
    the run file (vector_catches_resumed), and the run is judged as usual;
  - "n1": the Pico 2's series mode (--n1): the image's N = 1 sweep, run files of mode "n1";
  - "vcatch-nodfsr": the same with DFSR read 0 (a probe clears it at its attach, as seen on the G474): the halt
    is the catch's by the core's exception number (xPSR read through DCRSR/DCRDR: IPSR 3, HardFault).
No flash is written (no --flash). Needs the built bundle of BOARD (bash bench/onebuild.sh BOARD).
Usage: python3 -I bench/test_runner.py [BOARD]      exit 0: as expected
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
BOARD = sys.argv[1] if len(sys.argv) > 1 else "stm32g474"

FAKE = r'''#!/usr/bin/env python3
import importlib.util, json, os, sys
spec = importlib.util.spec_from_file_location("td", os.path.join(os.environ["VL_TEST_HERE"], "decode.py"))
td = importlib.util.module_from_spec(spec); spec.loader.exec_module(td)
st_path = os.environ["VL_TEST_STATE"]
st = json.load(open(st_path)) if os.path.exists(st_path) else {"mem": {}, "calls": [], "halted": False, "looks": 0}
a = sys.argv[1:]
st["calls"].append(" ".join(a))
def save():
    json.dump(st, open(st_path, "w"))
if a == ["--version"]:
    print("probe-rs 0.32.0 (test stand-in)"); save(); sys.exit(0)
op, rest, i = a[0], [], 1
while i < len(a):
    if a[i] in ("--chip", "--probe"):
        i += 2
    elif a[i].startswith("--"):
        i += 1
    else:
        rest.append(a[i]); i += 1
DHCSR, DFSR, DEMCR, DCRSR, DCRDR = 0xE000EDF0, 0xE000ED30, 0xE000EDFC, 0xE000EDF4, 0xE000EDF8
if op == "verify":
    if os.environ.get("VL_TEST_MODE", "").startswith("boot") and rest[-1].endswith("boot.elf") and not st.get("boot_written"):
        print("Verification failed: the stub is not on the board"); save(); sys.exit(1)
    print("Verification successful"); save(); sys.exit(0)
if op == "download":
    st["download"] = st.get("download", 0) + 1
    if rest[-1].endswith("boot.elf"):
        st["boot_written"] = True
    save(); sys.exit(0)
if op == "reset" or (op == "write" and int(rest[1], 16) == 0xE000ED0C):
    st["looks"], st["halted"], st["resumed"] = 0, False, False
    st["mem"][str(DEMCR)] = 0x01000400          # TRCENA and VC_HARDERR, as an attach may leave them
if op in ("reset",):
    save(); sys.exit(0)
if op == "write":
    addr = int(rest[1], 16)
    for k, w in enumerate(rest[2:]):
        v = int(w, 16)
        if addr + 4 * k == DHCSR and v >> 16 == 0xA05F and not v & 2:   # C_HALT clear: the core runs
            st["halted"], st["resumed"] = False, True
        elif addr + 4 * k == DFSR:
            st["mem"][str(DFSR)] = st["mem"].get(str(DFSR), 0) & ~v      # write 1 to clear
        else:
            st["mem"][str(addr + 4 * k)] = v
    save(); sys.exit(0)
if op == "read":
    addr, n = int(rest[1], 16), int(rest[2])
    sel, res_addr = int(os.environ["VL_TEST_SEL"], 16), int(os.environ["VL_TEST_RES"], 16)
    mode = os.environ.get("VL_TEST_MODE", "done")
    if addr == DHCSR:
        w = [((1 << 17) | (1 << 16)) if st["halted"] else 0]
    elif addr == DCRDR:
        w = [0x01000003 if st["halted"] and st["mem"].get(str(DCRSR)) == 16 else 0]   # xPSR: Thumb, IPSR 3
    elif addr == DFSR:
        w = [st["mem"].get(str(DFSR), 0)]
    elif addr == DEMCR:
        w = [st["mem"].get(str(DEMCR), 0)]
    elif addr == res_addr:
        base, nonce = st["mem"].get(str(sel + 4), 0), st["mem"].get(str(sel + 12), 0)
        imgs = json.load(open(os.environ["VL_TEST_MAN"]))["images"]
        im = next(x for x in imgs if int(x["base"], 16) == base)
        head, per = td.head_words()
        if n == head + 4 * per:
            st["looks"] += 1
            if mode.startswith("vcatch") and st["looks"] == 1 and not st.get("resumed"):
                st["halted"] = True                       # a fault in a trial, caught by the debugger
                # vcatch: DFSR says so; vcatch-nodfsr: the probe cleared DFSR at its attach (as on the G474)
                st["mem"][str(DFSR)] = (1 << 3) if mode == "vcatch" else 0
        done = 1 if (mode in ("done", "n1", "boot") or st.get("resumed")) and not st["halted"] else 0
        texts, sr, rs = td.layout()
        w = []
        for name, k, t in rs:
            if t == "struct scen_res":
                for blk in range(k):
                    for fn, fk, _ in sr:
                        if fn == "faults":
                            v = [0] * fk
                            if (im["s1_class"] == 2 and blk % 2 == 0) or (im["s2_class"] == 2 and blk % 2 == 1):
                                v[1] = 3                  # a control: caught
                            w += v
                        else:
                            w.append({"trials": 100, "inside": 60, "before": 20, "after": 20, "lat_min": 14,
                                      "lat_max": 30, "lat_n": 60}.get(fn, 0))
            elif k == 1:
                w.append({"magic": td.MAGIC, "version": 1, "done": done, "clock_hz": 170000000, "board_id": 3,
                          "image_base": base, "nonce": nonce, "s1_class": im["s1_class"], "s2_class": im["s2_class"],
                          "width": 32, "n_max": 1}.get(name, 0))
            elif name == "cov":
                w += [0x5] + [0] * (k - 1)
            else:
                w += {"cal_lat_min": [12, 12], "cal_lat_n": [50, 50]}.get(name, [0] * k)
        w = w[:n]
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


# what was swept (decode.py swept), and a control whose places are thinned with the cache off: caught in each cache state
import importlib.util   # noqa: E402
_s = importlib.util.spec_from_file_location("timers_decode_t", os.path.join(HERE, "decode.py"))
dec = importlib.util.module_from_spec(_s)
_s.loader.exec_module(dec)
ALL = {"n": [1, 10, 100], "step": 1}
check(dec.swept(1, 100) == {"off": ALL, "on": ALL}, "swept: version 1, the same with the cache off and on")
check(dec.swept(2 | 11 << 16, 100) == {"off": {"n": [1], "step": 11}, "on": ALL}, "swept: version 2, step 11 with the cache off")
for bad in (0, 2, 3 | 11 << 16):
    try:
        dec.swept(bad, 100)
        check(False, f"swept: version {bad:#x} refused")
    except ValueError:
        check(True, f"swept: version {bad:#x} refused")
for ver, off, on, want in ((1, 0, 3, "caught"), (2 | 11 << 16, 0, 3, "NOT CAUGHT"), (2 | 11 << 16, 3, 0, "NOT CAUGHT"),
                           (2 | 11 << 16, 3, 3, "caught")):
    r = {"class": {"S1": "control"}, "done": 1, "swept": dec.swept(ver, 100),
         "r": [{"scenario": "S1", "cache": c, "trials": 9, "inside": 5, "faults": {"x": k} if k else {}} for c, k in (("off", off), ("on", on))]}
    got = dec.judge_one(r, "S1")
    check(got == want, f"a control, version {ver:#x}, {off} faults with the cache off, {on} on: {got}")

src = os.path.join(KIND, "build/b400", BOARD)
man_path = os.path.join(src, "bundle400.json")
man = json.load(open(man_path))
with tempfile.TemporaryDirectory() as t:
    bin_dir = os.path.join(t, "bin")
    os.makedirs(bin_dir)
    with open(os.path.join(bin_dir, "probe-rs"), "w") as fh:
        fh.write(FAKE)
    os.chmod(os.path.join(bin_dir, "probe-rs"), 0o755)
    built = os.path.join(t, "built")
    shutil.copytree(src, built)
    with open(os.path.join(built, "build.json"), "w") as fh:
        json.dump({"board": BOARD, "kind": "timers-isr", "bench_commit": "0" * 12, "toolchain_image": "test",
                   "toolchain": {}, "libs_pinned": []}, fh)
    for mode in ("done", "vcatch", "vcatch-nodfsr", "n1"):
        out = os.path.join(t, mode)
        state = os.path.join(t, f"state-{mode}.json")
        env = dict(os.environ, VL_WEAR_DIR=os.path.join(t, "wear"), PATH=bin_dir + os.pathsep + os.environ["PATH"], VL_TEST_HERE=HERE, VL_TEST_STATE=state,
                   VL_TEST_SEL=man["select_addr"], VL_TEST_RES=man["results_addr"], VL_TEST_MAN=man_path,
                   VL_TEST_MODE=mode, VL_BOARD_LOCKED="1")
        p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "run-timers.py"), BOARD, out, "--from", built,
                            "--adapter", "adapter_ref", "--n1" if mode == "n1" else "--smoke", "--wait", "0", "--poll", "0"],
                           capture_output=True, text=True, env=env, timeout=300)
        log = open(os.path.join(out, "run.log")).read() if os.path.exists(os.path.join(out, "run.log")) else ""
        check(p.returncode == 0, f"{mode}: the runner ends with 0 ({p.returncode}) {p.stderr[-300:]}")
        check("done: 1 runs, 0 without a file, 0 flash writes" in log, f"{mode}: done line")
        rf = os.path.join(out, "adapter_ref.json")
        rec = json.load(open(rf)) if os.path.exists(rf) else {}
        want = "n1" if mode == "n1" else "smoke"
        check(rec.get("mode") == want and rec.get("n_max") == 1, f"{mode}: a run file of mode {want}, N = 1")
        check(rec.get("swept") == {"off": {"n": [1], "step": 1}, "on": {"n": [1], "step": 1}}, f"{mode}: what was swept")
        if mode == "n1":
            sel = int(man["select_addr"], 16)
            check(json.load(open(state))["mem"].get(str(sel + 12), 0) & 0xFF == 0x53, "n1: the image's N = 1 mode selected")
        check(rec.get("verdict") == {"S1": "caught", "S2": "caught"}, f"{mode}: the control caught ({rec.get('verdict')})")
        st = json.load(open(state))
        check(st["mem"].get(str(0xE000EDFC), 0) & 0x7F0 == 0, f"{mode}: DEMCR's fault vector catch cleared")
        check(not st.get("download"), f"{mode}: no flash written")
        pg = rec.get("progress", {}).get("looks", [])
        check(len(pg) >= 1 and len(pg[0]) == 6, f"{mode}: the looks' counters kept ({len(pg)} looks)")
        if mode.startswith("vcatch"):
            check(rec.get("vector_catches_resumed") == 1, f"{mode}: one vector catch resumed ({rec.get('vector_catches_resumed')})")
            check("halted by a vector catch" in log, f"{mode}: logged")
            check(st.get("resumed") is True, f"{mode}: the core resumed through DHCSR")
        elif mode == "done":
            check(rec.get("vector_catches_resumed") == 0, "done: no vector catch")
            check("DEMCR had the fault vector catch on" in log, "done: DEMCR cleared after the start, logged")

    # a board without our boot stub (kinds/timers/repeat.sh): written with --flash --boot, refused without --boot
    for mode, extra in (("boot", ["--flash", "--boot"]), ("boot-refused", ["--flash"])):
        out = os.path.join(t, mode)
        state = os.path.join(t, f"state-{mode}.json")
        env = dict(os.environ, VL_WEAR_DIR=os.path.join(t, "wear"), PATH=bin_dir + os.pathsep + os.environ["PATH"], VL_TEST_HERE=HERE, VL_TEST_STATE=state,
                   VL_TEST_SEL=man["select_addr"], VL_TEST_RES=man["results_addr"], VL_TEST_MAN=man_path,
                   VL_TEST_MODE=mode, VL_BOARD_LOCKED="1")
        p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "run-timers.py"), BOARD, out, "--from", built,
                            "--adapter", "adapter_ref", "--smoke", "--wait", "0", "--poll", "0"] + extra,
                           capture_output=True, text=True, env=env, timeout=300)
        log = open(os.path.join(out, "run.log")).read() if os.path.exists(os.path.join(out, "run.log")) else ""
        st = json.load(open(state))
        if mode == "boot":
            check(p.returncode == 0 and "done: 1 runs, 0 without a file, 1 flash writes" in log,
                  f"boot: the stub written once, the run done ({p.returncode})")
            check(st.get("boot_written") is True and st.get("download") == 1, "boot: one download, the stub's")
        else:
            check(p.returncode == 2 and "STOPPED" in log and not st.get("download"),
                  f"boot-refused: without --boot the run stops, nothing written ({p.returncode})")

print(f"{len(fails)} failed" if fails else "all as expected")
sys.exit(1 if fails else 0)
