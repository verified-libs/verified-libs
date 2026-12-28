#!/usr/bin/env python3
"""Write the two-interrupt stress test's table of RESULTS.md from site/data/libs.json (site/gen_libdata.py): one row per
configuration with a two-interrupt result, one column per mode that has a result (MPSC, SPMC, MPMC), each cell the configuration's results of
that mode on every board added up: "**0** errors", or "N errors in K of M runs"; "–" where it has none of that mode; a
two-core result named so. Replaces the text between <!-- table:mp --> and <!-- /table:mp --> in RESULTS.md.
--check: exit 1 if RESULTS.md is not up to date. Usage: site/mp_table.py [--check]"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODES = ("MPSC", "SPMC", "MPMC")


def table(D):
    modes = [m for m in MODES if any(r["test"] == "two-irq" and r["mode"] == m for l in D["libs"] for r in l["results"].values())]
    lines = ["| Configuration | " + " | ".join(modes) + " |", "|---" * (len(modes) + 1) + "|"]
    for l in D["libs"]:
        rs = [r for r in l["results"].values() if r["test"] == "two-irq"]
        if not rs:
            continue
        cells = []
        for m in modes:
            parts = []
            for cores in (1, 2):
                x = [r for r in rs if r["mode"] == m and r["cores"] == cores]
                if not x:
                    continue
                e = sum(r["errors"] for r in x)
                parts.append(("**0** errors" if not e else
                              f"{e} errors in {sum(r['runs_with_errors'] for r in x)} of {sum(r['runs'] for r in x)} runs")
                             + (" (two cores)" if cores == 2 else ""))
            cells.append("; ".join(parts) or "–")
        lines.append(f"| {l['name']} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main():
    D = json.load(open(os.path.join(HERE, "data", "libs.json"), encoding="utf-8"))
    p = os.path.join(ROOT, "RESULTS.md")
    s = open(p, encoding="utf-8").read()
    new, k = re.subn(r"(<!-- table:mp -->\n)(.*?)(\n<!-- /table:mp -->)", lambda m: m.group(1) + table(D) + m.group(3), s,
                     flags=re.S)
    if k != 1:
        sys.exit("RESULTS.md has not one <!-- table:mp --> ... <!-- /table:mp --> block")
    if "--check" in sys.argv[1:]:
        sys.exit(0 if new == s else 1)
    open(p, "w", encoding="utf-8").write(new)
    print("RESULTS.md: the two-interrupt table written")


if __name__ == "__main__":
    main()
