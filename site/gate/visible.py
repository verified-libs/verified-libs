#!/usr/bin/env python3
"""visible.py PREV_SITE NEW_SITE OUT_DIR [TITLE]: what a release changes on the pages and in the data, as a draft of
VISIBLE-CHANGES.md (OUT_DIR/VISIBLE-CHANGES.md), with every differing data leaf (OUT_DIR/leaves.tsv) and each changed
page's text diff (OUT_DIR/text/<page>.diff). PREV_SITE: the previous release's built site (its gh-pages less CNAME and
.nojekyll); NEW_SITE: the gate's built site of the candidate.
The draft gives:
  - files added, dropped and changed;
  - each configuration's speed and size cells, old -> new, in the form the pages show them (push and pop as whole
    cycles, block to one decimal, as compare.html's num() and dec1(); flash and RAM in bytes): a change-log entry's
    numbers are copied from here;
  - configurations and findings added or gone; the boards' facts that changed; the other leaves, counted by file and
    kind;
  - each changed page with its changed text lines;
  - MCP: the field paths the built data has that the previous release's had not, or the reverse (list items and keyed
    results collapsed; a finding's own fields are its content, not data shape: the reviewer's ruling, 2026-12-15). A new
    or gone field path means the MCP server's version goes up (lab/RUNBOOK.md).
Exit 0 always; the draft is read and its headings written by hand."""
import difflib, filecmp, json, os, re, sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import leaf_diff   # noqa: E402
import page_text   # noqa: E402

BOARDS = {"nrf5340dk": "nRF5340", "pico2": "Pico 2", "nucleo-g474re": "G474", "nucleo-h723zg": "H723",
          "nucleo-g0b1re": "G0B1", "sam-d20-xpro": "SAM D20"}


def whole(x):   # compare.html num(): Math.round, a tie up
    return str(int(Decimal(repr(x)).quantize(Decimal("1"), ROUND_HALF_UP))) if x is not None else "–"


def dec1(x):    # compare.html dec1(): toFixed(1) on the double's exact value, a tie up
    return str(Decimal(x).quantize(Decimal("0.1"), ROUND_HALF_UP)) if x is not None else "–"


def files(root):
    out = set()
    for top, _, fs in os.walk(root):
        for f in fs:
            out.add(os.path.relpath(os.path.join(top, f), root))
    return out


NAMED = ("id", "adapter", "config", "name", "full_name", "board", "lib")


def names(x, out):
    """the names of the data's configurations, adapters and boards (the string values of their naming fields): a key
    that is one of them holds an entry, not a field (the reviewer's ruling, 2026-12-17)"""
    if isinstance(x, dict):
        for k, v in x.items():
            if k in NAMED and isinstance(v, str):
                out.add(v)
            names(v, out)
    elif isinstance(x, list):
        for v in x:
            names(v, out)


def shape(x, p, out, named=frozenset()):
    """the field paths of a data file: list items as [], keys with a '|' (keyed results) and keys that are a
    configuration's, adapter's or board's name (named) as *, a finding's fields not"""
    if isinstance(x, dict):
        for k, v in x.items():
            q = f"{p}/{'*' if '|' in k or k in named else k}"
            out.add(q)
            if q != "/findings":
                shape(v, q, out, named)
            elif isinstance(v, list):
                out.add(q + "[]")
    elif isinstance(x, list):
        for v in x:
            shape(v, p + "[]", out, named)


def libs_by_name(site):
    p = os.path.join(site, "data/libs.json")
    if not os.path.exists(p):
        return {}, {}
    d = json.load(open(p))
    return {l["name"]: l for l in d.get("libs", [])}, {f["id"]: f for f in d.get("findings", [])}


def cells(lib):
    out = {}
    for k, r in (lib.get("results") or {}).items():
        test, board = k.split("|")[0], k.split("|")[1]
        if test == "speed" and isinstance(r, dict):
            out[("speed", board)] = f"{whole(r.get('push'))} / {whole(r.get('pop'))} · {dec1(r.get('block')) if r.get('block') is not None else '–'}"
        elif test == "size" and isinstance(r, dict):
            out[("size", board)] = f"flash {r.get('flash', '–')}, RAM {r.get('ram', '–')}"
    return out


def main(prev, new, out, title="the candidate"):
    os.makedirs(os.path.join(out, "text"), exist_ok=True)
    a, b = files(prev), files(new)
    a -= {"CNAME", ".nojekyll"}
    b -= {"CNAME", ".nojekyll"}
    added, dropped = sorted(b - a), sorted(a - b)
    changed = sorted(f for f in a & b if not filecmp.cmp(os.path.join(prev, f), os.path.join(new, f), shallow=False))
    L = [f"# VISIBLE-CHANGES of {title} (draft by site/gate/visible.py)",
         "", f"Built site against the previous release's: {len(dropped)} dropped, {len(added)} added, {len(changed)} changed.", ""]
    for f in dropped:
        L.append(f"- dropped: {f}")
    for f in added:
        L.append(f"- added: {f}")
    la, fa = libs_by_name(prev)
    lb, fb = libs_by_name(new)
    L += ["", "## Speed and size, as the pages show them (old → new)", ""]
    for n in sorted(set(la) & set(lb), key=str.lower):
        ca, cb = cells(la[n]), cells(lb[n])
        moves = [(k, ca.get(k, "–"), cb.get(k, "–")) for k in sorted(set(ca) | set(cb)) if ca.get(k) != cb.get(k)]
        for test in ("speed", "size"):
            m = [(bd, o, w) for (t, bd), o, w in moves if t == test]
            if m:
                L.append(f"- **{n}**, {test}: " + "; ".join(f"{BOARDS.get(bd, bd)} {o} → {w}" for bd, o, w in m))
    L += ["", "## Configurations and findings", ""]
    L += [f"- configuration added: {n}" for n in sorted(set(lb) - set(la), key=str.lower)]
    L += [f"- configuration gone: {n}" for n in sorted(set(la) - set(lb), key=str.lower)]
    L += [f"- finding added: {i}" for i in sorted(set(fb) - set(fa))]
    L += [f"- finding gone: {i}" for i in sorted(set(fa) - set(fb))]
    rows = leaf_diff.diff(os.path.join(prev, "data"), os.path.join(new, "data"))
    with open(os.path.join(out, "leaves.tsv"), "w") as o:
        for f, k, p, x, y in rows:
            o.write(f"{f}\t{k}\t{p}\t{leaf_diff.show(x)}\t{leaf_diff.show(y)}\n")
    ba = {x["id"]: x for x in json.load(open(os.path.join(prev, "data/libs.json"))).get("boards", [])} \
        if os.path.exists(os.path.join(prev, "data/libs.json")) else {}
    bb = {x["id"]: x for x in json.load(open(os.path.join(new, "data/libs.json"))).get("boards", [])} \
        if os.path.exists(os.path.join(new, "data/libs.json")) else {}
    blines = []
    for bid in sorted(set(ba) & set(bb)):
        fa_, fb_ = {}, {}
        leaf_diff.walk(ba[bid], "", fa_)
        leaf_diff.walk(bb[bid], "", fb_)
        lists = {}
        for p in set(fa_) | set(fb_):
            m = re.match(r"(.*)\[\d+\]$", p)
            if m:
                lists.setdefault(m.group(1), (set(), set()))
                if p in fa_:
                    lists[m.group(1)][0].add(fa_[p])
                if p in fb_:
                    lists[m.group(1)][1].add(fb_[p])
            elif fa_.get(p, leaf_diff.MISSING) != fb_.get(p, leaf_diff.MISSING):
                blines.append(f"- {BOARDS.get(bid, bid)} {p}: {leaf_diff.show(fa_.get(p, leaf_diff.MISSING))[:300]} → "
                              f"{leaf_diff.show(fb_.get(p, leaf_diff.MISSING))[:300]}")
        for p, (xa, xb) in sorted(lists.items()):
            if xa != xb:
                blines.append(f"- {BOARDS.get(bid, bid)} {p}: added {sorted(map(str, xb - xa))}, gone {sorted(map(str, xa - xb))}")
    if blines:
        L += ["", "## The boards' facts", ""] + blines
    L += ["", "## Data leaves by file and kind", ""]
    counts = {}
    for f, k, *_ in rows:
        counts[(f, k)] = counts.get((f, k), 0) + 1
    for f in leaf_diff.FILES:
        L.append(f"- {f}: " + (", ".join(f"{k} {n}" for (ff, k), n in sorted(counts.items()) if ff == f) or "no leaf differs"))
    L += ["", "## Pages", ""]
    for f in changed:
        if not f.endswith(".html"):
            L.append(f"- {f}: changed (not a page)")
            continue
        ta, tb = page_text.text(os.path.join(prev, f)), page_text.text(os.path.join(new, f))
        d = [x for x in difflib.unified_diff(ta, tb, lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))]
        if not d:
            L.append(f"- {f}: markup only")
            continue
        with open(os.path.join(out, "text", f.replace("/", "_") + ".diff"), "w") as o:
            o.write("\n".join(d) + "\n")
        L.append(f"- {f}: {len(d)} text lines changed")
        L += [f"    {x[:200]}" for x in d[:12]]
        if len(d) > 12:
            L.append(f"    ... ({len(d) - 12} more in text/{f.replace('/', '_')}.diff)")
    L += ["", "## MCP: the data's field paths", ""]
    new_paths, gone_paths = [], []
    for f in leaf_diff.FILES:
        sa, sb, named = set(), set(), set()
        pa, pb = os.path.join(prev, "data", f), os.path.join(new, "data", f)
        da = json.load(open(pa)) if os.path.exists(pa) else None
        db = json.load(open(pb)) if os.path.exists(pb) else None
        names(da, named)
        names(db, named)
        if da is not None:
            shape(da, "", sa, frozenset(named))
        if db is not None:
            shape(db, "", sb, frozenset(named))
        new_paths += [f"{f}{p}" for p in sorted(sb - sa)]
        gone_paths += [f"{f}{p}" for p in sorted(sa - sb)]
    if new_paths or gone_paths:
        L.append("MCP: the field set differs: the MCP server's version goes up.")
        L += [f"- new: {p}" for p in new_paths] + [f"- gone: {p}" for p in gone_paths]
    else:
        L.append("MCP: no new or gone field path: the MCP server's version stays.")
    with open(os.path.join(out, "VISIBLE-CHANGES.md"), "w") as o:
        o.write("\n".join(L) + "\n")
    print(f"visible: {len(dropped)} dropped, {len(added)} added, {len(changed)} changed; {len(rows)} data leaves; "
          + ("MCP: field set differs" if new_paths or gone_paths else "MCP: no new field"))


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    main(*sys.argv[1:])
