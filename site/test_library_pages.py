#!/usr/bin/env python3
"""The library pages (site/library_pages.py): every library shown in a comparison has a page with every kind it is shown
in, and no other library has one; each comparison's rows lead to their own library's page.
Usage: python3 -B site/test_library_pages.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import capability_pages   # noqa: E402
import kinds_registry     # noqa: E402
import library_pages      # noqa: E402

libs = json.load(open(os.path.join(HERE, "data/libs.json"), encoding="utf-8"))
cap = capability_pages.pages(libs, "https://example.org")
names = {c["library"] for c in libs["libs"]}
own = library_pages.pages(ROOT, "https://example.org", {n: (capability_pages.slug(n), cap[capability_pages.slug(n)][1]) for n in names})
rows = json.load(open(os.path.join(HERE, "data/row-library.json"), encoding="utf-8"))
fail = 0


def check(what, ok, more=""):
    global fail
    fail += not ok
    print(("ok   " if ok else "FAIL ") + what + (f": {more}" if not ok else ""))


# the libraries shown, from the data's own rows, not from the units the pages are made from
shown, keys = {}, []
for k in kinds_registry.KINDS:
    if not k.get("library_page"):   # a kind without a part has no pages of its libraries
        continue
    D = json.load(open(os.path.join(HERE, k["data"]), encoding="utf-8"))
    u = k["unit_kind"]
    for c in D[k["library_page"]["configs"]]:
        lib = next((rows[u][x] for x in (c.get("adapter"), c.get("id"), c.get("name"), c.get("record_name")) if x in rows[u]), None)
        if lib:
            shown.setdefault(lib, set()).add(u)
            keys.append((u, c.get("library") or c["name"], lib))   # the row's data-lib, as the comparisons' scripts set it
rb_page = {}   # library: its ring buffers' pages, whose addresses stay
for c in libs["libs"]:
    lib = rows["rb"].get(c["name"]) or rows["rb"].get(c["record_name"])
    rb_page.setdefault(lib, set()).add(capability_pages.slug(c["library"]))
fixed = library_pages.addresses()
page_of = lambda lib: rb_page.get(lib) or {fixed.get(lib, (f"lib-{lib}.html",))[0]}
want = {f for fs in rb_page.values() for f in fs} | {f for lib in shown if lib not in rb_page for f in page_of(lib)}
check("a page for every library shown, and no other", set(own) == want, f"missing {sorted(want - set(own))}, too many {sorted(set(own) - want)}")
for lib, kinds in sorted(shown.items()):
    fs = page_of(lib)
    got = {k for f in fs if f in own for k in own[f][3]}
    if got != kinds:
        check(f"{lib}'s page has every kind it is shown in", False, f"{sorted(got)}, shown in {sorted(kinds)}")
to = {u: library_pages.row_pages(own, u) for u, _, _ in keys}
wrong = sorted({(u, key) for u, key, lib in keys if to[u].get(key) not in page_of(lib)})
check("each comparison's rows lead to their library's page", not wrong, str(wrong))
check("each title and description once", len({t for t, *_ in own.values()}) == len(own) == len({d for _, _, d, *_ in own.values()}))
sys.exit(1 if fail else 0)
