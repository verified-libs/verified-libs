#!/usr/bin/env python3
"""The cases of site/gate/contract_same.py (the gate's --contract-same-as check) on files made here from a small
contract.json written as verify/contract/summary.py writes it. Usage: site/gate/test_contract_same.py   exit 1 if a case
is not as expected"""
import copy, json, os, subprocess, sys, tempfile

BASE = os.environ.get("TMPDIR") or os.path.expanduser("~/vl-scratch/tmp")
os.makedirs(BASE, exist_ok=True)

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


def case(label, new, want, grep, release=None, unit=False, old=OLD, prev=None):
    """release: the RELEASE's lib lines; a previous tree is made with library l's configuration named "lwrb"; unit: its
    unit is in this release too; prev: the previous tree's contract.json"""
    global bad
    with tempfile.TemporaryDirectory(dir=BASE) as w:
        extra = []
        if release is not None:
            u = os.path.join(w, "prev/libs/l/rb/l/configs/lwrb")
            os.makedirs(u)
            json.dump({"name": "lwrb"}, open(os.path.join(u, "use.json"), "w"))
            open(os.path.join(w, "RELEASE"), "w").write("tools tools-v1 abc\nsite def\n" + release)
            if prev is not None:
                os.makedirs(os.path.join(w, "prev/site/data"))
                json.dump(prev, open(os.path.join(w, "prev/site/data/contract.json"), "w"))
            if unit:
                os.makedirs(os.path.join(w, "libs/l/rb/l"))
            extra = ["--left", os.path.join(w, "prev"), os.path.join(w, "RELEASE")]
        n, o = os.path.join(w, "new.json"), os.path.join(w, "old.json")
        json.dump(new, open(n, "w"), indent=1, ensure_ascii=False)
        json.dump(old, open(o, "w"), indent=1, ensure_ascii=False)
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "contract_same.py"), n, o, "bbfebf3", *extra],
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
d = copy.deepcopy(OLD); del d["configs"]["lwrb"]; d["trials"] = 106838
case("a configuration of a library not in this release left, its trials with it", d, 0,
     "1 configuration(s) of a library or unit not in this release left", release="lib p 123 tools-v1\n")
case("the same, its library and unit in this release", d, 1, "differs from bbfebf3's", release="lib l 123 tools-v1\nlib p 1 tools-v1\n", unit=True)
case("the same, its library in this release, its unit not", d, 0, "1 configuration(s) of a library or unit not in this release left",
     release="lib l 123 tools-v1\nlib p 1 tools-v1\n")
case("the same, unit in this release, the configuration not in the previous contract.json", d, 0, "1 configuration(s) of a library or unit",
     release="lib l 123 tools-v1\n", unit=True, prev=d)
case("the same, unit in this release, the configuration in the previous contract.json", d, 1, "differs", release="lib l 123 tools-v1\n", unit=True, prev=OLD)
rust = copy.deepcopy(OLD); rust["configs"]["lwrb (Rust)"] = rust["configs"].pop("lwrb")
case("the same, its name with a language suffix", d, 0, "1 configuration(s) of a library or unit", release="lib l 123 tools-v1\n", old=rust)
case("the same, with a suffix that is no language", d, 1, "differs", release="lib l 123 tools-v1\n",
     old={**OLD, "configs": {("lwrb (two)" if k == "lwrb" else k): v for k, v in OLD["configs"].items()}})
d = copy.deepcopy(OLD); del d["configs"]["lwrb"]
case("a configuration of a library not in this release left, the total unchanged", d, 1, "differs", release="lib p 123 tools-v1\n")
case("the same file with --left: nothing left", OLD, 0, "byte-identical to bbfebf3's\n", release="lib p 123 tools-v1\n")
print(f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
