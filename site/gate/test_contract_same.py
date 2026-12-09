#!/usr/bin/env python3
"""The cases of site/gate/contract_same.py (the gate's --contract-same-as check) on files made here from a small
contract.json written as verify/contract/summary.py writes it. Usage: site/gate/test_contract_same.py   exit 1 if a case
is not as expected"""
import copy, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
bad = 0
OLD = {"commit": "e075234", "date": "2026-12-06", "source": "full-double.txt", "interrupts_per_call": 2,
       "configs": {"pxq SPSC": {"verdict": "pass", "trials": 106838}, "lwrb": {"verdict": "pass", "trials": 147161}},
       "trials": 253999}
RUN1 = {"source": "full-double.txt", "commit": "e075234", "date": "2026-12-06", "interrupts_per_call": 2,
        "configs": ["pxq SPSC", "lwrb"], "trials": 253999}
RUN2 = {"source": "own2.txt", "commit": "934fca3", "date": "2026-12-09", "interrupts_per_call": 2,
        "configs": ["lwrb + PRIMASK lock"], "trials": 371596}


def two_runs(old):
    d = copy.deepcopy(old)
    d["configs"]["lwrb + PRIMASK lock"] = {"verdict": "pass", "trials": 371596}
    d["runs"] = [RUN1, RUN2]
    return d


def case(label, new, want, grep):
    global bad
    with tempfile.TemporaryDirectory() as w:
        n, o = os.path.join(w, "new.json"), os.path.join(w, "old.json")
        json.dump(new, open(n, "w"), indent=1, ensure_ascii=False)
        json.dump(OLD, open(o, "w"), indent=1, ensure_ascii=False)
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "contract_same.py"), n, o, "bbfebf3"],
                           capture_output=True, text=True)
        out = r.stdout + r.stderr
        ok = r.returncode == want and grep in out
        print(f"{'ok  ' if ok else 'FAIL'} {label} (exit {r.returncode})" + ("" if ok else ": " + out.strip()))
        bad += not ok


case("one run, the same file", OLD, 0, "byte-identical to bbfebf3's\n")
case("two runs: the first run's file plus the later run's entry", two_runs(OLD), 0,
     "less the later runs' 1 configuration(s): lwrb + PRIMASK lock")
d = two_runs(OLD); d["configs"]["lwrb"]["trials"] += 1
case("two runs, an existing entry changed", d, 1, "differs from bbfebf3's (less")
d = two_runs(OLD); d["trials"] = 625595
case("two runs, the top-level trials made the total", d, 1, "differs")
d = two_runs(OLD); d["configs"] = {k: d["configs"][k] for k in ("lwrb", "pxq SPSC", "lwrb + PRIMASK lock")}
case("two runs, the old entries' order changed", d, 1, "differs")
d = copy.deepcopy(OLD); d["configs"]["new one"] = {"verdict": "pass", "trials": 1}
case("one run, an entry added without a later run", d, 1, "differs from bbfebf3's\n")
d = two_runs(OLD); d["runs"][1]["configs"].append("missing")
case("a later run's name without an entry", d, 1, "has no entry")
d = copy.deepcopy(OLD); d["runs"] = [RUN1]
case("a runs list without a later run", d, 1, "without a later run")
print(f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
