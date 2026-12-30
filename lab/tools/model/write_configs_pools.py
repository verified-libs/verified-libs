#!/usr/bin/env python3
"""write_configs_pools.py: the pools kind's part of write_configs.py (tools-v1.11; `write_configs.py TREE OUT --kind
pools`). The same form as the ring buffers' (the reviewer's design of 2026-12-09, widened to the other kinds on
2026-12-12): one configuration = one row = one directory, configs/<id>/ with use.json and results/, written from the
records that exist, nothing measured again and no record changed. Re-running it gives the same bytes.

Units: libs/<lib>/pools/<unit>/unit.tsv (a library's) and kinds/pools/ours/unit.tsv (ours: the references and the
controls, a tools path; the reviewer's ruling of 2026-12-12). Configurations are named by their adapter; <id> is the
adapter without "adapter_", "_" as "-". The name and language come from kinds/pools/configs.txt, or a "name" row.

use.json (vl-use/1) from the unit's use-read.tsv (configuration, field, quoted words, where) alone:
  name, library, pin, licence, lock   plain words (the table "The set")
  documented        {quote, where}: what the library documents about use from interrupts and threads
  interrupts        {quote, where}: only where that documentation allows use from interrupts (the concurrency
                    series' class "within"); concurrent_contexts and cores "1" take the same statement
  masks             {quote, where[, boards]}: the configuration takes interrupts off as built (boards: only there)
  boards            [{id}, {id, why}]: where it can run ("boards" row: the ids, then why not on the others)
  variant_of        the <id> of its base ("base" row): another build of the same library; it takes the base's
                    library, pin and licence where it reads none of its own
  notes             [{text, where}] ("note" rows, in file order)
  own               false: in vl-use/1 "own" is the project owner's library (none in this kind); an ours row is known
                    by its path, kinds/pools/ours/
  role              ours only ("role" row): baseline (timed in every library's image, the separate last row), row (a
                    row of the table as a library's), control (shown by the concurrency series only)
The ring buffers' modes, cores "2" and zero_copy do not apply to this kind: not written.

results/<test>-<board>-none-1c-<date>.json (vl-result/1), values as the pages show them before rounding:
  cycles  records/pools/<board>/<adapter>.json: {"on"|"off": {"init" | "<scenario>/<alloc|free>": [min, max]}}, the
          range over the placements, first pass, of the scenario's mean (null where it has no such call); with the
          board as the record names it (board, board_decoded, core, clock_hz) under "run"
  size    the same record's sizes: flash_bytes, ram_bytes (RAM beyond the blocks and canaries)
  isr     records/pools-isr/<board>/<adapter>.json, and a variant's from a bundle directory (b<nnn>/<board>/; of those
          only variants, and a configuration that kinds/pools-isr/slots.txt places in no bundle 300 on that board (the
          SAM D20's 256 KB, tools-v1.21.9): the bundle's controls proved its run and are bundle 300's names): class, trials, inside,
          faults {text: trials}, observed_trials, irq_wait_cycles {off, on}, coverage [reached, instructions], stopped;
          swept and irq_wait_over (tools-v1.21.52: the step between the places tried per cache state, and what each
          longest wait is the longest of) where the record has them
  ours "ref" cycles: the baseline, timed inside the libraries' images: per board the range over every library
          record's baseline (its source lists them)
A library is tested only in the use its documentation covers (the owner's rule; the reviewer's ruling of 2026-12-12):
an isr result of a library's configuration whose use file declares no use from interrupts (the series' class "outside")
gets no file, and not-migrated-pools.tsv lists it with the reason (the page: "not applicable", the reason from the use
file). Ours (the references and the controls) keep theirs: they show the test detects. A record whose class and the use
file disagree (within without "interrupts", or the reverse) stops the run.
"""
import glob, json, os, re, sys

FW = {"nrf5340": "nrf5340dk", "rp2350": "pico2", "samd20": "sam-d20-xpro", "stm32g0b1": "nucleo-g0b1re",
      "stm32g474": "nucleo-g474re", "stm32h723": "nucleo-h723zg"}
LANG = {"c": "C", "cpp": "C++", "rust": "Rust"}
SCENARIOS = ("pair", "pair_full", "fill_drain_lifo", "fill_drain_fifo", "mixed", "empty")   # kinds/pools/README.md
OPS = ("alloc", "free")
KEYS = ["init"] + [f"{s}/{o}" for s in SCENARIOS for o in OPS]
ONE = "pools-bench/1"
ISR = "pools-isr/1"
PLAIN = ("name", "library", "pin", "licence", "lock")


def slug(ad):
    return re.sub(r"^(adapter|pb)_", "", ad).replace("_", "-")


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")


def units(tree):
    """adapter -> (lib | "ours", unit dir relative to tree)"""
    out = {}
    for u in sorted(glob.glob(os.path.join(tree, "libs/*/pools/*/unit.tsv"))) + \
            sorted(glob.glob(os.path.join(tree, "kinds/pools/ours/unit.tsv"))):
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


def configs_txt(tree):
    out = {}
    for line in open(os.path.join(tree, "kinds/pools/configs.txt")):
        f = line.split(None, 2)
        if f and not f[0].startswith("#") and len(f) == 3:
            out[f[0]] = (LANG[f[1]], f[2].strip())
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
            r = reads.setdefault(c, {})
            if field == "note":
                r.setdefault("notes", []).append({"text": quote, "where": where})
            elif field in r:
                sys.exit(f"write_configs: {p}: {c}: two {field} rows")
            else:
                r[field] = {"quote": quote, "where": where}
    ct = configs_txt(tree)
    out = {}
    for c, (lib, ud) in sorted(U.items()):
        rd = reads.get(c, {})
        full = ct[c][1] if c in ct else (rd.get("name") or {}).get("quote")
        if not full:
            sys.exit(f"write_configs: {c}: no name (kinds/pools/configs.txt or a name row)")
        m = re.search(r" \((C|C\+\+|Rust)\)$", full)
        use = {"schema": "vl-use/1", "config": c, "id": slug(c), "name": full[:m.start()] if m else full,
               "full_name": full, "lang": ct[c][0] if c in ct else (m.group(1) if m else None),
               "own": False, "kind": "pools"}
        if (lib == "ours") != ("role" in rd) or rd.get("role", {}).get("quote", "row") not in ("baseline", "row", "control"):
            sys.exit(f"write_configs: {c}: a role row (baseline, row or control) on ours and only there")
        if lib == "ours":
            use["role"] = rd["role"]["quote"]
        for k in PLAIN[1:]:
            use[k] = rd[k]["quote"] if k in rd else None
        use["documented"] = rd.get("documented")
        use["interrupts"] = rd.get("interrupts")
        use["concurrent_contexts"] = rd.get("interrupts")
        use["cores"] = {"1": rd["interrupts"]} if rd.get("interrupts") else {}
        if rd.get("masks"):
            use["masks"] = dict(rd["masks"])
            if rd.get("masks-boards"):
                use["masks"]["boards"] = sorted(x.strip() for x in rd["masks-boards"]["quote"].split(","))
        b = [x.strip() for x in rd["boards"]["quote"].split(",")] if rd.get("boards") else None
        if b and not set(b) <= set(FW.values()):
            sys.exit(f"write_configs: {c}: boards {b}: not board ids")
        use["boards"] = [{"id": x} if not b or x in b else {"id": x, "why": rd["boards"]["where"]} for x in sorted(FW.values())]
        if rd.get("notes"):
            use["notes"] = rd["notes"]
        out[c] = use
    for c, rd in sorted(reads.items()):
        if "base" in rd:
            base = rd["base"]["quote"]
            if base not in out or U[base][1] != U[c][1] or "base" in reads.get(base, {}):
                sys.exit(f"write_configs: {c}: base {base!r} must be another configuration of its unit, not a variant")
            out[c]["variant_of"] = slug(base)
            for k in ("library", "pin", "licence"):
                if out[c][k] is None:
                    out[c][k] = out[base][k]
    return out


def placed_records(tree, series):
    """(tools-v1.18) a newer run of a configuration placed under it: libs/<lib>/pools/<unit>/configs/<id>/records/
    <series>-<date>/<board>.json, as [(path, board)]"""
    return [(f, os.path.basename(f)[:-5]) for f in
            sorted(glob.glob(os.path.join(tree, f"libs/*/pools/*/configs/*/records/{series}-2*/*.json")))]


def placed_tools(f):
    t = os.path.join(os.path.dirname(f), "tools.txt")
    return open(t).read().strip() or None if os.path.isfile(t) else None


def config_tools(tree):
    """(configuration id, bench commit) -> the tools tag its measuring tree ran with: configs/<id>/records/tools.txt,
    lines "<bench_commit> <tools tag>", written when the configuration's records are placed (from the measuring tree's
    RELEASE), as write_configs_timers.py config_tools() reads it: the tag of a record that no ledger line names yet (the
    reviewer, 2026-12-18)"""
    out = {}
    for f in sorted(glob.glob(os.path.join(tree, "libs/*/pools/*/configs/*/records", "tools.txt")) +
                    glob.glob(os.path.join(tree, "kinds/pools/ours/configs/*/records", "tools.txt"))):
        cid = f.split(os.sep)[-3]
        for l in open(f):
            w = l.split()
            if len(w) == 2 and not l.startswith("#"):
                out[(cid, w[0][:12])] = w[1]
    return out


def newest_per(files, schema):
    """(adapter, board) -> the path of its newest record of that schema (by the earliest run time in it)"""
    best = {}
    for f, fw in files:
        rec = json.load(open(f))
        if rec.get("schema") != schema:
            continue
        t = min(r["time"] for im in rec["images"] for r in im["runs"])
        k = (rec["adapter"], FW[fw])
        if k not in best or t > best[k][0]:
            best[k] = (t, f)
    return {k: f for k, (t, f) in best.items()}


def ledger_tools(tree):
    out = {}
    for f in sorted(glob.glob(os.path.join(tree, "records/ledger/libs/*/*/*.tsv"))):
        for l in open(f):
            w = l.rstrip("\n").split("\t")
            if len(w) >= 5 and not l.startswith("#"):
                out[w[0]] = (w[2][:12], w[4])   # measured with (the record's bench commit), tools
    return out


def proof_tools(tree):
    """record -> the newest tools tag whose proof file lists it MATCH (a record of ours has no ledger line)"""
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


def ranges(results_by_place):
    out = {}
    for cache in ("on", "off"):
        out[cache] = {}
        for k in KEYS:
            full = f"init/cache_{cache}" if k == "init" else f"{k}/cache_{cache}"
            vals = [res[full]["mean"] for res in results_by_place.values() if res.get(full)]
            out[cache][k] = [round(min(vals), 4), round(max(vals), 4)] if vals else None
    return out


def per_place(rec):
    return {im["place"]: sorted(im["runs"], key=lambda r: r["pass"])[0] for im in rec["images"]}


def isr_values(rec):
    c = rec["result"]["c"]
    faults = {}
    for x in c:
        for k, n in x["faults"].items():
            faults[k] = faults.get(k, 0) + n
    cov = rec.get("coverage") or {}
    v = {"class": rec["class"], "trials": sum(x["trials"] for x in c), "inside": sum(x["inside"] for x in c),
         "faults": faults, "observed_trials": sum(faults.values()),
         "irq_wait_cycles": {"off": c[0].get("irq_wait_cycles"), "on": c[1].get("irq_wait_cycles") if len(c) > 1 else None},
         "coverage": [cov.get("reached"), cov.get("instructions")] if cov else None,
         **{k: rec[k] for k in ("swept", "irq_wait_over") if k in rec}}
    st = rec["result"].get("stopped")
    if st:
        v["stopped"] = {k: st.get(k) for k in ("trial", "cache", "where", "desc", "pc_symbol")}
    return v


def main(tree, out):
    U = units(tree)
    uses = use_files(tree, U)
    LT, PT = ledger_tools(tree), proof_tools(tree)
    CT = config_tools(tree)
    # a ledger line names a record by its path: it holds for the record measured with the commit it names, not for a
    # record that replaced it at the same path (app_timer v1.0.0's, 2026-12-20: its line still named v0.9.0's)
    lt = lambda rel, rec: (LT[rel][1] if rel in LT and LT[rel][0] == str(rec.get("bench_commit") or "")[:12] else None)   # noqa: E731
    tools = lambda rel, rec: (lt(rel, rec) or PT.get(rel)   # noqa: E731
                              or CT.get((slug(rec["adapter"]), str(rec.get("bench_commit") or "")[:12])))
    R, left = [], []   # R: (adapter, test, board, date, body)
    base = {}          # board -> {(adapter, place): baseline results}, and the records
    # tools-v1.18: a newer run placed under its configuration (configs/<id>/records/pools-<date>/<board>.json, its
    # tree's tools.txt beside it) gives its own result files; the baseline row takes each adapter's newest record only
    cyc = [(f, f.split(os.sep)[-2]) for f in sorted(glob.glob(os.path.join(tree, "records/pools/*/*.json")))] + \
        placed_records(tree, "pools")
    newest = newest_per(cyc, ONE)
    for f, fw in cyc:
        rec, rel = json.load(open(f)), os.path.relpath(f, tree)
        if rec.get("schema") != ONE:
            continue
        ad, b = rec["adapter"], FW[fw]
        if ad not in U:
            left.append((ad, "cycles", b, f"no unit names this adapter ({rel})")); continue
        pp = per_place(rec)
        date = min(r["time"] for im in rec["images"] for r in im["runs"])[:10]
        run = {k: rec[k] for k in ("board", "board_decoded", "core", "clock_hz")}
        common = {"source": [rel], "records_in_release": True, "tools": tools(rel, rec) or placed_tools(f)}
        R.append((ad, "cycles", b, date, dict(common, values=ranges({p: x["results"] for p, x in pp.items()}), run=run)))
        s = rec.get("sizes") or {}
        R.append((ad, "size", b, date, dict(common, values={"flash_bytes": s.get("flash_bytes"),
                                                            "ram_bytes": s.get("ram_overhead_bytes")})))
        if U[ad][0] != "ours" and newest.get((ad, b)) == f:
            d = base.setdefault(b, {"res": {}, "src": [], "dates": [], "run": run})
            d["res"].update({(ad, p): x["baseline"] for p, x in pp.items()})
            d["src"].append(rel); d["dates"].append(date)
    if "adapter_ref" in U:
        for b, d in sorted(base.items()):
            R.append(("adapter_ref", "cycles", b, min(d["dates"]),
                      {"source": sorted(d["src"]), "records_in_release": True, "values": ranges(d["res"]), "run": d["run"],
                       "tools": None, "baseline": "timed inside the libraries' images: the range over every image above"}))
    variants = {c for c, u in uses.items() if u.get("variant_of")}
    sp = os.path.join(tree, "kinds/pools-isr/slots.txt")   # a tree without it: every bundle record as before, left out
    in300 = {(w[0], w[1]) for w in (l.split() for l in open(sp) if not l.startswith("#")) if len(w) >= 4 and w[2] == "300"} \
        if os.path.isfile(sp) else None
    isr_files = [(f, False, f.split(os.sep)[-2]) for f in sorted(glob.glob(os.path.join(tree, "records/pools-isr/*/*.json")))] + \
                [(f, True, f.split(os.sep)[-2]) for f in sorted(glob.glob(os.path.join(tree, "records/pools-isr/b[0-9]*/*/*.json")))] + \
                [(f, False, fw) for f, fw in placed_records(tree, "pools-isr")] + \
                [(f, True, fw) for f, fw in placed_records(tree, "pools-isr-b301")]   # tools-v1.21.23: bundle 301's, dated
    for f, bundle, fw in isr_files:
        rec, rel = json.load(open(f)), os.path.relpath(f, tree)
        if rec.get("schema") != ISR:
            continue
        ad, b = rec["adapter"], FW[fw]
        if bundle and ad not in variants and (in300 is None or (ad, fw) in in300):
            left.append((ad, "isr", b, f"a bundle's own run of a configuration shown from bundle 300 ({rel})")); continue
        if ad not in U:
            left.append((ad, "isr", b, f"no unit names this adapter ({rel})")); continue
        v = isr_values(rec)
        if (v["class"] == "within") != bool(uses[ad].get("interrupts")):
            sys.exit(f"write_configs: {rel}: class {v['class']}, its use file "
                     f"{'declares' if uses[ad].get('interrupts') else 'does not declare'} use from interrupts")
        if U[ad][0] != "ours" and not uses[ad].get("interrupts"):
            d = uses[ad].get("documented") or {}
            left.append((ad, "isr", b, f"no use from interrupts declared at the pin: {d.get('quote')} ({d.get('where')}) ({rel})"))
            continue
        R.append((ad, "isr", b, rec["time"][:10],
                  {"values": v, "source": [rel], "records_in_release": True, "tools": tools(rel, rec) or placed_tools(f)}))
    for c, u in sorted(uses.items()):
        dump(os.path.join(out, U[c][1], "configs", u["id"], "use.json"), u)
    counts = {}
    for ad, test, b, date, body in sorted(R, key=lambda r: tuple(str(x) for x in r[:4])):
        u = uses[ad]
        if not any(x["id"] == b and "why" not in x for x in u["boards"]):
            sys.exit(f"write_configs: {ad}: a {test} result on {b}, where its use file says it cannot run")
        name = f"{test}-{b}-none-1c-{date}.json"
        p = os.path.join(out, U[ad][1], "configs", u["id"], "results", name)
        if os.path.exists(p):
            sys.exit(f"write_configs: two results for {u['id']}/results/{name}")
        src = sorted({"tools" if U[ad][0] == "ours" else "the configuration's library branch"})
        doc = {"schema": "vl-result/1", "config": u["id"], "test": test, "board": b, "mode": None, "cores": 1,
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
    with open(os.path.join(out, "not-migrated-pools.tsv"), "w") as fh:
        fh.write("config\ttest\tboard\twhy (source)\n")
        for x in sorted(left):
            fh.write("\t".join(x) + "\n")
    print(json.dumps({"kind": "pools", "configurations": len(uses), "use_written": len(uses), "results": counts,
                      "not_migrated": len(left)}, sort_keys=True))
