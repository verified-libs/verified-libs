#!/usr/bin/env python3
"""The cases of site/gate/ground_sample.py (the release gate's ground step), on small trees with a stand-in
lab/tools/ground.py that answers "none" for the records named in NONE and "ground" for any other.
Usage: site/gate/test_ground_sample.py   exit 1 if a case is not as expected"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
STANDIN = '''import sys
NONE = %r
for r in sys.argv[3:]:
    print(("none" if r in NONE else "ground") + "\\t" + r + "\\tstand-in")
'''
bad = 0


def write(root, files):
    for p, text in files.items():
        if text is None:
            continue
        os.makedirs(os.path.dirname(os.path.join(root, p)), exist_ok=True)
        open(os.path.join(root, p), "w").write(text)


def led(*rows):
    return "# record\timage\tmeasured\tat\ttag\tresult\n" + "".join(f"{r}\tx\tc\tc\ttools-v1.2\t{v}\n" for r, v in rows)


BASE = {"RELEASE": "tools tools-v9 abcdef1\nsite abcdef2\n",
        "records/crc/nrf5340/a.json": "{}", "records/crc/nrf5340/b.json": "{}",
        "records/pools/nrf5340/p.json": "{}",
        "records/stress/2026-12-02/s.json": "{}",
        "records/bench/old.json": "{}",
        "site/kinds.json": '{"kinds": [{"unit_kind": "crc"}, {"unit_kind": "pools"}]}',
        "records/ledger/libs/x/crc/u.tsv": led(("records/crc/nrf5340/b.json", "MATCH"), ("records/crc/nrf5340/a.json", "MATCH")),
        "records/ledger/libs/y/pools/u.tsv": led(("records/pools/nrf5340/p.json", "MATCH")),
        "lab/tools/model/proofs/tools-v9.tsv": "# proof\nrecords/stress/2026-12-02/s.json\tMATCH\n"}


def case(label, want, files, none=(), expect=None):
    global bad
    with tempfile.TemporaryDirectory() as w:
        t = os.path.join(w, "tree")
        write(t, {**BASE, **files, "lab/tools/ground.py": STANDIN % (list(none),)})
        for p, v in files.items():
            if v is None and os.path.exists(os.path.join(t, p)):
                os.remove(os.path.join(t, p))
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "ground_sample.py"), t], capture_output=True, text=True)
        got = 1 if r.returncode else 0
        ok = got == want and (expect is None or expect in r.stdout)
        print(f"{'ok  ' if ok else 'FAIL'} {label} (exit {r.returncode})")
        if not ok:
            print(r.stdout + r.stderr)
            bad += 1
        return r.stdout


out = case("each series grounded: passes", 0, {}, expect="3 series sampled on tools-v9; each has a ground")
for s in ("records/crc/nrf5340/a.json", "records/pools/nrf5340/p.json", "records/stress/2026-12-02/s.json"):
    if s not in out:
        print(f"FAIL the sample lacks {s}"); bad += 1
if "records/crc/nrf5340/b.json" in out:
    print("FAIL the sample is not the first record by path"); bad += 1
case("one series without a ground (release-9's fault): fails, naming it", 1, {},
     none=("records/crc/nrf5340/a.json",), expect="no ground for: records/crc")
case("the stress record without a ground: fails", 1, {}, none=("records/stress/2026-12-02/s.json",),
     expect="no ground for: records/stress")
case("a directory under records/ that is no series and not on NOT_REBUILT: fails", 1,
     {"records/newkind/nrf5340/n.json": "{}"}, expect="records/newkind")
case("a series whose ledger lines are none MATCH: fails", 1,
     {"records/ledger/libs/y/pools/u.tsv": led(("records/pools/nrf5340/p.json", "DIFFERS"))}, expect="none MATCH")
case("a ledger record not in the tree is not sampled", 0,
     {"records/crc/nrf5340/a.json": None}, expect="3 series sampled")
case("no proof file for the tree's tools: stress is a note, the rest sampled", 0,
     {"lab/tools/model/proofs/tools-v9.tsv": None}, expect="note\trecords/stress")
case("a proof file of another tag is not read", 0,
     {"lab/tools/model/proofs/tools-v9.tsv": None, "lab/tools/model/proofs/tools-v8.tsv": "records/stress/2026-12-02/s.json\tMATCH\n"},
     expect="2 series sampled")
case("a NOT_REBUILT directory with a ledger line is a series and is sampled", 1,
     {"records/stress-campaigns/c1/r.json": "{}",
      "records/ledger/libs/z/rb/u.tsv": led(("records/stress-campaigns/c1/r.json", "MATCH"))},
     none=("records/stress-campaigns/c1/r.json",), expect="no ground for: records/stress-campaigns")
case("a carried proof: the stress series sampled through the earlier proof", 0,
     {"RELEASE": "tools tools-v10 abcdef1\nsite abcdef2\n",
      "lab/tools/model/proofs/tools-v10-carried.tsv": "# series\ttag\twhy\nstress\ttools-v9\tno build input changed\n"},
     expect="3 series sampled on tools-v10")
case("a carried line in a circle: stops", 1,
     {"RELEASE": "tools tools-v10 abcdef1\nsite abcdef2\n",
      "lab/tools/model/proofs/tools-v10-carried.tsv": "stress\ttools-v11\tx\n",
      "lab/tools/model/proofs/tools-v11-carried.tsv": "stress\ttools-v10\tx\n"})
case("no carried line: the stress series is a note", 0,
     {"RELEASE": "tools tools-v10 abcdef1\nsite abcdef2\n"}, expect="note\trecords/stress")
UNDER = "libs/z/hash/z/configs/%s/records/%s/nrf5340.json"
A, B, H = UNDER % ("a", "hash-2026-12-22"), UNDER % ("b", "hash-2026-12-23"), UNDER % ("a", "hash-host-2026-12-22")
HASH = {"site/kinds.json": '{"kinds": [{"unit_kind": "crc"}, {"unit_kind": "pools"}, {"unit_kind": "hash"}]}',
        A: "{}", B: "{}", H: "{}", "records/ledger/libs/z/hash/u.tsv": led((B, "MATCH"), (A, "MATCH"), (H, "MATCH"))}
out = case("a kind with its records under libs/: one record of each series, whatever the date, and its count", 0, HASH,
           expect="kind\thash\t2 records looked at")
if A not in out or H not in out or B in out:
    print("FAIL the sample under libs/ is not the first record of each series"); bad += 1
case("a record under libs/ without a ground: fails, naming its series", 1, HASH, none=(A,), expect="no ground for: libs/*/hash/hash")
case("a series under libs/ with no MATCH: fails", 1,
     {**HASH, "records/ledger/libs/z/hash/u.tsv": led((A, "DIFFERS"), (H, "MATCH"))}, expect="FAIL\tlibs/*/hash/hash\t")
case("a shown kind without a record in the sample: fails with 0", 1, {"site/kinds.json": HASH["site/kinds.json"]},
     expect="FAIL\thash\t0 records looked at")
case("RELEASE without a tools line: fails", 1, {"RELEASE": "site abcdef2\n"})
sys.exit(1 if bad else 0)
