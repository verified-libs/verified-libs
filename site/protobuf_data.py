#!/usr/bin/env python3
"""The data of the Protocol Buffers kind's pages, from each configuration's own files (site/config_files.py):
libs/<lib>/protobuf/<unit>/configs/<id>/ and our own rows' kinds/protobuf/ours/configs/<id>/ (the reference, role
baseline; the controls, role control): use.json and results/*.json, written from the records
(records/protobuf/<board>/<adapter>.json, protobuf-bench/1; records/protobuf/host, protobuf-host/1) by the tools.
site/data/protobuf.json for the comparison page (compare-protobuf.html, compare-protobuf.js) and the MCP server, and the
tables of the results page (site/content/results-protobuf.md, between its <!-- table:protobuf-... --> marks) and the
method page's notes per library. Every number is a result file's; of the records the result files name, only the
series' facts are read (the commit measured at, the toolchain image, the measure id, the library's pin).

Per board and configuration: the bytes (flash, with the library, the generated code, ours, the Rust core and the
toolchain's libraries apart where the objects allow it; static RAM), the stack of each operation and message (stack
painting, the null codec's depth subtracted), the cycles of encode and of decode-then-read-every-field per message,
cache off and on (the range of the means over the eight placements, first pass, as every kind), the encoded sizes,
and the checks on the board: the host tests' verdicts case for case (a record exists only where they are the same),
the guard words, the read check; and the two controls, each caught or not.

Held configurations: a held unit's branch is in no release, so its files are never in the tree; nothing here names
one. (site/data/protobuf-held.txt, not exported, is read by site/test_protobuf_data.py only, as a check that none of
its names is in the data.)

Usage: python3 -I site/protobuf_data.py [--write|--check]      (default: print the data)
       python3 -I site/protobuf_data.py --page [--write|--check] (the results page's tables)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import config_files   # noqa: E402
import kindgen        # noqa: E402
import library_parts as P   # noqa: E402  (the library pages' sentences and cells)
import lock_pin   # noqa: E402  (a library's commit: its pin in kinds/protobuf/libs.lock)
import verdicts   # noqa: E402
import measure   # noqa: E402
import tools_version   # noqa: E402

OUT = os.path.join(HERE, "data/protobuf.json")
PAGE = os.path.join(HERE, "content/results-protobuf.md")
HELD = os.path.join(HERE, "data/protobuf-held.txt")   # read by site/test_protobuf_data.py only (a lab check)

# the boards in the order of the other kinds' pages; the record directory of each
BOARDS = [("nrf5340", "nRF5340 DK"), ("rp2350", "Raspberry Pi Pico 2 H"), ("stm32g474", "NUCLEO-G474RE"),
          ("stm32h723", "NUCLEO-H723ZG"), ("stm32g0b1", "NUCLEO-G0B1RE"), ("samd20", "SAM D20 Xplained Pro")]
# the messages of the set (kinds/protobuf/schema), in the bit order of a record's "supported"
MSGS = [("reading", "M1 Reading"), ("config", "M2 Config"), ("nested", "M3 Nested"), ("choice", "M4 Choice (oneof)"),
        ("table", "M5 Table (map)"), ("reading2", "M1b Reading, proto2"), ("config2", "M2b Config, proto2")]
OPS = [("encode", "encode"), ("decode", "decode, then read every field once")]
LANG = {"c": "C", "cxx": "C++", "rust": "Rust"}
REF_NAME = "our reference (C)"
READ_TEXT = {0: "refused", 1: "accepted, the marker not read", 2: "read past the input (the marker seen)"}
# what the records' by_owner groups are called on the pages, in their order
OWNERS = [("library", "library"), ("generated", "generated"), ("crate", "our crate with its generated code"),
          ("ours", "ours"), ("rust_core", "Rust core"), ("toolchain", "toolchain's libraries")]
METHOD_PAGE = os.path.join(HERE, "content/method-protobuf.md")
METHOD_MARK = ("<!-- table:protobuf-method-notes -->\n", "<!-- /table:protobuf-method-notes -->")
# the points of the host tests and the fuzzing (host/cases.py) a use file's "claims" are keyed by, in this order, and
# what the pages call them
POINTS = [("V1", "valid messages: round trip, and decode and encode against the reference"),
          ("V2", "the same bytes as the reference's encoder"), ("A1", "what every parser must accept"),
          ("A2", "a singular message field twice"), ("M1", "malformed input: memory safety, no panic"),
          ("M2", "malformed input: refused or not, the error"), ("M3", "a field number above 2^29-1"),
          ("C1", "input past a capacity"), ("U1", "invalid UTF-8 in a proto3 string"),
          ("P1", "proto2 (required fields, defaults)")]
SET_CASES = 130   # host/cases.py: valid, accept, malformed and capacity cases on the boards


def load(root=ROOT):
    """[(id, use, {key: result}, ours)]: the libraries' configurations by name, then our own rows by name"""
    return kindgen.load(root, "protobuf", ("baseline", "control"), "protobuf row")


record = kindgen.record   # a record a result names, for the series' facts only


def pin(use, root=ROOT):
    """the library's commit (12 digits): its pin at this release (kinds/protobuf/libs.lock, the line of its repository),
    never a record's measuring commit (the reviewer's ruling, 2026-12-17); None if the lock has no line for it"""
    c = lock_pin.commit(root, "protobuf", use.get("repository"))
    return c[:12] if c else None


def rng(vals):
    """[lo, hi] of the means, unrounded"""
    return [min(vals), max(vals)] if vals else None


def ctext(lohi):
    return kindgen.rtext(lohi, kindgen.F0)


def cycles(v, flagged=True):
    """{cache: {msg: {op: {text, range, flags}}}} of a cycles result's values: the text from the unrounded range
    (raw), the range to two places; flags: where the two passes disagree (pass_agreement.outside, both passes' means,
    the placement) -- shown with a mark, never chosen between"""
    out = {}
    for cache, ms in v.items():
        for m, ops in ms.items():
            for op, x in ops.items():
                cell = {"text": ctext(x["raw"]), "range": x["range"]}
                if flagged and x.get("flags"):
                    cell["flags"] = x["flags"]
                    cell["text"] += " \u2691 (" + "; ".join(
                        f"placement {f['place']}: pass 1 {kindgen.F1(f['means'][0])}, pass 2 {kindgen.F1(f['means'][1])}"
                        for f in x["flags"]) + ")"
                out.setdefault(cache, {}).setdefault(m, {})[op] = cell
    return out


def sizes(z):
    own = {k: z["flash_by_owner"][k] for k, _ in OWNERS if z["flash_by_owner"].get(k)}
    return {"flash": z["flash"], "ram_static": z["ram_static"], "flash_by_owner": own,
            "flash_text": ", ".join(f"{label} {own[k]}" for k, label in OWNERS if k in own)}


def cell(text, cls, fine):
    """a verdict cell: its text, its tone (site/verdicts.py) and where its badge is"""
    t = verdicts.tone(cls, fine) if cls else ""
    return {"text": text, "tone": t, "badge": verdicts.badge(text, t), "class": cls or "na"}


def checks(v, read_class):
    """the checks on a board: the host's verdicts case for case, the guard words, the read check (judged against the
    library's documentation where its use file gives a read_class)"""
    g = v["guard_broken"]
    guards = cell("passed: no guard word broken" if not g else f"FAIL: {g} guard words broken", "within", not g)
    rc = v["readcheck"]
    if read_class:
        read = cell(("passed: " if rc == 0 else "FAIL: ") + READ_TEXT[rc], read_class, rc == 0)
    else:
        read = cell(READ_TEXT[rc], None, True)
    return {"host": f"the same verdicts as on the host, case for case ({SET_CASES} cases)", "guards": guards,
            "read": read}


def control(v):
    """a control on a board, by what its checks saw: the read check the marker (a read past the input), or a guard
    word broken; else not caught"""
    if v["readcheck"] == 2:
        return cell("caught: the read check saw the marker (a read past the input)", "control", True)
    if v["guard_broken"] > 0:
        return cell(f"caught: {v['guard_broken']} guard words broken in the capacity set", "control", True)
    return cell("NOT CAUGHT: the read check did not see the marker and no guard word broke", "control", False)


# ---- the host tests (records/protobuf/host/<adapter>.json, protobuf-host/1, kinds/protobuf/host/hostrecords.py) -------

SETS = [("valid", "valid messages"), ("accept", "what every parser must accept"), ("malformed", "malformed input"),
        ("capacity", "input past a capacity")]
DIFF_TEXT = {"pass": ("passed", "within", True),
             "fail": ("FAIL", "within", False),
             "observed": ("observed", "outside", False),
             "n/a": ("not applicable", None, True)}


def cases(n):
    return f"{n} case" + ("" if n == 1 else "s")


def count_cell(as_reference, not_claimed, verdicts_):
    """a set's (or all sets') cell: the worst verdict first, which gives its colour; the counts are never coloured"""
    n = {k: sum(1 for v in verdicts_ if v == k) for k in DIFF_TEXT}
    parts, lead = [], None
    if n["fail"]:
        parts.append(f"FAIL: {cases(n['fail'])}")
        lead = lead or ("within", False)
    if n["observed"]:
        parts.append(f"observed: {cases(n['observed'])}")
        lead = lead or ("outside", False)
    passed = as_reference + n["pass"]
    if passed:
        parts.append(f"passed: {cases(passed)}" + (f" ({n['pass']} by a rule of its own documentation)" if n["pass"] else ""))
        lead = lead or ("within", True)
    if n["n/a"]:
        parts.append(f"not applicable: {cases(n['n/a'])}")
    if not_claimed:
        parts.append(f"not claimed: {cases(not_claimed)}")
    cls, fine = lead or (None, True)
    return cell("; ".join(parts), cls, fine)


def fuzz_text(fz):
    if not fz or not fz.get("targets"):
        return "not fuzzed"
    t = fz["targets"]
    found = [f"{x['msg']}: {x['findings']}" for x in t if x["findings"] != "none" or x["exit"] != 0]
    return (f"{len(t)} messages, {fz['total_s']} s in all ({fz['executions']:,} inputs), libFuzzer with "
            f"AddressSanitizer and UndefinedBehaviorSanitizer: " + ("; ".join(found) if found else "no findings"))


def host_row(rel, r, read_class):
    sets, diffs, allv, ref, nc = {}, [], [], 0, 0
    for sid, _ in SETS:
        v = r["sets"][sid]
        vs = [x["verdict"] for x in v["differs"]]
        sets[sid] = {"cases": v["cases"], "not_claimed": v["not_claimed"], "as_reference": v["as_reference"],
                     "refused": v.get("refused"), "accepted": v.get("accepted"),
                     "cell": count_cell(v["as_reference"], v["not_claimed"], vs)}
        allv += vs
        ref += v["as_reference"]
        nc += v["not_claimed"]
        for x in v["differs"]:
            t, cls, fine = DIFF_TEXT[x["verdict"]]
            diffs.append({"set": sid, "case": x["case"], "msg": x["msg"], "result": x["what"], "point": x["claim"],
                          "documentation": x["claim_text"], "verdict": cell(t, cls, fine)})
    w = r["wire_identical"]
    rc = r.get("readcheck")
    cls = read_class
    read = (cell("–", None, True) if rc is None else
            cell(("passed: " if rc == 0 else "FAIL: ") + READ_TEXT[rc], cls, rc == 0) if cls else
            cell(READ_TEXT[rc], None, True))
    return {"record": rel, "commit": r["commit"], "compiler": r["compiler"],
            "cases": sum(r["sets"][s]["cases"] for s, _ in SETS), "summary": count_cell(ref, nc, allv), "sets": sets,
            "differs": diffs, "read": read,
            "wire": (f"the same bytes as the reference's in {w['same_bytes']} of {w['of']} encodings" +
                     ("" if w["judged"] else " (not judged: its documentation does not promise the same bytes)")),
            "sanitizers": "AddressSanitizer and UndefinedBehaviorSanitizer: " + r["sanitizers"]["asan_ubsan"],
            "fuzz": {"text": fuzz_text(r.get("fuzz")), "commit": (r.get("fuzz") or {}).get("commit"),
                     "targets": [{k: x[k] for k in ("msg", "seconds", "execs", "corpus_files", "coverage", "exit",
                                                    "findings")} for x in (r.get("fuzz") or {}).get("targets", [])]}}


def host_control(rel, r):
    ok = bool(r.get("caught"))
    return {"record": rel, "name": r["name"],
            "cell": cell(("caught: by " + "; ".join(r.get("caught_by") or [])) if ok else "NOT CAUGHT", "control", ok)}


def claims(use):
    """what a configuration's use file says it documents of each point: its class, the library's own words (quote) and
    where, and our note (text, md, where), in the order of POINTS"""
    cl, names = use.get("claims") or {}, dict(POINTS)
    out = []
    for p in [p for p, _ in POINTS if p in cl] + [p for p in cl if p not in names]:
        v, n = cl[p], cl[p].get("note") or {}
        e = {"point": p, "name": names.get(p, p), "class": v["class"]}
        if v.get("quote"):
            e.update(quote=v["quote"], where=v.get("where") or "")
        if n:
            e["note"] = {"text": config_files.note_text(n["text"], ROOT), "md": n["text"], "where": n.get("where") or ""}
        out.append(e)
    return out


def data(root=ROOT):
    cs = load(root)
    libs = [x for x in cs if not x[3]]
    ctls = [x for x in cs if x[3] and x[1]["role"] == "control"]
    ref = next((x for x in cs if x[3] and x[1]["role"] == "baseline"), None)
    out = {"kind": "protobuf", "ref_name": REF_NAME,
           "msgs": [{"id": m, "name": n} for m, n in MSGS], "ops": [{"id": o, "name": n} for o, n in OPS],
           "configs": [], "controls": [], "boards": []}
    rel, lmap = tools_version.release(ROOT), tools_version.library_map(ROOT)

    def res_of(res, test, board):
        return res.get(f"{test}|{board or ''}||1")
    for i, use, res, _ in libs:
        h = res_of(res, "host", None)
        out["configs"].append({
            "adapter": use["config"], "id": i, "name": use["full_name"], "lang": use["lang"], "licence": use["licence"],
            "licence_note": use.get("licence_note") or "", "url": use["repository"], "commit": pin(use, root),
            "note": " ".join(n["text"] for n in use.get("notes") or []),
            "notes": [{"text": config_files.note_text(n["text"], ROOT), "md": n["text"], "where": n["where"]}
                      for n in use.get("notes") or []],
            "method_notes": [{"text": config_files.note_text(n["text"], ROOT), "md": n["text"], "where": n["where"]}
                             for n in use.get("method_notes") or []],
            "claims": claims(use), "read_class": use.get("read_class"), "boards": [b["id"] for b in use.get("boards") or []],
            "host": host_row(h["source"][0], h["values"], use.get("read_class")) if h else None,
            "tools": tools_version.tools_of(rel, lmap, "protobuf", use["config"])})
    board_ctls = [x for x in ctls if any(r["board"] for r in x[2].values())]
    out["controls"] = [{"adapter": use["config"], "name": use["full_name"]} for _, use, _, _ in board_ctls]
    out["host_controls"] = [host_control(h["source"][0], h["values"]) for _, use, res, _ in
                            sorted(ctls, key=lambda x: x[1]["config"]) for h in [res_of(res, "host", None)] if h]
    rh = res_of(ref[2], "host", None) if ref else None
    out["host_reference"] = {"record": rh["source"][0], "name": rh["values"]["name"],
                             "sanitizers": "AddressSanitizer and UndefinedBehaviorSanitizer: " +
                                           rh["values"]["sanitizers"]["asan_ubsan"]} if rh else None
    bids = {}
    for _, _, res, _ in cs:
        for r in res.values():
            if r["board"]:
                bids.setdefault(kindgen.SITE_DIR[r["board"]], r["board"])   # the board's records directory, by its id
    for d, name in BOARDS:
        if d not in bids:
            continue
        bid = bids[d]
        runs = [r for _, _, res, _ in libs + board_ctls for r in res.values() if r["board"] == bid and r.get("run")]
        run = runs[0]["run"]
        b = {"core": run["core"], "mhz": round(run["clock_hz"] / 1e6), "toolchain_image": run["toolchain_image"],
             "commits": sorted({r["run"]["bench_commit"] for r in runs}), "name": name, "rows": {}, "controls": {}}
        b["measure"] = kindgen.one_measure((measure.measure_id(record(r["source"][0])) for _, _, res, _ in libs
                                            for r in res.values() if r["board"] == bid), f"records/protobuf/{d}")
        for _, use, res, _ in board_ctls:
            c = res_of(res, "checks", bid)
            if c:
                b["controls"][use["config"]] = dict(control(c["values"]), record=c["source"][0])
        for _, use, res, _ in libs:
            cy, sz, st, wi, ck = (res_of(res, t, bid) for t in ("cycles", "size", "stack", "wire", "checks"))
            if not cy:
                continue
            b["rows"][use["config"]] = {"record": cy["source"][0], "supported": ck["values"]["supported"],
                                        "sizes": sizes(sz["values"]), "stack": st["values"], "enc_len": wi["values"],
                                        "cycles": cycles(cy["values"]),
                                        "checks": checks(ck["values"], use.get("read_class"))}
        if ref:
            rc, rs = res_of(ref[2], "cycles", bid), res_of(ref[2], "stack", bid)
            if rc:
                b["reference"] = cycles(rc["values"], flagged=False)
            if rs:
                b["reference_stack"] = rs["values"]
        out["boards"].append(b)
    out["not_measured"] = [name for d, name in BOARDS if d not in bids]
    return out


def build_refusals():
    """what site/build.py refuses to build on (site/kinds.json "module"): this kind's data or pages not as written"""
    if open(OUT).read() != text():
        return ["build refused: site/data/protobuf.json is not up to date (python3 -I site/protobuf_data.py --write)"]
    if len(set(page_text())) != 1 or len(set(method_text())) != 1:
        return ["build refused: the Protocol Buffers pages are not up to date (python3 -I site/protobuf_data.py --page --write)"]
    return []


def text():
    return json.dumps(data(), indent=1, ensure_ascii=False, sort_keys=True) + "\n"


# ---- the results page's tables -------------------------------------------------------------------------------------

MARKS = {"libs": ("<!-- table:protobuf-libs -->\n", "<!-- /table:protobuf-libs -->"),
         "sizes": ("<!-- table:protobuf-sizes -->\n", "<!-- /table:protobuf-sizes -->"),
         "cycles": ("<!-- table:protobuf-cycles -->\n", "<!-- /table:protobuf-cycles -->"),
         "checks": ("<!-- table:protobuf-checks -->\n", "<!-- /table:protobuf-checks -->"),
         "host": ("<!-- table:protobuf-host -->\n", "<!-- /table:protobuf-host -->"),
         "claims": ("<!-- table:protobuf-claims -->\n", "<!-- /table:protobuf-claims -->")}


def anchor(s):
    return "".join(ch if ch.isalnum() else "-" for ch in s.lower()).strip("-").replace("--", "-")


def md_row(cells):
    return "| " + " | ".join(str(c).replace("|", "\\|") for c in cells) + " |"


def link(rel, page_dir, text_="record"):
    return f"[{text_}]({os.path.relpath(os.path.join(ROOT, rel), page_dir)})"


def row_link(row, page_dir):
    """a board row's record link"""
    return link(row["record"], page_dir)


def names(D):
    return {c["adapter"]: c for c in D["configs"]}


def fold(bid, summary, body):
    return (f'<details id="{bid}" markdown="1">\n<summary><strong>{summary}</strong></summary>\n\n' + body +
            "\n\n</details>\n")


def claimed(D, a):
    """the messages a configuration claims (its records' "supported"), as a short text"""
    ms = next((x["rows"][a]["supported"] for x in D["boards"] if a in x["rows"]), [])
    base = [n.split()[0] for m, n in MSGS[:5] if m in ms]
    t = f"{base[0]} to {base[-1]}" if len(base) > 1 and base == [n.split()[0] for _, n in MSGS[:len(base)]] else ", ".join(base)
    return t + (", proto2" if "reading2" in ms else "")


def tv(adapter):
    """A results table's Tools cell ([] when the tree has no RELEASE: no column; site/tools_version.py)."""
    v = kindgen.tools_cell("protobuf", adapter)
    return [] if v is None else [v]


def th():
    return ["Tools"] if kindgen.tools_cell("protobuf", "pb_ref") is not None else []


def ts():
    return "---|" if th() else ""


def libs_block(D, page_dir):
    lines = [md_row(["Library"] + th() + ["Language", "Licence", "Name and version, commit", "Messages it claims"]),
             "|---|" + ts() + "---|---|---|---|"]
    for c in D["configs"]:
        lic = c["licence"] + (f" ({c['licence_note']})" if c["licence_note"] else "")
        lines.append(md_row([f"[{c['name'].rsplit(' (', 1)[0].split(' ')[0]}]({c['url']})"] + tv(c["adapter"]) + [c["lang"], lic,
                             c["name"] + (f", `{c['commit']}`" if c["commit"] else ""), claimed(D, c["adapter"])]))
    notes = [f"- {c['name']}: {c['note']}" for c in D["configs"] if c["note"]]
    return "\n".join(lines + ([""] + notes if notes else [])) + "\n"


def said_md(e):
    """a point's words and source on the results page: the library's own in quotation marks with their where, then
    our note after "ours:"; where it states nothing, our note with its where"""
    n = e.get("note")
    if e.get("quote"):
        return f"“{e['quote']}”" + (f"; ours: {n['md']}" if n else ""), e["where"]
    return (n["md"], n["where"]) if n else ("", "")


def claims_block(D, page_dir):
    """what each library documents of each point, its source and the class it gives (each configuration's use file)"""
    rows = [(c, e) for c in D["configs"] for e in c["claims"]]
    if not rows:
        return ""
    lines = ["Each point of the host tests is judged where the library documents it, and otherwise observed and "
             "reported, never failed ([method](method-protobuf.md#the-host-tests)). The source of each row is at the "
             "pinned version; the library's own words are in quotation marks, ours are not.", "",
             md_row(["Configuration", "Point", "What it documents", "Source", "Class"]), "|---|---|---|---|---|"]
    for c, e in rows:
        said, where = said_md(e)
        lines.append(md_row([c["name"], e["name"], said, where, e["class"]]))
    return "\n".join(lines) + "\n"


def sizes_block(D, page_dir):
    if not D["boards"]:
        return "No records yet.\n"
    out, cs = [], names(D)
    for b in D["boards"]:
        lines = [f"{b['name']}, {b['core']}, at {b['mhz']} MHz, built at -O2 (C, C++), opt-level 2 (Rust), soft float; "
                 "the bytes are the configuration's own in its image, against a null image whose codec does nothing.",
                 "", md_row(["Configuration"] + th() + ["Licence", "Flash (bytes)", "Of which", "Static RAM (bytes)", ""]),
                 "|---|" + ts() + "---|---|---|---|---|"]
        for c in D["configs"]:
            row = b["rows"].get(c["adapter"])
            if not row:
                continue
            z = row["sizes"]
            lines.append(md_row([c["name"]] + tv(c["adapter"]) + [c["licence"], z["flash"], z["flash_text"], z["ram_static"],
                                 row_link(row, page_dir)]))
        out.append(fold(anchor(b["name"]) + "-bytes", f"{b['name']}</strong>: flash and RAM<strong>", "\n".join(lines)))
    return "\n".join(out)


def cycles_block(D, page_dir):
    if not D["boards"]:
        return "No records yet.\n"
    out = []
    for b in D["boards"]:
        lines = [f"{b['name']}, {b['core']}, at {b['mhz']} MHz, code in flash. Each cell: encode / decode, then read "
                 "every field once, in cycles per call: the range of the means over the eight placements, first pass. "
                 "Two rows differ only where their ranges do not overlap. A message a library does not claim is "
                 "\"–\". ⚑: the two passes differ by more than 1 % at one placement, in the mean and in the fastest call (both means are "
                 "given)."]
        for cache in ("on", "off"):
            lines += ["", f"Cache {cache}:", "", md_row(["Configuration"] + th() + [n for _, n in MSGS]),
                      "|---|" + ts() + "---|" * len(MSGS)]
            for c in D["configs"]:
                row = b["rows"].get(c["adapter"])
                if not row:
                    continue
                cc = row["cycles"].get(cache, {})
                lines.append(md_row([c["name"]] + tv(c["adapter"]) + [f"{cc[m]['encode']['text']} / {cc[m]['decode']['text']}"
                                                   if m in cc else "–" for m, _ in MSGS]))
            rc = b["reference"].get(cache, {})
            lines.append(md_row([D["ref_name"] + ", timed in the same images"] + tv("pb_ref") +
                                [f"{rc[m]['encode']['text']} / {rc[m]['decode']['text']}" if m in rc else "–"
                                 for m, _ in MSGS]))
        lines += ["", "The stack of each call (bytes; encode / decode, then read), by stack painting, less the null "
                  "codec's depth for the same call:", "", md_row(["Configuration"] + th() + [n for _, n in MSGS]),
                  "|---|" + ts() + "---|" * len(MSGS)]
        for c in D["configs"]:
            row = b["rows"].get(c["adapter"])
            if row:
                lines.append(md_row([c["name"]] + tv(c["adapter"]) + [f"{row['stack'][m]['encode']} / {row['stack'][m]['decode']}"
                                                   if m in row["stack"] else "–" for m, _ in MSGS]))
        rs = b.get("reference_stack", {})
        lines.append(md_row([D["ref_name"]] + tv("pb_ref") + [f"{rs[m]['encode']} / {rs[m]['decode']}" if m in rs else "–"
                                               for m, _ in MSGS]))
        out.append(fold(anchor(b["name"]) + "-cycles", f"{b['name']}</strong>: cycles and stack per call<strong>",
                        "\n".join(lines)))
    return "\n".join(out)


def checks_block(D, page_dir):
    if not D["boards"]:
        return "No records yet.\n"
    out = []
    for b in D["boards"]:
        lines = [md_row(["Configuration"] + th() + ["The host tests on the board", "Guard words", "Read check", ""]),
                 "|---|" + ts() + "---|---|---|---|"]
        for c in D["configs"]:
            row = b["rows"].get(c["adapter"])
            if row:
                k = row["checks"]
                lines.append(md_row([c["name"]] + tv(c["adapter"]) + [k["host"], verdicts.md(k["guards"]["text"], k["guards"]["tone"]),
                                     verdicts.md(k["read"]["text"], k["read"]["tone"]), row_link(row, page_dir)]))
        for c in D["controls"]:
            k = b["controls"].get(c["adapter"])
            if k:
                lines.append(md_row([c["name"]] + tv(c["adapter"]) + ["–", "–", verdicts.md(k["text"], k["tone"]),
                                     link(k["record"], page_dir)]))
        out.append(fold(anchor(b["name"]) + "-checks", f"{b['name']}</strong>: the checks on the board<strong>",
                        "\n".join(lines)))
    enc = []
    if D["boards"]:
        b = D["boards"][0]
        enc = ["", "The encoded size of each message's timed value set, in bytes (the same on every board):", "",
               md_row(["Configuration"] + [n for _, n in MSGS]), "|---|" + "---|" * len(MSGS)]
        for c in D["configs"]:
            row = next((x["rows"][c["adapter"]] for x in D["boards"] if c["adapter"] in x["rows"]), None)
            if row:
                enc.append(md_row([c["name"]] + [row["enc_len"].get(m, "–") for m, _ in MSGS]))
    return "\n".join(out) + "\n".join(enc) + "\n"


def host_block(D, page_dir):
    shown = [c for c in D["configs"] if c.get("host")]
    if not shown:
        return "No host records yet.\n"
    lines = [md_row(["Configuration"] + th() + ["The host tests' cases", "Read check, on the host", "Fuzzing", ""]),
             "|---|" + ts() + "---|---|---|---|"]
    for c in shown:
        h = c["host"]
        lines.append(md_row([c["name"]] + tv(c["adapter"]) + [verdicts.md(h["summary"]["text"], h["summary"]["tone"]),
                             verdicts.md(h["read"]["text"], h["read"]["tone"]), h["fuzz"]["text"],
                             link(h["record"], page_dir)]))
    out = ["\n".join(lines), ""]
    for c in shown:
        h = c["host"]
        body = [md_row(["Set", "Cases", "Verdicts", "Refused / accepted"]), "|---|---|---|---|"]
        for sid, sname in SETS:
            v = h["sets"][sid]
            ra = f"{v['refused']} / {v['accepted']}" if v["refused"] is not None else "–"
            body.append(md_row([sname, v["cases"], verdicts.md(v["cell"]["text"], v["cell"]["tone"]), ra]))
        body += ["", f"Every case where the result is not the reference's ({len(h['differs'])}):", ""]
        if h["differs"]:
            body += [md_row(["Set", "Case", "Message", "Result", "The library's documentation", "Verdict"]),
                     "|---|---|---|---|---|---|"]
            for x in h["differs"]:
                body.append(md_row([dict(SETS)[x["set"]], x["case"], dict(MSGS)[x["msg"]], x["result"],
                                    x["documentation"], verdicts.md(x["verdict"]["text"], x["verdict"]["tone"])]))
        else:
            body.append("none.")
        body += ["", f"Encoding: {h['wire']}. {h['sanitizers']}. Built with {h['compiler']}, cases run at commit "
                     f"`{h['commit']}`.", ""]
        if h["fuzz"]["targets"]:
            body += [f"Fuzzing (commit `{h['fuzz']['commit'][:7]}`), each message's decode:", "",
                     md_row(["Message", "Seconds", "Inputs", "Corpus files", "Coverage (libFuzzer's points)", "Exit",
                             "Findings"]), "|---|---|---|---|---|---|---|"]
            for t in h["fuzz"]["targets"]:
                body.append(md_row([dict(MSGS)[t["msg"]], t["seconds"], f"{t['execs']:,}", t["corpus_files"],
                                    t["coverage"] if t["coverage"] is not None else "–", t["exit"], t["findings"]]))
        out.append(fold(anchor(c["name"]) + "-host", f"{c['name']}</strong>: every set, every difference, the "
                        "fuzzing<strong>", "\n".join(body)))
    if D.get("host_controls"):
        ctl = [md_row(["Control", "On the host", ""]), "|---|---|---|"]
        for x in D["host_controls"]:
            ctl.append(md_row([x["name"], verdicts.md(x["cell"]["text"], x["cell"]["tone"]),
                               link(x["record"], page_dir)]))
        out += ["The controls, builds of our reference with one fault, on the host (their names say what catches them "
                "on the boards; controls 3 and 4 run on the host only):", "", "\n".join(ctl), ""]
    if D.get("host_reference"):
        r = D["host_reference"]
        out.append(f"Our reference codec (C) on the host: every case as the reference's; {r['sanitizers']} "
                   f"({link(r['record'], page_dir)}).")
    return "\n".join(out) + "\n"


def method_block(D):
    notes = [f"- **{c['name'].rsplit(' (', 1)[0]}:** {n['md']}" for c in D["configs"] for n in c["method_notes"]]
    return ("**Per library**, from its own documentation at the pin:\n\n" + "\n".join(notes) + "\n") if notes else ""


def method_text(path=METHOD_PAGE):
    s = open(path).read()
    return s, kindgen.between(s, *METHOD_MARK, "\n" + method_block(data()) + "\n")


def page_text(path=PAGE):
    s = open(path).read()
    D, page_dir = data(), os.path.dirname(os.path.abspath(path))
    new = s
    for k, fn in (("libs", libs_block), ("sizes", sizes_block), ("cycles", cycles_block), ("checks", checks_block), ("host", host_block),
                  ("claims", claims_block)):
        new = kindgen.between(new, *MARKS[k], "\n" + fn(D, page_dir) + "\n")
    return s, new


def main():
    a = sys.argv[1:]
    page = "--page" in a
    a = [x for x in a if x != "--page"]
    if page:   # the results page's tables and the method page's notes per library
        bad = []
        for path, (old, new) in ((PAGE, page_text(PAGE)), (METHOD_PAGE, method_text(METHOD_PAGE))):
            if a == ["--write"]:
                open(path, "w").write(new)
                print(f"{os.path.relpath(path, ROOT)}: written")
            elif a == ["--check"]:
                if old != new:
                    bad.append(os.path.relpath(path, ROOT))
            else:
                print(new)
        if bad:
            sys.exit(f"{', '.join(bad)} not up to date (python3 -I site/protobuf_data.py --page --write)")
        return
    t = text()
    if a == ["--write"]:
        open(OUT, "w").write(t)
        print(f"{os.path.relpath(OUT, ROOT)} written")
    elif a == ["--check"]:
        sys.exit(0 if os.path.exists(OUT) and open(OUT).read() == t else f"{os.path.relpath(OUT, ROOT)} is not up to date (--write)")
    else:
        print(t, end="")


def library_part(D, cs, name):
    """a library's part of the library pages (site/library_pages.py) from this kind's data: its sentence, sizes, checks and cycles"""
    sizes, cycles, lead = [], [], []
    msgs = [(m["id"], m["name"]) for m in D["msgs"]]
    for c in cs:
        rs = [b["rows"][c["adapter"]] for b in D["boards"] if c["adapter"] in b["rows"]]
        h = c.get("host")
        lead.append((c, "", P.join(filter(None, [P.nums([r["sizes"]["flash"] for r in rs], "bytes of flash"), P.nums([r["sizes"]["ram_static"] for r in rs], "bytes of static RAM")]))
                     + f" {P.on_boards(len(rs))}." + (f" The host tests' cases: {h['summary']['text']}. Fuzzing: {h['fuzz']['text']}." if h else "")))
        for b in D["boards"]:
            r = b["rows"].get(c["adapter"])
            if not r:
                continue
            bd = P.board_cell(b["name"], b["core"], b["mhz"])
            k = r["checks"]
            sizes.append([bd, r["sizes"]["flash"], r["sizes"]["flash_text"], r["sizes"]["ram_static"], k["host"], k["guards"]["text"], k["read"]["text"], P.record(r["record"])])
            for m, mn in msgs:
                on, off = (r["cycles"].get(x, {}).get(m) for x in ("on", "off"))
                if on or off:
                    st = r["stack"].get(m)
                    cycles.append([bd, mn] + [y[o]["text"] if y else P.DASH for y in (on, off) for o in ("encode", "decode")]
                                  + [f"{st['encode']} / {st['decode']}" if st else P.DASH, r["enc_len"].get(m, P.DASH), P.record(r["record"])])
    return [{"what": "Protocol Buffers", "name": "Protocol Buffers", "lead": lead,
             "tables": [("Flash, RAM and checks", ["Board", "Flash (bytes)", "Of which", "Static RAM (bytes)", "The host tests on the board", "Guard words", "Read check", "Record"], sizes),
                        ("Cycles and stack per call", ["Board", "Message", "Encode, cache on", "Decode, then read, cache on", "Encode, cache off", "Decode, then read, cache off",
                                                       "Stack, encode / decode (bytes)", "Encoded size (bytes)", "Record"], cycles)],
             "built": P.built(cs, name)}]


def library_name(cs):
    """the library's name, without its version"""
    return cs[0]["name"].split()[0]


def library_version(c):
    """the version tested, which stands in the configuration's name"""
    return c["name"].split(" (")[0].split()[-1]


if __name__ == "__main__":
    main()
