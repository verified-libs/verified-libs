"""Which tools version a row was made with (the branch model, step 2c): the release tree's RELEASE file, written by
the release (never typed), and site/data/row-library.json (which library each configuration belongs to, written by
site/gate/join_pages.py from the released units' unit.json). A configuration of no library (a control, a mutant, a
hardware unit, a baseline) is the tools' own: it carries the newest tools version that rebuilt its records, the newest
version up to RELEASE's tools tag whose proof file (lab/tools/model/proofs/tools-vX.Y.tsv) lists every record of the
row with MATCH (its records: the files <name>.json under its kind's series, SERIES, less host/ and held/: a host
record has no image for a proof to rebuild); a proof file that does not list a
record says nothing about it (tools-v1.4's proof rebuilt the stress records alone: the reviewer, 2026-12-09). A row
with no record of its own (a baseline timed in the others' images; a ring-buffer row, named by its text) takes the
newest proof file that lists a record of its kind's series with MATCH. A tag without a proof file (tagged on its checks
alone) rebuilt no record (the reviewer's ruling, 2026-12-08). No such proof file: None ("–"). Without a RELEASE nothing is known and every value is None.

RELEASE lines: "tools <tag> <commit>", "lib <lib> <commit> <tools tag it last passed on>", "archive <name> <commit>".
Shown as "tools v1.0" for the tag tools-v1.0 (shown(); the data keeps the tag) and "archive v1" for version 1's
records, whose commit the source line names."""
import json
import os
import re

PROOFS = "lab/tools/model/proofs"
# the records a kind's rows are measured in (their numbers on the results pages and in the data), by directory
SERIES = {"rb": ("records/bench-v2",), "crc": ("records/crc",), "pools": ("records/pools", "records/pools-isr"),
          "timers": ("records/timers", "records/timers-isr"), "protobuf": ("records/protobuf",)}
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


def proofs(root, tools):
    """The proof files up to TOOLS, newest first: [(tag, {record: result})]."""
    top, d, out = version(tools), os.path.join(root, PROOFS), []
    if top is None or not os.path.isdir(d):
        return out
    for n in os.listdir(d):
        m = PROOF.match(n)
        if m and version(m.group(1)) <= top:
            rows = {}
            for line in open(os.path.join(d, n), encoding="utf-8"):
                f = line.rstrip("\n").split("\t")
                if len(f) >= 2 and not line.startswith("#"):
                    rows[f[0]] = f[1]
            out.append((m.group(1), rows))
    return sorted(out, key=lambda x: version(x[0]), reverse=True)


def own_records(root, kind, name):
    """The records of a row of no library: every <name>.json under its kind's series."""
    out = []
    for s in SERIES.get(kind, ()):
        for top, ds, fs in os.walk(os.path.join(root, s)):
            ds[:] = sorted(x for x in ds if x not in ("held", "host"))   # host records: no image, no proof rebuilds them
            out += [os.path.relpath(os.path.join(top, f), root) for f in fs if f == name + ".json"]
    return sorted(out)


def own_version(rel, kind, name):
    """The newest proof that lists every record of the row with MATCH; for a row with none of its own, the newest
    that lists a record of its kind's series with MATCH; else None."""
    if rel.get("root") is None:
        return rel.get("proven")
    recs = own_records(rel["root"], kind, name)
    for tag, rows in rel["proofs"]:
        if recs and all(rows.get(r) == "MATCH" for r in recs):
            return tag
        if not recs and any(v == "MATCH" and r.startswith(tuple(s + "/" for s in SERIES.get(kind, ())))
                            for r, v in rows.items()):
            return tag
    return None


def release(root):
    out = {"tools": None, "proven": None, "libs": {}, "archive": {}, "root": root, "proofs": []}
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
        out["proofs"] = proofs(root, out["tools"])
    return out


def library_map(root):
    p = os.path.join(root, "site/data/row-library.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def tools_of(rel, lmap, kind, name):
    lib = lmap.get(kind, {}).get(name)
    return rel["libs"].get(lib) if lib else own_version(rel, kind, name)


def shown(tag):
    if not tag:
        return ""
    return "tools " + tag[len("tools-"):] if tag.startswith("tools-") else tag


def dated(result):
    """A shown result's date and tools where its record is a dated placed one (under libs/: a configuration's
    records/<series>-<date>/), else None: the pages give them beside that board's record link, since the row's own
    tools label is its library's last passed check (tools_of)."""
    if result and result["source"][0].startswith("libs/"):
        return {"date": result["date"], "tools": result["tools"]}
    return None


def dated_text(d):
    """ "2026-12-13, tools v1.18.1" for a dated() value (compare-core.js datedText)."""
    return f"{d['date']}, {shown(d['tools'])}"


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
