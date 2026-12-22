#!/usr/bin/env python3
"""The two texts about the pools tables (site/pools_texts.py: "What the tables show" on the results page, "What the
placements show" on the method page) on made-up data and records: each sentence takes its figures and the
configurations it names from the rows present; a configuration that is not in the data is named nowhere and a sentence
that rests on it alone is left out; a sentence whose condition does not hold is left out. That the pages hold the text
as the generator writes it from the tree is the gate's step generated-same (site/pools_tables.py --write).
Usage: python3 -I site/test_pools_texts.py   exit 1 if a case is not as expected"""
import copy
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pools_texts   # noqa: E402

bad = 0


def check(name, cond, text=""):
    global bad
    if cond:
        print(f"ok   {name}")
    else:
        bad += 1
        print(f"FAIL {name}\n{text}")


def flat(s):
    return re.sub(r"\s+", " ", s)


def cyc(alloc, free, off_add=20):
    """a row's cycles: pair alloc and free ranges with the cache on; with the cache off each 20 higher"""
    on = {"init": [100, 100], "pair/alloc": alloc, "pair/free": free}
    off = {k: [v[0] + off_add, v[1] + off_add] for k, v in on.items()}
    return {"on": on, "off": off}


def data():
    boards = [{"id": "b1", "records_dir": "d1", "name": "Board One", "core": "Cortex-M4F"},
              {"id": "b2", "records_dir": "d2", "name": "Board Two", "core": "Cortex-M4F"},
              {"id": "b3", "records_dir": "d3", "name": "Board Three", "core": "Cortex-M0+"}]
    confs = [{"adapter": "a_x", "name": "Xpool (C)", "lang": "C", "role": "library", "lock": "none", "use": {"boards": []}},
             {"adapter": "a_y", "name": "Ypool (C)", "lang": "C", "role": "library", "lock": "none", "use": {"boards": []}},
             {"adapter": "a_z", "name": "Zpool (Rust)", "lang": "Rust", "role": "library", "lock": "spin",
              "use": {"boards": [{"id": "b3", "why": "it needs LDREX"}]}}]
    base = {b["id"]: cyc([10, 10], [9, 9]) for b in boards}
    rows = []
    for b in ("b1", "b2", "b3"):
        rows.append({"board": b, "adapter": "a_x", "cycles": cyc([10, 10], [30, 31]),
                     "flash_bytes": 150 if b == "b3" else 100, "ram_bytes": 8})
        rows.append({"board": b, "adapter": "a_y", "cycles": cyc([40, 41] if b != "b2" else [9.5, 12], [40, 40]),
                     "flash_bytes": 200 + (10 if b == "b2" else 0), "ram_bytes": 8})
        if b != "b3":
            rows.append({"board": b, "adapter": "a_z", "cycles": cyc([50, 50], [50, 50]), "flash_bytes": 300, "ram_bytes": 4})
    return {"boards": boards, "configurations": confs, "rows": rows,
            "baseline": [{"board": b, "cycles": c} for b, c in base.items()]}


def without(d, adapter):
    d = copy.deepcopy(d)
    d["configurations"] = [c for c in d["configurations"] if c["adapter"] != adapter]
    d["rows"] = [r for r in d["rows"] if r["adapter"] != adapter]
    return d


def record(adapter, commit, time, means2=None, first=None):
    """one image, two passes; pass 2 differs where means2 says"""
    res = {"pair/alloc/cache_on": {"mean": 20.0 if first else 10.0, "min": 10, "count": 4, "first": first or 10}}
    base = {"pair/alloc/cache_on": {"mean": 10.0, "min": 10, "count": 4, "first": 10}}
    res2 = {k: dict(v, mean=(means2 or {}).get(k, v["mean"])) for k, v in res.items()}
    return {"adapter": adapter, "bench_commit": commit,
            "images": [{"place": 0, "runs": [{"pass": 1, "time": time, "results": res, "baseline": base},
                                             {"pass": 2, "time": time, "results": res2, "baseline": base}]}]}


d = data()
t = flat(pools_texts.tables_md(d))
check("a configuration whose alloc overlaps on every board: the all-boards sentence, its name without the language",
      "the alloc range of Xpool overlaps the baseline's on all three boards, with the cache on and off" in t, t)
check("its free does not, with the first board's figures", "its free does not (Board One, cache on: 30–31 against 9)" in t, t)
check("a configuration that overlaps on one board: that board and cache only",
      "Ypool overlaps the baseline in `pair` alloc on the Board Two, with the cache on (10–12 against 10) and off "
      "(30–32 against 30)." in t, t)
check("the closing sentence", "No other library's `pair` figure overlaps the baseline's." in t, t)
check("the Cortex-M0+ board: the configuration not built for it, in its use file's words",
      "Zpool is not built for it; its row says why." in t, t)
check("the configuration whose flash there exceeds its figure elsewhere by the most: its figures and its lock",
      "Xpool takes 150 flash bytes there against 100 on the other two boards (its lock as built: none)." in t, t)
check("the bytes: that one set apart", "but for Xpool's (100–150, above)" in t, t)
check("the bytes: the largest spread between the boards", "differ between the boards by at most 10 (Ypool: 200–210)" in t, t)

t2 = flat(pools_texts.tables_md(without(without(d, "a_x"), "a_y")))
check("without the two that overlap: no library overlaps, neither is named",
      "No library's `pair` figure overlaps the baseline's." in t2 and "Xpool" not in t2 and "Ypool" not in t2, t2)
t3 = flat(pools_texts.tables_md(without(d, "a_z")))
check("without the one not built for the Cortex-M0+ board: that sentence is left out", "not built for" not in t3, t3)
t4 = flat(pools_texts.tables_md(without(d, "a_y")))
check("without the one at the largest spread: the bytes sentence takes the next", "Ypool" not in t4
      and "differ between the boards by at most 0 (" in t4, t4)

recs = {"d1": [record("a_x", "c1", "2026-11-26T00:00"), record("a_z", "c2", "2026-12-13T00:00")],
        "d2": [record("a_x", "c1", "2026-11-26T00:00", means2={"pair/alloc/cache_on": 11.0}),
               record("a_y", "c1", "2026-11-26T00:00", first=50)]}
p = flat(pools_texts.placements_md(d, recs))
check("a configuration's records of a later run are named with their date", "Zpool's are from its records of 2026-12-13" in p, p)
check("one board whose means differ between the passes",
      "**The measurement repeats, but for one board.** On one of the two boards" in p
      and "On the Board Two, 1 of 4 means differ between the passes, all of them a configuration's and with the cache on, "
          "by at most 10.0 % (Xpool, `pair` alloc); the shortest call is the same in both passes." in p, p)
check("the first call: the largest, with its configuration", "(Ypool, `pair` alloc with the cache on: a first call of 50 cycles"
      in p, p)
p2 = flat(pools_texts.placements_md(without(d, "a_z"), {k: [r for r in v if r["adapter"] != "a_z"] for k, v in recs.items()}))
check("without that configuration: its records' sentence is left out", "Zpool" not in p2 and "records of 2026-12-13" not in p2, p2)

d3 = copy.deepcopy(d)   # names with a comma (release-37's pool-allocator rows): no possessives, apart by semicolons
for c in d3["configurations"]:
    if c["adapter"] == "a_z":
        c["name"] = "Zpool, hash (Rust)"
d3["configurations"].append(dict(copy.deepcopy(next(c for c in d3["configurations"] if c["adapter"] == "a_z")),
                                 adapter="a_w", name="Zpool, linear (Rust)"))
recs3 = copy.deepcopy(recs)
recs3["d1"].append(record("a_w", "c2", "2026-12-13T00:00"))
p3 = flat(pools_texts.placements_md(d3, recs3))
check("names with a comma: 'those of', apart by semicolons, no possessive",
      "; those of Zpool, hash and Zpool, linear are from their records of 2026-12-13 on the Board One." in p3
      and "hash's" not in p3, p3)

print(f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
