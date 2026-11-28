#!/usr/bin/env python3
"""The data of the timers comparison page (site/data/timers.json), from the records of the timers concurrency series
(records/timers-isr) and kinds/timers/claims.tsv, with the same texts as the results page's tables
(site/timers_tables.py): per board and configuration, each scenario's class and what was found or observed, the
longest wait of an interrupt (where the configuration takes interrupts off), the coverage, and the record.
Records of a smoke (1 pending alarm, the check before the series) or from outside records/ are marked preview.
Usage: python3 -I site/timers_data.py [--records DIR] [--write|--check]      (default: print it)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import timers_tables as t   # noqa: E402

OUT = os.path.join(HERE, "data/timers.json")


def data(rdir=None):
    recs = t.load(rdir)
    boards, cells = {}, {}
    for f, r in recs:
        b, desc = t.board_name(r)
        smoke = r["mode"] == "smoke"
        bd = boards.setdefault(b, {"name": b, "desc": desc, "mhz": round(r["clock_hz"] / 1e6), "n_max": r["n_max"],
                                   "bundle": r["bundle"], "preview": False})
        bd["n_max"] = max(bd["n_max"], r["n_max"])
        bd["preview"] = bd["preview"] or smoke or not os.path.abspath(f).startswith(t.RECORDS)
        rel = None if smoke else os.path.relpath(f, ROOT)
        cell = {}
        for scen in ("S1", "S2"):
            k = r["class"][scen]
            cell[scen] = {"class": k, "text": t.scen_cell(r, scen, None)}
        cell["wait"] = t.wait_cell(r)
        cell["coverage"] = t.cover_cell(r)
        cell["record"] = rel
        cells.setdefault(b, {})[r["adapter"]] = cell
    order = [b for b in t.crc_tables.PAGE_ORDER if b in boards] + sorted(b for b in boards if b not in t.crc_tables.PAGE_ORDER)
    return {"kind": "timers", "series": "the interrupt sweep (S1, S2), bundle 400",
            "boards": [boards[b] for b in order],
            "configs": [{"adapter": a, "name": n, "ours": a in dict(t.OURS), "masks": a in t.MASKS} for a, n in t.LIBS + t.OURS],
            "cells": cells,
            "claims": [{"adapter": a, "point": p, "documented": d, "source": s, "class": c}
                       for a, p, d, s, c in t.claims() if a in t.NAMES]}


def text(rdir=None):
    return json.dumps(data(rdir), indent=1, ensure_ascii=False) + "\n"


def main():
    a = sys.argv[1:]
    rdir = None
    if "--records" in a:
        i = a.index("--records")
        rdir, a = a[i + 1], a[:i] + a[i + 2:]
    if a == ["--write"]:
        open(OUT, "w").write(text(rdir))
        return 0
    if a == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT).read() == text(rdir)
        print(f"{OUT}: " + ("up to date" if ok else "not up to date (python3 -I site/timers_data.py --write)"))
        return 0 if ok else 1
    if a:
        sys.exit(__doc__)
    print(text(rdir), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
