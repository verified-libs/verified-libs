#!/usr/bin/env python3
"""The cryptographic primitives' data, site/data/crypto.json (first job: SHA-256), written from each configuration's
own files (libs/<lib>/crypto/<unit>/configs/<id>/use.json and results/*.json, by the tools' writers) through
site/config_files.py, so it cannot drift from them; site/build.py refuses to build if the file is not what this
program writes (build_refusals). Every number is a result file's; the record of a row is the one its cycles result
names. A kind may hold more than one job: the job is each configuration's "primitive" and a filter on the pages.
Every board a configuration's use file declares gets a row, a declared board without a result one with every test in
"not_tested" (the pages: "supported, not tested"). A known-answer result that did not pass is never shown: the build
stops (a failed answer is a finding and goes the hold way first).
Usage: python3 -I site/crypto_data.py [--write]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import kindgen   # noqa: E402  (what every kind shares: site/kindgen.py)
import lock_pin   # noqa: E402  (a library's version: its pin in kinds/crypto/libs.lock)
import measure   # noqa: E402
import tools_version   # noqa: E402

KIND = "crypto"   # the kind's directory under libs/<lib>/ and its unit_kind (site/kinds.json)
OUT = os.path.join(HERE, "data/crypto.json")
PRIMITIVES = {"sha256": "SHA-256"}   # the jobs, in the pages' order, and their names
# the timed operations of the cycles test: one:L a one-shot hash of L bytes, stream:L/C L bytes fed in pieces of C
OPS = ["one:0", "one:64", "one:1024", "one:4096", "stream:4096/64", "stream:4096/1"]
TESTS = ("kat", "cycles", "size")
# cycles per byte (the owner's word, 2026-12-21; the reviewer's correction): (one:4096 - one:64) / 4032 taken at each
# placement and cache state from the record's first-pass means by the boards side's writer (write_configs_crypto.py),
# its range over the placements carried in the cycles result beside the ops under this key; the page only shows it
CPB = "cpb"
CPB_SHOWN = True
# the comparison's weights: the reader's own, all 0 at the start; "of": where a row has the value (cycles: an operation,
# at the chosen cache; cpb: at the chosen cache; else a number of bytes)
WEIGHTS = [{"id": "short", "name": "Cycles, 64 B", "of": ["cycles", "one:64"]},
           {"id": "cpb", "name": "Cycles per byte", "of": ["cpb"]},
           {"id": "pieces", "name": "Cycles, 4096 B in 1-byte pieces", "of": ["cycles", "stream:4096/1"]},
           {"id": "flash", "name": "Flash bytes", "of": ["flash_bytes"]}, {"id": "stack", "name": "Stack bytes", "of": ["stack_bytes"]}]
# the comparison's filters, in the page's order; what a configuration is under each: filters_of()
FILTERS = [("lang", "Language"), ("licence", "Licence"), ("build", "Build")]
ASM = "C with assembly"
DEFAULT, OWN = "the library's default", "with options of its own"
# the short names of the licences, by the words the use files quote from the libraries' own licence files; a licence
# that is a choice has a name per choice. Words not here stop the build
LICENCES = {
    "this project is licensed under the Unlicense ... or the Zero Clause BSD license ..., at your option": ["Unlicense", "0BSD"],
    "Copyright (c) 2016 Thomas Pornin ... Permission is hereby granted, free of charge, ...": ["MIT"],
    "ISC": ["ISC"], "MIT": ["MIT"], "MIT OR Apache-2.0": ["MIT", "Apache-2.0"],
    "Mbed TLS files are provided under a dual Apache-2.0 OR GPL-2.0-or-later license.": ["Apache-2.0", "GPL-2.0-or-later"],
    "This software is released into the public domain. See UNLICENSE for the full text": ["Unlicense"],
    "The wolfSSL, Inc. software (\u201cwolfSSL Software\u201d) to which this text is appended is made available under the GNU "
    "General Public License version 3 (\u201cGPLv3\u201d) with the following exception: ...": ["GPL-3.0"],
}
# what the licence file says besides, shown after the name: wolfSSL's LICENSING, "a commercial license to wolfSSL and wolfCrypt
# is available"
LICENCE_ALSO = {"GPL-3.0": "commercial licence available"}
ABOUT = {
    "primitives": "the jobs of this kind, by key, with their names; a configuration's 'primitive' is one of them",
    "ops": "the timed operations of the cycles test: one:L a one-shot hash of L bytes, stream:L/C the same L bytes "
           "fed in pieces of C bytes",
    "weights": "the comparison's weights: id, name, and of: where a row has the value (cycles: that operation at the chosen "
               "cache, cpb: at the chosen cache, else a number of bytes)",
    "filters": "the comparison's filters: key and name, and shown: a value's words on the page where they are not the value "
               "itself; a configuration's values are under its own 'filters'",
    "boards": "the boards with a result, by id, in the pages' order (site/kindgen.py page_key)",
    "facts": "per board with a cycles result: its facts from that result's run (site/kindgen.py board_facts)",
    "source": "the records the cycles results name: their place, the commits measured at and the toolchain images "
              "(site/kindgen.py source)",
    "configs": "per configuration (libs/<lib>/crypto/<unit>/configs/<id>/use.json): id, name, library (its directory "
               "under libs/), library_name (its name as its use file gives it), lang, licence, primitive, options (the library's own options as built), boards (the "
               "boards its use file declares), documented_timing (the library's own words on its timing, {quote, where, "
               "note}, quoted, never graded; absent where it says nothing), timing_searched (where it says nothing: "
               "the files and words searched), notes (what was built and timed: {text, where}, from its use file), host_kat (its known-answer result on the host: the sets, each with "
               "its name, source, vectors and passed; null where it has none), host_known_answers (why it has none, in "
               "its use file's words; null where it has a result), filters (its values under each filter: the "
               "language, the short names of its licence, one per choice, and whether it is built as the library's default "
               "or with options of its own, those not every configuration of the library has), licence_short (the licence's short name as the comparison shows it), version (the library's release, or its commit, at the pin tested), tools (its library's last passed "
               "check: site/tools_version.py)",
    "rows": "per declared board and configuration: kat (its known-answer result on that board: the sets and pass), "
            "cycles {on, off}: {op: [min, max]} (its cycles result's values, a range over the placements), cpb "
            "{on, off}: [min, max] (cycles per byte, (one:4096 - one:64) / 4032 at each placement, the range over "
            "them, as its cycles result carries it; absent when not shown), flash_bytes, "
            "ram_bytes, ctx_bytes and, where measured, stack_bytes (its size result), record (the record its cycles "
            "result names), date, not_tested (the tests it has no result of on that board; all three: supported, "
            "not tested)",
}


def load(root=ROOT):
    """[(id, use, {key: result}, ours)]: the libraries' configurations by name (no rows of our own in this kind);
    use["_lib"]: a library's directory under libs/"""
    return kindgen.load(root, KIND, ("row",), name=name_of,
                        each=lambda d, use: dict(use, _lib=d.split(os.sep)[1]))


def name_of(use):
    return use.get("full_name") or use.get("name") or use["config"]


def filters_of(use, uses):
    """a configuration's values under each filter; uses: every configuration's use file"""
    if use.get("licence") not in LICENCES:
        sys.exit(f"crypto: {use['config']}: no short name for the licence {use.get('licence')!r} (crypto_data.py LICENCES)")
    mine = [set(u.get("options") or []) for u in uses if (u["_lib"], u["primitive"]) == (use["_lib"], use["primitive"])]
    own = set(use.get("options") or []) - set.intersection(*mine)
    asm = name_of(use).endswith(", asm)")   # the use file's name says what the code is: "(C, asm)"
    return {"lang": [ASM if asm else use["lang"]], "licence": LICENCES[use["licence"]], "build": [OWN if own else DEFAULT]}


def licence_short(use):
    """the licence's short name as the comparison shows it: "MIT or Apache-2.0" """
    ns = LICENCES[use["licence"]]
    return " or ".join(kindgen.LICENCE_SHOWN.get(n, n) for n in ns) + "".join(f"; {LICENCE_ALSO[n]}" for n in ns if n in LICENCE_ALSO)


def kat_of(r, where):
    """a known-answer result's values as the data carries them; one that failed, does not say that it passed, or
    names no vectors stops the build"""
    v = r["values"]
    sets = v.get("sets") or []
    if v.get("pass") is not True or not sets or any(s["passed"] != s["vectors"] or not s["vectors"] for s in sets):
        sys.exit(f"crypto: {where}: a known-answer result without \"pass\": true and every vector passed is never "
                 "shown (a failed one is a finding: the hold way)")
    return {"sets": [{k: s[k] for k in ("name", "source", "vectors", "passed")} for s in v["sets"]], "pass": True}


def cpb_of(cy):
    """{on, off}: [min, max] cycles per byte as the cycles result carries them, or None"""
    if not (CPB_SHOWN and cy):
        return None
    out = {c: cy["values"][c][CPB] for c in ("on", "off") if (cy["values"].get(c) or {}).get(CPB)}
    return out or None


def build(root=ROOT):
    cs = load(root)
    rel, lmap = tools_version.release(root), tools_version.library_map(root)
    configs, rows, boards, facts = [], [], set(), {}
    for i, use, res, _ in cs:
        if use.get("primitive") not in PRIMITIVES:
            sys.exit(f"crypto: {i}: primitive {use.get('primitive')!r} is not one of {sorted(PRIMITIVES)}")
        hk, no_host = res.get("kat|host||1"), use.get("host_known_answers")
        if hk and no_host:
            sys.exit(f"crypto: {i} has a known-answer result on the host, and its use file says why it has none")
        configs.append({"id": use["config"], "name": name_of(use), "library": use.get("_lib"),
                        "library_name": use.get("library"),
                        "lang": use.get("lang"), "licence": use.get("licence"), "primitive": use["primitive"],
                        "options": use.get("options"), "boards": [b["id"] for b in use.get("boards") or []],
                        "host_kat": kat_of(hk, f"{i}, host") if hk else None, "host_known_answers": no_host,
                        "filters": filters_of(use, [u for _, u, _, _ in cs]), "licence_short": licence_short(use),
                        "documented_timing": use.get("documented_timing"), "timing_searched": use.get("timing_searched"),
                        "notes": use.get("notes") or [],
                        "version": lock_pin.version(root, KIND, use),
                        "tools": tools_version.tools_of(rel, lmap, KIND, use["config"])})
        for r in res.values():
            if r["board"] == "host":
                continue
            boards.add(r["board"])
            if r["test"] == "cycles" and r.get("run"):
                facts.setdefault(r["board"], kindgen.board_facts(r["board"], r["run"]))
    boards = sorted(boards, key=lambda b: kindgen.page_key(facts[b]["name"] if b in facts else None, b))
    for b in boards:
        # one measure id per board (its records measured the same way), or one table could not hold them
        kindgen.one_measure((measure.measure_id(kindgen.record(s)) for _, _, res, _ in cs for r in res.values()
                             if r["board"] == b and r["test"] == "cycles" for s in r["source"]), f"crypto, board {b}")
        for (i, use, res, _), c in zip(cs, configs):
            got = {t: res.get(f"{t}|{b}||1") for t in TESTS}
            if b not in c["boards"]:
                if any(got.values()):
                    sys.exit(f"crypto: {i} has a result on {b}, which its use file does not declare")
                continue
            cy, sz = got["cycles"], got["size"]
            row = {"board": b, "config": use["config"],
                   "kat": kat_of(got["kat"], f"{i}, {b}") if got["kat"] else None,
                   "cycles": {c_: {op: (cy["values"].get(c_) or {}).get(op) for op in OPS} for c_ in ("on", "off")}
                   if cy else None}
            p = cpb_of(cy)
            if p:
                row["cpb"] = p
            for k in ("flash_bytes", "ram_bytes", "ctx_bytes", "stack_bytes"):
                if sz and k in sz["values"]:
                    row[k] = sz["values"][k]
                elif k != "stack_bytes":
                    row[k] = None
            first = cy or sz or got["kat"]
            row["record"] = first["source"][0] if first else None
            row["date"] = first["date"] if first else None
            nt = [t for t in TESTS if not got[t]]
            if nt:
                row["not_tested"] = nt
            rows.append(row)
    cyc = [s for _, _, res, _ in cs for r in res.values() if r["test"] == "cycles" for s in r["source"]]
    # in words, since the records have no directory of their own (a path here is a link the release gate follows); the
    # toolchain image by its own name, without podman's "localhost/"
    src = kindgen.source("libs, in each configuration's own records directory", cyc)
    src["toolchain_image"] = [i.removeprefix("localhost/") for i in src["toolchain_image"]]
    shown = {k: v for k, v in kindgen.LICENCE_SHOWN.items() if any(k in c["filters"]["licence"] for c in configs)}
    return {"kind": KIND, "about": ABOUT, "source": src,
            "primitives": [{"id": k, "name": v} for k, v in PRIMITIVES.items()], "ops": OPS,
            "weights": WEIGHTS, "filters": [{"key": k, "name": v, **({"shown": shown} if k == "licence" and shown else {})}
                                            for k, v in FILTERS],
            "boards": boards, "facts": {b: facts[b] for b in boards if b in facts},
            "configs": configs, "rows": rows}


def text(root=ROOT):
    return json.dumps(build(root), indent=1, ensure_ascii=False) + "\n"


def build_refusals():
    """what site/build.py refuses to build on (site/kinds.json "module"): this kind's data or pages not as written"""
    import crypto_tables
    if not os.path.exists(OUT) or open(OUT).read() != text():
        return ["build refused: site/data/crypto.json is not up to date (python3 -I site/crypto_data.py --write)"]
    for pg in (crypto_tables.PAGE, crypto_tables.METHOD):
        if len(set(crypto_tables.page_text(pg))) != 1:
            return [f"build refused: {pg} is not up to date (python3 -I site/crypto_tables.py --write {pg})"]
    return []


def counts():
    """the overview's counts (site/kinds_page.py, site/kinds.json "counts")"""
    D = build()
    return {"libraries": len({c["library"] for c in D["configs"]}), "configurations": len(D["configs"]),
            "boards": len(D["boards"]), "primitives": len({c["primitive"] for c in D["configs"]})}


def block(n):
    """the kind's block of the overview, site/content/kinds.md (site/kinds.json "block"); ends with a newline"""
    return f"""## Cryptographic primitives

- **What is measured:** whether each implementation gives the published answers (known-answer test vectors), the
  cycles of a hash at several lengths, whole and in pieces, and the bytes of flash and RAM.
- **What is not measured:** whether the time taken depends on the data or the key.
- **Libraries:** {n['libraries']}, in {n['configurations']} configurations (SHA-256).
- **Boards:** {n['boards']}.
- **Results:** [results page](results-crypto.md)
- **Method:** [method page](method-crypto.md)
- **Comparison page:** [Compare](compare-crypto.html)
- **How to repeat:** [Reproduce, "The cryptographic primitives' records"](reproduce.md#the-cryptographic-primitives-records)
"""


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        open(OUT, "w").write(text())
        print(f"{os.path.relpath(OUT, ROOT)}: written")
    else:
        print(text(), end="")
