#!/usr/bin/env python3
"""The cryptographic primitives' MCP tools (first job: SHA-256): list_crypto_configurations and compare_crypto, over
site/data/crypto.json (site/crypto_data.py). server.py registers them from site/kinds.json ("mcp"). compare_crypto is
a port of the comparison page's script (site/compare-crypto.js), tested against it (tests/test_parity_crypto.py): the
same rows in the same order (the configurations by name; no ranking of ours: with the caller's weights by the score, as
the page), the page's filters, every configuration whose use file declares the board, one without a result there
"supported, not tested". Python 3.9 or newer, standard library only."""
import functools
import hashlib
import json
import os

import kindquery as kq   # what the kinds' comparison ports share (mcp-server/kindquery.py)
import vlquery as q      # to_fixed: Number.prototype.toFixed

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://verified-libs.org"
REPO = "https://github.com/verified-libs/verified-libs/blob/main/"
KEYS = ["prim", "board", "cache", "lang"]   # always in the address; the other filters and the weights when set
# the page's filters as the tool's arguments
ARGS = {"lang": "language", "licence": "licence", "build": "build", "tag": "tag_compared_by", "refused": "after_refused_tag",
        "inplace": "in_place", "stream": "streamed_form", "tables": "aes_tables"}
NOT_TESTED = "supported, not tested"
OP_HEAD = {"one:0": "0 B", "one:64": "64 B", "one:1024": "1024 B", "one:4096": "4096 B",
           "stream:4096/64": "4096 B in 64-byte pieces", "stream:4096/1": "4096 B in 1-byte pieces"}
# the words for what a row of a job with a table per direction says beside its numbers (as site/compare-crypto.js)
IN_CALL, NOT_BUILT, NOT_TIMED = "in each call", "not in this build", "not timed"
NOT_TIMED_NOTE = "not timed: one call may take more than 4,294,967,295 cycles, the most our program counts"
TIMED_IN = {"in-place": "in place", "separate": "separate buffers"}
TAG_BY = {"library": "the library", "library-call": "the library, in a call of its own", "adapter": "our adapter"}
# the two sentences every answer carries (the owner's word, 2026-12-21)
NOT_MEASURED = 'This series does not measure whether the time taken depends on the data or the key; where a library says something about its timing, its own words are quoted with their source.'
NOT_A_REVIEW = "These results say whether each implementation gives the published answers, and what it costs in cycles and bytes on these boards. They are not a review of a library's security, and not a recommendation to use it."
_D = {}


class ToolError(Exception):
    """A problem with the arguments (server.py turns it into its own ToolError)."""


def crypto_data(path=None):
    """(data, provenance) of site/data/crypto.json, read once"""
    if "data" not in _D or path:
        path = path or os.path.join(os.path.dirname(HERE), "site", "data", "crypto.json")
        with open(path, "rb") as fh:
            raw = fh.read()
        _D["data"] = (json.loads(raw), {"file": "site/data/crypto.json", "sha256": hashlib.sha256(raw).hexdigest()})
    return _D["data"]


def fkeys(D):
    return [f["key"] for f in D["filters"]]


def rows_on(D, prim, board):
    """the rows of a job on a board, before the filters"""
    by = {c["id"]: c for c in D["configs"]}
    return [r for r in D["rows"] if r["board"] == board and by[r["config"]]["primitive"] == prim]


def values_on(D, prim, board, key):
    """the values of a filter among a job's rows on a board, by name"""
    by = {c["id"]: c for c in D["configs"]}
    return sorted({v for r in rows_on(D, prim, board) for v in by[r["config"]]["filters"].get(key, [])})


def every_value(D, key):
    return sorted({v for c in D["configs"] for v in c["filters"].get(key, [])})


def facts(D, b):
    return D["facts"].get(b) or {"name": b}


# ---- the page's script, ported (site/compare-crypto.js) ----

def parse(fragment):
    h = {}
    for kv in (fragment or "").lstrip("#").split("&"):
        p = kv.split("=")
        if p[0]:
            v = kq._dec(p[1] if len(p) > 1 else "")
            if v is None:
                raise ValueError("decodeURIComponent throws")
            h[p[0]] = v
    return h


def state(D, fragment):
    h = parse(fragment)
    prims = [p["id"] for p in D["primitives"]]
    st = {"prim": h["prim"] if h.get("prim") in prims else prims[0],
          "board": h["board"] if h.get("board") in D["boards"] else (D["boards"][0] if D["boards"] else ""),
          "cache": "off" if h.get("cache") == "off" else "on"}
    for k in fkeys(D):   # a filter with one value on the board is left out
        vs = values_on(D, st["prim"], st["board"], k)
        st[k] = h[k] if len(vs) > 1 and h.get(k) in vs else ""
    ts = [t["id"] for t in tables(D, st["prim"])]
    if ts:
        st["dir"] = h["dir"] if h.get("dir") in ts else ts[0]
    st["w"] = {m["id"]: 0 for m in D["weights"]}
    for m, x in zip(D["weights"], h["w"].split(",") if "w" in h else []):
        st["w"][m["id"]] = max(0, min(10, q._parse_int(x)))
    mine = {m["id"] for m in table_of(D, st)["weights"]}   # a weight the table has no value for does nothing there
    st["w"] = {k: v if k in mine else 0 for k, v in st["w"].items()}
    return st


def tables(D, prim):
    """a job's tables per direction (site/crypto_data.py "tables"), or none"""
    return next(p for p in D["primitives"] if p["id"] == prim).get("tables") or []


def table_of(D, st):
    """the table of the view: its operations with their heads, where its cycles per byte stand, and its weights"""
    return next((t for t in tables(D, st["prim"]) if t["id"] == st.get("dir")), None) or \
        {"id": None, "cpb": "cpb", "ops": [[o, OP_HEAD[o]] for o in D["ops"]], "weights": D["weights"]}


def refused(r, c):
    seen = (r.get("kat") or {}).get("refused_output")
    return seen + (", as documented" if c.get("after_refusal") == seen else "; documented as undefined"
                   if c.get("after_refusal") == "undefined" else "; the library does not say") if seen else "–"


def untimed(r, op, cache):
    return op in (r.get("not_timed") or {}).get(cache, [])


def cycles_text(r, c, op, cache):
    """the cell of a timed operation"""
    if "256" in op and c.get("key_lens") and 32 not in c["key_lens"]:
        return NOT_BUILT if c.get("keys_limited") else "–"
    if op.startswith("setup") and c.get("key_setup") is False:
        return IN_CALL
    return NOT_TIMED if untimed(r, op, cache) else rng(((r.get("cycles") or {}).get(cache) or {}).get(op))


def c_note(c):
    """the note at a library whose code uses C in a way the C standard does not define, every answer right (never
    counted against its known answers: the method page); one sentence for the places that have the same words"""
    at = {}
    for x in (c.get("host_kat") or {}).get("not_defined_by_c") or []:
        at.setdefault((x["what"], x.get("compiler")), []).append(f"{x['file']}:{', '.join(str(n) for n in x['lines'])}")
    return " ".join(f"Its code {what} ({'; '.join(places)}), which the C standard does not "
                    "define. Every answer was right in all our builds" + (f", and {compiler}." if compiler else ".")
                    for (what, compiler), places in at.items())


def build_note(c):
    """what else the use file says of the implementation the row is, with its place"""
    n = c.get("build_note")
    return f"{n['text']} ({n['where']})" if n else ""


def notes_cell(c, folded, bare):
    """the fold of the use file's notes as the page's cell has them, where folded, the build's note first; in a row
    without numbers (bare) the build's note stands before the fold; a web address without its https://"""
    ns = c.get("notes") or []
    keys = f"Keys in this build: {c['keys']}." if c.get("keys") else ""
    first = "" if bare else build_note(c)
    fold = FOLD + first + keys + (OWN if ns else "") + "".join(f"{n['text']} ({n['where']})" for n in ns) if folded and (ns or keys or first) else ""
    return ((build_note(c) if bare else "") + fold).replace("(https://", "(")


def weighted(st):
    return any(v > 0 for v in st["w"].values())


def frag(st):
    more = [k for k in ARGS if k not in KEYS and st.get(k)]
    return "#" + "&".join(k + "=" + kq._enc(st.get(k, "")) for k in KEYS + more) + ("&dir=" + st["dir"] if st.get("dir") else "") + (
        "&w=" + ",".join(str(v) for v in st["w"].values()) if weighted(st) else "")


def rng(v, d=0):
    if not v:
        return "–"
    a, b = q.to_fixed(v[0], d), q.to_fixed(v[1], d)
    return a if a == b else a + "–" + b


def kat(k):
    if not k:
        return "–"
    return f"{sum(s['passed'] for s in k['sets'])} of {sum(s['vectors'] for s in k['sets'])}"


def opt_text(o):
    if not o:
        return ""
    if isinstance(o, str):
        return o
    if isinstance(o, list):
        return ", ".join(o)
    return ", ".join(k if v is True else f"{k}={v}" for k, v in o.items())


def bytes_text(r, k):
    if "size" in (r.get("not_tested") or []):
        return "–"
    return "?" if r.get(k) is None else str(r[k])


def value_of(r, m, cache):
    """a row's value of a weight as a range [lower end, upper end]; bytes are exact; None where it has none"""
    of = m["of"]
    v = ((r.get("cycles") or {}).get(cache) or {}).get(of[1]) if of[0] == "cycles" else \
        (r.get(of[0]) or {}).get(cache) if of[0].startswith("cpb") else r.get(of[0])
    return None if v is None else v if isinstance(v, list) else [v, v]


def ordered(D, st):
    """[{"r": row, "i": its place by name[, "score": [lowest, highest]]}] of the view: by name, or with weights by the
    score's highest end (kindquery.py score: a missing value counts 0), a row without any result last, without a score"""
    by = {c["id"]: c for c in D["configs"]}
    xs = [{"r": r, "i": i} for i, r in enumerate(rows_on(D, st["prim"], st["board"]))
          if all(not st[k] or st[k] in by[r["config"]]["filters"].get(k, []) for k in fkeys(D))]
    if weighted(st):
        has = [x for x in xs if len(x["r"].get("not_tested") or []) < 3]
        ws = table_of(D, st)["weights"]
        kq.score(st, has, lambda s, r: {m["id"]: value_of(r, m, s["cache"]) for m in ws}, [m["id"] for m in ws])

        def cmp(a, b):
            if "score" not in a or "score" not in b:
                return ("score" not in a) - ("score" not in b) or a["i"] - b["i"]
            c = b["score"][1] - a["score"][1]
            return (c > 0) - (c < 0) or a["i"] - b["i"]
        xs.sort(key=functools.cmp_to_key(cmp))
    return xs


def above(xs, j):
    """whether the score of row j overlaps that of the row above it (judged before rounding)"""
    return j > 0 and kq.score_overlap(xs[j - 1].get("score"), xs[j].get("score"))


def header(tab, stream, stack, wd=False):
    return (["Configuration"] + (["Score (your weights)"] if wd else []) + ["Licence", "Known answers, this board", "Known answers, host", "Cycles per byte"]
            + ["Cycles, " + h for _, h in tab["ops"]] + (["Timed in"] if tab["id"] else [])
            + (["AES tables"] if tab.get("aes_tables") else [])
            + (["Tag compared by", "Output after a refused tag"] if tab["id"] == "open" else [])
            + ["Flash bytes", "RAM bytes", "Context bytes"] + (["Streamed context bytes"] if stream else [])
            + (["Stack bytes"] if stack else []))


FOLD, OWN = "what was built and timed", "A size or a speed in these notes is the library\u2019s own statement."   # as the cell's text runs


def page_view(D, st, folded=True):
    """the view as the page draws it: address, header, rows (each cell's text), count, note and source line; folded:
    with the notes folded away under each name (an answer to compare_crypto leaves them out)"""
    by = {c["id"]: c for c in D["configs"]}
    xs, wd = ordered(D, st), weighted(st)
    rs = [x["r"] for x in xs]
    tab, stream = table_of(D, st), any("stream_bytes" in r for r in rs)
    stack = any("stack_bytes" in r for r in rs)
    rows, untested, unmeasured = [], 0, 0
    for j, x in enumerate(xs):
        r = x["r"]
        c = by[r["config"]]
        every = len(r.get("not_tested") or []) == 3
        name = c["name"] + (c.get("version") or "") + (tools_text(c["tools"]) if c.get("tools") else "") + opt_text(c.get("options")) + notes_cell(c, folded, every) + c_note(c)
        if any(untimed(r, o, st["cache"]) for o, _ in tab["ops"]):
            name += NOT_TIMED_NOTE
        untested += every and not r.get("not_measured")
        unmeasured += every and bool(r.get("not_measured"))
        cells = [name] + ([rng(x.get("score"), 1) + ("overlaps above" if above(xs, j) else "")] if wd else []) + [
                 c["licence_short"], ("not measured" if r.get("not_measured") else NOT_TESTED) if every else kat(r.get("kat")), kat(c["host_kat"]) if c.get("host_kat") else c.get("host_known_answers") or "–",
                 rng((r.get(tab["cpb"]) or {}).get(st["cache"]), 1)]
        cells += [cycles_text(r, c, o, st["cache"]) for o, _ in tab["ops"]]
        if tab["id"]:
            cells.append(TIMED_IN.get(r.get("timed_buffers"), "–"))
        if tab.get("aes_tables"):
            cells.append(c["aead"]["tables"]["text"])
        if tab["id"] == "open":
            cells += [TAG_BY.get(c.get("tag_check"), "–"), refused(r, c)]
        cells += [bytes_text(r, k) for k in ("flash_bytes", "ram_bytes", "ctx_bytes")]
        if stream:
            cells.append(str(r["stream_bytes"]) if "stream_bytes" in r else "–")
        if stack:
            cells.append(str(r["stack_bytes"]) if "stack_bytes" in r else
                         "–" if "size" in (r.get("not_tested") or []) else "not measured")
        rows.append(cells)
    f = facts(D, st["board"])
    note = ""
    if st["board"]:
        note = (f["name"] + (f", {f['core']}, at {round_half_up(f['clock_hz'] / 1e6)} MHz" if f.get("core") else "")
                + f"; the cache {st['cache']}." + (" " + f["note_cache_off"] if st["cache"] == "off"
                                                     and f.get("note_cache_off") else ""))
    count = (f"{len(rows)} of {len(rows_on(D, st['prim'], st['board']))} configurations shown"
             + (f" ({untested} supported, not tested)" if untested else "") + (f" ({unmeasured} not measured)" if unmeasured else "")
             + (", ordered by the score of your weights, its highest end first; a score marked \u201coverlaps above\u201d is not "
                "told apart from the row above by this series." if wd else ", by name; this is not a ranking.")) if st["board"] else "The series has no records yet."
    src = (f"Rows from the records under {D['source']['records']} (commit {', '.join(D['source']['commits'])}, "
           f"toolchain image {', '.join(D['source']['toolchain_image'])}).") if st["board"] else ""
    return {"written": frag(st), "header": header(tab, stream, stack, wd), "rows": rows, "count": count, "note": note,
            "note_more": None, "src": src, "xs": xs}


def round_half_up(x):
    """Math.round"""
    import math
    return math.floor(x + 0.5)


def tools_text(t):
    """compare-core.js toolsText"""
    return "our tools " + t[6:] if t.startswith("tools-") else t


# ---- the tools ----

def tool_defs():
    D = crypto_data()[0]
    ts = next((p["tables"] for p in D["primitives"] if p.get("tables")), [])
    # a job that encrypts and checks a tag: its direction is an argument, only where the data has such a job
    direction = {"direction": {"type": "string", "enum": [t["id"] for t in ts], "description": "for "
                 + " and ".join(p["name"] for p in D["primitives"] if p.get("tables")) + " only: " + " or ".join(t["id"] for t in ts)}} if ts else {}
    return [
        {"name": "list_crypto_configurations", "title": "List the cryptographic primitives' configurations",
         "description": "The cryptographic primitives' configurations (jobs: SHA-256, ChaCha20-Poly1305, AES-GCM and AES-CCM; one library built with "
                        "one set of its own options each): library, language, licence, the job, the options as "
                        "built, the boards its use file declares, its known answers on the host, and the library's own words on its "
                        "timing (documented_timing: quoted with their source, never graded and never tested by this "
                        "series; absent where it says nothing, with timing_searched naming what was searched). No numbers and "
                        "no ranking; use compare_crypto. With 'configuration' (an id of this list) that one alone, with its notes: "
                        "what was built and timed, each with its place. " + NOT_MEASURED + " " + NOT_A_REVIEW,
         "inputSchema": {"type": "object", "additionalProperties": False, "properties": {
             "configuration": {"type": "string", "enum": [c["id"] for c in D["configs"]]}}}},
        {"name": "compare_crypto", "title": "Compare the cryptographic primitives",
         "description": "The comparison table of compare-crypto.html for one job, board and cache, with the page's "
                        "filters: per configuration whose use file declares the board, its known answers on the "
                        "board and on the host, cycles per byte and the cycles of each timed operation as "
                        "{min, max} over the placements of the code, flash, RAM, context and stack bytes, its licence, its record, and "
                        "not_tested (a configuration without a result on the board: supported, not tested; with not_measured, a board "
                        "it is not measured on, for the reason in its build_note). The "
                        "configurations by name; no ranking unless you give weights: then a score range, as the page. " + NOT_MEASURED + " " + NOT_A_REVIEW,
         "inputSchema": {"type": "object", "additionalProperties": False, "properties": {
             "primitive": {"type": "string", "enum": [p["id"] for p in D["primitives"]]},
             "board": {"type": "string", "enum": D["boards"]},
             **direction,
             "cache": {"type": "string", "enum": ["on", "off"], "default": "on"},
             **{ARGS[k]: {"type": "string", "enum": every_value(D, k)} for k in fkeys(D)},
             "weights": {"type": "object", "additionalProperties": False,
                         "properties": {m["id"]: {"type": "integer", "minimum": 0, "maximum": 10, "description": m["name"]} for m in D["weights"]},
                         "description": "How much each value matters to the user, 0 (ignore) to 10. With a weight above 0 each "
                                        "row gets a score range (as the page) and the rows are ordered by its highest end; "
                                        "leave out for no ranking."}}}},
    ]


def tool_list_crypto(args, check_args, choice):
    check_args(args, ["configuration"])
    D, prov = crypto_data()
    one = choice(args, "configuration", [c["id"] for c in D["configs"]], None) if args.get("configuration") is not None else None
    more = ("key_lens", "nonce_lens", "tag_lens", "key_setup", "buffers", "tag_check", "after_refusal", "aead", "keys", "keys_limited", "build_note", "host_options", "host_other_code")
    return {"configurations": [{**{k: c.get(k) for k in ("id", "name", "library", "library_name", "lang", "licence",
                                                      "primitive", "options", "filters", "licence_short", "boards", "host_kat", "host_known_answers", "documented_timing",
                                                      "timing_searched", "version", "tools")}, **{k: c[k] for k in more if k in c},
                                **({"notes": c["notes"]} if one else {})}
                               for c in D["configs"] if one in (None, c["id"])],
            "primitives": D["primitives"], "boards": D["boards"], "not_measured": NOT_MEASURED,
            "not_a_review": NOT_A_REVIEW, "data": prov}


def tool_compare_crypto(args, check_args, choice):
    D, prov = crypto_data()
    check_args(args, ["primitive", "direction", "board", "cache", "weights"] + [ARGS[k] for k in fkeys(D)])
    if not D["boards"]:
        raise ToolError("no board has a result yet")
    st = {"prim": choice(args, "primitive", [p["id"] for p in D["primitives"]], D["primitives"][0]["id"]),
          "board": choice(args, "board", D["boards"], D["boards"][0]),
          "cache": choice(args, "cache", ["on", "off"], "on"),
          **{k: choice(args, ARGS[k], every_value(D, k), "") if args.get(ARGS[k]) else "" for k in fkeys(D)}}
    ts = [t["id"] for t in tables(D, st["prim"])]
    if ts:
        st["dir"] = choice(args, "direction", ts, ts[0])
    elif args.get("direction"):
        raise ToolError(f"{st['prim']} has no direction")
    tab = table_of(D, st)
    w, ids = args.get("weights", {}), [m["id"] for m in tab["weights"]]
    if not isinstance(w, dict):
        raise ToolError("'weights' must be an object, e.g. {\"cpb\": 5, \"flash\": 5}.")
    check_args(w, ids)
    for k, x in w.items():
        if isinstance(x, bool) or not isinstance(x, int) or not 0 <= x <= 10:
            raise ToolError(f"Weight '{k}' must be a whole number from 0 to 10. Got {json.dumps(x)}.")
    st["w"] = {m["id"]: w.get(m["id"], 0) for m in D["weights"]}
    v = page_view(D, st, folded=False)
    by = {c["id"]: c for c in D["configs"]}
    rows = []
    for j, (x, cells) in enumerate(zip(v["xs"], v["rows"])):
        r = x["r"]
        c = by[r["config"]]
        row = {"name": c["name"], "options": c.get("options"), "licence": c["licence_short"], "build": c["filters"]["build"][0], "known_answers_board": r.get("kat"),
               "known_answers_host": c.get("host_kat"), "no_known_answers_on_host": c.get("host_known_answers"),
               "cycles_per_byte": (r.get(tab["cpb"]) or {}).get(st["cache"]),
               "cycles": {o: ((r.get("cycles") or {}).get(st["cache"]) or {}).get(o) for o, _ in tab["ops"]},
               "flash_bytes": r.get("flash_bytes"), "ram_bytes": r.get("ram_bytes"), "ctx_bytes": r.get("ctx_bytes"),
               "record": REPO + r["record"] if r.get("record") else None, "as_the_page_shows": cells}
        if weighted(st):
            row["score"] = {"min": round(x["score"][0], 2), "max": round(x["score"][1], 2)} if "score" in x else None
            row["score_not_told_apart_from_the_row_above"] = bool(above(v["xs"], j))
        for k in ("stack_bytes", "stream_bytes", "timed_buffers"):
            if k in r:
                row[k] = r[k]
        if tab["id"]:   # the key setup in each call or apart, who compares the tag, the library's words on a refused one
            row.update({k: c.get(k) for k in ("key_setup", "tag_check", "after_refusal")})
        if tab.get("aes_tables"):   # where its tables are, its key lengths, and what was not timed at this cache, with why
            row.update(aes_tables=c["aead"]["tables"]["text"], keys_in_this_build=c.get("keys"))
            left = [o for o, _ in tab["ops"] if untimed(r, o, st["cache"])]
            if left:
                row.update(not_timed=left, not_timed_why=NOT_TIMED_NOTE)
        if build_note(c):
            row["build_note"] = build_note(c)
        if c_note(c):
            row["note"] = c_note(c)
        for k in ("not_tested", "not_measured"):
            if r.get(k):
                row[k] = r[k]
        rows.append(row)
    return {"primitive": st["prim"], **({"direction": st["dir"]} if ts else {}), "board": st["board"], "cache": st["cache"], "language": st["lang"] or None,
            **{ARGS[k]: st[k] or None for k in fkeys(D) if k != "lang"},
            "ranking": ("the caller's weights (" + ", ".join(f"{m['name']} {st['w'][m['id']]}" for m in tab["weights"] if st["w"][m["id"]])
                        + "): the score's highest end first; per weighted value the smallest lower end among the rows shown divided by "
                        "the row's own, the weighted mean times 100; it says nothing of the known answers, the licence or the API")
            if weighted(st) else "none: no weights were given; the order is by name, not a recommendation",
            "header": v["header"], "rows": rows, "count": v["count"], "note": v["note"],
            "not_measured": NOT_MEASURED, "not_a_review": NOT_A_REVIEW, "data": prov,
            "same_view_on_the_site": SITE + "/compare-crypto.html" + v["written"]}
