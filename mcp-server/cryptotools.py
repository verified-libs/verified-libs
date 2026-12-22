#!/usr/bin/env python3
"""The cryptographic primitives' MCP tools (first job: SHA-256): list_crypto_configurations and compare_crypto, over
site/data/crypto.json (site/crypto_data.py). server.py registers them from site/kinds.json ("mcp"). compare_crypto is
a port of the comparison page's script (site/compare-crypto.js), tested against it (tests/test_parity_crypto.py): the
same rows in the same order (the configurations by name; no ranking, no weights), every configuration whose use file
declares the board, one without a result there "supported, not tested". Python 3.9 or newer, standard library only."""
import hashlib
import json
import os

import kindquery as kq   # what the kinds' comparison ports share (mcp-server/kindquery.py)
import vlquery as q      # to_fixed: Number.prototype.toFixed

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://verified-libs.org"
REPO = "https://github.com/verified-libs/verified-libs/blob/main/"
KEYS = ["prim", "board", "cache", "lang"]
NOT_TESTED = "supported, not tested"
OP_HEAD = {"one:0": "0 B", "one:64": "64 B", "one:1024": "1024 B", "one:4096": "4096 B",
           "stream:4096/64": "4096 B in 64-byte pieces", "stream:4096/1": "4096 B in 1-byte pieces"}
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


def langs(D):
    return sorted({c["lang"] for c in D["configs"] if c.get("lang")})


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
    return {"prim": h["prim"] if h.get("prim") in prims else prims[0],
            "board": h["board"] if h.get("board") in D["boards"] else (D["boards"][0] if D["boards"] else ""),
            "cache": "off" if h.get("cache") == "off" else "on",
            "lang": h["lang"] if h.get("lang") in langs(D) else ""}


def frag(st):
    return "#" + "&".join(k + "=" + kq._enc(st[k]) for k in KEYS)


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


def header(D, stack):
    return (["Configuration", "Known answers, this board", "Known answers, host", "Cycles per byte"]
            + ["Cycles, " + OP_HEAD[o] for o in D["ops"]] + ["Flash bytes", "RAM bytes", "Context bytes"]
            + (["Stack bytes"] if stack else []))


def rows_of(D, st):
    by = {c["id"]: c for c in D["configs"]}
    return [r for r in D["rows"] if r["board"] == st["board"] and by[r["config"]]["primitive"] == st["prim"]
            and (not st["lang"] or by[r["config"]].get("lang") == st["lang"])]


def page_view(D, st):
    """the view as the page draws it: address, header, rows (each cell's text), count, note and source line"""
    by = {c["id"]: c for c in D["configs"]}
    rs = rows_of(D, st)
    stack = any("stack_bytes" in r for r in rs)
    rows, untested = [], 0
    for r in rs:
        c = by[r["config"]]
        name = c["name"] + (tools_text(c["tools"]) if c.get("tools") else "") + opt_text(c.get("options"))
        every = len(r.get("not_tested") or []) == 3
        untested += every
        cy = (r.get("cycles") or {}).get(st["cache"]) or {}
        cells = [name, NOT_TESTED if every else kat(r.get("kat")), kat(c["host_kat"]) if c.get("host_kat") else c.get("host_known_answers") or "–",
                 rng((r.get("cpb") or {}).get(st["cache"]), 1)]
        cells += [rng(cy.get(o)) for o in D["ops"]]
        cells += [bytes_text(r, k) for k in ("flash_bytes", "ram_bytes", "ctx_bytes")]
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
    n = len(rows)
    count = (f"{n} configuration{'' if n == 1 else 's'}" + (f" ({untested} supported, not tested)" if untested else "")
             + ", by name; this is not a ranking.") if st["board"] else "The series has no records yet."
    src = (f"Rows from the records under {D['source']['records']} (commit {', '.join(D['source']['commits'])}, "
           f"toolchain image {', '.join(D['source']['toolchain_image'])}).") if st["board"] else ""
    return {"written": frag(st), "header": header(D, stack), "rows": rows, "count": count, "note": note,
            "note_more": None, "src": src, "rs": rs}


def round_half_up(x):
    """Math.round"""
    import math
    return math.floor(x + 0.5)


def tools_text(t):
    """compare-core.js toolsText"""
    return "tools " + t[6:] if t.startswith("tools-") else t


# ---- the tools ----

def tool_defs():
    D = crypto_data()[0]
    return [
        {"name": "list_crypto_configurations", "title": "List the cryptographic primitives' configurations",
         "description": "The cryptographic primitives' configurations (first job: SHA-256; one library built with "
                        "one set of its own options each): library, language, licence, the job, the options as "
                        "built, the boards its use file declares, its known answers on the host, and the library's own words on its "
                        "timing (documented_timing: quoted with their source, never graded and never tested by this "
                        "series; absent where it says nothing, with timing_searched naming what was searched). No numbers and "
                        "no ranking; use compare_crypto. " + NOT_MEASURED + " " + NOT_A_REVIEW,
         "inputSchema": {"type": "object", "additionalProperties": False}},
        {"name": "compare_crypto", "title": "Compare the cryptographic primitives",
         "description": "The comparison table of compare-crypto.html for one job, board and cache (and a language "
                        "filter): per configuration whose use file declares the board, its known answers on the "
                        "board and on the host, cycles per byte and the cycles of each timed operation as "
                        "{min, max} over the placements of the code, flash, RAM and context bytes, its record, and "
                        "not_tested (a configuration without a result on the board: supported, not tested). The "
                        "configurations by name; no ranking. " + NOT_MEASURED + " " + NOT_A_REVIEW,
         "inputSchema": {"type": "object", "additionalProperties": False, "properties": {
             "primitive": {"type": "string", "enum": [p["id"] for p in D["primitives"]]},
             "board": {"type": "string", "enum": D["boards"]},
             "cache": {"type": "string", "enum": ["on", "off"], "default": "on"},
             "language": {"type": "string", "enum": langs(D)}}}},
    ]


def tool_list_crypto(args, check_args):
    check_args(args, [])
    D, prov = crypto_data()
    return {"configurations": [{k: c.get(k) for k in ("id", "name", "library", "library_name", "lang", "licence",
                                                      "primitive", "options", "boards", "host_kat", "host_known_answers", "documented_timing",
                                                      "timing_searched", "tools")}
                               for c in D["configs"]],
            "primitives": D["primitives"], "boards": D["boards"], "not_measured": NOT_MEASURED,
            "not_a_review": NOT_A_REVIEW, "data": prov}


def tool_compare_crypto(args, check_args, choice):
    check_args(args, ["primitive", "board", "cache", "language"])
    D, prov = crypto_data()
    if not D["boards"]:
        raise ToolError("no board has a result yet")
    st = {"prim": choice(args, "primitive", [p["id"] for p in D["primitives"]], D["primitives"][0]["id"]),
          "board": choice(args, "board", D["boards"], D["boards"][0]),
          "cache": choice(args, "cache", ["on", "off"], "on"),
          "lang": choice(args, "language", langs(D), "") if args.get("language") else ""}
    v = page_view(D, st)
    by = {c["id"]: c for c in D["configs"]}
    rows = []
    for r, cells in zip(v["rs"], v["rows"]):
        c = by[r["config"]]
        row = {"name": c["name"], "options": c.get("options"), "known_answers_board": r.get("kat"),
               "known_answers_host": c.get("host_kat"), "no_known_answers_on_host": c.get("host_known_answers"),
               "cycles_per_byte": (r.get("cpb") or {}).get(st["cache"]),
               "cycles": {o: ((r.get("cycles") or {}).get(st["cache"]) or {}).get(o) for o in D["ops"]},
               "flash_bytes": r.get("flash_bytes"), "ram_bytes": r.get("ram_bytes"), "ctx_bytes": r.get("ctx_bytes"),
               "record": REPO + r["record"] if r.get("record") else None, "as_the_page_shows": cells}
        if "stack_bytes" in r:
            row["stack_bytes"] = r["stack_bytes"]
        if r.get("not_tested"):
            row["not_tested"] = r["not_tested"]
        rows.append(row)
    return {"primitive": st["prim"], "board": st["board"], "cache": st["cache"], "language": st["lang"] or None,
            "header": v["header"], "rows": rows, "count": v["count"], "note": v["note"],
            "not_measured": NOT_MEASURED, "not_a_review": NOT_A_REVIEW, "data": prov,
            "same_view_on_the_site": SITE + "/compare-crypto.html" + v["written"]}
