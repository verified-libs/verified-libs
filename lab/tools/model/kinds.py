#!/usr/bin/env python3
"""kinds.py: update.sh's part that is the same for every kind with a descriptor (kinds/<kind>/update.tsv; the reviewer's
shape of 2026-12-20, tools-v1.21.21). What differs per kind is in its descriptor; nothing here names a kind.

  (the descriptors are those of the tools this file is part of: TOOLS/kinds/<kind>/update.tsv)
  kinds.py list TREE LIB                     the kinds of LIB with a descriptor (not those with their own planning):
                                             "<kind> <adapter>,<adapter>..." per line
  kinds.py get TREE KIND FIELD               the field's values, one per line (a field may repeat)
  kinds.py carry TREE KIND ADAPTERS          each adapter's images in each series and board against its stored record:
                                             "<a> <series> <board>: <r> recorded (<record>), <n> built: carried,
                                             byte-identical|DIFFERS" (or "<a>: no stored record to carry"); exit 3 when
                                             any differs or has no record, 0 when every one is carried
  kinds.py norecord TREE KIND ADAPTERS       (tools-v1.21.37) those of the adapters with no stored record of the kind on
                                             any board, a comma list
  kinds.py first TREE KIND ADAPTERS          (tools-v1.21.30) configurations with no stored record (one that has is
                                             refused by name; tools-v1.21.37): each
                                             adapter's images in each series and board they are built for: "<a>
                                             <series> <board>: no stored record, <n> built (a first measurement):
                                             DIFFERS", the form plan reads
  kinds.py others TREE KIND ADAPTERS         independence: every OTHER adapter in a bundle that holds one of ADAPTERS
                                             carried byte-identical against its record (one without a record has
                                             nothing to move); exit 3 naming each library whose image moved
  kinds.py plan TREE KIND ADAPTERS CARRY     the writes per board: each bundle that holds an image CARRY (carry's
                                             output) said DIFFERS, plus the boot stub where the descriptor says the
                                             kind's runners share one: "<board> <n> <bundle>,<bundle>... [boot stub]"
  kinds.py runners TREE KIND                 the distinct "runner<TAB>records" pairs of the kind's series
  kinds.py place WT LIB KIND OUT MC TAG      the records of LIB's adapters in OUT (OUT/records/..., the tree's layout:
                                             a board-records.sh's output) into their places by each series' place
                                             rule: fixed, the units' files/records/... (a held record's always; and, where the descriptor
                                             says tools_txt, each configuration's configs/<id>/records/tools.txt
                                             "<MC 12> <TAG>"); dated:<dir> (tools-v1.21.23), the configuration's
                                             configs/<id>/records/<dir>-<date>/<board>.json, <date> the UTC date of
                                             the record's earliest run, and tools.txt "<TAG>" beside it; prints each
                                             file placed; exit 3 when a dated file is there with other bytes;
                                             (tools-v1.21.24) the descriptor's sizes_record entries: a sizes record
                                             per configuration, configs/<id>/records/<dir>-<date>/<board|core>.json
  kinds.py registry verify|dirs|locks        (tools-v1.21.28) the shared tools' lists from every descriptor, by its
                                             order field: "<series> <script> <libs var> <default>", "<regex>
                                             <series> <file filter>", "<lock>" (tab-separated)
  kinds.py named                             (tools-v1.21.25) the kinds with their own planning (a descriptor that
                                             names a planner, a driver and a placer: the ring buffers), one per line
  kinds.py adapters WT LIB KIND              such a kind's adapters of LIB by its adapters_from field, a comma list
  kinds.py slots TREE WT LIB KIND BEFORE     after the kind's slot program ran in TREE (BEFORE: the slot table as it
                                             was): every line it removed or added names one of LIB's adapters, else
                                             exit 3 naming the libraries whose lines moved; LIB's lines of the new
                                             table written into its unit's frag file (its keys, numbered in order);
                                             prints "unchanged" or the lines changed

Series (the descriptor's "series NAME BUILD RECORD[ | RECORD...]"): BUILD a directory under kinds/<kind> per board
({FB}; a glob), its bundle*.json naming each image's adapter and sha; RECORD a path under TREE ({FB}, {A}; a glob):
the alternatives are tried in order, the first with a record is the adapter's; a path without {A} is a placed record
whose "adapter" field names it, the newest by name."""
import glob
import json
import os
import re
import sys

BOARDS = ("nrf5340", "rp2350", "samd20", "stm32g0b1", "stm32g474", "stm32h723")
# the descriptors are the running tools' own (beside this file), whatever tree is worked on: a library branch's
# worktree may hold older tools
TOOLS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))


def descriptor(tree, kind):
    p = os.path.join(TOOLS, "kinds", kind, "update.tsv")
    out = {}
    for line in open(p):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        k, _, v = line.partition("\t")
        out.setdefault(k.strip(), []).append(v)
    if "check" in out:   # host checks with a verdict: reserved in the form (the ring buffers' step), not read yet
        sys.exit(f"kinds: {p}: check entries are not read by this version (host checks with a verdict: not built yet)")
    return out


def one(d, field, default=None):
    v = d.get(field)
    return v[0] if v else default


def shas(x, out):
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "image_sha256":
                out.add(v)
            else:
                shas(v, out)
    elif isinstance(x, list):
        for v in x:
            shas(v, out)
    return out


def series(d):
    """[(name, build, [record alternatives])] of the descriptor's typed series entries:
    series NAME BUILD RECORD[ | RECORD...] PLACE RUNNER RECORDS"""
    out = []
    for v in d.get("series", []):
        f = v.split("\t")
        if len(f) != 6:
            sys.exit(f"kinds: a series entry has {len(f) + 1} fields, not 7 (series NAME BUILD RECORD PLACE RUNNER RECORDS): {v}")
        out.append((f[0], f[1], [r.strip() for r in f[2].split(" | ")]))
    return out


def entries(d):
    """[(name, place, runner, records)] of the series entries"""
    return [tuple([v.split("\t")[0]] + v.split("\t")[3:6]) for v in d.get("series", [])]


def records_of(tree, recs, fb, ad):
    """the adapter's record files on the board: the first alternative that has one"""
    for r in recs:
        if "{A}" in r:
            fs = sorted(glob.glob(os.path.join(tree, r.format(FB=fb, A=ad))))
            if fs:
                return fs
        else:
            fs = [f for f in sorted(glob.glob(os.path.join(tree, r.format(FB=fb, A=ad))))
                  if json.load(open(f)).get("adapter") == ad]
            if fs:
                return fs[-1:]
    return []


def built(tree, kind, build, fb, ad=None):
    """{adapter: {sha}} of the images in the series' bundles on the board (one adapter's when ad is given), and the
    bundles' numbers by adapter"""
    shas_, bundles = {}, {}
    for bj in sorted(glob.glob(os.path.join(tree, "kinds", kind, build.format(FB=fb), "bundle*.json"))):
        man = json.load(open(bj))
        n = str(man.get("bundle", os.path.basename(bj)[6:-5]))
        for im in man.get("images", []):
            a = im.get("adapter")
            if a and (ad is None or a == ad):
                shas_.setdefault(a, set()).add(im.get("image_sha256"))
                bundles.setdefault(a, set()).add(n)
    return shas_, bundles


def carry(tree, kind, ads, quiet_missing=False):
    """[(adapter, series, board, recorded, built, record, same)] and the adapters with no record"""
    d = descriptor(tree, kind)
    rows, missing = [], []
    for ad in ads:
        seen = 0
        for name, build, recs in series(d):
            for fb in BOARDS:
                for f in records_of(tree, recs, fb, ad):
                    r = shas(json.load(open(f)), set())
                    n = built(tree, kind, build, fb, ad)[0].get(ad, set())
                    rows.append((ad, name, fb, len(r), len(n), os.path.relpath(f, tree), bool(r) and r == n))
                    seen += 1
        if not seen:
            missing.append(ad)
    return rows, missing


def recorded(tree, kind, ad):
    """a stored record of the adapter in the kind's series, on any board; None when there is none"""
    for _, _, recs in series(descriptor(tree, kind)):
        for fb in BOARDS:
            for f in records_of(tree, recs, fb, ad):
                return f
    return None


def units(tree, lib, kind):
    """{unit directory: [configuration names]} from each unit.tsv of LIB in KIND (its fourth column, ';'-separated): a
    joined tree and a library branch's worktree both hold it"""
    out = {}
    for f in sorted(glob.glob(os.path.join(tree, "libs", lib, kind, "*", "unit.tsv"))):
        for line in open(f):
            w = line.rstrip("\n").split("\t")
            if not line.startswith("#") and len(w) >= 4 and w[1] == kind:
                out.setdefault(os.path.dirname(f), []).extend(x for x in w[3].split(";") if x)
    return out


def owner(tree, kind, ad):
    """the library whose unit lists the adapter, else the tools' own"""
    for f in glob.glob(os.path.join(tree, "libs", "*", kind, "*", "unit.tsv")):
        for line in open(f):
            w = line.rstrip("\n").split("\t")
            if not line.startswith("#") and len(w) >= 4 and ad in w[3].split(";"):
                return f.split(os.sep)[-4]
    return "the tools' own"


def adapters_of(tree, lib, kind):
    pat = re.compile(one(descriptor(tree, kind), "adapters", "^adapter"))
    return [a for us in units(tree, lib, kind).values() for a in us if pat.search(a)]


def unit_of(wt, lib, kind, ad):
    return next((u for u, cs in units(wt, lib, kind).items() if ad in cs), None)


PLACED_FIXED = set()


def config_id(ad):
    """the configuration directory of an adapter, as the writers name it: the adapter without "adapter_" or "pb_",
    "_" as "-" (write_configs_<kind>.py slug())"""
    return re.sub(r"^(adapter|pb)_", "", ad).replace("_", "-")


def run_date(rec):
    """the UTC date of a record's earliest run, the date its result file carries (write_configs_<kind>.py): the earliest
    time of its images' runs; a record without runs (protobuf-bench/1) its images' times; else its own time"""
    ims = rec.get("images") if isinstance(rec.get("images"), list) else []
    t = [r["time"] for im in ims if isinstance(im, dict) for r in (im.get("runs") or []) if isinstance(r, dict) and "time" in r]
    if not t:
        t = [im["time"] for im in ims if isinstance(im, dict) and "time" in im]
    if not t and isinstance(rec.get("time"), str):
        t = [rec["time"]]
    return min(t)[:10] if t else None


def out_pattern(recs):
    """a series' record path in the tree's layout (its alternative with {A}), as a regular expression over OUT's
    relative paths: groups fb and a"""
    r = next((x for x in reversed(recs) if "{A}" in x), None)
    if r is None:
        return None
    rx = re.escape(r).replace(re.escape("{FB}"), "(?P<fb>[a-z0-9]+)").replace(re.escape("{A}"), "(?P<a>[^/]+)")
    return re.compile("^" + rx.replace(re.escape("*"), "[^/]+") + "$")


def lay(src, dst, wt):
    """dst from src's bytes; a dst that exists with the same bytes is left as it is; with other bytes: False (an
    existing record is never rewritten)"""
    b = open(src, "rb").read() if not isinstance(src, bytes) else src
    if os.path.exists(dst):
        if open(dst, "rb").read() == b:
            print(f"{os.path.relpath(dst, wt)}\t(there already, the same bytes)")
            return True
        return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "wb").write(b)
    print(os.path.relpath(dst, wt))
    return True


def place_records(wt, lib, kind, d, out, tag):
    """the records of LIB's adapters in OUT into their places: each series' place rule (fixed: the unit's
    files/records/... as made; dated:<dir>: the configuration's configs/<id>/records/<dir>-<date>/<board>.json, <date>
    the record's run_date(), and tools.txt beside it, the tools tag). A record of no series is laid as fixed. Exit 3
    (update.sh: stop f) when a dated record or its tools.txt is there with other bytes"""
    ads = set(adapters_of(wt, lib, kind))
    pats = []
    for (name, build, recs), (_, pl, _, _) in zip(series(d), entries(d)):
        if pl != "fixed" and not re.fullmatch(r"dated:[a-z0-9][a-z0-9-]*", pl):
            print(f"kinds: place: {kind} series {name}: place rule {pl!r} (fixed or dated:<dir>)")
            return 2
        pats.append((name, pl, out_pattern(recs)))
    # (tools-v1.21.24) the kind's sizes records per configuration: "sizes_record RECORD PLACE DATE"
    sizes = []
    for v in d.get("sizes_record", []):
        w = v.split("\t")
        if len(w) != 3 or not w[1].startswith("dated:") or not (w[2] == "own" or w[2] in {n for n, _, _ in series(d)}):
            print(f"kinds: place: {kind}: a sizes_record entry is RECORD<TAB>dated:<dir><TAB>own|<series>: {v}")
            return 2
        sizes.append((w[1], out_pattern([w[0]]), w[2]))
    alts = {n: recs for n, _, recs in series(d)}
    clash = []
    for f in sorted(glob.glob(os.path.join(out, "records", "**", "*.json"), recursive=True)):
        rel = os.path.relpath(f, out)
        sz = next(((pl, m, by) for pl, rx, by in sizes for m in [rx.match(rel)] if m), None)
        if sz:
            pl, m, by = sz
            ad, fb = m.group("a"), m.group("fb")
            if ad not in ads:
                continue
            rec = json.load(open(f))
            if len(rec.get("rows") or {}) != 1:
                print(f"kinds: place: {rel}: a sizes record of one configuration holds {len(rec.get('rows') or {})} rows")
                return 2
            if by == "own":
                day = run_date(rec)
            else:   # the date of the adapter's record of that series on the board, of the same bench commit
                fx = next((x for x in reversed(alts[by]) if "{A}" in x), "")
                cands = [json.load(open(g)) for g in sorted(glob.glob(os.path.join(out, fx.format(FB=fb, A=ad))))]
                cands = [c for c in cands if c.get("bench_commit") == rec.get("bench_commit")]
                day = min(run_date(c) for c in cands) if cands and all(run_date(c) for c in cands) else None
            if not day:
                print(f"kinds: place: {rel}: no date ({'its own time' if by == 'own' else 'no ' + by + ' record of its bench commit on ' + fb})")
                return 2
            u = unit_of(wt, lib, kind, ad)
            dd = os.path.join(u, "configs", config_id(ad), "records", f"{pl[6:]}-{day}")
            if not lay(f, os.path.join(dd, f"{fb}.json"), wt):
                clash.append(os.path.relpath(os.path.join(dd, f"{fb}.json"), wt))
            if not lay(f"{tag}\n".encode(), os.path.join(dd, "tools.txt"), wt):
                clash.append(os.path.relpath(os.path.join(dd, "tools.txt"), wt))
            continue
        # a held configuration's record (records/<kind>/held/..., read only where a tree holds its unit) keeps the fixed
        # form: its held state is its path
        hit = None if "/held/" in "/" + rel else \
            next(((n, pl, m) for n, pl, rx in pats if rx is not None for m in [rx.match(rel)] if m), None)
        ad = hit[2].group("a") if hit else os.path.basename(f)[:-5]
        if ad not in ads:
            continue
        u = unit_of(wt, lib, kind, ad)
        if hit and hit[1].startswith("dated:"):
            fb = hit[2].group("fb")
            rec = json.load(open(f))
            day = run_date(rec)
            if fb not in BOARDS or rec.get("adapter") != ad or not day:
                print(f"kinds: place: {rel}: board {fb}, adapter {rec.get('adapter')}, date {day}: not a {hit[0]} record of {ad}")
                return 2
            dd = os.path.join(u, "configs", config_id(ad), "records", f"{hit[1][6:]}-{day}")
            if not lay(f, os.path.join(dd, f"{fb}.json"), wt):
                clash.append(os.path.relpath(os.path.join(dd, f"{fb}.json"), wt))
            if not lay(f"{tag}\n".encode(), os.path.join(dd, "tools.txt"), wt):
                clash.append(os.path.relpath(os.path.join(dd, "tools.txt"), wt))
        else:
            dst = os.path.join(u, "files", rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "wb").write(open(f, "rb").read())
            PLACED_FIXED.add(u)
            print(os.path.relpath(dst, wt))
    for c in clash:
        print(f"STOP: {c} is there with other bytes (an existing record is never rewritten: a second run of the "
              "configuration on the same UTC day)")
    return 3 if clash else 0


def named():
    """(tools-v1.21.25) the kinds with their own planning: a descriptor naming a planner (and a driver and a placer)"""
    return [k for k in sorted(os.listdir(os.path.join(TOOLS, "kinds")))
            if os.path.isfile(os.path.join(TOOLS, "kinds", k, "update.tsv")) and one(descriptor(TOOLS, k), "planner")]


def adapters_from(wt, lib, kind):
    """(tools-v1.21.25) a kind's adapters by its adapters_from field: "configs.txt", the second tab field's first word of
    each line of its units' frag <base>/configs.txt that begins with "adapter" (as cut -f2 | awk '{print $1}' | grep
    '^adapter' | sort -u)"""
    d = descriptor(wt, kind)
    if one(d, "adapters_from") != "configs.txt":
        sys.exit(f"kinds: {kind}: adapters_from {one(d, 'adapters_from')!r} (configs.txt)")
    out = set()
    for f in glob.glob(os.path.join(wt, "libs", lib, "*", "*", "frag", one(d, "base"), "configs.txt")):
        for line in open(f).read().split("\n"):
            fs = line.split("\t")
            w = (fs[1] if len(fs) > 1 else line).split()
            if w and w[0].startswith("adapter"):
                out.add(w[0])
    return sorted(out)


def registry():
    """(tools-v1.21.28) [(kind, descriptor)] of every kind with a descriptor, by its order field: the shared tools'
    lists (check-lib.sh's and prove.sh's verify scripts, listing.sh's series, readinv.py's maps, lib-mirror.py's locks)
    are made from them in this order"""
    out = []
    for k in sorted(os.listdir(os.path.join(TOOLS, "kinds"))):
        if os.path.isfile(os.path.join(TOOLS, "kinds", k, "update.tsv")):
            d = descriptor(TOOLS, k)
            out.append((int(one(d, "order", "999")), k, d))
    return [(k, d) for _, k, d in sorted(out)]


def reg_verify():
    """[(series, script, libs variable, its default)]: each series' verify script and the kind's libraries"""
    out, seen = [], set()
    for k, d in registry():
        lf = (one(d, "libs_from", "VL_LIBS_FROM\t") + "\t").split("\t")
        for v in d.get("verify", []):
            series, script = v.split("\t")[:2]
            if series in seen:
                sys.exit(f"kinds: the series {series} in two descriptors")
            seen.add(series)
            out.append((series, script, lf[0], lf[1].replace("~", os.path.expanduser("~"), 1) if lf[1].startswith("~") else lf[1]))
    return out


def reg_readinv():
    """[(map glob, compile dir, /work's meaning, lock, [tables], records dir)] (readinv.py's SERIES, its RECDIR)"""
    dash = lambda x: "" if x == "-" else x   # noqa: E731
    out = []
    for k, d in registry():
        for v in d.get("readinv", []):
            m, c, w, lock, rd, tables = v.split("\t")
            out.append((m, dash(c), dash(w), lock, tables.split(), rd))
    return out


def reg_list(field):
    """the values of a field over every descriptor, in order"""
    return [v for k, d in registry() for v in d.get(field, [])]


def own_files(name):
    """(tools-v1.21.28) the kinds' own rows of a shared table: kinds/<kind>/NAME, in the registry's order"""
    return [p for k, _ in registry() for p in [os.path.join(TOOLS, "kinds", k, name)] if os.path.isfile(p)]


def main(a):
    cmd = a[0] if a else ""
    if cmd == "registry":   # verify | dirs | locks: the shared tools' lists, tab-separated, one per line
        what = a[1] if len(a) > 1 else ""
        if what == "verify":
            for x in reg_verify():
                print("\t".join(x))
        elif what == "dirs":
            for v in reg_list("series_dir"):
                print(v if v.count("\t") == 2 else v + "\t")
        elif what == "locks":
            for v in reg_list("lock"):
                print(v)
        else:
            sys.exit("kinds.py registry verify|dirs|locks")
        return 0
    if cmd == "named":   # the kinds with their own planning, one per line
        for k in named():
            print(k)
        return 0
    if cmd == "adapters":   # WT LIB KIND: a named kind's adapters, a comma list
        print(",".join(adapters_from(a[1], a[2], a[3])))
        return 0
    if cmd == "list":
        tree, lib = a[1:3]
        own = set(named())
        for k in sorted(os.listdir(os.path.join(tree, "libs", lib))):
            if k not in own and os.path.isfile(os.path.join(TOOLS, "kinds", k, "update.tsv")):
                ads = adapters_of(tree, lib, k)
                if ads:
                    print(k, ",".join(ads))
        return 0
    if cmd == "get":
        tree, kind, field = a[1:4]
        for v in descriptor(tree, kind).get(field, []):
            print(v)
        return 0
    if cmd == "carry":
        tree, kind, ads = a[1], a[2], [x for x in a[3].split(",") if x]
        rows, missing = carry(tree, kind, ads)
        for ad, name, fb, r, n, f, same in rows:
            print(f"{ad} {name} {fb}: {r} recorded ({f}), {n} built: {'carried, byte-identical' if same else 'DIFFERS'}")
        for ad in missing:
            print(f"{ad}: no stored record to carry")
        return 3 if missing or not all(x[-1] for x in rows) else 0
    if cmd == "norecord":   # those of the adapters with no stored record of the kind on any board, a comma list
        tree, kind, ads = a[1], a[2], [x for x in a[3].split(",") if x]
        print(",".join(x for x in ads if not recorded(tree, kind, x)))
        return 0
    if cmd == "first":
        tree, kind, ads = a[1], a[2], [x for x in a[3].split(",") if x]
        for ad in ads:   # a first measurement is of a configuration without a record (tools-v1.21.37)
            f = recorded(tree, kind, ad)
            if f:
                sys.exit(f"kinds.py first: {ad} has a stored record ({os.path.relpath(f, tree)}): not a first measurement")
        for ad in ads:
            for name, build, _ in series(descriptor(tree, kind)):
                for fb in BOARDS:
                    n = built(tree, kind, build, fb, ad)[0].get(ad, set())
                    if n:
                        print(f"{ad} {name} {fb}: no stored record, {len(n)} built (a first measurement): DIFFERS")
        return 0
    if cmd == "again":   # TREE KIND ADS BOARDS: for kind-first.sh --again, what is measured again on the named boards
        tree, kind, ads, fbs = a[1], a[2], [x for x in a[3].split(",") if x], a[4].split(",")
        bad = [x for x in fbs if x not in BOARDS]
        if bad:
            sys.exit(f"kinds.py again: no board {bad}")
        lacks = []
        for ad in ads:
            for name, build, recs in series(descriptor(tree, kind)):
                for fb in BOARDS:
                    n = built(tree, kind, build, fb, ad)[0].get(ad, set())
                    fs = records_of(tree, recs, fb, ad)[-1:]   # the newest: the dated directories sort by date
                    if not n:
                        continue
                    if fb not in fbs:
                        if not fs:
                            lacks.append(f"{ad} {name} {fb}")
                        continue
                    r = shas(json.load(open(fs[0])), set()) if fs else set()
                    of = f"{len(r)} recorded ({os.path.relpath(fs[0], tree)})" if fs else "no stored record"
                    print(f"{ad} {name} {fb}: {of}, {len(n)} built: {'carried, byte-identical' if r and r == n else 'DIFFERS'}")
        if lacks:
            sys.exit("kinds.py again: no stored record on a board that is not named: " + "; ".join(lacks))
        return 0
    if cmd == "others":
        tree, kind, ads = a[1], a[2], set(x for x in a[3].split(",") if x)
        d = descriptor(tree, kind)
        others = set()
        for name, build, recs in series(d):
            for fb in BOARDS:
                _, bundles = built(tree, kind, build, fb)
                mine = set().union(*[bundles.get(x, set()) for x in ads]) if ads else set()
                others |= {x for x, bs in bundles.items() if x not in ads and bs & mine}
        rows, _ = carry(tree, kind, sorted(others))
        # a record stays at the tools version it names, so an image can differ from it through the tools alone: with BASE,
        # the same tree without this library's change and built, such an image is compared with BASE's
        base = a[4] if len(a) > 4 else None
        bld = {name: build for name, build, _ in series(d)}
        moved, asbase = {}, 0
        for ad, name, fb, r, n, f, same in rows:
            if same:
                continue
            new = built(tree, kind, bld[name], fb, ad)[0].get(ad)
            if base and new and new == built(base, kind, bld[name], fb, ad)[0].get(ad):
                asbase += 1
            else:
                moved.setdefault(owner(tree, kind, ad), []).append(f"{ad} {name} {fb}")
        nm = sum(len(v) for v in moved.values())
        print(f"independence: {len(others)} other adapters in the bundles of {','.join(sorted(ads))}, "
              f"{len(rows)} records compared, {nm} moved"
              + (f" ({len(rows) - asbase - nm} as their records, {asbase} not as their records but the same without this library's change)" if base else ""))
        for lib, what in sorted(moved.items()):
            print(f"MOVED: {lib}: {'; '.join(what)}")
        return 3 if moved else 0
    if cmd == "plan":
        tree, kind, ads, carry_out = a[1], a[2], set(x for x in a[3].split(",") if x), a[4]
        d = descriptor(tree, kind)
        differs = set()
        for line in open(carry_out):
            m = re.match(r"(\S+) (\S+) (\S+): .* DIFFERS$", line.strip())
            if m and m.group(1) in ads:
                differs.add((m.group(1), m.group(2), m.group(3)))
        stub = one(d, "boot_stub", "no") == "yes"
        for fb in BOARDS:
            bs = set()
            for name, build, _ in series(d):
                _, bundles = built(tree, kind, build, fb)
                for ad in ads:
                    if (ad, name, fb) in differs:
                        bs |= {f"{name}:{b}" for b in bundles.get(ad, set())}
            n = len(bs) + (1 if bs and stub else 0)
            print(f"{fb} {n} {','.join(sorted(bs)) or '-'}{' boot stub' if bs and stub else ''}")
        return 0
    if cmd == "runners":   # the distinct (runner, records) pairs of the kind's series, one per line
        tree, kind = a[1:3]
        seen = []
        for name, place, runner, rec in entries(descriptor(tree, kind)):
            if (runner, rec) not in seen:
                seen.append((runner, rec))
                print(f"{runner}\t{rec}")
        return 0
    if cmd == "place":
        wt, lib, kind, out, mc, tag = a[1:7]
        d = descriptor(wt, kind)
        rc = place_records(wt, lib, kind, d, out, tag)
        if rc:
            return rc
        head = one(d, "tools_txt", "no")
        if head != "no" and any(p == "fixed" for _, p, _, _ in entries(d)):
            for u in sorted(PLACED_FIXED):
                for c in sorted(glob.glob(os.path.join(u, "configs", "*"))):
                    p = os.path.join(c, "records", "tools.txt")
                    os.makedirs(os.path.dirname(p), exist_ok=True)
                    open(p, "w").write(f"{head}\n{mc[:12]} {tag}\n")
                    print(os.path.relpath(p, wt))
        return 0
    if cmd == "slots":
        tree, wt, lib, kind, before = a[1:6]
        d = descriptor(tree, kind)
        table = one(d, "slot_table", "slots.txt")
        new = open(os.path.join(tree, "kinds", kind, table)).read().splitlines()
        old = open(before).read().splitlines()
        ads = set(adapters_of(wt, lib, kind))
        gone = [l for l in old if l not in set(new)]
        came = [l for l in new if l not in set(old)]
        if not gone and not came:
            print("unchanged")
            return 0
        foreign = {}
        for l in gone + came:
            w = l.split()
            if not l.startswith("#") and w and w[0] not in ads:
                foreign.setdefault(owner(tree, kind, w[0]), []).append(w[0])
        if foreign:
            for o, w in sorted(foreign.items()):
                print(f"MOVED: {o}: slot lines of {', '.join(sorted(set(w)))}")
            return 3
        mine = [l for l in new if not l.startswith("#") and l.split() and l.split()[0] in ads]
        frags = sorted(glob.glob(os.path.join(wt, "libs", lib, kind, "*", "frag", "kinds", kind, table)))
        if len(frags) != 1:
            print(f"slots: {len(frags)} frag files of {table} for {lib} (one wanted)")
            return 2
        fr = open(frags[0]).read().splitlines()
        keys = [l.split("\t", 1)[0] for l in fr if "\t" in l]
        if not keys:
            print(f"slots: {frags[0]} has no keyed line to take the anchor from")
            return 2
        anchor = re.match(r"(\d{6})", keys[0]).group(1)
        open(frags[0], "w").write("".join(f"{anchor}-{lib}-{i + 1:02d}\t{l}\n" for i, l in enumerate(mine)))
        for l in gone:
            print(f"- {l}")
        for l in came:
            print(f"+ {l}")
        return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
