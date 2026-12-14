#!/usr/bin/env python3
"""shared_copies.py TREE OUT: the per-configuration copies of the shared records (the reviewer's rulings of 2026-12-14):
every result of TREE (libs/<lib>/<kind>/<unit>/configs/<id>/results/*.json) whose source is one of the four forms that
hold several libraries gets, beside it, a copy of that source cut to its configuration, written to
OUT/libs/<lib>/<kind>/<unit>/configs/<id>/records/<dir>/<file>.json:
  a  records/timers/sizes/<board>.json (timers-sizes/1)          -> timers-sizes/<board>.json
  b  records/crc/sizes/<core>.json (crc-sizes/1)                 -> crc-sizes/<core>.json
  c  records/size/<board>-rb-size-20261130T*.json (the extract)  -> size-extract-20261130/<board>.json
  d  records/campaign/<board>.json, records/campaign/2026-12-02/<board>.json (the campaign indexes)
                                                                 -> campaign-20261122/ or campaign-20261201/<board>.json
A copy is a plain filter of its original: the original's fields unchanged but the multi-library ones, cut to the
configuration (a, b: rows, libs_pinned; c: libs, libraries, sets; d: modes' libs; the mutants, the tools' controls, kept), plus member_copy
{of, of_sha256, kept, made_by}. One derived field (the reviewer's ruling, d): a copy of the 2026-12-01 campaign's index
carries not_counted per (name, cores), counted as write_configs.py's not_counted() counts it from the campaign's own
records, which member_copy.records names with their sha256. The configuration's names are its unit.tsv's, matched by
the writers' own slug(): a copy holds exactly what its results were made from."""
import glob, hashlib, json, os, re, sys

TREE, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(TREE, "lab/tools/model"))
sys.path.insert(0, os.path.join(TREE, "lab/tools"))
import write_configs as wc          # noqa: E402  (slug, canon, units, not_counted, owner)
import write_configs_timers as wt   # noqa: E402  (slug)
import write_configs_crc as wcrc    # noqa: E402  (slug)
import ownpins                       # noqa: E402

MADE_BY = "lab/tools/model/shared_copies.py"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def form(s):
    if re.fullmatch(r"records/timers/sizes/[a-z0-9]+\.json", s): return "a"
    if re.fullmatch(r"records/crc/sizes/[a-z0-9]+\.json", s): return "b"
    if re.fullmatch(r"records/size/[a-z0-9]+-rb-size-20261130T\d+Z\.json", s): return "c"
    if re.fullmatch(r"records/campaign/(2026-12-02/)?[a-z0-9-]+\.json", s): return "d"
    return None


def unit_names(unit_dir):
    out = []
    for ln in open(os.path.join(TREE, unit_dir, "unit.tsv")):
        if ln.startswith("#") or not ln.strip():
            continue
        out += [c.strip() for c in ln.rstrip("\n").split("\t")[3].split(";") if c.strip()]
    return out


def keyed_names(path):
    return {l.split("\t", 1)[1].split()[0] for l in open(path) if "\t" in l and l.split("\t", 1)[1].split()
            and not l.split("\t", 1)[1].startswith("#")} if os.path.isfile(path) else set()


def pins_kept(kind, adapter, pins, unit):
    """the pins of the configuration: with VL_PARTS (the libraries' parts: <part>/libs/<lib>/<kind>/<unit>/frag) and
    VL_TOOLS (the tools' checkout), its unit's own lock lines (its library and every dependency its crate resolves,
    the reviewer's option (i)) and the tools' lock lines; without them, its own pins (ownpins.py) and those of no
    unit's repository. Another unit's pins are cut."""
    parts, tools = os.environ.get("VL_PARTS"), os.environ.get("VL_TOOLS")
    if parts and tools:
        mine = set()
        lib_common = os.path.join("libs", unit.split("/")[1], "common")   # a library's lines for all its units
        for f in glob.glob(os.path.join(parts, "*", unit, "frag", "kinds", kind, "libs.lock")) + \
                 glob.glob(os.path.join(parts, "*", lib_common, "frag", "kinds", kind, "libs.lock")):
            mine |= keyed_names(f)
        mine |= keyed_names(os.path.join(tools, "kinds", kind, "libs.lock.tools"))
        assert unit.startswith("kinds/") or any(p.split()[0] in mine for p in pins) or not pins, (unit, adapter)
        return [p for p in pins if p.split()[0] in mine]
    lock = os.path.join(TREE, "kinds", kind, "libs.lock")
    url = {}
    for ln in open(lock):
        w = ln.split()
        if len(w) >= 3 and not w[0].startswith("#"):
            url[w[0]] = ownpins._url(w[1])
    unit_repos = set()
    for f in glob.glob(os.path.join(TREE, "libs/*/*/*/unit.tsv")):
        for ln in open(f):
            w = ln.rstrip("\n").split("\t")
            if len(w) >= 4 and not ln.startswith("#") and w[1] == kind:
                unit_repos.add(ownpins._url(w[2]))
    own = ownpins.own([TREE], kind, adapter, [lock]) or set()
    return [p for p in pins if p.split()[0] in own or (p.split()[0] in url and url[p.split()[0]] not in unit_repos)]


known = set(wc.units(TREE))
jobs = {}
for r in sorted(glob.glob(os.path.join(TREE, "libs/*/*/*/configs/*/results/*.json")) +
                glob.glob(os.path.join(TREE, "kinds/*/ours/configs/*/results/*.json"))):   # the tools' rows too
    res = json.load(open(r))
    for s in res.get("source") or []:
        f = form(s)
        if f:
            cdir = os.path.dirname(os.path.dirname(r))
            jobs[(os.path.relpath(cdir, TREE), s)] = f
# d also for a configuration of the tree that the index names but no result uses (no concurrent use declared): repeat.sh
# compares a stress run with the whole reference, library by library (firmware/nrf5340-rb-stress/reference.py merge)
U = wc.units(TREE)
for s in sorted(glob.glob(os.path.join(TREE, "records/campaign/*.json")) + glob.glob(os.path.join(TREE, "records/campaign/2026-12-02/*.json"))):
    s = os.path.relpath(s, TREE)
    for m in json.load(open(os.path.join(TREE, s)))["modes"].values():
        for n in (m.get("libs") or m.get("libraries") or {}):
            c = wc.canon(n, known)
            if c and os.path.isdir(os.path.join(TREE, U[c][1], "configs", wc.slug(c))):
                jobs.setdefault((os.path.join(U[c][1], "configs", wc.slug(c)), s), "d")
made = {}
for (cdir, s), f in sorted(jobs.items()):
    unit = cdir.split("/configs/")[0]
    cfg = os.path.basename(cdir)
    ours = cdir.startswith("kinds/")
    names = [json.load(open(os.path.join(TREE, cdir, "use.json")))["config"]] if ours else unit_names(unit)
    orig = json.load(open(os.path.join(TREE, s)))
    copy = dict(orig)
    base = os.path.basename(s)[:-5]
    if f in ("a", "b"):
        # the row its results were made from (the writers': the configuration's adapter; a CRC variant with its table in
        # RAM, variant_of, the row of the configuration it varies, without "adapter_", as write_configs_crc.size_values)
        use = json.load(open(os.path.join(TREE, cdir, "use.json")))
        ad = use["config"]
        assert ad in names, (cdir, ad)
        key = ad
        if f == "b":
            vbase = next((json.load(open(u))["config"] for u in glob.glob(os.path.join(TREE, unit, "configs/*/use.json"))
                         if use.get("variant_of") and json.load(open(u)).get("id") == use["variant_of"]), None)
            key = (vbase or ad).replace("adapter_", "")
        role_row = f == "b" and use.get("role") == "row"   # a board's own CRC unit (the tools'): its "boards" entry
        if role_row:
            copy["rows"] = {}
            copy["boards"] = {b: {ad: v[ad]} for b, v in (orig.get("boards") or {}).items() if ad in v}
            assert copy["boards"], (cdir, s)
        elif ad == "adapter_ref" and f == "a":   # the reference: its own field, "reference", kept as it is
            copy["rows"] = {}
        else:
            assert key in orig["rows"], (cdir, s, key)
            copy["rows"] = {key: orig["rows"][key]}
            if "boards" in orig:
                copy["boards"] = {}       # the boards' own CRC units (the tools' rows)
        copy["libs_pinned"] = pins_kept("timers" if f == "a" else "crc", ad, orig["libs_pinned"], unit)
        cut = ["rows", "libs_pinned"] + (["boards"] if "boards" in orig else [])
        d = "timers-sizes" if f == "a" else "crc-sizes"
    elif f == "c":
        mine = [x for x in orig["libs"] if wc.canon(x["name"], known) in names and wc.slug(wc.canon(x["name"], known)) == cfg]
        assert mine, (cdir, s)
        lib = unit.split("/")[1]
        copy["libs"] = mine
        copy["libraries"] = [x for x in orig["libraries"] if x.split()[0] == lib]
        copy["sets"] = {k: v for k, v in orig["sets"].items() if k in {x["set"] for x in mine}}
        cut = ["libs", "libraries", "sets"]
        d, base = "size-extract-20261130", orig["board"]
    else:
        ns = {n for m in orig["modes"].values() for n in (m.get("libs") or m.get("libraries") or {})
              if wc.canon(n, known) in names and wc.slug(wc.canon(n, known)) == cfg}
        assert ns, (cdir, s)
        modes = {}
        for m, v in orig["modes"].items():
            key = "libs" if "libs" in v else "libraries"
            nv = dict(v)                  # runs, transfers and the mutants (the tools' controls) as they are
            nv[key] = {n: x for n, x in (v.get(key) or {}).items() if n in ns}
            modes[m] = nv
        copy["modes"] = modes
        cut = ["modes"]
        d = "campaign-20261201" if "/2026-12-02/" in s else "campaign-20261122"
        recs = []
        for c in orig.get("campaigns") or []:
            rt = os.path.join(TREE, "records/stress-campaigns", c, "runs.tsv")
            if os.path.isfile(rt):
                recs.append([os.path.relpath(rt, TREE), sha(rt)])
                import csv
                for row in csv.DictReader(open(rt), delimiter="\t"):
                    p = row.get("record")
                    if p not in ("", "-", None) and os.path.isfile(os.path.join(TREE, p)):
                        recs.append([p, sha(os.path.join(TREE, p))])
        if recs:
            nc = wc.not_counted(TREE, orig.get("campaigns") or [])
            copy["not_counted"] = {f"{n}|{k}": v for (n, k), v in sorted(nc.items()) if n in ns}
            cut.append("not_counted (added: counted from the campaign's records, member_copy.records)")
    copy["member_copy"] = {"of": s, "of_sha256": sha(os.path.join(TREE, s)), "kept": f"cut to the configuration: {', '.join(cut)}",
                           "made_by": MADE_BY}
    if f == "d" and recs:
        copy["member_copy"]["records"] = recs
    out = os.path.join(OUT, cdir, "records", d, base + ".json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as fh:
        json.dump(copy, fh, indent=1, sort_keys=True)
        fh.write("\n")
    made[f] = made.get(f, 0) + 1
print("shared_copies:", ", ".join(f"{k} {v}" for k, v in sorted(made.items())), "copies")
