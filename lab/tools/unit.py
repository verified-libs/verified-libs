#!/usr/bin/env python3
"""Hold a unit from publication, or show it again: one command (lab/plans/2026-12-04-workflow.md, step 3.3).

Usage: python3 -I lab/tools/unit.py hold UNIT --until DATE --pointer TEXT [--note TEXT] [--no-generators]
       python3 -I lab/tools/unit.py unhold UNIT [--note TEXT] [--contract-run FILE] [--no-generators]
       python3 -I lab/tools/unit.py release FINDING [--maintainer-ok DATE]
         (a finding from the findings register's held twin to its public file, after an unhold: release() below)
UNIT is a unit of units/status.tsv (e.g. rb/ece-ringbuffer, timers/zephyr-k_timer, protobuf/roo_pb). It changes the
working tree only; nothing is committed. What it does, in this order:
  1. units/status.tsv: the unit's line held (until, pointer to its finding: no finding words, the note) or shown;
  2. its records (the ledger map's names for the unit: every records/<kind>/.../<key>.json, the Protocol
     Buffers host record among them) moved under its kind's held path, records/<kind>/held/..., or back;
  3. site/embargo-paths.txt: the kind's held path added where it is not there (a held path stays when the last held
     record leaves it: an empty path is harmless);
  4. the ledger (lab/tools/ledgerfiles.py): the moved records' entries renamed (held/ in their names, or out of
     them), unchanged otherwise, written into the files the new maps give (units.py ledger-map);
  5. the generated lists (units.py write: site/data/hold.txt, protobuf-held.txt, held-names.txt);
  5a. a ring-buffer unit: its capability entries (site/data/capabilities.json, which every shown configuration
     needs) moved to the held twin site/data/capabilities-held.json (an embargo path) or back; an unhold with no
     entry in either stops before it changes anything (the entry is written by hand first);
  5b. a ring-buffer unit: the one-core contract check's data (site/data/contract.json, verify/contract/summary.py,
     which leaves out the configurations of site/data/hold.txt): made again from the stored run
     (summary.py --stored, verify/contract/held/runs) with the hold list as it now is; --contract-run FILE uses
     another run's output (at the commit and date contract.json names); without either, a hold takes the entries out
     as summary.py does and an unhold leaves contract.json as it is;
  6. the site's generators (--no-generators leaves them): gen_libdata.py (lab host: it reads ~/lab-runs), the
     results, CRC, pools, timers and Protocol Buffers data and tables, the kinds page;
  6b. the prose counts (prose_counts.py --write: after 5b and 6, it counts from contract.json and libs.json);
  7. it prints what is left by hand: the hand-written places that name the unit (units.py names), and the steps the
     command does not take.
Then: pre-flight (lab/tools/preflight.py), the pages' remaining sentences, a commit, the full test.
"""
import json
import os
import re
import subprocess
import sys

ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
sys.path.insert(0, os.path.join(ROOT, "lab/tools"))
import ledgerfiles   # noqa: E402

STATUS = os.path.join(ROOT, "units/status.tsv")
# in the order of what they read: the kinds' data first (gen_libdata.py reads protobuf.json and contract.json), the
# ring buffers' libs.json next, the tables and the kinds page (libs.json, protobuf.json) last
GENERATORS = [["site/crc_data.py", "--write"], ["site/pools_data.py", "--write"], ["site/timers_data.py", "--write"],
              ["site/protobuf_data.py", "--write"], ["site/protobuf_data.py", "--page", "--write"],
              ["site/gen_libdata.py"], ["site/results_tables.py"],
              ["site/pools_tables.py", "--write", "site/content/results-pools.md"],
              ["site/timers_tables.py", "--write", "site/content/results-timers.md"], ["site/kinds_page.py", "--write"]]
NOT_DONE = ["a published finding of the unit (site/site.conf PUBLISH_FINDINGS, site/gen_libdata.py OTHER_KIND_FINDINGS): "
            "taken out by hand before a hold (gen_libdata.py refuses a published finding whose configuration is held), "
            "put back by hand after an unhold, with its findings page",
            "a Protocol Buffers library's licence and repository: between site/data/protobuf-held.json (held) and "
            "site/protobuf_data.py's LIB (shown), by hand",
            "a kind's held sources and tables (kinds/protobuf/held: adapter, configs/slots/libs.lock lines, generators, "
            "expected sets; kinds/timers/held/claims.tsv): moved by hand, with their checks (hostrun, check_claims)",
            "the pages' sentences that name it (the list above), its change-log entry, its findings page, the MCP data",
            "a finding's held words (site/held-names.txt via the unit's held-names column, site/embargo.txt): written "
            "into units/status.tsv and site/embargo.txt by hand",
            "the records' ledger entries made again (image-ledger.py) where the sources changed with it"]


def run(*cmd):
    r = subprocess.run([sys.executable, "-I", *cmd], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"{' '.join(cmd)} rc {r.returncode}:\n" + (r.stdout + r.stderr)[-2000:])
    return r.stdout


def git(*a):
    return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, check=True).stdout


def set_status(unit, status, until, pointer, note):
    lines = open(STATUS).read().split("\n")
    for i, ln in enumerate(lines):
        f = ln.split("\t")
        if f[0] == unit and not ln.startswith("#"):
            old = f[4]
            f[4] = status
            if until is not None:
                f[5] = until
            if pointer is not None:
                f[6] = pointer
            if note:
                f[9] = note
            lines[i] = "\t".join(f)
            open(STATUS, "w").write("\n".join(lines))
            return old
    sys.exit(f"no unit {unit} in units/status.tsv")


def unit_records(unit, held):
    """[(kind, record path)] of the unit's records in the tree, by the ledger maps (the unit's file name is the part
    of its id after the kind), under held paths (held) or not"""
    slug = unit.split("/", 1)[1]
    keys = {(k, key) for (hd, k, key), u in ledgerfiles.maps(ROOT).items() if u == slug and (hd is not None) == held}
    out = []
    for kind, key in sorted(keys):
        for f in git("ls-files", f"records/{kind}").split():
            rest = f[len(f"records/{kind}/"):]
            if os.path.basename(f) == key + ".json" and rest.startswith("held/") == held and "/ledger/" not in f:
                out.append((kind, f))
    return out   # the Protocol Buffers host record (records/protobuf/host/<key>.json) among them


def move(path, to_held):
    kind = path.split("/")[1]
    rest = path[len(f"records/{kind}/"):]
    new = f"records/{kind}/held/{rest}" if to_held else f"records/{kind}/{rest[len('held/'):]}"
    os.makedirs(os.path.dirname(os.path.join(ROOT, new)), exist_ok=True)
    git("mv", path, new)
    return new


def contract(unit_kind, to_held, run_file):
    """5b: site/data/contract.json after a ring-buffer unit's hold or unhold"""
    if unit_kind != "ring buffers":
        return None
    p = os.path.join(ROOT, "site/data/contract.json")
    if not run_file and os.path.exists(os.path.join(ROOT, "verify/contract/held/runs")):
        # the run contract.json is made from, kept in the tree (verify/contract/summary.py STORED): made again from it,
        # with the hold list as it now is
        return "site/data/contract.json: " + run("verify/contract/summary.py", "--stored", "--json",
                                                 "site/data/contract.json").strip().splitlines()[-1]
    hold = {re.sub(r" \((C\+\+|C|Rust)\)$", "", ln.strip()) for ln in open(os.path.join(ROOT, "site/data/hold.txt"))
            if ln.strip() and not ln.startswith("#")}
    d = json.load(open(p))
    if to_held:
        gone = [n for n in d["configs"] if n in hold]
        for n in gone:
            d["trials"] -= d["configs"].pop(n)["trials"]
        if gone:
            with open(p, "w") as fh:
                json.dump(d, fh, indent=1, ensure_ascii=False)   # as summary.py writes it (no newline at the end)
        return f"site/data/contract.json: {len(gone)} entries taken out ({', '.join(gone) or 'none'}), {d['trials']} trials"
    if not run_file:
        return ("site/data/contract.json: as it was (no stored run, no --contract-run): the unit has no contract "
                "verdict on the pages until verify/contract/summary.py is run again over the run's output")
    cmd = ["verify/contract/summary.py", os.path.abspath(run_file), "--commit", d["commit"], "--date", d["date"],
           "--json", "site/data/contract.json"] + (["--single"] if d.get("interrupts_per_call") == 1 else [])
    return "site/data/contract.json: " + run(*cmd).strip().splitlines()[-1]


CAPS = "site/data/capabilities.json"
CAPS_HELD = "site/data/capabilities-held.json"


def caps_load(path):
    return json.load(open(os.path.join(ROOT, path)))


def caps_save(path, d):
    with open(os.path.join(ROOT, path), "w") as fh:
        fh.write(json.dumps(d, indent=1, ensure_ascii=False))   # as the file is written (no newline at the end)


def caps_missing(configs):
    """an unhold's configurations whose capability entry is in neither file"""
    if not os.path.exists(os.path.join(ROOT, CAPS)):
        return []
    have = set(caps_load(CAPS)["configurations"]) | set(caps_load(CAPS_HELD)["configurations"])
    return [c for c in configs if c not in have]


def caps_move(configs, to_held):
    """5c: a ring-buffer unit's capability entries from site/data/capabilities.json to its held twin (with the entry
    it followed, '_after') or back (after that entry if it is there, else at the end)"""
    if not os.path.exists(os.path.join(ROOT, CAPS)):
        return None
    pub, held = caps_load(CAPS), caps_load(CAPS_HELD)
    pc, hc = pub["configurations"], held["configurations"]
    moved = []
    for c in configs:
        if to_held and c in pc:
            keys = list(pc)
            i = keys.index(c)
            hc[c] = dict(pc.pop(c), _after=keys[i - 1] if i else None)
            moved.append(c)
        elif not to_held and c in hc:
            e = dict(hc.pop(c))
            held_here = "_after" in e   # moved here by a hold (else written here by hand: it goes at the end)
            after = e.pop("_after", None)
            items = list(pc.items())
            keys = [k for k, _ in items]
            if held_here and after is None:
                pos = 0
            elif held_here and after in pc:
                pos = keys.index(after) + 1
            else:
                pos = len(items)
            items.insert(pos, (c, e))
            pc.clear()
            pc.update(items)
            moved.append(c)
    caps_save(CAPS, pub)
    caps_save(CAPS_HELD, held)
    return f"capabilities: {len(moved)} entries moved " + ("to site/data/capabilities-held.json" if to_held else
                                                         "back to site/data/capabilities.json")


REG_PUBLIC, REG_TWIN = "verify/findings/register.tsv", "lab/held/findings-register.tsv"
RELEASE_BY_HAND = ["the finding page's status paragraph (verify/findings/<id>/README.md): released, the date and why "
                   "(the date passed, or the maintainer's agreement)",
                   "the comment lines left above the removed lines of site/embargo-paths.txt and site/embargo.txt",
                   "a library held whole (no unit): its names in site/held-names.txt, its held paths",
                   "the anchor line in lab/held/finding-anchors.tsv (kept while the defect is open upstream)",
                   "the change-log entry; the overview on findings.html is generated from the register"]


def register():
    """lab/tools/findings-register.py as a module (its file name has a hyphen)"""
    import importlib.util
    spec = importlib.util.spec_from_file_location("findings_register", os.path.join(ROOT, "lab/tools/findings-register.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def release(fid, rest):
    """Move finding FID from the held twin of the findings register to its public file (the reviewer's design,
    2026-12-05). Refuses, and changes nothing, unless the twin has the row, the public file does not, the row's
    unit (if it has one) is shown in units/status.tsv, the embargo date has passed or --maintainer-ok DATE names the
    maintainer's agreement, and the row's reported, channel, state, state_date and what are filled. Then: the row to
    the public file with embargo_until '-'; a finding with a folder under verify/findings: its lines out of
    site/embargo-paths.txt, its id into PUBLISH_FINDINGS (site/site.conf), its page cell set; the unit's embargoed
    words out of site/embargo.txt and its embargo column '-'. The register's check and units.py check must pass
    after it, or every file is put back as it was."""
    import datetime
    ok = None
    while rest:
        k = rest.pop(0)
        if k == "--maintainer-ok" and rest:
            ok = rest.pop(0)
        else:
            sys.exit(__doc__)
    reg = register()
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    paths = [REG_TWIN, REG_PUBLIC, "site/embargo-paths.txt", "site/embargo.txt", "site/site.conf", "units/status.tsv"]
    before = {p: open(os.path.join(ROOT, p), encoding="utf-8").read() for p in paths}
    tl = before[REG_TWIN].split("\n")
    i = next((n for n, ln in enumerate(tl) if not ln.startswith("#") and ln.split("\t")[0] == fid), None)
    if i is None:
        sys.exit(f"release: no finding {fid} in {REG_TWIN}")
    if any(ln.split("\t")[0] == fid for ln in before[REG_PUBLIC].split("\n") if not ln.startswith("#")):
        sys.exit(f"release: {fid} is in {REG_PUBLIC} already")
    row = dict(zip(reg.COLS, tl[i].split("\t")))
    unit = row["unit"]
    st = None
    if unit != "-":
        st = next((ln.split("\t") for ln in before["units/status.tsv"].split("\n")
                   if not ln.startswith("#") and ln.split("\t")[0] == unit), None)
        if st is None:
            sys.exit(f"release: {fid}: its unit {unit} is not in units/status.tsv")
        if st[4] != "shown":
            sys.exit(f"release: {fid}: its unit {unit} is '{st[4]}' in units/status.tsv: unhold it first "
                     f"(lab/tools/unit.py unhold {unit})")
    if ok is not None:
        if not reg.DATE.match(ok) or ok > today:
            sys.exit(f"release: --maintainer-ok {ok!r} is not a date up to today ({today})")
    elif not reg.DATE.match(row["embargo_until"]) or row["embargo_until"] > today:
        sys.exit(f"release: {fid}: its embargo runs until {row['embargo_until'] or '(empty)'}; before that only with "
                 f"--maintainer-ok DATE (the maintainer's agreement)")
    empty = [k for k in ("reported", "channel", "state", "state_date", "what") if row[k] in ("", "-")]
    if empty:
        sys.exit(f"release: {fid}: fill {', '.join(empty)} in {REG_TWIN} first")
    folder = f"verify/findings/{fid}"
    has_page = os.path.isfile(os.path.join(ROOT, folder, "README.md"))
    try:
        row["embargo_until"] = "-"
        if has_page:
            row["page"] = folder + "/README.md"
        del tl[i]
        open(os.path.join(ROOT, REG_TWIN), "w", encoding="utf-8").write("\n".join(tl))
        pub = before[REG_PUBLIC]
        pub = (pub if pub.endswith("\n") else pub + "\n") + "\t".join(row[k] for k in reg.COLS) + "\n"
        open(os.path.join(ROOT, REG_PUBLIC), "w", encoding="utf-8").write(pub)
        print(f"register: {fid} moved from {REG_TWIN} to {REG_PUBLIC}")
        if has_page:
            ep = before["site/embargo-paths.txt"].split("\n")
            keep = [ln for ln in ep if not (ln.strip() == folder or ln.strip().startswith(folder + "/"))]
            open(os.path.join(ROOT, "site/embargo-paths.txt"), "w", encoding="utf-8").write("\n".join(keep))
            print(f"site/embargo-paths.txt: {len(ep) - len(keep)} lines of {folder} removed")
            conf = before["site/site.conf"].split("\n")
            for n, ln in enumerate(conf):
                if ln.startswith("PUBLISH_FINDINGS="):
                    fs = [f for f in ln.split("=", 1)[1].split(",") if f.strip()]
                    conf[n] = "PUBLISH_FINDINGS=" + ",".join(fs + [fid])
                    break
            else:
                raise SystemExit("release: no PUBLISH_FINDINGS line in site/site.conf")
            open(os.path.join(ROOT, "site/site.conf"), "w", encoding="utf-8").write("\n".join(conf))
            print(f"site/site.conf: {fid} added to PUBLISH_FINDINGS")
        if st is not None and st[8] not in ("", "-"):
            # a word another unit still owns stays (the Protocol Buffers units share theirs)
            others = {w.strip().lower() for ln in before["units/status.tsv"].split("\n") if not ln.startswith("#")
                      and len(ln.split("\t")) > 8 and ln.split("\t")[0] != unit for w in ln.split("\t")[8].split(";")}
            words = {w.strip().lower() for w in st[8].split(";") if w.strip()} - others
            el = before["site/embargo.txt"].split("\n")
            keep = [ln for ln in el if ln.startswith("#") or ln.strip().lower() not in words]
            open(os.path.join(ROOT, "site/embargo.txt"), "w", encoding="utf-8").write("\n".join(keep))
            sl = before["units/status.tsv"].split("\n")
            for n, ln in enumerate(sl):
                f = ln.split("\t")
                if not ln.startswith("#") and f[0] == unit:
                    f[8] = "-"
                    sl[n] = "\t".join(f)
            open(os.path.join(ROOT, "units/status.tsv"), "w", encoding="utf-8").write("\n".join(sl))
            print(f"site/embargo.txt: {len(el) - len(keep)} words of {unit} removed; its embargo column '-'")
        bad = reg.check(ROOT)
        if bad:
            raise SystemExit("release: the register's check fails after the move:\n  " + "\n  ".join(bad))
        r = subprocess.run([sys.executable, "-I", "lab/tools/units.py", "check"], cwd=ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit("release: units.py check fails after the move:\n" + (r.stdout + r.stderr)[-2000:])
    except BaseException:
        for p, text in before.items():
            open(os.path.join(ROOT, p), "w", encoding="utf-8").write(text)
        print("release: every file put back as it was", file=sys.stderr)
        raise
    print("findings register: ok; units.py check: ok")
    print("left by hand:")
    for n in RELEASE_BY_HAND:
        print(f"  - {n}")
    print("then: pre-flight (lab/tools/preflight.py), a commit, the full test")


def main():
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "release":
        return release(a[1], a[2:])
    if len(a) < 2 or a[0] not in ("hold", "unhold"):
        sys.exit(__doc__)
    what, unit, rest = a[0], a[1], a[2:]
    opt = {}
    gens = "--no-generators" not in rest
    rest = [x for x in rest if x != "--no-generators"]
    while rest:
        k = rest.pop(0)
        if k in ("--until", "--pointer", "--note", "--contract-run") and rest:
            opt[k[2:]] = rest.pop(0)
        else:
            sys.exit(__doc__)
    if what == "hold" and not (opt.get("until") and opt.get("pointer")):
        sys.exit("hold needs --until DATE and --pointer TEXT (a pointer to the finding, no finding words)")
    to_held = what == "hold"
    st = next((ln.rstrip("\n").split("\t") for ln in open(STATUS) if ln.split("\t")[0] == unit), None)
    if st is None:
        sys.exit(f"no unit {unit} in units/status.tsv")
    configs = [] if st[3] in ("", "-") else st[3].split(";")
    if st[1] == "ring buffers" and not to_held:
        miss = caps_missing(configs)
        if miss:   # checked before anything changes
            sys.exit("no capability entry for " + ", ".join(miss) + ": write it first, in site/data/capabilities-held.json "
                     "(the form of site/data/capabilities.json; site/content/method.md#capabilities), then unhold")
    # the ledger before the move: its entries and the head of its files
    files = ledgerfiles.read(None, ROOT)
    head = {k: v for k, v in files[0][1].items() if k != "records"} if files else None
    union = ledgerfiles.union(None, ROOT)
    recs = unit_records(unit, held=not to_held)
    old = set_status(unit, "held" if to_held else "shown", opt.get("until") if to_held else "-",
                     opt.get("pointer") if to_held else "-", opt.get("note"))   # a shown unit has no pointer
    print(f"units/status.tsv: {unit} {old} -> {'held' if to_held else 'shown'}")
    moved, kinds = [], set()
    for kind, f in recs:
        new = move(f, to_held)
        moved.append((f, new))
        kinds.add(kind)
    print(f"records: {len(moved)} moved " + ("to held paths" if to_held else "out of held paths") +
          (f" ({', '.join(sorted(kinds))})" if kinds else ""))
    if to_held:
        ep = os.path.join(ROOT, "site/embargo-paths.txt")
        have = [ln.strip() for ln in open(ep)]
        add = [f"records/{k}/held" for k in sorted(kinds) if f"records/{k}/held" not in have]
        if add:
            with open(ep, "a") as fh:
                fh.write(f"# {unit} held (lab/tools/unit.py): its records and their ledgers\n" + "".join(p + "\n" for p in add))
        print(f"site/embargo-paths.txt: {len(add)} held paths added")
    renamed = 0
    for f, new in moved:
        on, nn = f[len("records/"):], new[len("records/"):]
        if on in union:
            union[nn] = union.pop(on)
            renamed += 1
    run("lab/tools/units.py", "ledger-map")
    if head is not None:
        written = ledgerfiles.write(union, head, ROOT)
        print(f"ledger: {renamed} entries renamed, {len(union)} in {len(written)} files")
    run("lab/tools/units.py", "write")
    if st[1] == "ring buffers":
        cm = caps_move(configs, to_held)
        if cm:
            print(cm)
    print("units.py write: done")
    ukind = next((ln.split("\t")[1] for ln in open(STATUS) if ln.split("\t")[0] == unit), None)
    c = contract(ukind, to_held, opt.get("contract-run"))
    if c:
        print(c)
    if gens:
        for g in GENERATORS:
            if os.path.exists(os.path.join(ROOT, g[0])):
                run(*g)
        print(f"generators: {len(GENERATORS)} run")
    run("lab/tools/prose_counts.py", "--write")   # after contract.json and libs.json (it counts from them)
    print("prose_counts.py --write: done")
    # the result files of reports (reports/**/*.json) are evidence, never edited: not places to change
    places = [p for p in run("lab/tools/units.py", "names", unit).strip().splitlines()
              if not re.match(r"^reports/.*\.json:", p)]
    print(f"left by hand: the {len(places)} hand-written places that name {unit}" + (":" if places else ""))
    for p in places[:60]:
        print(f"  {p}")
    print("and what this command does not do:")
    for n in NOT_DONE:
        print(f"  - {n}")


if __name__ == "__main__":
    main()
