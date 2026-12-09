#!/usr/bin/env python3
"""site/mp_table.py: the two-interrupt table of 2026-12-01/02 as generated from the test's unit summaries is the table
RESULTS.md had written by hand until release-10 (HAND, byte for byte: the reviewer, 2026-12-09), and the comparison page's
counts of those rows (site/data/libs.json, mp.stress and mp.stress_also) add up to the table's. Exit 1 on a difference.
Usage: site/test_mp_table.py"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mp_table, stress_summaries   # noqa: E402

HAND = """| Library, mode | MPSC | SPMC |
|---|---|---|
| pxq ⚠ `Topology::MPSC` / `SPMC` / `MPMC` [N7] | **0** errors | **0** errors |
| pxq ⚠ `Topology::MPSC`, reserve/commit | **0** errors | – |
| RIOT tsrb | **0** errors | **0** errors |
| wizard97 RingBufCPP + PRIMASK macros | **0** errors | **0** errors |
| DNedic lockfree `mpmc::Queue` (not on the Cortex-M0+ boards: it cannot be built there; GenMC with 2 producers + 1 consumer and 1 producer + 2 consumers: **pass**, [GenMC](verify/genmc/README.md)) | **0** errors | **0** errors |
| heapless `mpmc::Queue` (Rust) [N9] | **0** errors | **0** errors |
| control: an SPSC library used with two producers / consumers | caught in 464 of 466 runs | |"""

bad = 0
spec = json.load(open(os.path.join(HERE, "data", "mp-table.json"), encoding="utf-8"))
sums = stress_summaries.load(os.path.dirname(HERE))
got = mp_table.tables({"mp-2026-12-02": spec["mp-2026-12-02"]}, sums)["mp-2026-12-02"]
if got != HAND:
    print("FAIL the generated table of 2026-12-01/02 is not the hand-written one:\n" + got)
    bad += 1
else:
    print("ok   the generated table of 2026-12-01/02 is the hand-written one, byte for byte")

# the page's counts: per row and mode, over the boards, the errors of the cell's form and the forms in its "more"
D = json.load(open(os.path.join(HERE, "data", "libs.json"), encoding="utf-8"))
for camp, sp in spec.items():
    cells = mp_table.tables({camp: sp}, sums)[camp].split("\n")[2:-1]
    for line in cells:
        label, mpsc, spmc = line[2:-2].split(" | ")
        for col, txt in (("MPSC", mpsc), ("SPMC", spmc)):
            if txt != "**0** errors":
                continue
            page = [c for l in D["libs"] for v in ((l.get("mp") or {}).get("stress") or {}).values() for m, c in v.items()
                    if m == col] + \
                   [c for l in D["libs"] for v in ((l.get("mp") or {}).get("stress_two_cores") or {}).values()
                    for m, c in v.items() if m == col] + \
                   [c for l in D["libs"] for v in ((l.get("mp") or {}).get("stress_also") or {}).values()
                    for m, cs in v.items() if m == col for c in cs]
            if any(c["errors"] for c in page if stress_summaries.campaign(c["summary"]) == camp):
                print(f"FAIL {camp} {label[:30]} {col}: the table says 0 errors, the page has errors")
                bad += 1
n = sum(len(v) for l in D["libs"] for k in ("stress", "stress_two_cores")
        for v in ((l.get("mp") or {}).get(k) or {}).values())
print(f"{'ok  ' if not bad else 'FAIL'} the page's {n} two-interrupt cells agree with the tables")
sys.exit(1 if bad else 0)
