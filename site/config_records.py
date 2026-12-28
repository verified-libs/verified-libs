#!/usr/bin/env python3
"""The records the pages read, of one record family on one board: the archive's records/<family>/<board>/*.json, each
replaced by the newest copy its configuration keeps under its own library
(libs/<lib>/<kind>/<unit>/configs/<config>/records/<family>-<date>/<board>.json, the same record name), and a
configuration's newest copy whose record name the archive does not have, added after them. A configuration measured
again after a library update has its new record only there. Families: bench-v2 (site/gen_libdata.py and
site/results_tables.py read the same list), pools (site/pools_texts.py)."""
import glob
import json
import os
import re


def files(root, family, board):
    """The record files of family on board directory board (e.g. nrf5340): the archive's order, a newer copy in its
    place."""
    dated = re.compile(r"/records/" + re.escape(family) + r"-(\d{4}-\d{2}-\d{2})/[^/]+\.json$")
    newest = {}
    for f in glob.glob(os.path.join(root, "libs/*/*/*/configs/*/records", family + "-*", board + ".json")):
        m = dated.search(f)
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
    for f in sorted(glob.glob(os.path.join(root, "records", family, board, "*.json"))):
        n = json.load(open(f))["name"]
        out.append(copies.get(n, f))
        seen.add(n)
    out.extend(copies[n] for n in sorted(copies) if n not in seen)
    return out
