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
PRIMITIVES = {"sha256": "SHA-256", "chacha20-poly1305": "ChaCha20-Poly1305", "aes-gcm": "AES-GCM"}   # the jobs, in the pages' order, and
#   their names; the data names a job once a configuration of it is in the tree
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
# a job that encrypts and checks a tag (AEAD) has a table per direction: its operations with their column heads, the key its
# cycles per byte stand under (4096 and 64 bytes of that direction, as CPB above), and where the weights take their values
LENGTHS = [("0", "0 B"), ("64", "64 B"), ("1024", "1024 B"), ("4096", "4096 B")]
SETUP = ["setup", "key setup"]


def aead_table(d, name, more, aes=False):
    """the table of a direction; more: its operations beside the lengths, each a weight "pieces" too; aes: a key length more,
    timed at its key setup and at 4096 bytes, and the column "AES tables" ("aes_tables")"""
    w = {"short": ("Cycles, 64 B", ["cycles", f"{d}:64"]), "cpb": ("Cycles per byte", [f"cpb_{d}"]),
         **{"pieces": (f"Cycles, {h}", ["cycles", op]) for op, h in more}}
    return {"id": d, "name": name, "cpb": f"cpb_{d}", **({"aes_tables": True} if aes else {}),
            "ops": ([["setup", "key setup, 128-bit key"], ["setup256", "key setup, 256-bit key"]] if aes else [SETUP])
            + [[f"{d}:{n}", h] for n, h in LENGTHS] + ([[f"{d}256:4096", "4096 B, 256-bit key"]] if aes else []) + more,
            "weights": [{"id": m["id"], "name": w[m["id"]][0], "of": w[m["id"]][1]} if m["id"] in w else m for m in WEIGHTS
                        if m["id"] in w or len(m["of"]) == 1 and m["id"] != "cpb"]}


def aead_tables(aes=False):
    return [aead_table("seal", "Seal", [["stream:4096/64", "4096 B in 64-byte pieces"]], aes), aead_table("open", "Open", [], aes)]


TABLES = {"chacha20-poly1305": aead_tables(), "aes-gcm": aead_tables(aes=True)}
AES = tuple(p for p, ts in TABLES.items() if ts[0].get("aes_tables"))
# where an AES configuration keeps the tables its AES reads while it works: its use file's word (aead.tables), one of these
AES_TABLES = ("none", "in flash", "in RAM, made at the start", "in RAM, one set per context")
KEYS_ONLY = "-DVL_KEY_LENS="   # the build option that keeps a configuration to fewer key lengths than its library has
# such a job's filters beside FILTERS, from what the library takes (AEAD_USE) and its results
AEAD_FILTERS = [("tag", "Tag compared by"), ("refused", "Output after a refused tag"), ("inplace", "In place"), ("stream", "Streamed form")]
AES_FILTERS = [("tables", "AES tables")]
REFUSED = {"not stated": "the library does not say", "undefined": "documented as undefined"}   # the others as they are
TAG_BY = {"library": "the library", "library-call": "the library, in a call of its own", "adapter": "our adapter"}
IN_PLACE = {"both": "in place or into a second buffer", "in-place": "in place only", "separate": "into a second buffer only",
            "open-in-place": "open only"}
# what an AEAD configuration's use file says besides (the tools' writer): what the library takes, from its records, and
# the library's own words
AEAD_USE = ("key_lens", "nonce_lens", "tag_lens", "key_setup", "buffers", "tag_check", "after_refusal", "aead",
            "host_options", "host_other_code")
# the comparison's filters, in the page's order; what a configuration is under each: filters_of()
FILTERS = [("lang", "Language"), ("licence", "Licence"), ("build", "Build")]
ASM = "C with assembly"
DEFAULT, OWN, ONE_OF = "the library's default", "with options of its own", "one of the library's implementations"
# what a use file's "build" says the configuration is ({"is", "options": those that count, "why": {"text", "where"}} and, where
# there is something to say at the row, "note": {"text", "where"}); without it the options decide (filters_of)
BUILD_IS = {"default": DEFAULT, "own": OWN, "one-of": ONE_OF}
# the short names of the licences, by the words the use files quote from the libraries' own licence files; a licence
# that is a choice has a name per choice. Words not here stop the build
LICENCES = {
    "this project is licensed under the Unlicense ... or the Zero Clause BSD license ..., at your option": ["Unlicense", "0BSD"],
    "Copyright (c) 2016 Thomas Pornin ... Permission is hereby granted, free of charge, ...": ["MIT"],
    "ISC": ["ISC"], "MIT": ["MIT"], "MIT License": ["MIT"], "CC0-1.0": ["CC0-1.0"], "CC0 1.0 Universal": ["CC0-1.0"],
    "Project code is licensed under GPL-2.0-or-later, with an additional permission to link": ["GPL-2.0-or-later"],
    "This is free and unencumbered software released into the public domain.": ["Unlicense"],
    "MIT OR Apache-2.0": ["MIT", "Apache-2.0"], "Apache-2.0 OR MIT": ["MIT", "Apache-2.0"],
    "In conclusion, you should consider the combined work MIT licensed.": ["MIT"],
    "Monocypher as a whole is dual-licensed. ... The first licence is a regular 2-clause BSD licence. The second licence is "
    "the CC-0 from Creative Commons.": ["BSD-2-Clause", "CC0-1.0"],
    "Mbed TLS files are provided under a dual Apache-2.0 OR GPL-2.0-or-later license.": ["Apache-2.0", "GPL-2.0-or-later"],
    "This software is released into the public domain. See UNLICENSE for the full text": ["Unlicense"],
    "The wolfSSL, Inc. software (\u201cwolfSSL Software\u201d) to which this text is appended is made available under the GNU "
    "General Public License version 3 (\u201cGPLv3\u201d) with the following exception: ...": ["GPL-3.0"],
}
# what the licence file says besides, shown after the name: wolfSSL's LICENSING, "a commercial license to wolfSSL and wolfCrypt
# is available"; by the words the use files quote: tiny-crypto-c's "additional permission to link" (of Espressif's ESP-IDF)
LICENCE_ALSO = {"GPL-3.0": "commercial licence available",
                "Project code is licensed under GPL-2.0-or-later, with an additional permission to link": "additional linking permission"}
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


# said only when the data has a job with a table per direction
ABOUT_AEAD = {
    "primitives": "; one with 'tables' has a table per direction (seal: encrypt and make the tag; open: check the tag and "
                  "decrypt), each with its operations and their column heads, the key of its cycles per byte, and its weights",
    "configs": "; of a job with tables also what the library takes, the same in its records of every board: key_lens, "
               "nonce_lens, tag_lens (bytes), key_setup (true: the library has a key setup of its own, timed as 'setup', and "
               "seal and open do not contain it; false: they do), buffers (both, in-place, separate, open-in-place: sealed "
               "into a second buffer, opened either way), tag_check (who compares the tag: library, library-call: a function "
               "of the library the caller must call, adapter: our adapter), after_refusal (what the library documents of the "
               "output after a refused tag: untouched, zeroed, not stated); aead: its own words on these, each with its place; "
               "host_options, host_other_code: where the host's build differs from the boards'",
    "configs_aes": "; of an AES job: keys (key_lens in words, as built), keys_limited (true: the library has more key lengths "
                   "than this build), after_refusal also undefined (the library documents the output as undefined), and in "
                   "aead tables (where the tables its AES reads while it works are: " + "; ".join(AES_TABLES) + ")",
    "rows_not_timed": "; not_timed {on, off}: the operations of which one call may take more than 4,294,967,295 cycles, the "
                      "most our program counts",
    "rows": "; of a job with tables: cycles by the operations the library has, cpb_seal and cpb_open in place of cpb, "
            "timed_buffers (in-place or separate: the form that is timed), stream_bytes (the streamed form's context), and in "
            "kat not_taken (the sets or cases the library does not take, and why) and refused_output (what a refused tag left "
            "in the output: untouched, zeroed, plaintext or other)",
    "configs_build": "; build_note, where there is one: what else is to be said of the implementation the row is, with its place",
    "rows_not_measured": "; not_measured (true): a board the configuration is not measured on though it could run there; its "
                         "build_note says why",
    "configs_c": "; host_kat's not_defined_by_c, where there is any: where the library's code uses C in a way the C standard "
                 "does not define and every answer was right (what, file, lines, compiler: what a compiler documents of it)",
}


# what our own build does to a library's numbers, said at its configurations as a build's note is (not in its use file,
# whose words are of the library); by configuration, with its place
FREESTANDING = {"text": "Built with -ffreestanding, which makes Mbed TLS's code larger on the Cortex-M4, M7 and M33 and can cost it cycles",
                "where": "https://verified-libs.org/method-crypto.html#compiler-flags"}
OUR_BUILD = {c: FREESTANDING for c in ("adapter_mbedtls_sha256", "adapter_mbedtls_sha256_smaller", "adapter_mbedtls_chachapoly")}


def build_note_of(use):
    """the note of what a configuration's build is: its use file's, or ours of our build (one with both stops the build)"""
    said, ours = (use.get("build") or {}).get("note"), OUR_BUILD.get(use["config"])
    if said and ours:
        sys.exit(f"crypto: {use['config']}: a build's note in its use file and one of ours (OUR_BUILD): a row shows one")
    return said or ours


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
    said = use.get("build")
    if said and (said.get("is") not in BUILD_IS or not (said.get("why") or {}).get("where") or bool(said.get("options")) != (said["is"] == "own")
                 or not set(said.get("options") or []) <= set(use.get("options") or [])):
        sys.exit(f"crypto: {use['config']}: its \"build\" is not one of {sorted(BUILD_IS)} with a reason and its place, and the options that count where it is \"own\"")
    asm = name_of(use).endswith(", asm)")   # the use file's name says what the code is: "(C, asm)"
    return {"lang": [ASM if asm else use["lang"]], "licence": LICENCES[use["licence"]],
            "build": [BUILD_IS[said["is"]] if said else OWN if own else DEFAULT]}


def after_refusal(use):
    """what the library documents of the output after a refused tag; "undefined" where its own words say so"""
    said = ((use.get("aead") or {}).get("after_refusal") or {}).get("text", "")
    return "undefined" if use["after_refusal"] == "not stated" and "output data is undefined" in said else use["after_refusal"]


def in_place(use):
    """the forms the library documents: a configuration timed with separate buffers only takes both where the library's
    own words are of one buffer too"""
    said = ((use.get("aead") or {}).get("buffers") or {}).get("text", "nothing is said")
    return "both" if use["buffers"] == "separate" and not said.startswith("nothing is said") else use["buffers"]


def aes_of(use):
    """what the data says of an AES configuration besides: its key lengths in words, and whether its library has more"""
    if (use["aead"].get("tables") or {}).get("text") not in AES_TABLES:
        sys.exit(f"crypto: {use['config']}: where its AES tables are is not one of {AES_TABLES}")
    ks = [str(8 * k) for k in use.get("key_lens") or []]
    return {**({"keys": (", ".join(ks[:-1]) + " and " if ks[1:] else "") + ks[-1] + " bits"} if ks else {}),
            **({"keys_limited": True} if any(o.startswith(KEYS_ONLY) for o in use.get("options") or []) else {})}


def aead_filters_of(use, res):
    """such a job's values under AEAD_FILTERS; none before its first result, which says what the library takes"""
    if not use.get("tag_check"):
        return {k: [] for k, _ in AEAD_FILTERS}
    after = after_refusal(use)
    stream = any("stream:4096/64" in r["values"]["on"] for r in res.values() if r["test"] == "cycles")
    return {"tag": [TAG_BY[use["tag_check"]]], "refused": [REFUSED.get(after, after)],
            "inplace": [IN_PLACE[in_place(use)]], "stream": ["yes" if stream else "no"]}


def licence_short(use):
    """the licence's short name as the comparison shows it: "MIT or Apache-2.0" """
    ns = LICENCES[use["licence"]]
    return " or ".join(kindgen.LICENCE_SHOWN.get(n, n) for n in ns) + "".join(f"; {LICENCE_ALSO[n]}" for n in [*ns, use["licence"]] if n in LICENCE_ALSO)


def not_measured_on(use):
    """the boards a configuration that could run there is not measured on, by id, from its use file's own words
    (aead.not_measured; the reason is its build's note); such a board gets a row that says "not measured"."""
    ids = ((use.get("aead") or {}).get("not_measured") or {}).get("text", "").split()
    declared = [b["id"] for b in use.get("boards") or []]
    if ids and (set(ids) & set(declared) or not (use.get("build") or {}).get("note")):
        sys.exit(f"crypto: {use['config']}: not_measured names a board it declares, or its build has no note that says why")
    return ids


def not_tested_on(use):
    """the boards a configuration's library supports that it was not built for, by id, from its use file's own words
    (aead.not_tested; the reason is its build's note); such a board gets a row that says "supported, not tested"."""
    ids = ((use.get("aead") or {}).get("not_tested") or {}).get("text", "").split()
    if ids and (set(ids) & {b["id"] for b in use.get("boards") or []} or not (use.get("build") or {}).get("note")):
        sys.exit(f"crypto: {use['config']}: not_tested names a board it declares, or its build has no note that says why")
    return ids


def kat_of(r, where):
    """a known-answer result's values as the data carries them; one that failed, does not say that it passed, or
    names no vectors stops the build"""
    v = r["values"]
    sets = v.get("sets") or []
    if v.get("pass") is not True or not sets or any(s["passed"] != s["vectors"] or not s["vectors"] for s in sets):
        sys.exit(f"crypto: {where}: a known-answer result without \"pass\": true and every vector passed is never "
                 "shown (a failed one is a finding: the hold way)")
    out = {"sets": [{k: s[k] for k in ("name", "source", "vectors", "passed")} for s in v["sets"]], "pass": True}
    out.update({k: v[k] for k in ("not_taken", "refused_output", "not_defined_by_c") if v.get(k)})
    return out


def cpb_of(cy, key=CPB):
    """{on, off}: [min, max] cycles per byte as the cycles result carries them under key, or None"""
    if not (CPB_SHOWN and cy):
        return None
    out = {c: cy["values"][c][key] for c in ("on", "off") if (cy["values"].get(c) or {}).get(key)}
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
        aead = {k: use[k] for k in AEAD_USE if use.get(k) is not None} if use["primitive"] in TABLES else {}
        fs = filters_of(use, [u for _, u, _, _ in cs])
        if use["primitive"] in TABLES:
            fs.update(aead_filters_of(use, res))
            if "after_refusal" in aead:
                aead["after_refusal"] = after_refusal(use)
        if use["primitive"] in AES:
            aead.update(aes_of(use))
            fs["tables"] = [use["aead"]["tables"]["text"]]
        if build_note_of(use):
            aead["build_note"] = build_note_of(use)
        configs.append({"id": use["config"], "name": name_of(use), "library": use.get("_lib"),
                        "library_name": use.get("library"),
                        "lang": use.get("lang"), "licence": use.get("licence"), "primitive": use["primitive"],
                        "options": use.get("options"), "boards": [b["id"] for b in use.get("boards") or []],
                        "host_kat": kat_of(hk, f"{i}, host") if hk else None, "host_known_answers": no_host,
                        "filters": fs, "licence_short": licence_short(use),
                        "documented_timing": use.get("documented_timing"), "timing_searched": use.get("timing_searched"),
                        "notes": use.get("notes") or [],
                        "version": lock_pin.version(root, KIND, use),
                        "tools": tools_version.tools_of(rel, lmap, KIND, use["config"]), **aead})
        for r in res.values():
            if r["board"] == "host":
                continue
            boards.add(r["board"])
            if r["test"] == "cycles" and r.get("run"):
                facts.setdefault(r["board"], kindgen.board_facts(r["board"], r["run"]))
    boards = sorted(boards, key=lambda b: kindgen.page_key(facts[b]["name"] if b in facts else None, b))
    for b in boards:
        # one measure id per board and job (its records measured the same way), or one table could not hold them
        for p in PRIMITIVES:
            ids = [measure.measure_id(kindgen.record(s)) for _, use, res, _ in cs if use["primitive"] == p
                   for r in res.values() if r["board"] == b and r["test"] == "cycles" for s in r["source"]]
            if ids:
                kindgen.one_measure(ids, f"crypto, board {b}, {PRIMITIVES[p]}")
        for (i, use, res, _), c in zip(cs, configs):
            got = {t: res.get(f"{t}|{b}||1") for t in TESTS}
            unmeasured = b in not_measured_on(use)
            if b not in c["boards"]:
                if any(got.values()):
                    sys.exit(f"crypto: {i} has a result on {b}, which its use file does not declare")
                if not unmeasured and b not in not_tested_on(use):
                    continue
            cy, sz, tables = got["cycles"], got["size"], TABLES.get(use["primitive"])
            ops = list(dict.fromkeys(op for t in tables for op, _ in t["ops"])) if tables else OPS
            row = {"board": b, "config": use["config"],
                   "kat": kat_of(got["kat"], f"{i}, {b}") if got["kat"] else None,
                   "cycles": {c_: {op: v.get(op) for op in ops if op in v or not tables}
                              for c_ in ("on", "off") for v in [cy["values"].get(c_) or {}]} if cy else None}
            for key in [t["cpb"] for t in tables] if tables else [CPB]:
                p = cpb_of(cy, key)
                if p:
                    row[key] = p
            if tables and cy:
                row["timed_buffers"] = cy["values"]["timed_buffers"]
                if cy["values"].get("not_timed"):
                    row["not_timed"] = cy["values"]["not_timed"]
            for k in ("flash_bytes", "ram_bytes", "ctx_bytes", "stream_bytes", "stack_bytes"):
                if sz and k in sz["values"]:
                    row[k] = sz["values"][k]
                elif k not in ("stack_bytes", "stream_bytes"):
                    row[k] = None
            first = cy or sz or got["kat"]
            row["record"] = first["source"][0] if first else None
            row["date"] = first["date"] if first else None
            nt = [t for t in TESTS if not got[t]]
            if nt:
                row["not_tested"] = nt
            if unmeasured:
                row["not_measured"] = True
            rows.append(row)
    cyc = [s for _, _, res, _ in cs for r in res.values() if r["test"] == "cycles" for s in r["source"]]
    # in words, since the records have no directory of their own (a path here is a link the release gate follows); the
    # toolchain image by its own name, without podman's "localhost/"
    src = kindgen.source("libs, in each configuration's own records directory", cyc)
    src["toolchain_image"] = [i.removeprefix("localhost/") for i in src["toolchain_image"]]
    used = {c["primitive"] for c in configs}
    prims = [{"id": k, "name": v, **({"tables": TABLES[k]} if k in TABLES else {})} for k, v in PRIMITIVES.items() if k in used]
    about = {k: v + (ABOUT_AEAD.get(k, "") if used & set(TABLES) else "") for k, v in ABOUT.items()}
    if any((c["host_kat"] or {}).get("not_defined_by_c") for c in configs):
        about["configs"] += ABOUT_AEAD["configs_c"]
    if any("build_note" in c for c in configs):
        about["configs"] += ABOUT_AEAD["configs_build"]
    if used & set(AES):
        about["configs"] += ABOUT_AEAD["configs_aes"]
    if any(r.get("not_timed") for r in rows):
        about["rows"] += ABOUT_AEAD["rows_not_timed"]
    if any(r.get("not_measured") for r in rows):
        about["rows"] += ABOUT_AEAD["rows_not_measured"]
    shown = {k: v for k, v in kindgen.LICENCE_SHOWN.items() if any(k in c["filters"]["licence"] for c in configs)}
    return {"kind": KIND, "about": about, "source": src, "primitives": prims, "ops": OPS,
            "weights": WEIGHTS, "filters": [{"key": k, "name": v, **({"shown": shown} if k == "licence" and shown else {})}
                                            for k, v in FILTERS + (AEAD_FILTERS if used & set(TABLES) else [])
                                            + (AES_FILTERS if used & set(AES) else [])],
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
            "boards": len(D["boards"]), "primitives": len({c["primitive"] for c in D["configs"]}),
            "jobs": ", ".join(p["name"] for p in D["primitives"])}


def block(n):
    """the kind's block of the overview, site/content/kinds.md (site/kinds.json "block"); ends with a newline"""
    return f"""## Cryptographic primitives

- **What is measured:** whether each implementation gives the published answers (known-answer test vectors), the
  cycles of a hash, or of sealing and opening a message, at several lengths, and the bytes of flash and RAM.
- **What is not measured:** whether the time taken depends on the data or the key.
- **Libraries:** {n['libraries']}, in {n['configurations']} configurations ({n['jobs']}).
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
