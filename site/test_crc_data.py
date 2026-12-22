#!/usr/bin/env python3
"""A test that site/data/crc.json (read from each configuration's own files) says what the records say, and the
results page what the data says: per board, CRC, cache and configuration the 16-byte figure and the per-byte figure
(offset 0) computed again here from the record its result names (the range of the first pass's means over the
placements; per byte (mean at 1024 - mean at 256) / 768), and on the results page the class, the table place, flash
and RAM bytes and those two figures, the libraries first, the board's CRC unit the last row of the same table,
labelled in its name cell. Also that the file and the page are up to date.

Usage: python3 -I site/test_crc_data.py      exit 0: every cell equal
"""
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import crc_data     # noqa: E402
import crc_tables   # noqa: E402


def fixed(v, digits):
    """a record's value (never negative) as text with so many decimals, an exact half upwards: counted in whole last
    digits with exact fractions, the test's own way and not the pages' (site/kindgen.py), so that it can disagree"""
    n = str((2 * Fraction(v) * 10 ** digits + 1) // 2).rjust(digits + 1, "0")
    return n[:len(n) - digits] + ("." + n[-digits:] if digits else "")


def fmt_range(r, f):
    if r is None:
        return "–"
    lo, hi = f(r[0]), f(r[1])
    return lo if lo == hi else f"{lo}–{hi}"


def crc_tables_page():
    """(the results page as it is, as crc_tables.py writes it)"""
    import crc_data as d
    path = os.path.join(ROOT, "site/content/results-crc.md")
    s = open(path).read()
    a, b = "<!-- table:crc -->\n", "<!-- /table:crc -->"
    i, j = s.index(a) + len(a), s.index(b)
    return s, s[:i] + "\n" + crc_tables.page_block(d.build(), "site/content") + "\n" + s[j:]


def main():
    data = json.load(open(crc_data.OUT))
    fails = 0
    if open(crc_data.OUT).read() != crc_data.text():
        print("FAIL site/data/crc.json is not up to date"); fails += 1
    roles = [c["role"] for c in data["configurations"]]
    if roles != sorted(roles, key=lambda r: r == "hardware"):
        print("FAIL the board's CRC units are not after the libraries in the configurations"); fails += 1
    cfg = {c["adapter"]: c for c in data["configurations"]}
    bname = {b["id"]: b for b in data["boards"]}
    page = open(os.path.join(ROOT, "site/content/results-crc.md")).read()
    if len(set(crc_tables_page())) != 1:
        print("FAIL site/content/results-crc.md is not up to date"); fails += 1
    f0, f1 = (lambda v: fixed(v, 0)), (lambda v: fixed(v, 1))
    cells = 0
    for b in data["boards"]:
        for crc in data["crcs"]:
            rows = [r for r in data["rows"] if r["board"] == b["id"] and cfg[r["adapter"]]["crc"] == crc]
            rows = [r for r in rows if cfg[r["adapter"]]["role"] == "library"] + \
                   [r for r in rows if cfg[r["adapter"]]["role"] == "hardware"]
            if not rows:
                continue
            for cache in ("on", "off"):
                sec = page[page.index(f'<details id="{crc_tables.slug(f"{crc}, {b["name"]}, cache {cache}")}"'):]
                sec = sec[:sec.index("</details>")]
                printed = [l for l in sec.splitlines() if l.startswith("| ") and not l.startswith("| Configuration")]
                tcol = "| Configuration | Tools |" in sec   # the Tools column, by the table's header (a tree with a RELEASE)
                if len(printed) != len(rows):
                    print(f"FAIL {b['id']} {crc} cache {cache}: {len(printed)} rows on the page, {len(rows)} in the file")
                    fails += 1
                    continue
                for line, row in zip(printed, rows):
                    c = cfg[row["adapter"]]
                    rec = json.load(open(os.path.join(ROOT, row["record"])))
                    firsts = [sorted(im["runs"], key=lambda r: r["pass"])[0]["results"] for im in rec["images"]]
                    k = lambda n: f"len{n}/offset0/cache_{cache}"   # noqa: E731
                    b16 = [x[k(16)]["mean"] for x in firsts if k(16) in x]
                    pb = [(x[k(1024)]["mean"] - x[k(256)]["mean"]) / 768 for x in firsts if k(1024) in x and k(256) in x]
                    want_rec = [fmt_range([min(b16), max(b16)], f0) if b16 else "–", fmt_range([min(pb), max(pb)], f1) if pb else "–"]
                    want_data = [fmt_range(row["cycles"][cache]["0"]["16"], f0), fmt_range(row["per_byte"][cache]["0"], f1)]
                    if want_rec != want_data:
                        print(f"FAIL {b['id']} {row['adapter']} cache {cache}: data {want_data}, record {want_rec}"); fails += 1
                    got = [x.strip() for x in line.strip("|").split("|")][1:]
                    if tcol:
                        got.pop(0)
                    want = [c["class"], c["table"], str(row["flash_bytes"]), str(row["ram_bytes"])] + want_data
                    cells += len(want)
                    if got != want:
                        print(f"FAIL {b['id']} {row['adapter']} cache {cache}: page {got}, file {want}"); fails += 1
                    if not line.startswith(f"| [{c['name']}]"):
                        print(f"FAIL {b['id']} {row['adapter']}: row order differs ({line[:60]})"); fails += 1
                    if (crc_tables.HW_LABEL in line.split("|")[1]) != (c["role"] == "hardware"):
                        print(f"FAIL {b['id']} {row['adapter']}: the label of the board's CRC unit is wrong"); fails += 1
    print(f"{cells} cells of {len(data['rows'])} rows compared, cache on and off; {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
