"""The record ledger as files per unit (lab/plans/2026-12-04-workflow.md, step 3.2; the reviewer, 2026-12-04).

The ledger (lab/tools/image-ledger.py: which records of other commits this tree still builds, byte for byte) is kept as
one file per unit and record kind: records/ledger/<kind>/<unit>.json, a held unit's under its kind's held path
(records/<kind>/held/ledger/<unit>.json), and records/ledger/shared.json for the entries of no one library (our own
rows, the controls, records of more than one library). Every file has the same head (about, commit, the sources'
checksums) and its own entries; read together they are the ledger. Which file an entry goes to is the map
records/ledger/units.tsv (and records/<kind>/held/ledger/units.tsv for a held unit's), lines "<kind>\\t<key>\\t<unit>",
the key being the record's file name without .json; lab/tools/units.py writes the maps from units/status.tsv.
"""
import glob
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = "records/ledger"
SHARED = "records/ledger/shared.json"
SHARED_ABOUT = (" This file holds the entries of no one library: our own rows (the reference rows, the boards' CRC units),"
                " the controls, and records of more than one library.")


def kind_of(name):
    return name.split("/", 1)[0]


def key_of(name):
    return os.path.basename(name)[:-5] if name.endswith(".json") else os.path.basename(name)


def held_dir(name):
    """records/<kind>/held for an entry named <kind>/held/..., else None"""
    parts = name.split("/")
    return f"records/{parts[0]}/held" if len(parts) > 2 and parts[1] == "held" else None


def maps(root=ROOT):
    """{(held dir or None, kind, key): unit} from records/ledger/units.tsv and every held twin in the tree"""
    out = {}
    for path in [os.path.join(root, DIR, "units.tsv")] + glob.glob(os.path.join(root, "records/*/held/ledger/units.tsv")):
        if not os.path.exists(path):
            continue
        hd = None if path.endswith(DIR + "/units.tsv") else os.path.relpath(os.path.dirname(os.path.dirname(path)), root)
        for ln in open(path):
            if ln.startswith("#") or not ln.strip():
                continue
            kind, key, unit = ln.rstrip("\n").split("\t")
            out[(hd, kind, key)] = unit
    return out


def file_of(name, m):
    """the ledger file an entry belongs to, by the map; None if the map does not know it"""
    if "/" not in name:   # a ring-buffer stress or campaign record (records/stress, records/campaign): of more than one library
        return SHARED
    hd, kind, key = held_dir(name), kind_of(name), key_of(name)
    unit = m.get((hd, kind, key))
    if unit is None:
        return None
    if unit == "shared":
        return SHARED if hd is None else f"{hd}/ledger/shared.json"
    return f"{DIR}/{kind}/{unit}.json" if hd is None else f"{hd}/ledger/{unit}.json"


def write(records, head, root=ROOT, only=None):
    """write every entry into its unit's file (each file: the head and its entries, sorted); return the files written.
    An entry the map does not know stops it (no entry goes anywhere by default). only (a set of files): write those
    alone and remove none (image-ledger.py --changed); an entry of another file stops it."""
    m = maps(root)
    files, unknown = {}, []
    for n, e in records.items():
        f = file_of(n, m)
        if f is None:
            unknown.append(n)
        else:
            files.setdefault(f, {})[n] = e
    if unknown:
        raise SystemExit("records/ledger/units.tsv names no unit for: " + ", ".join(sorted(unknown)[:12]) +
                         (" …" if len(unknown) > 12 else "") + " (lab/tools/units.py ledger-map)")
    if only is not None:
        stray = sorted(f for f in files if f not in only)
        if stray:
            raise SystemExit("ledgerfiles.write: entries of files not to be written: " + ", ".join(stray[:8]))
    else:
        old = [os.path.relpath(p, root) for p in glob.glob(os.path.join(root, DIR, "**", "*.json"), recursive=True)] + \
              [os.path.relpath(p, root) for p in glob.glob(os.path.join(root, "records/*/held/ledger/*.json"))]
        for f in old:
            if f not in files:
                os.remove(os.path.join(root, f))   # a unit with no entry any more
    for f, recs in sorted(files.items()):
        h = dict(head)
        if os.path.basename(f) == "shared.json":
            h["about"] = h["about"] + SHARED_ABOUT
        os.makedirs(os.path.dirname(os.path.join(root, f)), exist_ok=True)
        with open(os.path.join(root, f), "w") as fh:
            json.dump(dict(h, records={n: recs[n] for n in sorted(recs)}), fh, indent=1)
            fh.write("\n")
    return sorted(files)


def _git(*a, root=ROOT):
    return subprocess.run(["git", "-C", root, *a], capture_output=True, text=True)


def read(ref=None, root=ROOT, held=True):
    """[(file, its JSON)] of the ledger files at ref (a commit: as committed there; None: the working tree), the held
    ones too unless held=False. A tree of the earlier layout (records/rebuilt.json and records/<kind>/held/rebuilt.json)
    is read as it is."""
    out = []
    if ref is None:
        paths = [os.path.relpath(p, root) for p in glob.glob(os.path.join(root, DIR, "**", "*.json"), recursive=True)]
        if held:
            paths += [os.path.relpath(p, root) for p in glob.glob(os.path.join(root, "records/*/held/ledger/*.json"))]
        if not paths:   # the earlier layout
            paths = ["records/rebuilt.json"] + ([os.path.relpath(p, root) for p in glob.glob(os.path.join(root, "records/*/held/rebuilt.json"))] if held else [])
        for p in sorted(paths):
            if os.path.exists(os.path.join(root, p)):
                out.append((p, json.load(open(os.path.join(root, p)))))
        return out
    ls = _git("ls-tree", "-r", "--name-only", ref, "--", "records", root=root).stdout.split("\n")
    paths = [p for p in ls if p.startswith(DIR + "/") and p.endswith(".json")]
    if held:
        paths += [p for p in ls if p.startswith("records/") and "/held/ledger/" in p and p.endswith(".json")]
    if not paths:
        paths = [p for p in ls if p == "records/rebuilt.json" or (held and p.endswith("/held/rebuilt.json"))]
    for p in sorted(paths):
        r = _git("show", f"{ref}:{p}", root=root)
        if r.returncode == 0:
            out.append((p, json.loads(r.stdout)))
    return out


def union(ref=None, root=ROOT, held=True):
    """{name: entry} of every ledger file at ref"""
    out = {}
    for _, d in read(ref, root, held):
        out.update(d.get("records", {}))
    return out
