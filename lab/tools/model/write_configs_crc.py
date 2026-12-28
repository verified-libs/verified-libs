#!/usr/bin/env python3
"""write_configs_crc.py: the CRC kind's part of write_configs.py (`write_configs.py TREE OUT --kind crc`), in the form of
the pools and timers kinds': one configuration = one row = one directory, configs/<id>/ with use.json and results/,
from the records that exist; nothing measured again, no record changed; the same bytes twice.

Units: libs/<lib>/crc/<unit>/unit.tsv and kinds/crc/ours/unit.tsv (ours: the board's CRC units, driven by our code, and
the bitwise references, the baseline). <id> = the adapter without "adapter_", "_" as "-"; the name from a "name" row,
else kinds/crc/configs.txt, whose second column is the language and third the library.

use.json (vl-use/1) from the unit's use-read.tsv alone: crc, class, table (plain words, kinds/crc/README.md step 2),
variant_of (a "base" row: the configuration whose table this one has in RAM), boards (a "boards" row: the ids, then why
not on the others), licence (the short name, from the library's own licence file), notes, role (ours: row for a board's CRC unit, baseline for a reference), own false. A CRC is a
function of one context: no concurrent use, no interrupt use, no modes; not written.
results/<test>-<board>-none-1c-<date>.json (vl-result/1):
  cycles  records/crc/<board>/<adapter>.json, or (tools-v1.21.23) configs/<id>/records/crc-<date>/<board>.json, its
          tools.txt beside it (crc-bench/1 and /2): {"cycles": {cache: {offset: {length: [min, max]}}},
          "per_byte": {cache: {offset: [min, max]}}}: over the placements, first pass, of the scenario's mean (per byte:
          (mean at 1024 - mean at 256) / 768); cache on|off, offset 0|1, length 1..1024; "run": the record's board, its
          description, core, clock, schema and bench commit. Ours "ref<width>": the baseline of that CRC, timed in the
          libraries' images of that CRC on the board
  size    records/crc/sizes/<core>.json or a configuration's copy of it, or (tools-v1.21.24) the configuration's own
          dated record of the cycle record's bench commit, configs/<id>/records/crc-sizes-<date>/<core>.json (its
          tools.txt's tag, source_branch its library's branch) (crc-sizes/1, sizes.py; host cross builds, no board): flash_bytes (table in
          flash plus code at -O2 for the board's core) and ram_bytes; a configuration with its table in RAM: its base's
          bytes with the table counted in RAM too (kinds/crc/README.md, step 11); a board's CRC unit: the board's entry
"""
import glob, json, os, re, sys

FW = {"nrf5340": "nrf5340dk", "rp2350": "pico2", "samd20": "sam-d20-xpro", "stm32g0b1": "nucleo-g0b1re",
      "stm32g474": "nucleo-g474re", "stm32h723": "nucleo-h723zg"}
LANG = {"c": "C", "cpp": "C++", "rust": "Rust"}
LENS = (1, 4, 16, 64, 256, 1024)
CORE = {"Cortex-M0+": "m0plus", "Cortex-M4": "m4", "Cortex-M4F": "m4", "Cortex-M7": "m7", "Cortex-M33": "m33"}
PLAIN = ("name", "crc", "class", "table", "role", "licence")   # licence: the short name, from the library's own licence file


def slug(ad):
    return re.sub(r"^adapter_", "", ad).replace("_", "-")


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")


def units(tree):
    out = {}
    for u in sorted(glob.glob(os.path.join(tree, "libs/*/crc/*/unit.tsv"))) + \
            sorted(glob.glob(os.path.join(tree, "kinds/crc/ours/unit.tsv"))):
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
            if field == "note":
                r.setdefault("notes", []).append({"text": quote, "where": where})
            elif field in r:
                sys.exit(f"write_configs: {p}: {c}: two {field} rows")
            else:
                r[field] = {"quote": quote, "where": where}
    ct = {}
    for line in open(os.path.join(tree, "kinds/crc/configs.txt")):
        f = line.split(None, 2)
        if f and not f[0].startswith("#") and len(f) == 3:
            ct[f[0]] = (LANG.get(f[1]), f[2].split()[0], f[2].strip())
    out = {}
    for c, (lib, ud) in sorted(U.items()):
        rd = reads.get(c, {})
        full = (rd.get("name") or {}).get("quote") or (ct.get(c) or (None, None, None))[2]
        if not full:
            sys.exit(f"write_configs: {c}: no name (a name row or kinds/crc/configs.txt)")
        m = re.search(r" \((C|C\+\+|Rust)\)", full)
        use = {"schema": "vl-use/1", "config": c, "id": slug(c), "full_name": full, "kind": "crc", "own": False,
               "lang": (ct.get(c) or (None,))[0] or (m.group(1) if m else None),
               "library": None if lib == "ours" else (ct.get(c) or (None, None))[1]}
        if (lib == "ours") != ("role" in rd) or rd.get("role", {}).get("quote", "row") not in ("baseline", "row"):
            sys.exit(f"write_configs: {c}: a role row (baseline or row) on ours and only there")
        for k in PLAIN[1:]:
            if k in rd:
                use[k] = rd[k]["quote"]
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


def per_place(rec):
    return {im["place"]: sorted(im["runs"], key=lambda r: r["pass"])[0] for im in rec["images"]}


def ranges(per):
    """placement -> results: {"cycles": ..., "per_byte": ...} (as site/crc_data.py's ranges, rounded to 4 places)"""
    def rng(vals):
        vals = [v for v in vals if v is not None]
        return [round(min(vals), 4), round(max(vals), 4)] if vals else None
    cyc, pb = {}, {}
    for cache in ("on", "off"):
        cyc[cache], pb[cache] = {}, {}
        for off in (0, 1):
            k = lambda n: f"len{n}/offset{off}/cache_{cache}"   # noqa: E731
            cyc[cache][str(off)] = {str(n): rng([res[k(n)]["mean"] for res in per.values() if k(n) in res]) for n in LENS}
            pb[cache][str(off)] = rng([(res[k(1024)]["mean"] - res[k(256)]["mean"]) / 768
                                       for res in per.values() if k(1024) in res and k(256) in res])
    return {"cycles": cyc, "per_byte": pb}


def placed_tools(f):
    """the tools tag in the tools.txt beside a dated record (kinds.py place), or None"""
    t = os.path.join(os.path.dirname(f), "tools.txt")
    return open(t).read().strip() or None if os.path.isfile(t) else None


def sizes(tree):
    """(core, configuration id) -> the configuration's copy of the core's sizes record (configs/<id>/records/crc-sizes/
    <core>.json, lab/tools/model/shared_copies.py: one library per file, the reviewer's ruling of 2026-12-14), and its
    path; (core, None) -> the shared record (records/crc/sizes/<core>.json) where a tree still holds it"""
    out = {}
    for f in sorted(glob.glob(os.path.join(tree, "records/crc/sizes/*.json"))):
        r = json.load(open(f))
        if r.get("schema") == "crc-sizes/1":
            out[(r["core"], None)] = (r, os.path.relpath(f, tree))
    for f in sorted(glob.glob(os.path.join(tree, "libs/*/crc/*/configs/*/records/crc-sizes/*.json")) +
                    glob.glob(os.path.join(tree, "kinds/crc/ours/configs/*/records/crc-sizes/*.json"))):
        r = json.load(open(f))
        if r.get("schema") == "crc-sizes/1":
            out[(r["core"], f.split(os.sep)[-4])] = (r, os.path.relpath(f, tree))
    return out


def dated_sizes(tree):
    """(tools-v1.21.24) (core, configuration id, bench commit) -> (record, path, file) of a configuration's own dated
    sizes record (configs/<id>/records/crc-sizes-<date>/<core>.json, made per configuration from the start)"""
    out = {}
    for f in sorted(glob.glob(os.path.join(tree, "libs/*/crc/*/configs/*/records/crc-sizes-2*/*.json"))):
        r = json.load(open(f))
        if r.get("schema") == "crc-sizes/1":
            out[(r["core"], f.split(os.sep)[-4], str(r.get("bench_commit") or "")[:12])] = (r, os.path.relpath(f, tree), f)
    return out


def size_values(S, core, board_dir, ad, use, uses):
    """{flash_bytes, ram_bytes} of a configuration on a board's core, or None where the sizes records hold none"""
    key = (core, use.get("id")) if (core, use.get("id")) in S else (core, None)
    if key not in S:
        return None, None
    r, rel = S[key]
    if use.get("role") == "row":   # a board's CRC unit: the board's own entry
        z = ((r.get("boards") or {}).get(board_dir) or {}).get(ad)
        return (None, None) if not z else ({"flash_bytes": z["table"] + z["code"], "ram_bytes": z["ram"]}, rel)
    base = next((a for a, u in uses.items() if use.get("variant_of") and u["id"] == use["variant_of"]), None)
    z = (r.get("rows") or {}).get((base or ad).replace("adapter_", ""), {}).get("O2")
    if not z:
        return None, None
    ram = z["ram"] + (z["table"] if base else 0)   # its table copied to RAM by the image: in flash and in RAM
    return {"flash_bytes": z["table"] + z["code"], "ram_bytes": ram}, rel


def main(tree, out):
    U = units(tree)
    uses = use_files(tree, U)
    LT, PT = ledger_tools(tree), proof_tools(tree)
    S = sizes(tree)
    SD = dated_sizes(tree)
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
    R, left, base = [], [], {}
    # tools-v1.21.23: after the fixed records, a newer run placed under its configuration (configs/<id>/records/
    # crc-<date>/<board>.json, its tools.txt beside it), as the pools and Protocol Buffers kinds' (tools-v1.18)
    cyc = [(f, f.split(os.sep)[-2], False) for f in sorted(glob.glob(os.path.join(tree, "records/crc/*/*.json")))] + \
        [(f, os.path.basename(f)[:-5], True) for f in sorted(glob.glob(os.path.join(tree, "libs/*/crc/*/configs/*/records/crc-2*/*.json")))]
    for f, bd, dated in cyc:
        rec, rel = json.load(open(f)), os.path.relpath(f, tree)
        if rec.get("schema") not in ("crc-bench/1", "crc-bench/2"):
            continue
        ad, b = rec["adapter"], FW[bd]
        if ad not in U:
            left.append((ad, "cycles", b, f"no unit names this adapter ({rel})")); continue
        pp = per_place(rec)
        date = min(r["time"] for im in rec["images"] for r in im["runs"])[:10]
        run = {k: rec.get(k) for k in ("board", "board_decoded", "core", "clock_hz", "schema", "bench_commit")}
        R.append((ad, "cycles", b, date, {"values": ranges({p: x["results"] for p, x in pp.items()}), "run": run,
                                          "source": [rel], "records_in_release": True,
                                          "tools": tools(rel) or (placed_tools(f) if dated else None)}))
        core = CORE.get(rec["core"].split("(")[-1].rstrip(")"))
        # tools-v1.21.24: the configuration's own dated sizes record of the cycle record's bench commit (configs/<id>/
        # records/crc-sizes-<date>/<core>.json, made per configuration by its update), its tools.txt's tag and its
        # library's branch; else the copy or the shared record as before
        dz = SD.get((core, uses[ad].get("id"), str(rec.get("bench_commit") or "")[:12]))
        if dz:
            sv, srel = size_values({(core, uses[ad].get("id")): dz[:2]}, core, bd, ad, uses[ad], uses)
        else:
            sv, srel = size_values(S, core, bd, ad, uses[ad], uses)
        if sv and dz:
            R.append((ad, "size", b, date, {"values": sv, "core": core, "source": [srel], "records_in_release": True,
                                            "tools": tools(srel) or placed_tools(dz[2]), "_library_branch": True}))
        elif sv:
            R.append((ad, "size", b, date, {"values": sv, "core": core, "source": [srel], "records_in_release": True,
                                            "tools": tools(srel)}))
        elif S:
            left.append((ad, "size", b, f"no size in records/crc/sizes for {core} ({rel})"))
        if U[ad][0] != "ours":
            d = base.setdefault((b, uses[ad].get("crc")), {"per": {}, "src": [], "dates": [], "run": run})
            d["per"].update({(ad, p): x["baseline"] for p, x in pp.items()})
            d["src"].append(rel); d["dates"].append(date)
    refs = {u.get("crc"): c for c, u in uses.items() if u.get("role") == "baseline"}
    for (b, crc), d in sorted(base.items()):
        if crc not in refs:
            left.append((crc, "cycles", b, "the baseline of a CRC no reference of ours names")); continue
        R.append((refs[crc], "cycles", b, min(d["dates"]),
                  {"values": ranges(d["per"]), "run": d["run"], "source": sorted(d["src"]), "records_in_release": True,
                   "tools": None, "baseline": "timed inside the libraries' images of this CRC: the range over every image above"}))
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
        lb = body.pop("_library_branch", False)   # a size result of the configuration's own dated sizes record
        src = ["tools"] if U[ad][0] == "ours" or (test == "size" and not lb) else ["the configuration's library branch"]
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
    with open(os.path.join(out, "not-migrated-crc.tsv"), "w") as fh:
        fh.write("config\ttest\tboard\twhy (source)\n")
        for x in sorted(left):
            fh.write("\t".join(str(v) for v in x) + "\n")
    print(json.dumps({"kind": "crc", "configurations": len(uses), "use_written": len(uses), "results": counts,
                      "not_migrated": len(left)}, sort_keys=True))
