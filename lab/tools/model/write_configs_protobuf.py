#!/usr/bin/env python3
"""write_configs_protobuf.py: the protobuf kind's part of write_configs.py (`write_configs.py TREE OUT --kind
protobuf`), in the form of the other kinds': one configuration = one row = one directory, configs/<id>/ with use.json
and results/, from the records that exist; nothing measured again, no record changed; the same bytes twice.

Units: libs/<lib>/protobuf/<unit>/unit.tsv and kinds/protobuf/ours/unit.tsv (ours: our reference, the baseline, and the
controls). A held unit's records are under records/protobuf/held/; they are read only where the tree holds its unit.
<id> = the adapter without "pb_", "_" as "-"; the name from a "name" row, else kinds/protobuf/configs.txt (and
kinds/protobuf/held/configs.txt where the tree has it); its second column the language.

use.json (vl-use/1) from the unit's use-read.tsv alone: licence, licence_note, repository, read_class (the class of the
read check: within where the library promises no read past the input), notes and method_notes (our words), role (ours:
baseline or control), own false; claims (tools-v1.15): {point: {class, quote, where, note}} of the host tests' points.
results/<test>-<board|host>-none-1c-<date>.json (vl-result/1), from records/protobuf/<board>/<adapter>.json
(protobuf-bench/1, series) and records/protobuf/host/<adapter>.json (protobuf-host/1):
  size    flash, ram_static, flash_by_owner {owner: bytes}
  stack   {msg: {op: bytes}}: the largest over the images
  cycles  {cache: {msg: {op: {"range": [min, max] (2 places), "flags": [...]}}}}: over the first pass's placements;
          flags: the record's pass_agreement outside (both passes' means, the placement)
  wire    {msg: bytes}: the encoded lengths (the first pass's first image)
  checks  supported [msgs], guard_broken, readcheck (the verdicts on the board)
  host    (board null): commit, compiler, sets {set: {cases, not_claimed, as_reference, refused, accepted, differs}},
          wire_identical, readcheck, sanitizers, fuzz
  ours "ref": cycles (its reference_cycles over every shown record's first pass on the board), stack (reference_stack,
  the largest), host (name, sanitizers); a control: checks on the board, host (name, caught, caught_by, sanitizers)
"""
import glob, json, os, re, sys

FW = {"nrf5340": "nrf5340dk", "rp2350": "pico2", "samd20": "sam-d20-xpro", "stm32g0b1": "nucleo-g0b1re",
      "stm32g474": "nucleo-g474re", "stm32h723": "nucleo-h723zg"}
LANG = {"c": "C", "cxx": "C++", "rust": "Rust", "control": None}
MSGS = ("reading", "config", "nested", "choice", "table", "reading2", "config2")   # supported's bits, in order (site/protobuf_data.py MSGS)
OWNERS = ("library", "generated", "crate", "ours", "rust_core", "toolchain")
PLAIN = ("licence", "licence-note", "repository", "read-class", "role")


def slug(ad):
    return re.sub(r"^pb_", "", ad).replace("_", "-")


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")


def units(tree):
    out = {}
    for u in sorted(glob.glob(os.path.join(tree, "libs/*/protobuf/*/unit.tsv"))) + \
            sorted(glob.glob(os.path.join(tree, "kinds/protobuf/ours/unit.tsv"))):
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
            r = reads.setdefault(c, {})
            if field in ("note", "method-note"):
                r.setdefault(field + "s", []).append({"text": quote, "where": where})
            elif field in r:
                sys.exit(f"write_configs: {p}: {c}: two {field} rows")
            else:
                r[field] = {"quote": quote, "where": where}
    ct = {}
    for path in ("kinds/protobuf/configs.txt", "kinds/protobuf/held/configs.txt"):
        p = os.path.join(tree, path)
        for line in open(p) if os.path.isfile(p) else []:
            if line.strip() and not line.startswith("#"):
                a, k, _, n = line.split(None, 3)
                ct[a] = (LANG.get(k), n.strip())
    out = {}
    for c, (lib, ud) in sorted(U.items()):
        rd = reads.get(c, {})
        full = (rd.get("name") or {}).get("quote") or (ct.get(c) or (None, None))[1]
        if not full:
            sys.exit(f"write_configs: {c}: no name (a name row or kinds/protobuf/configs.txt)")
        if (lib == "ours") != ("role" in rd) or rd.get("role", {}).get("quote", "control") not in ("baseline", "control"):
            sys.exit(f"write_configs: {c}: a role row (baseline or control) on ours and only there")
        use = {"schema": "vl-use/1", "config": c, "id": slug(c), "full_name": full, "kind": "protobuf", "own": False,
               "lang": (ct.get(c) or (None,))[0]}
        for k in PLAIN:
            if k in rd:
                use[k.replace("-", "_")] = rd[k]["quote"]
        for k in ("notes", "method-notes"):
            if rd.get(k):
                use[k.replace("-", "_")] = rd[k]
        # tools-v1.15 (the owner's go of 2026-12-12): each point of the host tests the claims cover, by its id
        # ("claim-<point>", "-class", "-note" rows): {class, quote, where, note}; the quote only the library's own words
        # (no row where it states nothing), our words in the note; the point's readable name is page text
        claims = {}
        for f in sorted(rd):
            if f.startswith("claim-") and f.endswith("-class"):
                pt = f[len("claim-"):-len("-class")]
                cl = {"class": rd[f]["quote"]}
                if "claim-" + pt in rd:
                    cl.update(rd["claim-" + pt])
                if "claim-" + pt + "-note" in rd:
                    cl["note"] = {"text": rd["claim-" + pt + "-note"]["quote"], "where": rd["claim-" + pt + "-note"]["where"]}
                claims[pt] = cl
        stray = [f for f in rd if f.startswith("claim-") and not f.endswith("-class")
                 and re.sub(r"-note$", "", f[len("claim-"):]) not in claims]
        if stray:
            sys.exit(f"write_configs: {c}: claim rows without their class row: {sorted(stray)}")
        if claims:
            use["claims"] = claims
        use["boards"] = [{"id": x} for x in sorted(FW.values())]
        out[c] = use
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
    return [im for im in r["images"] if im["pass"] == 1]


def supported(r):
    return [m for i, m in enumerate(MSGS) if r["supported"] >> i & 1]


def cycles(r, which="cycles"):
    out, flags = {}, {}
    if which == "cycles":
        for o in r.get("pass_agreement", {}).get("outside", []):
            if o.get("part") == "cycles":
                flags.setdefault(o["key"], []).append({"place": o["place"], "means": o["means"]})
    for cache in ("on", "off"):
        for m in supported(r):
            for op in ("encode", "decode"):
                key = f"{cache}/{m}/{op}"
                vals = [im[which][key]["mean"] for im in first_pass(r) if key in im[which]]
                if not vals:
                    continue
                cell = {"range": [round(min(vals), 2), round(max(vals), 2)], "raw": [min(vals), max(vals)]}
                if key in flags:
                    cell["flags"] = flags[key]
                out.setdefault(cache, {}).setdefault(m, {})[op] = cell
    return out


def stack(images, which="stack"):
    out = {}
    for im in images:
        for k, v in im[which].items():
            m, op = k.split("/")
            out.setdefault(m, {})[op] = max(v, out.get(m, {}).get(op, 0))
    return out


def placed_records(tree):
    """(tools-v1.18) a newer run of a configuration placed under it: libs/<lib>/protobuf/<unit>/configs/<id>/records/
    protobuf-<date>/<board|host>.json, as [(path, board or "host")]"""
    return [(f, os.path.basename(f)[:-5]) for f in
            sorted(glob.glob(os.path.join(tree, "libs/*/protobuf/*/configs/*/records/protobuf-2*/*.json")))]


def placed_tools(f):
    t = os.path.join(os.path.dirname(f), "tools.txt")
    return open(t).read().strip() or None if os.path.isfile(t) else None


def main(tree, out):
    U = units(tree)
    uses = use_files(tree, U)
    LT, PT = ledger_tools(tree), proof_tools(tree)
    # a ledger line names a record by its path: it holds for the record measured with the commit it names, not for a
    # record that replaced it at the same path (app_timer v1.0.0's, 2026-12-20: its line still named v0.9.0's)
    def lt(rel):
        if rel not in LT:
            return None
        try:
            bc = str(json.load(open(os.path.join(tree, rel))).get("bench_commit") or "")[:12]
        except (OSError, ValueError):
            return None
        return LT[rel][1] if LT[rel][0] == bc else None
    tools = lambda rel: lt(rel) or PT.get(rel)   # noqa: E731
    R, left, ref = [], [], {}
    held = lambda rel: "/held/" in rel   # noqa: E731
    # tools-v1.18: a newer run placed under its configuration (configs/<id>/records/protobuf-<date>/<board>.json, its
    # tree's tools.txt beside it) gives its own result files; the reference row takes each adapter's newest record only
    placed = placed_records(tree)
    newest = {}
    for d in sorted(FW):
        for f in sorted(glob.glob(os.path.join(tree, "records/protobuf", d, "*.json")) +
                        glob.glob(os.path.join(tree, "records/protobuf/held", d, "*.json"))) + [f for f, fw in placed if fw == d]:
            rec = json.load(open(f))
            if rec.get("schema") == "protobuf-bench/1" and rec.get("mode") == "series":
                t, k = min(im["time"] for im in rec["images"]), (rec["adapter"], d)
                if k not in newest or t > newest[k][0]:
                    newest[k] = (t, f)
    for d in sorted(FW):
        for f in sorted(glob.glob(os.path.join(tree, "records/protobuf", d, "*.json")) +
                        glob.glob(os.path.join(tree, "records/protobuf/held", d, "*.json"))) + [f for f, fw in placed if fw == d]:
            rec, rel = json.load(open(f)), os.path.relpath(f, tree)
            if rec.get("schema") != "protobuf-bench/1" or rec.get("mode") != "series":
                continue
            ad, b = rec["adapter"], FW[d]
            if ad not in U:
                left.append((ad, "board", b, f"no unit names this adapter in this tree ({rel})")); continue
            fp = first_pass(rec)
            date = min(im["time"] for im in rec["images"])[:10]
            run = {"core": rec["core"], "clock_hz": rec["images"][0]["clock_hz"], "toolchain_image": rec["toolchain_image"],
                   "bench_commit": rec["bench_commit"]}
            common = {"source": [rel], "records_in_release": not held(rel), "tools": tools(rel) or placed_tools(f), "run": run}
            checks = {"supported": supported(rec), "guard_broken": rec["verdicts"]["guard_broken"],
                      "readcheck": rec["verdicts"]["readcheck"]}
            R.append((ad, "checks", b, date, dict(common, values=checks)))
            if uses[ad].get("role") == "control":
                continue
            z = rec["sizes"]
            own = {k: z["by_owner"][k]["flash"] for k in OWNERS if z["by_owner"].get(k, {}).get("flash")}
            R.append((ad, "size", b, date, dict(common, values={"flash": z["flash_bytes"], "ram_static": z["ram_static_bytes"],
                                                                "flash_by_owner": own})))
            R.append((ad, "stack", b, date, dict(common, values=stack(rec["images"]))))
            R.append((ad, "cycles", b, date, dict(common, values=cycles(rec))))
            R.append((ad, "wire", b, date, dict(common, values=fp[0]["enc_len"])))
            if not held(rel) and newest.get((ad, d), (0, None))[1] == f:   # our reference, timed in every shown record's images (as the page: none of a held one)
                x = ref.setdefault(b, {"vals": {}, "stack": [], "src": [], "dates": [], "run": run})
                for im in fp:
                    for key, c in im["reference_cycles"].items():
                        x["vals"].setdefault(key, []).append(c["mean"])
                x["stack"] += rec["images"]
                x["src"].append(rel); x["dates"].append(date)
    if "pb_ref" in U:
        for b, x in sorted(ref.items()):
            cyc = {}
            for key, vals in x["vals"].items():
                cache, m, op = key.split("/")
                cyc.setdefault(cache, {}).setdefault(m, {})[op] = {"range": [round(min(vals), 2), round(max(vals), 2)],
                                                                   "raw": [min(vals), max(vals)]}
            body = {"source": sorted(x["src"]), "records_in_release": True, "tools": None, "run": x["run"],
                    "baseline": "timed inside the shown configurations' images: the range over every image above"}
            R.append(("pb_ref", "cycles", b, min(x["dates"]), dict(body, values=cyc)))
            R.append(("pb_ref", "stack", b, min(x["dates"]), dict(body, values=stack(x["stack"], "reference_stack"))))
    for f in sorted(glob.glob(os.path.join(tree, "records/protobuf/host/*.json")) +
                    glob.glob(os.path.join(tree, "records/protobuf/held/host/*.json"))) + [f for f, fw in placed if fw == "host"]:
        rec, rel = json.load(open(f)), os.path.relpath(f, tree)
        if rec.get("schema") != "protobuf-host/1":
            continue
        ad = rec["adapter"]
        if ad not in U:
            left.append((ad, "host", "host", f"no unit names this adapter in this tree ({rel})")); continue
        keep = ("name", "commit", "compiler", "sets", "wire_identical", "readcheck", "sanitizers", "fuzz", "caught",
                "caught_by", "stopped")
        date = (rec.get("fuzz") or {}).get("date") or rec.get("date") or None
        R.append((ad, "host", None, date, {"values": {k: rec[k] for k in keep if k in rec}, "source": [rel],
                                           "records_in_release": not held(rel), "tools": tools(rel) or placed_tools(f)}))
    for c, u in sorted(uses.items()):
        dump(os.path.join(out, U[c][1], "configs", u["id"], "use.json"), u)
    counts = {}
    for ad, test, b, date, body in sorted(R, key=lambda r: tuple(str(x) for x in r[:4])):
        u = uses[ad]
        name = f"{test}-{b or 'host'}-none-1c{('-' + date) if date else ''}.json"
        p = os.path.join(out, U[ad][1], "configs", u["id"], "results", name)
        if os.path.exists(p):
            sys.exit(f"write_configs: two results for {u['id']}/results/{name}")
        src = ["tools"] if U[ad][0] == "ours" else ["the configuration's library branch"]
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
    with open(os.path.join(out, "not-migrated-protobuf.tsv"), "w") as fh:
        fh.write("config\ttest\tboard\twhy (source)\n")
        for x in sorted(left):
            fh.write("\t".join(str(v) for v in x) + "\n")
    print(json.dumps({"kind": "protobuf", "configurations": len(uses), "use_written": len(uses), "results": counts,
                      "not_migrated": len(left)}, sort_keys=True))
