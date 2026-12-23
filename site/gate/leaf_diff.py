#!/usr/bin/env python3
"""leaf_diff.py DIR_A DIR_B [OUT]: every leaf of the six site data files (libs, crc, pools, timers, protobuf, crypto .json), by
path (list items keyed by their id/board/adapter/name fields), A against B. Each differing leaf gets a kind: "tools" (a
leaf named tools or tools_version, or a string that only changes a tools-vX tag), "number" (int or float), "path-only"
(only on one side), "text" (any other). Prints the count by file and kind; OUT: every differing leaf, one per line
(file, kind, path, A, B). Used by site/gate/visible.py."""
import json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import kinds_registry   # noqa: E402  (site/kinds.json: each kind's data file)
FILES = tuple(os.path.basename(k["data"]) for k in kinds_registry.KINDS)
TAG = re.compile(r"tools[- ]v?\d+(\.\d+)*")
KEYS = ("id", "kind", "lib", "adapter", "config", "name", "board", "test", "mode", "cores", "message", "variant", "unit")
MISSING = object()


def key(x):
    if isinstance(x, dict):
        k = [str(x[f]) for f in KEYS if f in x and isinstance(x[f], (str, int))]
        return "|".join(k) if k else None
    return None


def walk(x, p, out):
    if isinstance(x, dict):
        if not x:
            out[p] = "{}"
        for k, v in x.items():
            walk(v, f"{p}/{k}", out)
    elif isinstance(x, list):
        if not x:
            out[p] = "[]"
        keys = [key(v) for v in x]
        uniq = None not in keys and len(set(keys)) == len(keys)
        for i, v in enumerate(x):
            walk(v, f"{p}[{keys[i] if uniq else i}]", out)
    else:
        out[p] = x


def kind(p, a, b):
    if a is MISSING or b is MISSING:
        return "path-only"
    last = re.sub(r"\[.*?\]", "", p).rsplit("/", 1)[-1]
    if last in ("tools", "tools_version"):
        return "tools"
    if isinstance(a, str) and isinstance(b, str) and TAG.sub("T", a) == TAG.sub("T", b):
        return "tools"
    if isinstance(a, (int, float)) and not isinstance(a, bool) and isinstance(b, (int, float)) and not isinstance(b, bool):
        return "number"
    return "text"


def diff(da, db):
    """[(file, kind, path, a, b)] for every differing leaf (a or b MISSING when the leaf is on one side only)."""
    rows = []
    for f in FILES:
        a, b = {}, {}
        pa, pb = os.path.join(da, f), os.path.join(db, f)
        if os.path.exists(pa):
            walk(json.load(open(pa)), "", a)
        if os.path.exists(pb):
            walk(json.load(open(pb)), "", b)
        for p in sorted(set(a) | set(b)):
            va, vb = a.get(p, MISSING), b.get(p, MISSING)
            if va is not MISSING and vb is not MISSING and va == vb and type(va) is type(vb):
                continue
            rows.append((f, kind(p, va, vb), p, va, vb))
    return rows


def show(v):
    return "-" if v is MISSING else json.dumps(v)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    rows = diff(sys.argv[1], sys.argv[2])
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w") as o:
            for f, k, p, a, b in rows:
                o.write(f"{f}\t{k}\t{p}\t{show(a)}\t{show(b)}\n")
    counts = {}
    for f, k, *_ in rows:
        counts[(f, k)] = counts.get((f, k), 0) + 1
    for f in FILES:
        print(f, ", ".join(f"{k} {n}" for (ff, k), n in sorted(counts.items()) if ff == f) or "no leaf differs")
