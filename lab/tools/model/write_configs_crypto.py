#!/usr/bin/env python3
"""write_configs_crypto.py: the cryptographic-primitives kind's part of write_configs.py (`write_configs.py TREE OUT
--kind crypto`; from the kind skeleton's), in the form of the other kinds': one configuration = one row = one
directory, configs/<id>/ with use.json and results/, from the records that exist; nothing measured again, no record
changed; the same bytes twice.

Units: libs/<lib>/crypto/<unit>/unit.tsv. <id> = the adapter without "adapter_", "_" as "-"; the name from a "name" row
of the unit's use-read.tsv, else kinds/crypto/configs.txt (its third field); the language from configs.txt.
use.json (vl-use/1): config, id, full_name, kind, primitive ("sha256"), lang, library, own false, the unit's plain rows
(licence, repository), notes, documented_timing (a "timing" row: the library's own words, quoted, never graded; a
"timing-note" row: what they concern where it is not SHA-256) or else timing_searched (rows "timing-files", "timing-words"
and "timing-searched-note": the files and words searched at the pin where nothing on SHA-256 was found), options (the configuration's defines or Rust cfg, kinds/crypto/build.txt), boards (the
boards it applies to, always written out: build.txt's boards, all six unless it names fewer). A build.txt line with measured=no
is a configuration without records, named in use-read.tsv alone: its use.json, no results.
An AEAD configuration (build.txt prim=): primitive is that name, and besides "host_options" (the host builds' own defines
or cfg), "host_other_code" (host_other=) and "aead": {<field>: {"text", "where"}} from its rows "aead-<field>": tag-check
(who compares the tag), after-refusal and buffers (the library's words on the output after a refused tag and on one
buffer for input and output, or that it says nothing), added (what the adapter does beside the library's calls inside the
timed part), and others as notes of the same form; and, for a library with more than one AEAD configuration, "build": {"is":
"default" (what the library ships), "own" (with options of its own, named in "options") or "one-of" (one of the library's
implementations, named by the caller), "options", "why"[, "note"]}, from its rows "build", "build-why" and "build-note". Once it has records, also what they say the library takes, the same on
every board: key_lens, nonce_lens, tag_lens, key_setup (true: the library has one of its own, so seal and open
do not contain it; false: they do), buffers ("both", "in-place", "separate" or "open-in-place": sealed into a second
buffer, opened either way), tag_check ("library", "library-call", "adapter") and after_refusal ("untouched", "zeroed", "not stated").
results/<test>-<board>-none-1c-<date>.json (vl-result/1), from a configuration's dated records,
configs/<id>/records/crypto-<date>/<board>.json (crypto-bench/1, /2; tools.txt beside it) and
configs/<id>/records/crypto-host-<date>/host.json (crypto-host/1):
  kat     {"sets": [{"name", "source", "vectors", "passed"}], "pass": bool}, per board (the board's five sets: every
          run of the record gave the expected folds, or there is no record) and for the host ("host": the sets of the
          host test in every build named in "source", "passed" the fewest of the builds)
  cycles  {"on"|"off": {"<op>": [min, max], ..., "cpb": [min, max]}}: per operation the range of the first pass's
          means over the eight placements; cpb per placement (one:4096 - one:64) / 4032 from the same means, its range;
          "run": the record's board, its description, core, clock and bench commit
  size    {"flash_bytes", "ram_bytes", "ctx_bytes"[, "stack_bytes"]}: the bytes the configuration's adapter and library
          add to an image (onecrypto.py map_sizes()), its context, and the deepest stack of its operations (the first
          pass, all placements; left out where the record has none)
  of an AEAD record (crypto-aead-bench/1, /2): kat also "not_taken" ([{"name", "vectors", "why"}]: sets, or cases of the host,
          that the library does not take), for the host "not_defined_by_c" where the record has
          such places ([{"what", "file", "lines", "check"[, "compiler"]}], one per file and kind of place), and "refused_output" (the one thing a refused tag leaves in the output); cycles
          its own operations, one the library does not have left out, "cpb_seal" and "cpb_open" (as cpb, from 4096 and 64
          bytes), and beside the caches "timed_buffers" ("in-place" or "separate") and, where the record has any, "not_timed" ({"on"|"off":
          ["<op>", ...]}: the operations whose call may be longer than the program can count); size also "stream_bytes", the streamed form's context, where it has one
  a result's tools: its ledger line's (the record's path and bench commit), else a proof's, else the tools.txt beside a
  dated record
"""
import glob, json, os, re, sys

FW = {"nrf5340": "nrf5340dk", "rp2350": "pico2", "samd20": "sam-d20-xpro", "stm32g0b1": "nucleo-g0b1re",
      "stm32g474": "nucleo-g474re", "stm32h723": "nucleo-h723zg"}
LANG = {"c": "C", "cpp": "C++", "rust": "Rust"}
OPS = ["one:0", "one:64", "one:1024", "one:4096", "stream:4096/64", "stream:4096/1"]
PLAIN = ("licence", "repository")
CACHE = ("off", "on")


def slug(ad):
    return re.sub(r"^adapter_", "", ad).replace("_", "-")


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")


def units(tree):
    out = {}
    for u in sorted(glob.glob(os.path.join(tree, "libs/*/crypto/*/unit.tsv"))):
        ud = os.path.relpath(os.path.dirname(u), tree)
        lib = ud.split(os.sep)[1]
        for l in open(u):
            if l.startswith("#") or not l.strip():
                continue
            for c in l.rstrip("\n").split("\t")[3].split(";"):
                if c in out:
                    sys.exit(f"write_configs: {c} in two units ({out[c][1]}, {ud})")
                out[c] = (lib, ud)
    return out


def use_files(tree, U):
    reads, build = {}, {}
    for line in open(os.path.join(tree, "kinds/crypto/build.txt")):
        f = line.split("#")[0].rstrip("\n").split("\t")
        if len(f) > 1 and f[0].strip():
            build[f[0].strip()] = dict(kv.strip().partition("=")[::2] for kv in f[1:] if kv.strip())
    for ud in sorted({ud for _, ud in U.values()}):
        p = os.path.join(tree, ud, "use-read.tsv")
        if not os.path.isfile(p):
            continue
        for l in open(p):
            if l.startswith("#") or not l.strip():
                continue
            c, field, quote, where = l.rstrip("\n").split("\t")[:4]
            if c not in U and build.get(c, {}).get("measured") == "no":     # named on the pages, no records: it is this unit's
                U[c] = (ud.split(os.sep)[1], ud)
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
    for line in open(os.path.join(tree, "kinds/crypto/configs.txt")):
        f = line.split(None, 2)
        if f and not f[0].startswith("#") and len(f) == 3:
            ct[f[0]] = (LANG.get(f[1]), f[2].split()[0], f[2].strip())
    out = {}
    for c, (lib, ud) in sorted(U.items()):
        rd = reads.get(c, {})
        full = (rd.get("name") or {}).get("quote") or (ct.get(c) or (None, None, None))[2]
        if not full:
            sys.exit(f"write_configs: {c}: no name (a name row or kinds/crypto/configs.txt)")
        use = {"schema": "vl-use/1", "config": c, "id": slug(c), "full_name": full, "kind": "crypto", "own": False,
               "primitive": "sha256",
               "lang": (ct.get(c) or (LANG.get(build.get(c, {}).get("lang")),))[0],
               # the first word of its name in configs.txt, or a "library" row where the name is longer (Mbed TLS)
               "library": (rd.get("library") or {}).get("quote") or (ct.get(c) or (None, None))[1]}
        for k in PLAIN:
            if k in rd:
                use[k] = rd[k]["quote"]
        if rd.get("notes"):
            use["notes"] = rd["notes"]
        if "timing" in rd:   # the library's own words on timing, quoted with their source, never graded
            use["documented_timing"] = {"quote": rd["timing"]["quote"], "where": rd["timing"]["where"]}
            if "timing-note" in rd:   # what the words concern where it is not SHA-256 itself
                use["documented_timing"]["note"] = rd["timing-note"]["quote"]
        elif "timing-files" in rd:   # nothing said: where it was looked for, at the pin, so the "nothing" is checkable
            use["timing_searched"] = {"files": rd["timing-files"]["quote"].split(),
                                      "words": [w.strip() for w in rd["timing-words"]["quote"].split(";")],
                                      "at": rd["timing-files"]["where"]}
            if "timing-searched-note" in rd:
                use["timing_searched"]["note"] = rd["timing-searched-note"]["quote"]
        b = build.get(c, {}).get("boards", "all").split()
        use["boards"] = [{"id": FW[x]} for x in sorted(FW)] if b == ["all"] else [{"id": FW[x]} for x in sorted(b)]
        opts = build.get(c, {}).get("defs", "").split() + [f"--cfg {x}" for x in build.get(c, {}).get("cfg", "").split()]
        use["options"] = opts
        if build.get(c, {}).get("host") == "no":   # as the board records say it (cryptorecords.py HOST_NONE)
            use["host_known_answers"] = ("none: this code runs on the boards only; its known answers are the boards' "
                                         "sets, a smaller set than the host's")
        if build.get(c, {}).get("measured") == "no":
            use["host_known_answers"] = "not tested"
        prim = build.get(c, {}).get("prim")
        if prim:
            use["primitive"] = prim
            ho = build[c].get("hostdefs", "").split() + [f"--cfg {x}" for x in build[c].get("hostcfg", "").split()]
            use.update({k: v for k, v in (("host_options", ho), ("host_other_code", build[c].get("host_other"))) if v})
            if "build" in rd:   # which of the library's builds this is, where it has more than one here
                kind, _, o = rd["build"]["quote"].partition(" ")
                o = re.split(r" (?=-)", o) if o else []   # a Rust option has a space of its own: --cfg name="value"
                if kind not in ("default", "own", "one-of") or (kind == "own") != bool(o) or not set(o) <= set(opts) or "build-why" not in rd:
                    sys.exit(f"write_configs: {c}: its build row does not fit its options, or says no why")
                use["build"] = {"is": kind, "options": o}
                use["build"].update({k: {"text": rd["build-" + k]["quote"], "where": rd["build-" + k]["where"]}
                                     for k in ("why", "note") if "build-" + k in rd})
            use["aead"] = {k[5:].replace("-", "_"): {"text": v["quote"], "where": v["where"]} for k, v in sorted(rd.items()) if k.startswith("aead-")}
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


def placed_tools(f):
    """the tools tag in the tools.txt beside a dated record (kinds.py place), or None"""
    t = os.path.join(os.path.dirname(f), "tools.txt")
    return open(t).read().strip() or None if os.path.isfile(t) else None


def first_means(rec, cache, op):
    """{placement: the first pass's mean} of an operation"""
    return {im["place"]: r["results"][f"{op}/cache_{cache}"]["mean"] for im in rec["images"] for r in im["runs"]
            if r["pass"] == 1 and r["results"].get(f"{op}/cache_{cache}")}


def cycles(rec):
    """{cache: {op: [min, max], "cpb": [min, max]}}: the first pass's mean per placement, their range; cpb per
    placement from that placement's one:4096 and one:64"""
    out = {}
    for cache in CACHE:
        o = {}
        for op in OPS:
            vals = list(first_means(rec, cache, op).values())
            if vals:
                o[op] = [min(vals), max(vals)]
        a, b = first_means(rec, cache, "one:4096"), first_means(rec, cache, "one:64")
        cpb = [(a[p] - b[p]) / 4032 for p in a if p in b]
        if cpb:
            o["cpb"] = [min(cpb), max(cpb)]
        if o:
            out[cache] = o
    return out


def kat_board(rec):
    """the board's sets: a record exists only when every run gave the expected folds (cryptorecords.py)"""
    sets = [{"name": x["name"], "source": x["source"], "vectors": x["vectors"], "passed": x["vectors"]}
            for x in rec.get("kat_sets") or []]
    return {"sets": sets, "pass": bool(sets)}


# the checks of kinds/crypto/bench/hostbuild.py NOT_DEFINED: what a report of it means, by its first words, and what the
# compiler says of it; a report with no entry here stops the writer
C_PLACES = {"shift-base": (("left shift of negative value", "shifts a negative int to the left"),
                           ("left shift of ", "shifts a value to the left into the sign bit of an int"))}
C_COMPILER = {"shift-base": "GCC documents the result it gives"}


def not_defined(places):
    """the host record's places, together per file and kind; the file as the library's repository has it"""
    out = {}
    for x in places:
        what = next((w for start, w in C_PLACES.get(x["check"], ()) if x["words"].startswith(start)), None)
        if what is None:
            sys.exit(f"write_configs: no words for {x['check']}: {x['words']}")
        d = out.setdefault((x["file"], x["check"], what), {"what": what, "file": x["file"].split("/", 1)[-1], "lines": [], "check": x["check"]})
        d["lines"] = sorted(set(d["lines"] + [x["line"]]))
        if x["check"] in C_COMPILER:
            d["compiler"] = C_COMPILER[x["check"]]
    return [out[k] for k in sorted(out)]


def aead_cycles(rec):
    """cycles() for an AEAD record's operations"""
    out = {}
    for cache in CACHE:
        o = {op: [min(v), max(v)] for op in rec["ops"] for v in [list(first_means(rec, cache, op).values())] if v}
        for d in ("seal", "open"):
            a, b = first_means(rec, cache, f"{d}:4096"), first_means(rec, cache, f"{d}:64")
            x = [(a[p] - b[p]) / 4032 for p in a if p in b]
            if x:
                o[f"cpb_{d}"] = [min(x), max(x)]
        out[cache] = o
    out["timed_buffers"] = "in-place" if rec["buffers"] == "in-place" else "separate"
    if rec.get("not_timed"):
        for x in rec["not_timed"]:
            op, _, cache = x.rpartition("/cache_")
            out.setdefault("not_timed", {}).setdefault(cache, []).append(op)
    return out


STACK_PAINT = 4096   # kinds/crypto/bench/main.c: the bytes painted; a call that goes deeper reads as exactly this


AEAD_PAINT = 8192    # main_aead.c


def stack(rec):
    """(the deepest stack of any operation, why there is none): a value at the painted depth is a floor, not a figure"""
    v = [x for im in rec["images"] for r in im["runs"] if r["pass"] == 1 for x in (r.get("stack") or {}).values() if x]
    paint = AEAD_PAINT if rec["schema"].startswith("crypto-aead") else STACK_PAINT
    if v and max(v) >= paint:
        return None, f"stack: {max(v)} bytes is the whole painted depth ({paint}): deeper than measured, no figure"
    return (max(v) if v else None), None


def main(tree, out):
    U = units(tree)
    uses = use_files(tree, U)
    LT, PT = ledger_tools(tree), proof_tools(tree)

    def tools(rel, rec, f, dated):
        bc = str(rec.get("bench_commit") or "")[:12]
        return (LT[rel][1] if rel in LT and LT[rel][0] == bc else None) or PT.get(rel) or (placed_tools(f) if dated else None)
    R, left = [], []
    recs = [(f, f.split(os.sep)[-2], False) for f in sorted(glob.glob(os.path.join(tree, "records/crypto/*/*.json")))] + \
        [(f, os.path.basename(f)[:-5], True) for f in sorted(glob.glob(os.path.join(tree, "libs/*/crypto/*/configs/*/records/crypto-2*/*.json")))]
    for f, bd, dated in recs:
        rec, rel = json.load(open(f)), os.path.relpath(f, tree)
        if rec.get("schema") not in ("crypto-bench/1", "crypto-bench/2", "crypto-aead-bench/1", "crypto-aead-bench/2"):
            continue
        aead = rec["schema"].startswith("crypto-aead")
        ad, b = rec["adapter"], FW[bd]
        if ad not in U:
            left.append((ad, "cycles", b, f"no unit names this adapter ({rel})")); continue
        date = min(r["time"] for im in rec["images"] for r in im["runs"])[:10]
        run = {k: rec.get(k) for k in ("board", "board_decoded", "core", "clock_hz", "bench_commit")}
        common = {"source": [rel], "records_in_release": True, "tools": tools(rel, rec, f, dated)}
        kv = kat_board(rec)
        if aead:
            kv.update({k: rec[f] for k, f in (("not_taken", "kat_not_taken"),)}, refused_output=rec["refused_output"][0])
            takes = {k: rec[k] for k in ("key_lens", "nonce_lens", "tag_lens", "key_setup", "buffers", "tag_check", "after_refusal")}
            if any(uses[ad].get(k, v) != v for k, v in takes.items()):
                sys.exit(f"write_configs: {rel}: what {ad} takes is not what another board's record says")
            uses[ad].update(takes)
        R.append((ad, "cycles", b, date, dict(common, values=aead_cycles(rec) if aead else cycles(rec), run=run)))
        R.append((ad, "kat", b, date, dict(common, values=kv, run=run)))
        z = rec.get("sizes") or {}
        sv = {"flash_bytes": z.get("flash_bytes"), "ram_bytes": z.get("ram_bytes"), "ctx_bytes": rec.get("ctx_bytes")}
        if aead and rec["stream_bytes"]:
            sv["stream_bytes"] = rec["stream_bytes"]
        st, why = stack(rec)
        if st:
            sv["stack_bytes"] = st
        if why:
            left.append((ad, "size", b, f"{why} ({rel})"))
        R.append((ad, "size", b, date, dict(common, values=sv)))
    for f in sorted(glob.glob(os.path.join(tree, "libs/*/crypto/*/configs/*/records/crypto-host-2*/host.json"))):
        rec, rel = json.load(open(f)), os.path.relpath(f, tree)
        if rec.get("schema") != "crypto-host/1":
            continue
        ad = rec["adapter"]
        if rec.get("pass") is not True:   # a missing verdict is no pass
            sys.exit(f"write_configs: {rel}: pass is {rec.get('pass')!r}: no host result is written from it")
        if ad not in U:
            left.append((ad, "kat", "host", f"no unit names this adapter ({rel})")); continue
        common = {"source": [rel], "records_in_release": True, "tools": tools(rel, rec, f, True)}
        more = {"not_taken": rec["not_taken"], "refused_output": rec["refused_output"][0]} if "refused_output" in rec else {}
        if rec.get("not_defined_by_c"):
            more["not_defined_by_c"] = not_defined(rec["not_defined_by_c"])
        R.append((ad, "kat", "host", rec["time"][:10], dict(common, values=dict({"sets": rec["sets"], "pass": rec["pass"]}, **more),
                                                               run={"host": rec.get("host_builds")})))
    for c, u in sorted(uses.items()):
        dump(os.path.join(out, U[c][1], "configs", u["id"], "use.json"), u)
    counts = {}
    for ad, test, b, date, body in sorted(R, key=lambda r: tuple(str(x) for x in r[:4])):
        u = uses[ad]
        name = f"{test}-{b}-none-1c-{date}.json"
        p = os.path.join(out, U[ad][1], "configs", u["id"], "results", name)
        if os.path.exists(p):
            sys.exit(f"write_configs: two results for {u['id']}/results/{name}")
        dump(p, {"schema": "vl-result/1", "config": u["id"], "test": test, "board": b, "mode": None, "cores": 1,
                 "date": date, **body, "source_branch": ["the configuration's library branch"]})
        counts[test] = counts.get(test, 0) + 1
    with open(os.path.join(out, "not-migrated-crypto.tsv"), "w") as fh:
        fh.write("config\ttest\tboard\twhy (source)\n")
        for x in sorted(left):
            fh.write("\t".join(str(v) for v in x) + "\n")
    print(json.dumps({"kind": "crypto", "configurations": len(uses), "use_written": len(uses), "results": counts,
                      "not_migrated": len(left)}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
