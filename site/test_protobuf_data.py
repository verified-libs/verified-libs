#!/usr/bin/env python3
"""Checks of the Protocol Buffers kind's pages and data (site/protobuf_data.py):

- the committed data and pages are what the generator writes (from each configuration's own files), and none of them
  names a held configuration (site/data/protobuf-held.txt, on lab: its adapters and names);
- every board's two controls are caught; every shown row's checks have a class where the read check is classed;
- a cell the record flags in pass_agreement.outside carries the mark and both passes' means, and no other cell does;
- what each library documents of each point is its use file's, every point once, and the results page has each: the
  library's own words in quotation marks with their where, else our note with its where;
- the held records are left out of the export (site/embargo-paths.txt).

    python3 -I site/test_protobuf_data.py
"""
import json
import glob
import os
import re
import subprocess
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import protobuf_data as pd   # noqa: E402

FAILED = []


def fixed(v, digits):
    """a record's value (never negative) as text with so many decimals, an exact half upwards: counted in whole last
    digits with exact fractions, the test's own way and not the pages' (site/kindgen.py), so that it can disagree"""
    n = str((2 * Fraction(v) * 10 ** digits + 1) // 2).rjust(digits + 1, "0")
    return n[:len(n) - digits] + ("." + n[-digits:] if digits else "")


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILED.append(what)


def held_rows():
    """[(adapter, name or "")] of the lab's list of held configurations, where the tree has it"""
    if not os.path.exists(pd.HELD):
        return []
    out = []
    for l in open(pd.HELD):
        if l.strip() and not l.startswith("#"):
            f = l.rstrip("\n").split(None, 1)
            out.append((f[0], f[1].strip() if len(f) > 1 else ""))
    return out


def main():
    data = open(pd.OUT).read()
    check(data == pd.text(), "site/data/protobuf.json is what protobuf_data.py writes")
    for path, (old, new) in ((pd.PAGE, pd.page_text()), (pd.METHOD_PAGE, pd.method_text())):
        check(old == new, f"{os.path.relpath(path, ROOT)} is up to date")
    texts = {"protobuf.json": data, "results-protobuf.md": open(pd.PAGE).read(),
             "method-protobuf.md": open(pd.METHOD_PAGE).read()}
    for a, n in held_rows():
        for f, t in texts.items():
            check(not re.search(r"\b" + re.escape(a) + r"\b", t) and (not n or n not in t), f"{f} does not name the held {a}")
    D = json.loads(data)
    read_class = {use["config"]: use.get("read_class") for _, use, _, mine in pd.load() if not mine}
    page = texts["results-protobuf.md"]
    for _, use, _, mine in pd.load():
        if mine:
            continue
        c = next(x for x in D["configs"] if x["adapter"] == use["config"])
        cl = use.get("claims") or {}
        check(sorted(e["point"] for e in c["claims"]) == sorted(cl), f"{c['name']}: every point of its use file once")
        for e in c["claims"]:
            v = cl[e["point"]]
            check(e["class"] == v["class"] and e.get("quote") == v.get("quote"), f"{c['name']} {e['point']}: class and quote its use file's")
            said, where = (f"“{v['quote']}”" + (f"; ours: {v['note']['text']}" if v.get("note") else ""), v["where"]) \
                if v.get("quote") else (v["note"]["text"], v["note"]["where"])
            row = pd.md_row([c["name"], e["name"], said, where, v["class"]])
            check(row in page, f"{c['name']} {e['point']}: on the results page")
    for b in D["boards"]:
        check(len(b["controls"]) == 2 and all(c["tone"] == "ok" and c["text"].startswith("caught") for c in b["controls"].values()),
              f"{b['name']}: both controls caught")
        for a, row in b["rows"].items():
            check(row["checks"]["guards"]["class"] == "within", f"{b['name']} {a}: the guard words judged")
            if read_class.get(a):
                check(row["checks"]["read"]["class"] == read_class[a], f"{b['name']} {a}: the read check classed")
    for b in D["boards"]:
        name = b["name"]
        for f, row in b["rows"].items():
            r = json.load(open(os.path.join(ROOT, row["record"])))   # the record its results name
            out = {(o["key"]) for o in r["pass_agreement"]["outside"] if o["part"] == "cycles"}
            for cache, ms in row["cycles"].items():
                for m, ops in ms.items():
                    for op, c in ops.items():
                        key = f"{cache}/{m}/{op}"
                        if key in out:
                            o = [x for x in r["pass_agreement"]["outside"] if x["key"] == key][0]
                            check("⚑" in c["text"] and fixed(o['means'][0], 1) in c["text"] and fixed(o['means'][1], 1) in c["text"],
                                  f"{name} {f} {key}: flagged with both passes' means")
                        else:
                            if "⚑" in c["text"]:
                                check(False, f"{name} {f} {key}: a mark without a flag")
    ep = os.path.join(HERE, "embargo-paths.txt")
    if os.path.exists(ep) and os.path.exists(pd.HELD):   # the lab's tree: its held records are left out of the export
        paths = [l.strip() for l in open(ep) if l.strip() and not l.startswith("#")]
        held_files = [os.path.relpath(f, ROOT) for a, _ in held_rows()
                      for f in glob.glob(os.path.join(ROOT, "records/protobuf/**", a + ".json"), recursive=True)]
        check(held_files, "the held records found")
        for p in held_files:
            check(any(p == x or p.startswith(x.rstrip("/") + "/") for x in paths), f"{p} left out of the export")
    else:   # a release tree (the branch model): no held list and no held record in it; the output lock checks
        print("note a tree without the lab's lists (a release tree): the held records' check is the lab's")
    print("all as expected" if not FAILED else f"{len(FAILED)} failed")
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
