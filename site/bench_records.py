#!/usr/bin/env python3
"""The records of benchmark version 2 that the pages read, per board: the archive's records/bench-v2/<board>/*.json,
each replaced by the newest copy its configuration keeps under its own library
(libs/<lib>/<kind>/<unit>/configs/<config>/records/bench-v2-<date>/<board>.json, the same record name), and a
configuration's newest copy whose record name the archive does not have, added after them. A configuration measured
again after a library update has its new record only there. One list for site/gen_libdata.py (the comparison page)
and site/results_tables.py (RESULTS.md), so the two read the same records."""
import glob
import json
import os
import re

DATED = re.compile(r"/records/bench-v2-(\d{4}-\d{2}-\d{2})/[^/]+\.json$")


def files(root, fw):
    """The record files of board directory fw (e.g. nrf5340): the archive's order, a newer copy in its place."""
    newest = {}
    for f in glob.glob(os.path.join(root, "libs/*/*/*/configs/*/records/bench-v2-*", fw + ".json")):
        m = DATED.search(f)
        if not m:
            continue
        cfg = f[:m.start()]
        if cfg not in newest or m.group(1) > newest[cfg][0]:
            newest[cfg] = (m.group(1), f)
    copies = {}
    for cfg in sorted(newest):
        f = newest[cfg][1]
        copies.setdefault(json.load(open(f))["name"], f)
    out, seen = [], set()
    for f in sorted(glob.glob(os.path.join(root, "records/bench-v2", fw, "*.json"))):
        n = json.load(open(f))["name"]
        out.append(copies.get(n, f))
        seen.add(n)
    out.extend(copies[n] for n in sorted(copies) if n not in seen)
    return out
