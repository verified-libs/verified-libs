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


def tables(spec, summaries):
    seen, cells = {}, {}
    for rel, d in summaries:
        if d["test"] != stress_summaries.MP:
            continue
        for m, v in d["modes"].items():
            for rec, e in v["libraries"].items():
                if not e["documented_mode"]:
                    continue
                seen.setdefault(d["measured"], set()).add(rec)
                t = cells.setdefault((d["measured"], rec, m), {"runs": 0, "errors": 0, "runs_with_errors": 0})
                for k in t:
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
                cs.append("**0** errors" if not e else
                          f"{e} errors in {sum(t['runs_with_errors'] for t in ts)} of {sum(t['runs'] for t in ts)} runs")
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
