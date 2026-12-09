#!/usr/bin/env python3
"""Write the two-interrupt stress test's tables of RESULTS.md from the test's unit summaries (site/stress_summaries.py).

Replaces the text between <!-- table:mp CAMPAIGN --> and <!-- /table:mp --> in RESULTS.md, one block per campaign of
site/data/mp-table.json (the rows' labels, which records each cell adds up, and the control's label; the measured date
of the summaries is the campaign). A cell is "**0** errors" when the records' valid runs had none on every board, else
"N errors in K of M runs"; "–" where the row has no record of that mode. The control's row: caught in how many of the
campaign's runs. Every record of a campaign's summaries must be in one of its rows, and every row's records in the
summaries. --check: exit 1 if RESULTS.md is not up to date. Usage: site/mp_table.py [--check]"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import stress_summaries   # noqa: E402

COLS = {"MPSC": ("mpsc", "oc-mpsc"), "SPMC": ("spmc", "oc-spmc")}


def superseded(summaries):
    """(campaign, record, mode, board) whose order errors under the earlier SPMC check are the check's limit: the same
    record, mode and board in a campaign under the exact check (tools-v1.4.1) has none, no value was lost or duplicated,
    and the summary's mode carries a note (the reviewer, 2026-12-09: not counted, not hidden; site/stress_summaries.py)"""
    exact = {(rec, m, d["board"]) for rel, d in summaries if d["test"] == stress_summaries.MP
             and any(x.startswith(stress_summaries.EXACT) for x in d.get("order_check") or [])
             for m, v in d["modes"].items() for rec, e in v["libraries"].items() if not e["errors"] and not e.get("lost_dup")}
    return {(stress_summaries.campaign(rel), rec, m, d["board"]) for rel, d in summaries if d["test"] == stress_summaries.MP
            for m, v in d["modes"].items() if v.get("note") for rec, e in v["libraries"].items()
            if e["errors"] and not e.get("lost_dup") and (rec, m, d["board"]) in exact}


def tables(spec, summaries):
    seen, cells, sup = {}, {}, superseded(summaries)
    for rel, d in summaries:
        if d["test"] != stress_summaries.MP:
            continue
        camp = stress_summaries.campaign(rel)
        for m, v in d["modes"].items():
            for rec, e in v["libraries"].items():
                if not e["documented_mode"]:
                    continue
                seen.setdefault(camp, set()).add(rec)
                t = cells.setdefault((camp, rec, m), {"runs": 0, "errors": 0, "runs_with_errors": 0, "see": []})
                if (camp, rec, m, d["board"]) in sup:   # the earlier check's limit: in the text above the table
                    t["see"].append(d["board"])
                    continue
                for k in ("runs", "errors", "runs_with_errors"):
                    t[k] += e[k]
    ctl = stress_summaries.control(summaries)
    out = {}
    for camp, sp in spec.items():
        used = set()
        lines = ["| Library, mode | MPSC | SPMC |", "|---|---|---|"]
        for row in sp["rows"]:
            cs = []
            for col, modes in COLS.items():
                recs = row.get(col) or []
                used |= set(recs)
                if not recs:
                    cs.append("–")
                    continue
                ts = [cells[(camp, r, m)] for r in recs for m in modes if (camp, r, m) in cells]
                if not ts:
                    sys.exit(f"mp-table.json {camp}: {row['label'][:40]!r} {col}: no summary of {recs}")
                e = sum(t["errors"] for t in ts)
                see = sorted({b for t in ts for b in t["see"]})
                cs.append(("**0** errors" if not e else
                           f"{e} errors in {sum(t['runs_with_errors'] for t in ts)} of {sum(t['runs'] for t in ts)} runs")
                          + (f" ({', '.join(see)}: see above)" if see else ""))
            lines.append(f"| {row['label']} | {cs[0]} | {cs[1]} |")
        if camp not in ctl:
            sys.exit(f"mp-table.json {camp}: no summary of that campaign")
        lines.append(f"| {sp['control']} | caught in {ctl[camp]['caught']} of {ctl[camp]['runs']} runs | |")
        missing = seen.get(camp, set()) - used
        if missing:
            sys.exit(f"mp-table.json {camp}: records of the summaries in no row: {sorted(missing)}")
        out[camp] = "\n".join(lines)
    return out


def main():
    spec = json.load(open(os.path.join(HERE, "data", "mp-table.json"), encoding="utf-8"))
    t = tables(spec, stress_summaries.load(ROOT))
    p = os.path.join(ROOT, "RESULTS.md")
    s = open(p, encoding="utf-8").read()
    new = s
    for camp, text in t.items():
        pat = re.compile(r"(<!-- table:mp " + re.escape(camp) + r" -->\n)(.*?)(\n<!-- /table:mp -->)", re.S)
        new, k = pat.subn(lambda m: m.group(1) + text + m.group(3), new)
        if k != 1:
            sys.exit(f"RESULTS.md has not one <!-- table:mp {camp} --> ... <!-- /table:mp --> block")
    if len(re.findall(r"<!-- table:mp ", new)) != len(t):
        sys.exit("RESULTS.md has a <!-- table:mp --> block that site/data/mp-table.json does not name")
    if "--check" in sys.argv[1:]:
        sys.exit(0 if new == s else 1)
    open(p, "w", encoding="utf-8").write(new)
    print(f"RESULTS.md: {len(t)} two-interrupt table(s) written")


if __name__ == "__main__":
    main()
