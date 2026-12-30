#!/usr/bin/env python3
"""write_configs_timers.py: the timers kind's part of write_configs.py (`write_configs.py TREE OUT --kind timers`), in
the form of the pools kind's (write_configs_pools.py): one configuration = one row = one directory, configs/<id>/ with
use.json and results/, from the records that exist; nothing measured again, no record changed; the same bytes twice.

Units: libs/<lib>/timers/<unit>/unit.tsv and kinds/timers/ours/unit.tsv (ours). A held unit's records are under the
series' held/ directories (records/timers/held/, records/timers-isr/held/); they are read only where the tree holds
its unit, so its configurations are written only from a tree that joins its held branch, onto that branch.
Configurations are named by their adapter; <id> = the adapter without "adapter_", "_" as "-"; the name from a "name"
row, else kinds/timers/configs.txt.

use.json (vl-use/1) from the unit's use-read.tsv alone:
  contract    {point: {quote, where, class, note}}: each point of the contract (C2, C2a, C3, stop: the answer of a stop): the
              library's own words and where ("contract-<point>" row; none where it states nothing), the class that gives
              it ("-class" row), and our note ("-note" row: our reading, or where we looked); class always, quote or note
  scenarios   {S1|S2: {quote, where, class, note}}: the same for the two interrupt scenarios (S1: the timer interrupt runs the
              expiry while main starts or stops; S2: an interrupt starts or stops)
  interrupts  the first scenario's statement whose class is "within its documentation", else null; concurrent_contexts
              and cores "1" the same
  masks       {quote, where}: takes interrupts off as built
  licence     its short name, from the library's own licence file
  not_timed   {text, where}: why it has no cycles on the boards (our words)
  role        ours only: baseline, row or control; own false (vl-use/1: the project owner's library)
results/<test>-<board>-<mode>-1c-<date>.json (vl-result/1):
  cycles  records/timers/<board>/<adapter>.json, or (tools-v1.21.23) configs/<id>/records/timers-<date>/<board>.json,
          its tools.txt beside it (timers-bench/1): {op: {"on"|"off": {"1"|"10"|"100": [min, max]}}}, the
          range of the means over the placements, first pass (null where none); "run": the record's board, its
          description, clock and where the code ran. Ours "ref": the baseline timed in the same images, per board over
          every record's baseline
  size    records/timers/sizes/<board>.json (timers-sizes/1, a file of every configuration) or a configuration's copy
          of it, or (tools-v1.21.24) the configuration's own dated record, configs/<id>/records/timers-sizes-<date>/
          <board>.json (its tools.txt's tag, source_branch its library's branch): the row's flash_bytes,
          ram_static_bytes, ram_per_alarm_bytes, adapter_per_alarm_bytes, stub_code_bytes, stub_ram_bytes,
          apart_not_linked, on_boards (ours "ref": the record's reference); dated by the board's cycle records of the
          same bench commit (the record holds no time)
  isr     records/timers-isr/<bundle>/<board>/<adapter>.json, or (tools-v1.21.23) configs/<id>/records/
          timers-isr-<date>/<board>.json, its tools.txt beside it (timers-isr/1), one file per scenario (mode S1 or S2): class,
          verdict, trials, faults {text: trials}, irq_wait_cycles {off, on} (the longest), coverage [reached,
          instructions], n_max, bundle, run mode; and swept and irq_wait_over (tools-v1.21.51: what was
          swept per cache state, and what each longest wait is the longest of) where the record has them
A library is tested only in the use its documentation covers (the reviewer's ruling, 2026-12-12): a scenario of class
"outside" or "na" of a library's configuration gets no file; not-migrated-timers.tsv lists it with the reason (the
scenario's statement). Ours keep theirs, but "na". A record whose scenario class and the use file's disagree stops the run.
"""
import glob, json, os, re, sys

FW = {"nrf5340": "nrf5340dk", "rp2350": "pico2", "samd20": "sam-d20-xpro", "stm32g0b1": "nucleo-g0b1re",
      "stm32g474": "nucleo-g474re", "stm32h723": "nucleo-h723zg"}
LANG = {"c": "C", "cpp": "C++", "rust": "Rust"}
NS = (1, 10, 100)
POINTS = ("C2", "C2a", "C3", "stop")   # "stop": the answer of a stop (pending or not); its readable name is page text
CLS = {"within its documentation": "within", "outside its documentation": "outside", "not applicable": "na"}


def slug(ad):
    return re.sub(r"^adapter_", "", ad).replace("_", "-")


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")


def units(tree):
    out = {}
    for u in sorted(glob.glob(os.path.join(tree, "libs/*/timers/*/unit.tsv"))) + \
            sorted(glob.glob(os.path.join(tree, "kinds/timers/ours/unit.tsv"))):
        ud = os.path.relpath(os.path.dirname(u), tree)
        lib = "ours" if ud.startswith("kinds/") else ud.split(os.sep)[1]
        for l in open(u):
            if l.startswith("#") or not l.strip():
                continue
            for c in l.rstrip("\n").split("\t")[3].split(";"):
                if c in out:
                    sys.exit(f"write_configs: {c} in two units ({out[c][1]}, {ud})")
                out[c] = (lib, ud)
    return out


def use_files(tree, U):
    reads = {}
    for ud in sorted({ud for _, ud in U.values()}):
        p = os.path.join(tree, ud, "use-read.tsv")
        if not os.path.isfile(p):
            continue
        for l in open(p):
            if l.startswith("#") or not l.strip():
                continue
            c, field, quote, where = l.rstrip("\n").split("\t")[:4]
            if c not in U or U[c][1] != ud:
                sys.exit(f"write_configs: {p}: {c} is not a configuration of this unit")
            if field in reads.setdefault(c, {}):
                sys.exit(f"write_configs: {p}: {c}: two {field} rows")
            reads[c][field] = {"quote": quote, "where": where}
    ct = {}
    p = os.path.join(tree, "kinds/timers/configs.txt")
    for line in open(p) if os.path.isfile(p) else []:
        f = line.split(None, 2)
        if f and not f[0].startswith("#") and len(f) == 3:
            ct[f[0]] = f[2].strip()
    out = {}
    for c, (lib, ud) in sorted(U.items()):
        rd = reads.get(c, {})
        full = (rd.get("name") or {}).get("quote") or ct.get(c)
        if not full:
            sys.exit(f"write_configs: {c}: no name (a name row or kinds/timers/configs.txt)")
        m = re.search(r" \((C|C\+\+|Rust)\)$", full)
        use = {"schema": "vl-use/1", "config": c, "id": slug(c), "full_name": full, "name": full[:m.start()] if m else full,
               "lang": m.group(1) if m else None, "own": False, "kind": "timers"}
        if (lib == "ours") != ("role" in rd) or rd.get("role", {}).get("quote", "row") not in ("baseline", "row", "control"):
            sys.exit(f"write_configs: {c}: a role row (baseline, row or control) on ours and only there")
        if lib == "ours":
            use["role"] = rd["role"]["quote"]

        def point(f):   # a quote holds only the library's words; a point it states nothing on keeps its class and
            if f + "-class" not in rd:   # a note of where we looked (the reviewer, 2026-12-12)
                if f in rd or f + "-note" in rd:
                    sys.exit(f"write_configs: {c}: {f} without its class row")
                return None
            pt = {"class": rd[f + "-class"]["quote"]}
            if f in rd:
                pt.update(rd[f])
            if f + "-note" in rd:
                pt["note"] = {"text": rd[f + "-note"]["quote"], "where": rd[f + "-note"]["where"]}
            if "quote" not in pt and "note" not in pt:
                sys.exit(f"write_configs: {c}: {f}: a class with neither a quote nor a note")
            return pt
        use["contract"] = {p: point("contract-" + p) for p in POINTS if point("contract-" + p)}
        use["scenarios"] = {s: point("scenario-" + s) for s in ("S1", "S2") if point("scenario-" + s)}
        within = [use["scenarios"][s] for s in ("S1", "S2") if CLS.get((use["scenarios"].get(s) or {}).get("class", "")) == "within"]
        if any("quote" not in w for w in within):
            sys.exit(f"write_configs: {c}: a scenario within its documentation needs the library's words (a quote row)")
        st = {"quote": within[0]["quote"], "where": within[0]["where"]} if within else None
        use["interrupts"] = use["concurrent_contexts"] = st
        use["cores"] = {"1": st} if st else {}
        if rd.get("licence"):   # the short name, from the library's own licence file
            use["licence"] = rd["licence"]["quote"]
        if rd.get("masks"):
            use["masks"] = rd["masks"]
        if rd.get("not-timed"):   # our words, why it has no cycles: a note {text, where}, never a quote (tools-v1.12.1)
            use["not_timed"] = {"text": rd["not-timed"]["quote"], "where": rd["not-timed"]["where"]}
        use["boards"] = [{"id": x} for x in sorted(FW.values())]
        out[c] = use
    return out


def placed_records(tree, series):
    """(tools-v1.21.23) a newer run of a configuration placed under it: libs/<lib>/timers/<unit>/configs/<id>/records/
    <series>-<date>/<board>.json (kinds.py place, dated:<series>), as [(path, board)]"""
    return [(f, os.path.basename(f)[:-5]) for f in
            sorted(glob.glob(os.path.join(tree, f"libs/*/timers/*/configs/*/records/{series}-2*/*.json")))]


def placed_tools(f):
    """the tools tag in the tools.txt beside a dated record (kinds.py place), or None"""
    t = os.path.join(os.path.dirname(f), "tools.txt")
    return open(t).read().strip() or None if os.path.isfile(t) else None


def config_tools(tree):
    """(configuration id, bench commit) -> the tools tag its measuring tree ran with: configs/<id>/records/tools.txt,
    lines "<bench_commit> <tools tag>", written when the configuration's records are placed (from the measuring tree's
    RELEASE; a record's directory is shared by every library, so the file sits under the configuration). The tag of a
    record that no ledger line names yet (the reviewer, 2026-12-17: right before the roll, not by writing twice)"""
    out = {}
    for f in sorted(glob.glob(os.path.join(tree, "libs/*/timers/*/configs/*/records", "tools.txt")) +
                    glob.glob(os.path.join(tree, "kinds/timers/ours/configs/*/records", "tools.txt"))):
        cid = f.split(os.sep)[-3]
        for l in open(f):
            w = l.split()
            if len(w) == 2 and not l.startswith("#"):
                out[(cid, w[0][:12])] = w[1]
    return out


def ledger_tools(tree):
    out = {}
    for f in sorted(glob.glob(os.path.join(tree, "records/ledger/libs/*/*/*.tsv"))):
        for l in open(f):
            w = l.rstrip("\n").split("\t")
            if len(w) >= 5 and not l.startswith("#"):
                out[w[0]] = (w[2][:12], w[4])   # measured with (the record's bench commit), tools
    return out


def proof_tools(tree):
    best = {}
    for f in glob.glob(os.path.join(tree, "lab/tools/model/proofs/tools-v*.tsv")):
        m = re.match(r"^tools-v(\d+(?:\.\d+)*)\.tsv$", os.path.basename(f))
        if not m:
            continue
        v = tuple(int(x) for x in m.group(1).split("."))
        for l in open(f):
            w = l.rstrip("\n").split("\t")
            if len(w) >= 2 and w[1] == "MATCH" and (w[0] not in best or v > best[w[0]]):
                best[w[0]] = v
    return {r: "tools-v" + ".".join(map(str, v)) for r, v in best.items()}


def first_pass(r):
    return {im["place"]: sorted(im["runs"], key=lambda x: x["pass"])[0] for im in r["images"]}


def crange(runs, part, key):
    vals = [ru[part][key]["mean"] for ru in runs if (ru.get(part) or {}).get(key)]
    return [min(vals), max(vals)] if vals else None


def cycles_of(runs, part, ops):
    return {op: {c: {str(n): crange(runs, part, f"{op}/n{n}/cache_{c}") for n in NS} for c in ("on", "off")} for op in ops}


def main(tree, out):
    U = units(tree)
    uses = use_files(tree, U)
    LT, PT = ledger_tools(tree), proof_tools(tree)
    PL = config_tools(tree)
    # a ledger line names a record by its path: it holds for the record measured with the commit it names, not for a
    # record that replaced it at the same path (app_timer v1.0.0's, 2026-12-20: its line still named v0.9.0's)
    lt = lambda rel, rec: (LT[rel][1] if rel in LT and LT[rel][0] == str(rec.get("bench_commit") or "")[:12] else None)   # noqa: E731
    tools = lambda rel, rec: (lt(rel, rec) or PT.get(rel)   # noqa: E731
                              or PL.get((slug(rec["adapter"]), str(rec.get("bench_commit") or "")[:12])))
    R, left = [], []
    base = {}
    held = lambda f: "/held/" in f   # noqa: E731
    # tools-v1.21.23: after the fixed records, a newer run placed under its configuration (configs/<id>/records/
    # timers-<date>/<board>.json, its tools.txt beside it), as the pools and Protocol Buffers kinds' (tools-v1.18)
    cyc = [(f, f.split(os.sep)[-2], False) for f in sorted(glob.glob(os.path.join(tree, "records/timers/*/adapter_*.json")) +
                                                           glob.glob(os.path.join(tree, "records/timers/held/*/adapter_*.json")))] + \
        [(f, fw, True) for f, fw in placed_records(tree, "timers")]
    for f, fw, dated in cyc:
        rec, rel = json.load(open(f)), os.path.relpath(f, tree)
        if rec.get("schema") != "timers-bench/1":
            continue
        ad, b = rec["adapter"], FW[fw]
        if ad not in U:
            left.append((ad, "cycles", b, f"no unit names this adapter ({rel})")); continue
        runs = list(first_pass(rec).values())
        date = min(r["time"] for im in rec["images"] for r in im["runs"])[:10]
        run = {k: rec.get(k) for k in ("board", "board_decoded", "clock_hz", "code_location", "mode")}
        if "calls_per_case" in rec:   # tools-v1.21.51: the timed calls of a case, {"off", "on"} (until then 256 in both)
            run["calls_per_case"] = rec["calls_per_case"]
        R.append((ad, "cycles", b, None, date, {"values": cycles_of(runs, "results", rec["ops"]), "run": run,
                                                "source": [rel], "records_in_release": not held(rel),
                                                "tools": tools(rel, rec) or (placed_tools(f) if dated else None)}))
        if not held(rel):   # the baseline over the shown records' images (as the page: a held one is not in its tree)
            d = base.setdefault(b, {"runs": [], "src": [], "dates": [], "run": run, "ops": set()})
            d["runs"] += runs; d["src"].append(rel); d["dates"].append(date); d["ops"] |= set(rec["ops"])
    if "adapter_ref" in U:
        for b, d in sorted(base.items()):
            v = {op: x for op, x in cycles_of(d["runs"], "baseline", sorted(d["ops"])).items()
                 if any(r for c in x.values() for r in c.values())}
            R.append(("adapter_ref", "cycles", b, None, min(d["dates"]),
                      {"values": v, "run": d["run"], "source": sorted(d["src"]), "records_in_release": True, "tools": None,
                       "baseline": "timed inside the configurations' images: the range over every image above"}))
    # the configurations' copies of the sizes records (configs/<id>/records/timers-sizes/<board>.json, one configuration
    # each, lab/tools/model/shared_copies.py; the reviewer's ruling of 2026-12-14), or, in a tree without copies, the
    # shared records (records/timers/sizes/<board>.json, every configuration of a board)
    copies = sorted(glob.glob(os.path.join(tree, "libs/*/timers/*/configs/*/records/timers-sizes/*.json")) +
                    glob.glob(os.path.join(tree, "kinds/timers/ours/configs/*/records/timers-sizes/*.json")))
    # tools-v1.21.24: after them, a configuration's own dated sizes record (configs/<id>/records/timers-sizes-<date>/
    # <board>.json, made per configuration by its update): its tools.txt's tag, source_branch its library's branch
    dated_sz = sorted(glob.glob(os.path.join(tree, "libs/*/timers/*/configs/*/records/timers-sizes-2*/*.json")))
    for f in (copies or sorted(glob.glob(os.path.join(tree, "records/timers/sizes/*.json")))) + dated_sz:
        rec, rel = json.load(open(f)), os.path.relpath(f, tree)
        if rec.get("schema") != "timers-sizes/1":
            continue
        b = FW[rec["board"]]
        # a sizes record holds no time: the date of the board's cycle records of the same bench commit (one series)
        same = [r for r in R if r[1] == "cycles" and r[2] == b and r[0] != "adapter_ref"
                and json.load(open(os.path.join(tree, r[5]["source"][0]))).get("bench_commit") == rec.get("bench_commit")]
        if not same:
            sys.exit(f"write_configs: {rel}: no cycle record of its bench commit on {b} to date it by")
        date = min(r[4] for r in same)
        own = f in dated_sz
        if not copies and not own:       # the shared record: every row and the reference
            items = list(rec["rows"].items()) + [("adapter_ref", rec["reference"])]
        elif rec["rows"]:                # a configuration's copy: its one row
            items = list(rec["rows"].items())
        else:                            # the reference's copy: no row, the reference
            items = [("adapter_ref", rec["reference"])]
        for ad, z in sorted(items):
            if ad not in U:
                left.append((ad, "size", b, f"no unit names this adapter in this tree ({rel})")); continue
            keep = ("flash_bytes", "ram_static_bytes", "ram_per_alarm_bytes", "adapter_per_alarm_bytes", "stub_code_bytes",
                    "stub_ram_bytes", "apart_not_linked", "on_boards")
            body = {"values": {k: z.get(k) for k in keep}, "run": {k: rec.get(k) for k in ("board", "cpu", "opt", "timer_n")},
                    "source": [rel], "records_in_release": True, "tools": "archive/kinds"}
            if own:
                body.update(tools=lt(rel, rec) or PT.get(rel) or placed_tools(f), _library_branch=True)
            R.append((ad, "size", b, None, date, body))
    isr = [(f, f.split(os.sep)[-2], False) for f in sorted(glob.glob(os.path.join(tree, "records/timers-isr/*/*/adapter_*.json")) +
                                                           glob.glob(os.path.join(tree, "records/timers-isr/held/*/*/adapter_*.json")))] + \
        [(f, fw, True) for f, fw in placed_records(tree, "timers-isr")]   # tools-v1.21.23: configs/<id>/records/timers-isr-<date>/
    for f, fw, dated in isr:
        rec, rel = json.load(open(f)), os.path.relpath(f, tree)
        if rec.get("schema") != "timers-isr/1" or (not dated and not held(rel) and rel.split(os.sep)[2] == "held"):
            continue
        ad, b = rec["adapter"], FW[fw]
        if ad not in U:
            left.append((ad, "isr", b, f"no unit names this adapter ({rel})")); continue
        u = uses[ad]
        cov = rec.get("coverage") or {}
        for s in ("S1", "S2"):
            k = rec["class"][s]
            if U[ad][0] != "ours":
                want = CLS.get((u["scenarios"].get(s) or {}).get("class", ""))
                if want != k:
                    sys.exit(f"write_configs: {rel}: {s} class {k}, its use file {want}")
            if k == "na" or (k == "outside" and U[ad][0] != "ours"):
                st = u["scenarios"].get(s) or {}
                left.append((ad, "isr", b, f"{s}: {'not applicable' if k == 'na' else 'not declared'} at the pin: "
                                           f"{st.get('quote') or (st.get('note') or {}).get('text')} ({st.get('where') or (st.get('note') or {}).get('where')}) ({rel})"))
                continue
            blocks = [c for c in rec["result"]["r"] if c["scenario"] == s]
            faults = {}
            for c in blocks:
                for t, n in c["faults"].items():
                    faults[t] = faults.get(t, 0) + n
            wait = {}
            for cache in ("off", "on"):
                w = [c["irq_wait_cycles"] for c in rec["result"]["r"] if c["cache"] == cache and c["irq_wait_cycles"] is not None]
                wait[cache] = max(w) if w else None
            R.append((ad, "isr", b, s, rec["time"][:10],
                      {"values": {"class": k, "verdict": rec["verdict"].get(s), "trials": sum(c["trials"] for c in blocks),
                                  "faults": faults, "irq_wait_cycles": wait,
                                  "coverage": [cov.get("reached"), cov.get("instructions")] if cov.get("instructions") else None,
                                  "n_max": rec["n_max"], "bundle": rec["bundle"], "run_mode": rec["mode"],
                                  **{k: rec[k] for k in ("swept", "irq_wait_over") if k in rec}},
                       "source": [rel], "records_in_release": not held(rel),
                       "tools": tools(rel, rec) or (placed_tools(f) if dated else None)}))
    for c, u in sorted(uses.items()):
        dump(os.path.join(out, U[c][1], "configs", u["id"], "use.json"), u)
    counts = {}
    for ad, test, b, mode, date, body in sorted(R, key=lambda r: tuple(str(x) for x in r[:5])):
        u = uses[ad]
        name = f"{test}-{b}-{mode or 'none'}-1c-{date}.json"
        p = os.path.join(out, U[ad][1], "configs", u["id"], "results", name)
        if os.path.exists(p):
            sys.exit(f"write_configs: two results for {u['id']}/results/{name}")
        lb = body.pop("_library_branch", False)   # a size result of the configuration's own dated sizes record
        src = ["tools"] if U[ad][0] == "ours" else ["archive/kinds"] if test == "size" and not lb else ["the configuration's library branch"]
        doc = {"schema": "vl-result/1", "config": u["id"], "test": test, "board": b, "mode": mode, "cores": 1,
               "date": date, **body, "source_branch": src}
        if U[ad][0] == "ours" and u.get("role") == "baseline" and test in ("cycles", "stack"):
            # our reference (timed inside the libraries' images): the page makes its range from the records in the tree
            # (site/ref_rows.py), so its stored result keeps no number, source or date of other libraries' records
            # (the reviewer's ruling of 2026-12-14)
            for k in ("values", "source", "date", "baseline"):
                doc.pop(k, None)
            # the board's facts only (the reviewer's ruling of 2026-12-14): no bench commit or other field of another
            # library's record, and a name without a date
            doc["run"] = {k: v for k, v in (doc.get("run") or {}).items() if k in ("board", "board_decoded", "core", "clock_hz")}
            p = os.path.join(os.path.dirname(p), f"{test}-{b}-none-1c.json")
            if os.path.exists(p):
                sys.exit(f"write_configs: two results for {u['id']}/results/{os.path.basename(p)}")
        dump(p, doc)
        counts[test] = counts.get(test, 0) + 1
    with open(os.path.join(out, "not-migrated-timers.tsv"), "w") as fh:
        fh.write("config\ttest\tboard\twhy (source)\n")
        for x in sorted(left):
            fh.write("\t".join(x) + "\n")
    print(json.dumps({"kind": "timers", "configurations": len(uses), "use_written": len(uses), "results": counts,
                      "not_migrated": len(left)}, sort_keys=True))
