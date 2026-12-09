"""Which tools version a row was made with (the branch model, step 2c): the release tree's RELEASE file, written by
the release (never typed), and site/data/row-library.json (which library each configuration belongs to, written by
site/gate/join_pages.py from the released units' unit.json). A configuration of no library (a control, a mutant, a
hardware unit, a baseline) is the tools' own: it carries the newest tools version that rebuilt its records, the newest
version up to RELEASE's tools tag with a proof file (lab/tools/model/proofs/tools-vX.Y.tsv: every record rebuilt with
those tools); a tag without one (tagged on its checks alone) rebuilt no record (the reviewer's ruling, 2026-12-08).
No proof file: None ("–"). Without a RELEASE nothing is known and every value is None.

RELEASE lines: "tools <tag> <commit>", "lib <lib> <commit> <tools tag it last passed on>", "archive <name> <commit>".
Shown as "tools v1.0" for the tag tools-v1.0 (shown(); the data keeps the tag) and "archive v1" for version 1's
records, whose commit the source line names."""
import json
import os
import re

PROOFS = "lab/tools/model/proofs"
PROOF = re.compile(r"^(tools-v(\d+(?:\.\d+)*))\.tsv$")


def version(tag):
    """tools-v1.3.1 -> (1, 3, 1); None for another form."""
    m = re.fullmatch(r"tools-v(\d+(?:\.\d+)*)", tag or "")
    return tuple(int(x) for x in m.group(1).split(".")) if m else None


def proven(root, tools):
    """The newest tools tag, up to TOOLS, with a proof file in the tree: the last version that rebuilt every record."""
    top, best = version(tools), None
    d = os.path.join(root, PROOFS)
    if top is None or not os.path.isdir(d):
        return None
    for n in os.listdir(d):
        m = PROOF.match(n)
        if m and version(m.group(1)) <= top and (best is None or version(m.group(1)) > version(best)):
            best = m.group(1)
    return best


def release(root):
    out = {"tools": None, "proven": None, "libs": {}, "archive": {}}
    p = os.path.join(root, "RELEASE")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            f = line.split()
            if len(f) >= 3 and f[0] == "tools":
                out["tools"] = f[1]
            elif len(f) >= 4 and f[0] == "lib":
                out["libs"][f[1]] = f[3]
            elif len(f) >= 3 and f[0] == "archive":
                out["archive"][f[1]] = f"archive {f[1]} {f[2][:12]}"
        out["proven"] = proven(root, out["tools"])
    return out


def library_map(root):
    p = os.path.join(root, "site/data/row-library.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def tools_of(rel, lmap, kind, name):
    lib = lmap.get(kind, {}).get(name)
    return rel["libs"].get(lib) if lib else rel.get("proven")


def shown(tag):
    if not tag:
        return ""
    return "tools " + tag[len("tools-"):] if tag.startswith("tools-") else tag


_CACHE = {}


def cell(root, kind, name):
    """The text of a results table's Tools cell for a configuration (kind as in units: rb, crc, pools, timers,
    protobuf), or None when the tree has no RELEASE (then no table has the column)."""
    if root not in _CACHE:
        _CACHE[root] = (release(root), library_map(root))
    rel, lmap = _CACHE[root]
    if not rel["tools"]:
        return None
    return shown(tools_of(rel, lmap, kind, name)) or "–"
