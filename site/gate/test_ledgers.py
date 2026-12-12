#!/usr/bin/env python3
"""The cases of site/gate/ledgers.py (the release gate's ledgers step; the reviewer, 2026-12-09): a rolled ledger
passes; a record whose last line is at an older tag passes (it stays valid at that tag; the owner's rule of
2026-12-12); a DIFFERS line anywhere fails; a line at an unknown tag
fails; a unit without a line or without a ledger fails. Usage: site/gate/test_ledgers.py   exit 1 on a wrong case"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
bad = 0


def line(rec, tag, res="MATCH"):
    return f"{rec}\tsha\tc1\tc2\t{tag}\t{res}\tsame\t10\t2026-12-09\n"


def case(label, want, ledger, release_tag="tools-v1.4.1", unit=True):
    global bad
    with tempfile.TemporaryDirectory() as w:
        t = os.path.join(w, "tree")
        for p, text in {"RELEASE": f"tools tools-v1.4.1 abc\nsite def\nlib x 123 {release_tag}\n",
                        "lab/tools/model/proofs/tools-v1.2.tsv": "", "lab/tools/model/proofs/tools-v1.4.1.tsv": "",
                        "lab/tools/model/proofs/tools-v1.3.5-host-side.tsv": "",
                        "lab/tools/model/proofs/tools-v1.4.2-carried.tsv": ""}.items():
            os.makedirs(os.path.dirname(os.path.join(t, p)) or t, exist_ok=True)
            open(os.path.join(t, p), "w").write(text)
        if unit:
            os.makedirs(os.path.join(t, "libs/x/rb/x"))
            open(os.path.join(t, "libs/x/rb/x/unit.tsv"), "w").write("x\n")
        if ledger is not None:
            os.makedirs(os.path.join(t, "records/ledger/libs/x/rb"))
            open(os.path.join(t, "records/ledger/libs/x/rb/x.tsv"), "w").write("# record\t...\n" + "".join(ledger))
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "ledgers.py"), t], capture_output=True, text=True)
        got = 1 if r.returncode else 0
        print(f"{'ok  ' if got == want else 'FAIL'} {label} (exit {r.returncode})")
        if got != want:
            print(r.stdout + r.stderr)
            bad += 1


case("never rolled: every line MATCH at RELEASE's tag", 0, [line("a", "tools-v1.4.1"), line("b", "tools-v1.4.1")])
case("rolled: older lines MATCH at an older tag, the last at RELEASE's", 0,
     [line("a", "tools-v1.2"), line("b", "tools-v1.2"), line("a", "tools-v1.4.1"), line("b", "tools-v1.4.1")])
case("a record whose last line is at an older tag: it stays valid at that tag (the owner's rule, 2026-12-12)", 0,
     [line("a", "tools-v1.2"), line("b", "tools-v1.2"), line("a", "tools-v1.4.1")])
case("a DIFFERS line in the history", 1,
     [line("a", "tools-v1.2", "DIFFERS"), line("a", "tools-v1.4.1")])
case("a DIFFERS last line", 1, [line("a", "tools-v1.2"), line("a", "tools-v1.4.1", "DIFFERS")])
case("a line at a tag no proof file names", 1, [line("a", "tools-v0.9"), line("a", "tools-v1.4.1")])
case("a tag known from a host-side proof file", 0, [line("a", "tools-v1.3.5"), line("a", "tools-v1.4.1")])
case("a tag known from a carried proof file", 0, [line("a", "tools-v1.4.2")], release_tag="tools-v1.4.2")
case("a unit's ledger without a line", 1, [])
case("a unit without a ledger", 1, None)
case("a library without a unit", 1, None, unit=False)
sys.exit(1 if bad else 0)
