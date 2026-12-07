#!/usr/bin/env python3
"""The data of the Protocol Buffers kind's pages, from its records (records/protobuf/<board>/<adapter>.json, schema
protobuf-bench/1, written by kinds/protobuf/bench/pbrecords.py): site/data/protobuf.json for the comparison page
(compare-protobuf.html, compare-protobuf.js) and the MCP server, and the tables of the results page
(site/content/results-protobuf.md, between its <!-- table:protobuf-... --> marks).

Per board and configuration: the bytes (flash, with the library, the generated code, ours, the Rust core and the
toolchain's libraries apart where the objects allow it; static RAM), the stack of each operation and message (stack
painting, the null codec's depth subtracted), the cycles of encode and of decode-then-read-every-field per message,
cache off and on (the range of the means over the eight placements, first pass, as every kind), the encoded sizes,
and the checks on the board: the host tests' verdicts case for case (a record exists only where they are the same),
the guard words, the read check; and the two controls, each caught or not.

Held configurations: only the configurations of the released units are written here (the allow list, held()): the
data, the tables and the counts; a held one is no released unit's (site/data/protobuf-held.txt, not exported, is read
by site/test_protobuf_data.py only, as a check that none of its names is in the data). VL_PROTOBUF_SHOW_HELD=1 keeps them, for an internal preview only
(site/build.py refuses it without --preview).

Usage: python3 -I site/protobuf_data.py [--records DIR] [--write|--check]      (default: print the data)
       python3 -I site/protobuf_data.py --page [--records DIR] [--write|--check] (the results page's tables)
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import verdicts   # noqa: E402
import measure   # noqa: E402
import tools_version   # noqa: E402

RECORDS = os.path.join(ROOT, "records/protobuf")
HOST_SCHEMA = "protobuf-host/1"
OUT = os.path.join(HERE, "data/protobuf.json")
PAGE = os.path.join(HERE, "content/results-protobuf.md")
HELD = os.path.join(HERE, "data/protobuf-held.txt")   # read by site/test_protobuf_data.py only (a lab check)
CONFIGS = os.path.join(ROOT, "kinds/protobuf/configs.txt")
HELD_CONFIGS = os.path.join(ROOT, "kinds/protobuf/held/configs.txt")

# the boards in the order of the other kinds' pages; the record directory of each
BOARDS = [("nrf5340", "nRF5340 DK"), ("rp2350", "Raspberry Pi Pico 2 H"), ("stm32g474", "NUCLEO-G474RE"),
          ("stm32h723", "NUCLEO-H723ZG"), ("stm32g0b1", "NUCLEO-G0B1RE"), ("samd20", "SAM D20 Xplained Pro")]
# the messages of the set (kinds/protobuf/schema), in the bit order of a record's "supported"
MSGS = [("reading", "M1 Reading"), ("config", "M2 Config"), ("nested", "M3 Nested"), ("choice", "M4 Choice (oneof)"),
        ("table", "M5 Table (map)"), ("reading2", "M1b Reading, proto2"), ("config2", "M2b Config, proto2")]
OPS = [("encode", "encode"), ("decode", "decode, then read every field once")]
LANG = {"c": "C", "cxx": "C++", "rust": "Rust"}
REF_NAME = "our reference (C)"
# each library's licence (kinds/protobuf/LICENSE-NOTES.md) and repository; the pin is in its record
LIB = {
    "pb_nanopb": ("Zlib", "", "https://github.com/nanopb/nanopb"),
    "pb_pbview": ("Apache-2.0 OR MIT", "", "https://github.com/fughilli/pbview"),
    "pb_micropb_cpp": ("BSD-3-Clause", "", "https://github.com/P-i-N/micropb"),
    "pb_roo_pb": ("MIT", "", "https://github.com/dejwk/roo_pb"),
}
# The class of the read check (a length past the input, plan section 7) by what the library documents about
# malformed input (lab/plans/2026-11-29-protobuf-kind.md, section 4): within its documentation where it promises no
# read past the input (nanopb's invariants, MicroPB's errors and no out-of-bounds access, pbview's validation); our
# reference is ours. A configuration not listed is not classed here: its cell has no colour.
READ_CLASS = {"pb_nanopb": "within", "pb_micropb_cpp": "within", "pb_pbview": "within"}
READ_TEXT = {0: "refused", 1: "accepted, the marker not read", 2: "read past the input (the marker seen)"}
# what the records' by_owner groups are called on the pages, in their order
OWNERS = [("library", "library"), ("generated", "generated"), ("crate", "our crate with its generated code"),
          ("ours", "ours"), ("rust_core", "Rust core"), ("toolchain", "toolchain's libraries")]
NOTES = {}
# What the method page says per library (its own documented rules, and how our adapter calls it), for the shown ones
METHOD_NOTES = {
    "pb_nanopb": "nanopb checks UTF-8 in strings only with `PB_VALIDATE_UTF8`, which our build does not set (its "
                 "`docs/reference.md`); its decode does no such check here.",
    "pb_pbview": "pbview takes the last of a singular message field that occurs more than once instead of merging the "
                 "two (its README, a documented deviation): its own rule, never a failure here.",
    "pb_micropb_cpp": "MicroPB skips known fields with an unexpected wire type (its DETAILS.md): its own rule, never a "
                      "failure here. It is proto3 only, so it runs M1 to M5.",
}
# the held configurations' licences, notes and method notes: in a file of their own, left out of the export
HELD_INFO = os.path.join(HERE, "data/protobuf-held.json")
if os.path.exists(HELD_INFO):
    _h = json.load(open(HELD_INFO))
    LIB.update({a: tuple(v) for a, v in _h["lib"].items()})
    NOTES.update(_h["notes"])
    METHOD_NOTES.update(_h["method_notes"])
METHOD_PAGE = os.path.join(HERE, "content/method-protobuf.md")
METHOD_MARK = ("<!-- table:protobuf-method-notes -->\n", "<!-- /table:protobuf-method-notes -->")
SET_CASES = 130   # host/cases.py: valid, accept, malformed and capacity cases on the boards


def pins():
    """{adapter: the commit (12 digits) of its first library in libs.lock, or None (Rust: the crate's version is in
    its name)}"""
    out = {}
    for lock in ("kinds/protobuf/libs.lock", "kinds/protobuf/held/libs.lock"):
        if not os.path.exists(os.path.join(ROOT, lock)):
            continue
        for line in open(os.path.join(ROOT, lock)):
            f = line.split()
            if len(f) >= 3 and not line.startswith("#"):
                out[f[0]] = f[2][:12]
    return {a: out.get(libs.split(",")[0]) for a, _, libs, _ in config_lines()}


def held():
    """the adapters left out of every page and data file: by the allow list (the reviewer's ruling, 2026-12-07), every
    configuration that is no released unit's (site/data/row-library.json, joined from the released units' unit.json)
    and no control; no list of held names is read. VL_PROTOBUF_SHOW_HELD=1 keeps every one (an internal preview)."""
    if os.environ.get("VL_PROTOBUF_SHOW_HELD") == "1":
        return set()
    allowed = set(tools_version.library_map(ROOT).get("protobuf", {}))
    return {a for a, k, _, _ in config_lines() if k != "control" and a not in allowed}


def config_lines():
    """[(adapter, kind, its libraries in libs.lock or -, name)] of configs.txt, in its order, then of held/configs.txt
    where that is there"""
    out = []
    for path in (CONFIGS, HELD_CONFIGS):
        if not os.path.exists(path):
            continue
        for line in open(path):
            if line.strip() and not line.startswith("#"):
                a, k, libs, n = line.split(None, 3)
                out.append((a, k, libs, n.strip()))
    return out


def configs():
    """[(adapter, kind, name)] of config_lines()"""
    return [(a, k, n) for a, k, _, n in config_lines()]


def load(rdir=None):
    """{board dir: {adapter: (path, record)}} of the records, held configurations left out"""
    rdir, hold, out = rdir or RECORDS, held(), {}
    for d, _ in BOARDS:
        for f in sorted(glob.glob(os.path.join(rdir, d, "*.json")) + glob.glob(os.path.join(rdir, "held", d, "*.json"))):
            r = json.load(open(f))
            if r.get("schema") != "protobuf-bench/1" or r.get("mode") != "series":
                sys.exit(f"{f}: not a series record of protobuf-bench/1")
            if r["adapter"] in hold:
                continue
            out.setdefault(d, {})[r["adapter"]] = (f, r)
    return out


def first_pass(r):
    return [im for im in r["images"] if im["pass"] == 1]


def rng(vals):
    """[lo, hi] of the means, unrounded"""
    return [min(vals), max(vals)] if vals else None


def ctext(lohi):
    a, b = round(lohi[0]), round(lohi[1])
    return str(a) if a == b else f"{a}–{b}"


def supported(r):
    return [m for i, (m, _) in enumerate(MSGS) if r["supported"] >> i & 1]


def cycles(r, which="cycles"):
    """{cache: {msg: {op: {text, range, flags}}}} over the first pass's placements; flags: the keys of the record's
    pass_agreement.outside (both passes' means, the placement) -- shown with a mark, never chosen between"""
    out, flags = {}, {}
    if which == "cycles":
        for o in r.get("pass_agreement", {}).get("outside", []):
            if o.get("part") == "cycles":
                flags.setdefault(o["key"], []).append({"place": o["place"], "means": o["means"]})
    for cache in ("on", "off"):
        for m in supported(r):
            for op, _ in OPS:
                key = f"{cache}/{m}/{op}"
                vals = [im[which][key]["mean"] for im in first_pass(r) if key in im[which]]
                if not vals:
                    continue
                lohi = rng(vals)
                cell = {"text": ctext(lohi), "range": [round(lohi[0], 2), round(lohi[1], 2)]}
                if key in flags:
                    cell["flags"] = flags[key]
                    cell["text"] += " ⚑ (" + "; ".join(
                        f"placement {f['place']}: pass 1 {f['means'][0]:.1f}, pass 2 {f['means'][1]:.1f}"
                        for f in flags[key]) + ")"
                out.setdefault(cache, {}).setdefault(m, {})[op] = cell
    return out


def stack(r, which="stack"):
    """{msg: {op: bytes}}: the largest over the images (the same in every image of the series records)"""
    out = {}
    for im in r["images"]:
        for k, v in im[which].items():
            m, op = k.split("/")
            out.setdefault(m, {})[op] = max(v, out.get(m, {}).get(op, 0))
    return out


def sizes(r):
    z = r["sizes"]
    own = {k: z["by_owner"][k]["flash"] for k, _ in OWNERS if z["by_owner"].get(k, {}).get("flash")}
    return {"flash": z["flash_bytes"], "ram_static": z["ram_static_bytes"], "flash_by_owner": own,
            "flash_text": ", ".join(f"{label} {own[k]}" for k, label in OWNERS if k in own)}


def cell(text, cls, fine):
    """a verdict cell: its text, its tone (site/verdicts.py) and where its badge is"""
    t = verdicts.tone(cls, fine) if cls else ""
    return {"text": text, "tone": t, "badge": verdicts.badge(text, t), "class": cls or "na"}


def checks(a, r):
    v = r["verdicts"]
    g = v["guard_broken"]
    guards = cell("passed: no guard word broken" if not g else f"FAIL: {g} guard words broken", "within", not g)
    rc = v["readcheck"]
    cls = READ_CLASS.get(a)
    if cls:
        read = cell(("passed: " if rc == 0 else "FAIL: ") + READ_TEXT[rc], cls, rc == 0)
    else:
        read = cell(READ_TEXT[rc], None, True)
    return {"host": f"the same verdicts as on the host, case for case ({SET_CASES} cases)", "guards": guards,
            "read": read}


def control(a, r):
    v = r["verdicts"]
    if a == "pb_ctl1":
        ok = v["readcheck"] == 2
        return cell("caught: the read check saw the marker (a read past the input)" if ok else
                    "NOT CAUGHT: the read check did not see the marker", "control", ok)
    ok = v["guard_broken"] > 0
    return cell(f"caught: {v['guard_broken']} guard words broken in the capacity set" if ok else
                "NOT CAUGHT: no guard word broken", "control", ok)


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


def load_host(rdir=None):
    """{adapter: (path, record)} of the host records, held configurations left out"""
    rdir, hold, out = rdir or RECORDS, held(), {}
    for f in sorted(glob.glob(os.path.join(rdir, "host", "*.json")) + glob.glob(os.path.join(rdir, "held", "host", "*.json"))):
        r = json.load(open(f))
        if r.get("schema") != HOST_SCHEMA:
            sys.exit(f"{f}: not a record of {HOST_SCHEMA}")
        if r["adapter"] in hold:
            continue
        out[r["adapter"]] = (f, r)
    return out


def fuzz_text(fz):
    if not fz or not fz.get("targets"):
        return "not fuzzed"
    t = fz["targets"]
    found = [f"{x['msg']}: {x['findings']}" for x in t if x["findings"] != "none" or x["exit"] != 0]
    return (f"{len(t)} messages, {fz['total_s']} s in all ({fz['executions']:,} inputs), libFuzzer with "
            f"AddressSanitizer and UndefinedBehaviorSanitizer: " + ("; ".join(found) if found else "no findings"))


def host_row(a, f, r):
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
    cls = READ_CLASS.get(a)
    read = (cell("–", None, True) if rc is None else
            cell(("passed: " if rc == 0 else "FAIL: ") + READ_TEXT[rc], cls, rc == 0) if cls else
            cell(READ_TEXT[rc], None, True))
    return {"record": os.path.relpath(f, ROOT), "commit": r["commit"], "compiler": r["compiler"],
            "cases": sum(r["sets"][s]["cases"] for s, _ in SETS), "summary": count_cell(ref, nc, allv), "sets": sets,
            "differs": diffs, "read": read,
            "wire": (f"the same bytes as the reference's in {w['same_bytes']} of {w['of']} encodings" +
                     ("" if w["judged"] else " (not judged: its documentation does not promise the same bytes)")),
            "sanitizers": "AddressSanitizer and UndefinedBehaviorSanitizer: " + r["sanitizers"]["asan_ubsan"],
            "fuzz": {"text": fuzz_text(r.get("fuzz")), "commit": (r.get("fuzz") or {}).get("commit"),
                     "targets": [{k: x[k] for k in ("msg", "seconds", "execs", "corpus_files", "coverage", "exit",
                                                    "findings")} for x in (r.get("fuzz") or {}).get("targets", [])]}}


def host_control(f, r):
    ok = bool(r.get("caught"))
    return {"record": os.path.relpath(f, ROOT), "name": r["name"],
            "cell": cell(("caught: by " + "; ".join(r.get("caught_by") or [])) if ok else "NOT CAUGHT", "control", ok)}


def board_info(recs):
    r = next(iter(recs.values()))[1]
    return {"core": r["core"], "mhz": round(r["images"][0]["clock_hz"] / 1e6),
            "toolchain_image": r["toolchain_image"], "commits": sorted({x["bench_commit"] for _, x in recs.values()})}


def data(rdir=None):
    recs, cfg, hrec = load(rdir), configs(), load_host(rdir)
    hold = held()
    shown = [(a, k, n) for a, k, n in cfg if k != "control" and a not in hold]
    out = {"kind": "protobuf", "ref_name": REF_NAME,
           "msgs": [{"id": m, "name": n} for m, n in MSGS], "ops": [{"id": o, "name": n} for o, n in OPS],
           "configs": [], "controls": [], "boards": []}
    pin = pins()
    for a, k, n in shown:
        lic, note, url = LIB[a]
        out["configs"].append({"adapter": a, "name": n, "lang": LANG[k], "licence": lic, "licence_note": note,
                               "url": url, "commit": pin.get(a), "note": NOTES.get(a, ""),
                               "host": host_row(a, *hrec[a]) if a in hrec else None})
    # each configuration's tools version (RELEASE, site/tools_version.py)
    rel, lmap = tools_version.release(ROOT), tools_version.library_map(ROOT)
    for c in out["configs"]:
        c["tools"] = tools_version.tools_of(rel, lmap, "protobuf", c["adapter"])
    out["controls"] = [{"adapter": a, "name": n} for a, k, n in cfg if k == "control"]
    out["host_controls"] = [host_control(*hrec[a]) for a in sorted(hrec) if a.startswith("pb_ctl")]
    ref = hrec.get("pb_ref")
    out["host_reference"] = {"record": os.path.relpath(ref[0], ROOT), "name": ref[1]["name"],
                             "sanitizers": "AddressSanitizer and UndefinedBehaviorSanitizer: " +
                                           ref[1]["sanitizers"]["asan_ubsan"]} if ref else None
    for d, name in BOARDS:
        if d not in recs:
            continue
        b = dict(board_info(recs[d]), name=name, rows={}, controls={})
        # one measure id per board's table (site/measure.py); the controls are no row of it
        ids = sorted({measure.measure_id(r) for a, (_, r) in recs[d].items() if a not in {c["adapter"] for c in out["controls"]}})
        if len(ids) != 1:
            sys.exit(f"records/protobuf/{d}: records of {len(ids)} measure ids: one table cannot hold them")
        b["measure"] = ids[0]
        ref_runs = {}
        for a, (f, r) in recs[d].items():
            rel = os.path.relpath(f, ROOT)
            if a in {c["adapter"] for c in out["controls"]}:
                b["controls"][a] = dict(control(a, r), record=rel)
                continue
            first = first_pass(r)[0]
            b["rows"][a] = {"record": rel, "supported": supported(r), "sizes": sizes(r), "stack": stack(r),
                            "enc_len": first["enc_len"], "cycles": cycles(r), "checks": checks(a, r)}
            for im in first_pass(r):
                for key, c in im["reference_cycles"].items():
                    ref_runs.setdefault(key, []).append(c["mean"])
            ref_stack = stack(r, "reference_stack")
            b.setdefault("reference_stack", {})
            for m, ops in ref_stack.items():
                for op, v in ops.items():
                    b["reference_stack"].setdefault(m, {})[op] = max(v, b["reference_stack"].get(m, {}).get(op, 0))
        b["reference"] = {}
        for key, vals in ref_runs.items():
            cache, m, op = key.split("/")
            lohi = rng(vals)
            b["reference"].setdefault(cache, {}).setdefault(m, {})[op] = {"text": ctext(lohi),
                                                                         "range": [round(lohi[0], 2), round(lohi[1], 2)]}
        out["boards"].append(b)
    out["not_measured"] = [name for d, name in BOARDS if d not in recs]
    return out


def text(rdir=None):
    return json.dumps(data(rdir), indent=1, ensure_ascii=False, sort_keys=True) + "\n"


# ---- the results page's tables -------------------------------------------------------------------------------------

MARKS = {"libs": ("<!-- table:protobuf-libs -->\n", "<!-- /table:protobuf-libs -->"),
         "sizes": ("<!-- table:protobuf-sizes -->\n", "<!-- /table:protobuf-sizes -->"),
         "cycles": ("<!-- table:protobuf-cycles -->\n", "<!-- /table:protobuf-cycles -->"),
         "checks": ("<!-- table:protobuf-checks -->\n", "<!-- /table:protobuf-checks -->"),
         "host": ("<!-- table:protobuf-host -->\n", "<!-- /table:protobuf-host -->")}


def anchor(s):
    return "".join(ch if ch.isalnum() else "-" for ch in s.lower()).strip("-").replace("--", "-")


def md_row(cells):
    return "| " + " | ".join(str(c).replace("|", "\\|") for c in cells) + " |"


def link(rel, page_dir, text_="record"):
    return f"[{text_}]({os.path.relpath(os.path.join(ROOT, rel), page_dir)})"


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
    v = tools_version.cell(ROOT, "protobuf", adapter)
    return [] if v is None else [v]


def th():
    return ["Tools"] if tools_version.cell(ROOT, "protobuf", "pb_ref") is not None else []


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
                                 link(row["record"], page_dir)]))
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
                 "\"–\". ⚑: the two passes' means of one placement differ by more than 1 % (both are given)."]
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
                                     verdicts.md(k["read"]["text"], k["read"]["tone"]), link(row["record"], page_dir)]))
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
            body += [f"Fuzzing (commit `{h['fuzz']['commit']}`), each message's decode:", "",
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
    notes = [f"- **{c['name'].rsplit(' (', 1)[0]}:** {METHOD_NOTES[c['adapter']]}" for c in D["configs"]
             if c["adapter"] in METHOD_NOTES]
    return ("**Per library**, from its own documentation at the pin:\n\n" + "\n".join(notes) + "\n") if notes else ""


def method_text(path=METHOD_PAGE, rdir=None):
    s = open(path).read()
    ma, mb = METHOD_MARK
    i, j = s.index(ma) + len(ma), s.index(mb)
    return s, s[:i] + "\n" + method_block(data(rdir)) + "\n" + s[j:]


def page_text(path=PAGE, rdir=None):
    s = open(path).read()
    D, page_dir = data(rdir), os.path.dirname(os.path.abspath(path))
    new = s
    for k, fn in (("libs", libs_block), ("sizes", sizes_block), ("cycles", cycles_block), ("checks", checks_block), ("host", host_block)):
        ma, mb = MARKS[k]
        i, j = new.index(ma) + len(ma), new.index(mb)
        new = new[:i] + "\n" + fn(D, page_dir) + "\n" + new[j:]
    return s, new


def main():
    a = sys.argv[1:]
    rdir = None
    if "--records" in a:
        i = a.index("--records")
        rdir, a = a[i + 1], a[:i] + a[i + 2:]
    page = "--page" in a
    a = [x for x in a if x != "--page"]
    if page:   # the results page's tables and the method page's notes per library
        bad = []
        for path, (old, new) in ((PAGE, page_text(PAGE, rdir)), (METHOD_PAGE, method_text(METHOD_PAGE, rdir))):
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
    t = text(rdir)
    if a == ["--write"]:
        open(OUT, "w").write(t)
        print(f"{os.path.relpath(OUT, ROOT)} written")
    elif a == ["--check"]:
        sys.exit(0 if os.path.exists(OUT) and open(OUT).read() == t else f"{os.path.relpath(OUT, ROOT)} is not up to date (--write)")
    else:
        print(t, end="")


if __name__ == "__main__":
    main()
