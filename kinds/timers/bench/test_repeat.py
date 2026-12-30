#!/usr/bin/env python3
"""A test of the repeat's compare step (bench/timerscompare.py) and of kinds/timers/repeat.sh without a board.
The compare step, on records made here (schema timers-isr/1):
  - ours against a copy of ours: SAME, exit 0;
  - a judged verdict changed (within its documentation: pass -> FAIL; a control: caught -> NOT CAUGHT): DIFFERS;
  - a class changed: DIFFERS;
  - an observation outside a library's documentation changed (nothing observed -> observed), and the trial
    counts: still SAME, with the observation reported;
  - a configuration of ours missing from yours: DIFFERS; one only in yours: listed, not a difference;
  - --part (the quick level: five configurations at 1 pending alarm against ours at 100): SAME, the sweep said;
    without --part the same records: DIFFERS (the sweep).
repeat.sh: its syntax, its help, and that an unknown level is refused.
Usage: python3 -I bench/test_repeat.py      exit 0: as expected
"""
import copy
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
fails = []


def check(cond, what):
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        fails.append(what)


def rec(adapter, s1, s2, v1, v2, n_max=100, faults2=0):
    blk = lambda cache, scen, f: {"cache": cache, "scenario": scen, "trials": 1000, "faults": f, "irq_wait_cycles": 10}
    f2 = {"an alarm never fired": faults2} if faults2 else {}
    return {"schema": "timers-isr/1", "adapter": adapter, "class": {"S1": s1, "S2": s2}, "n_max": n_max,
            "verdict": {k: v for k, v in (("S1", v1), ("S2", v2)) if v is not None},
            "result": {"r": [blk("off", "S1", {}), blk("off", "S2", f2), blk("on", "S1", {}), blk("on", "S2", f2)]}}


OURS = [rec("adapter_ref", "control", "control", "caught", "caught"),
        rec("adapter_ref_primask", "ours", "ours", "pass", "pass"),
        rec("adapter_nuttx", "within", "within", "pass", "pass"),
        rec("adapter_lwip", "na", "outside", None, "outside its documentation; nothing observed in 2000 trials"),
        rec("adapter_embassy", "within", "outside", "pass", "outside its documentation; nothing observed in 2000 trials")]


def run(ours, yours, part=False):
    with tempfile.TemporaryDirectory() as t:
        for name, rs in (("ours", ours), ("yours", yours)):
            os.makedirs(os.path.join(t, name))
            for r in rs:
                json.dump(r, open(os.path.join(t, name, r["adapter"] + ".json"), "w"))
        p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "timerscompare.py")] + (["--part"] if part else []) +
                           [os.path.join(t, "ours"), os.path.join(t, "yours")], capture_output=True, text=True)
        return p.returncode, p.stdout


def changed(i, f):
    y = copy.deepcopy(OURS)
    f(y[i])
    return y


rc, out = run(OURS, copy.deepcopy(OURS))
check(rc == 0 and out.splitlines()[1].startswith("SAME"), "ours against a copy: SAME")
rc, out = run(OURS, changed(2, lambda r: r["verdict"].update(S1="FAIL")))
check(rc == 1 and "adapter_nuttx: DIFFERS" in out, "a verdict within its documentation changed: DIFFERS")
rc, out = run(OURS, changed(0, lambda r: r["verdict"].update(S2="NOT CAUGHT")))
check(rc == 1 and "adapter_ref: DIFFERS" in out, "a control not caught: DIFFERS")
rc, out = run(OURS, changed(4, lambda r: r["class"].update(S2="within")))
check(rc == 1 and "adapter_embassy: DIFFERS" in out, "a class changed: DIFFERS")


def observed(r):
    r["result"]["r"][1]["faults"] = {"an alarm never fired": 7}
    r["verdict"]["S2"] = "outside its documentation; observed in 7 of 2000 trials: an alarm never fired"
    for c in r["result"]["r"]:
        c["trials"] += 13


rc, out = run(OURS, changed(3, observed))
check(rc == 0 and "not compared): ours nothing observed" in out and "yours observed in 7" in out,
      "an observation outside its documentation and the trial counts changed: SAME, reported")
rc, out = run(OURS, OURS[:4])
check(rc == 1 and "adapter_embassy: only in ours" in out, "a configuration of ours missing: DIFFERS")
rc, out = run(OURS, OURS + [rec("adapter_rtic", "within", "outside", "pass", "x")])
check(rc == 0 and "adapter_rtic: only in yours" in out, "a configuration only in yours: listed, SAME")
quick = [dict(copy.deepcopy(r), n_max=1) for r in OURS[:3]]
rc, out = run(OURS, quick, part=True)
check(rc == 0 and "a part of the sweep: not compared" in out, "--part, the quick level at 1 pending alarm: SAME")
rc, out = run(OURS, quick)
check(rc == 1 and "the sweep: ours up to 100 pending, yours up to 1" in out, "without --part the same: DIFFERS")
n1 = [dict(r, mode="n1") for r in quick]   # the Pico 2's records before tools-v1.21.51
rc, out = run(n1, copy.deepcopy(OURS[:3]))
check(rc == 0 and "yours up to 100 (a larger sweep than ours)" in out, "a larger sweep than an n1 record's: SAME, said")
worse = copy.deepcopy(OURS[:3])
worse[2]["verdict"].update(S1="FAIL")
rc, out = run(n1, worse)
check(rc == 1 and "adapter_nuttx: DIFFERS" in out, "a larger sweep with another verdict: DIFFERS")

sh = os.path.join(KIND, "repeat.sh")
check(subprocess.run(["bash", "-n", sh]).returncode == 0, "repeat.sh: syntax")
p = subprocess.run(["bash", sh, "--help"], capture_output=True, text=True)
check(p.returncode == 0 and "--level full" in p.stdout and "Pico 2" in p.stdout, "repeat.sh --help")
p = subprocess.run(["bash", sh, "--level", "fast"], capture_output=True, text=True)
check(p.returncode == 2, "repeat.sh: an unknown level is refused")

print(f"{len(fails)} failed" if fails else "all as expected")
sys.exit(1 if fails else 0)
