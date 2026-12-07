#!/usr/bin/env python3
"""The data of the timers comparison page (site/data/timers.json), from the records of the timers concurrency series
(records/timers-isr) and kinds/timers/claims.tsv, with the same texts as the results page's tables
(site/timers_tables.py): per board and configuration, each scenario's class and what was found or observed, the
longest wait of an interrupt (where the configuration takes interrupts off), the coverage, and the record.
Records of a smoke (1 pending alarm, the check before the series) or from outside records/ are marked preview.
And the bytes of the one-context series (records/timers/sizes, schema timers-sizes/1), with the results page's
texts: per board and configuration, flash, static RAM, RAM per alarm and the kernel stubs counted apart; sizes
from outside records/ are marked preview. And its cycles (records/timers/<board>, schema timers-bench/1), with the
results page's texts: per board, configuration and operation the six cells (1, 10 and 100 pending alarms, cache on
and off), the reference timed in the same images, and the configurations not timed with why; cycles from outside
records/ or of a smoke are marked preview. Beside the texts, the numbers the page's weights score: the bytes, and
each cycle cell's range [lo, hi] before rounding.
Usage: python3 -I site/timers_data.py [--records DIR] [--sizes DIR] [--cycles DIR] [--write|--check]
       (default: print it)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import timers_tables as t   # noqa: E402
import measure   # noqa: E402
import tools_version   # noqa: E402

OUT = os.path.join(HERE, "data/timers.json")


def sizes(sdir=None):
    """{board: {cpu, opt, timer_n, record, preview, rows: {adapter: texts and their values}}} of the sizes records"""
    out = {}
    for f, r in t.load_sizes(sdir):
        preview = t.sizes_preview(f)
        out[t.SIZE_BOARD[r["board"]]] = {
            "cpu": r["cpu"], "opt": r["opt"], "timer_n": r["timer_n"], "preview": preview,
            "record": None if preview else os.path.relpath(f, ROOT),
            "rows": {a: dict(t.size_cells(z), values=size_values(z)) for a in t.SIZE_ROWS for z in [t.size_row(r, a)]}}
    return out


def size_values(z):
    """the bytes the comparison page's weights score (compare-timers.js): flash, static RAM, and RAM per alarm with
    our adapter's own storage per alarm, as the cell shows them together (and that storage alone, for the RAM at N
    the page writes out); the kernel stubs counted apart are not in it"""
    return {"flash": z["flash_bytes"], "ram_static": z["ram_static_bytes"],
            "ram_per_alarm": z["ram_per_alarm_bytes"] + (z.get("adapter_per_alarm_bytes") or 0),
            "adapter_per_alarm": z.get("adapter_per_alarm_bytes") or 0}


def cycle_values(runs, op):
    """the six [lo, hi] of one operation, as cycle_cells has them as text (N = 1, 10, 100 with the cache on, then
    off), for the page's score; None where there is none"""
    return [t.cycle_range(runs, "results", f"{op}/n{n}/cache_{c}") for c in ("on", "off") for n in t.CYCLE_NS]


def cycles(cdir=None, sdir=None):
    """{board: {desc, mhz, preview, rows: {adapter: {record, ops: {op: six texts}, values: {op: six [lo, hi]}}},
    reference: {op: six texts},
    not_timed: {adapter: why}}} of the cycle records"""
    sizes_by = {t.SIZE_BOARD[r["board"]]: r for _, r in t.load_sizes(sdir)}
    out = {}
    for b, recs in t.load_cycles(cdir).items():
        recs = sorted(recs, key=lambda x: t.CYCLE_ROWS.index(x[1]["adapter"]))
        first = recs[0][1]
        ref_runs = [ru for _, r in recs for ru in t.first_pass(r).values()]
        meta = sizes_by.get(b, {}).get("rows", {})
        # one measure id per board's cycles (site/measure.py), so the cost table never holds two
        ids = sorted({measure.measure_id(r) for _, r in recs})
        if len(ids) != 1:
            sys.exit(f"records/timers/{b}: records of {len(ids)} measure ids: one table cannot hold them")
        out[b] = {"desc": first["board_decoded"], "mhz": round(first["clock_hz"] / 1e6), "measure": ids[0],
                  "preview": any(t.cycles_preview(f, r) for f, r in recs),
                  "rows": {r["adapter"]: {"record": None if t.cycles_preview(f, r) else os.path.relpath(f, ROOT),
                                          "ops": {op: t.cycle_cells(list(t.first_pass(r).values()), "results", op)
                                                  for op in r["ops"]},
                                          "values": {op: cycle_values(list(t.first_pass(r).values()), op)
                                                     for op in r["ops"]}} for f, r in recs},
                  "reference": {op: c for op, _ in t.OPS
                                for c in [t.cycle_cells(ref_runs, "baseline", op)] if any(x != "–" for x in c)},
                  "not_timed": {a: t.NOT_ON_BOARDS.get(a, "") for a in t.CYCLE_ROWS if meta.get(a, {}).get("on_boards") is False}}
    return out


REL, LMAP = tools_version.release(ROOT), tools_version.library_map(ROOT)


def data(rdir=None, sdir=None, cdir=None):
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
            text, tone = t.scen_cell(r, scen, None), t.scen_tone(r, scen)
            short = t.scen_short(r, scen)
            cell[scen] = {"class": k, "text": text, "tone": tone, "badge": t.verdicts.badge(text, tone),
                          "short": short, "short_badge": t.verdicts.badge(short, tone)}
        cell["wait"] = t.wait_cell(r)
        cell["coverage"] = t.cover_cell(r)
        cell["record"] = rel
        cells.setdefault(b, {})[r["adapter"]] = cell
    order = [b for b in t.crc_tables.PAGE_ORDER if b in boards] + sorted(b for b in boards if b not in t.crc_tables.PAGE_ORDER)
    return {"kind": "timers", "series": "the interrupt sweep (S1, S2), bundle 400",
            "boards": [boards[b] for b in order],
            # each configuration's tools version (RELEASE, site/tools_version.py)
            "configs": [{"adapter": a, "name": n, "ours": a in dict(t.OURS), "masks": a in t.MASKS,
                         "tools": tools_version.tools_of(REL, LMAP, "timers", a)} for a, n in t.LIBS + t.OURS],
            "cells": cells,
            "claims": [{"adapter": a, "point": p, "documented": d, "source": s, "class": c}
                       for a, p, d, s, c in t.claims() if a in dict(t.LIBS + t.OURS)],
            "sizes": sizes(sdir),
            "ops": [{"op": o, "name": n} for o, n in t.OPS], "ns": t.CYCLE_NS, "ref_name": t.COST_REF_NAME,
            "cycles": cycles(cdir, sdir)}


def text(rdir=None, sdir=None, cdir=None):
    return json.dumps(data(rdir, sdir, cdir), indent=1, ensure_ascii=False) + "\n"


def main():
    a = sys.argv[1:]
    rdir = sdir = None
    if "--records" in a:
        i = a.index("--records")
        rdir, a = a[i + 1], a[:i] + a[i + 2:]
    if "--sizes" in a:
        i = a.index("--sizes")
        sdir, a = a[i + 1], a[:i] + a[i + 2:]
    cdir = None
    if "--cycles" in a:
        i = a.index("--cycles")
        cdir, a = a[i + 1], a[:i] + a[i + 2:]
    if a == ["--write"]:
        open(OUT, "w").write(text(rdir, sdir, cdir))
        return 0
    if a == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT).read() == text(rdir, sdir, cdir)
        print(f"{OUT}: " + ("up to date" if ok else "not up to date (python3 -I site/timers_data.py --write)"))
        return 0 if ok else 1
    if a:
        sys.exit(__doc__)
    print(text(rdir, sdir, cdir), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
