#!/usr/bin/env python3
"""The MCP server's tools for the Protocol Buffers kind: list_protobuf_configurations and compare_protobuf, over
site/data/protobuf.json (site/protobuf_data.py), with protobufquery.py, the port of the comparison page's own script
(site/compare-protobuf.js, tested against it). server.py registers them; the other tools do not change.

No ranking of ours: optional weights on one board and one message give a score range, as the page does; without them
the rows are in list order. A library is compared only on the messages its documentation claims. The checks on the
board are in the class the library's own documentation gives them, never part of a score.
Python 3.9 or newer, standard library only.
"""
import protobufquery as pq

SITE = pq.SITE
_P = {}
NOTES = [
    "No ranking of ours: without weights the rows are the libraries by name; do not present one. "
    "Only the caller's weights give a score, as the page does.",
    "A library is compared only on the messages its documentation claims; one that does not claim the message chosen "
    "is named in 'not_claimed_by', never scored down.",
    "Cycles: encode, from the library's own form already filled; decode, then read every field once, in one call. "
    "Each the range of the means over eight code placements, first pass; two rows differ only where their ranges do "
    "not overlap. A cell marked ⚑ had its two passes differ by more than 1 % at one placement (the Raspberry Pi Pico 2 "
    "with the cache on): both passes' means are given in its text.",
    "Bytes: what a configuration adds to the board's own image against a null image whose codec does nothing, at -O2 "
    "(C, C++) or opt-level 2 (Rust), soft float in every language. Stack: the deepest stack of the call by stack "
    "painting, less the null codec's.",
    "Checks on the board: guard words around every buffer and message structure (they see writes), and a read check "
    "(an input whose last length runs past its end into a marker). 'passed' or 'FAIL' where the library documents the "
    "point; a check without a class has no verdict. The controls are broken builds of our reference that must be "
    "caught. The host tests' cases are run again on the board and give the host's verdicts, case for case.",
    "Host tests (a PC, AddressSanitizer and UndefinedBehaviorSanitizer, against Google's protobuf for Python): the 130 "
    "cases per set; a case that differs from the reference is in the class the library's documentation gives it: "
    "'passed' (as it documents, its own rule included), 'FAIL' (against what it documents), 'observed' (it promises "
    "nothing on the point: not a failure), 'not applicable'. The first verdict of a summary is the worst. Then "
    "libFuzzer on the decode of each message claimed. 'host_tests' has the counts, every difference and the fuzzing.",
    "declared_use gives each point of the host tests as the configuration's use file declares it: its class, the "
    "library's own words (quote) and where, or our note where it states nothing; and its read check's class and boards.",
    "Our reference is a plain C codec timed in the same images: for scale, no score.",
    "Licences differ: give the row's licence (and its note) with any recommendation.",
    "Method: " + SITE + "/method-protobuf.html; results: " + SITE + "/results-protobuf.html.",
]


class ToolError(Exception):
    """A problem with the arguments (server.py turns it into its own ToolError)."""


def protobuf_data(path=None):
    if "data" not in _P or path:
        _P["data"] = pq.load(path)
    return _P["data"]


def _boards(P):
    return [b["name"] for b in P["boards"]]


def host_out(h):
    if not h:
        return None
    return {"summary": h["summary"]["text"],
            "sets": {k: {"cases": v["cases"], "verdicts": v["cell"]["text"], "refused": v["refused"],
                         "accepted": v["accepted"]} for k, v in h["sets"].items()},
            "differences": [{"set": x["set"], "case": x["case"], "message": x["msg"], "result": x["result"],
                             "documentation": x["documentation"], "verdict": x["verdict"]["text"]} for x in h["differs"]],
            "read_check_on_the_host": h["read"]["text"], "encoding": h["wire"], "sanitizers": h["sanitizers"], "fuzzing": h["fuzz"]["text"],
            "record": pq.REPO + h["record"]}


def tool_defs():
    P = protobuf_data()[0]
    boards = _boards(P)
    board = {"type": "string",
             "description": ("The board whose rows are shown. " +
                             ("Boards: " + "; ".join(f"{b['name']} ({b['core']}, {b['mhz']} MHz)" for b in P["boards"])
                              + f". Default: {boards[0]}." if boards else "No board yet: the series has no records."))}
    if boards:
        board["enum"] = boards
    return [
        {
            "name": "list_protobuf_configurations",
            "title": "List the Protocol Buffers configurations",
            "description": "The tested Protocol Buffers encoders and decoders without a heap (one configuration per "
                           "library), with language, licence, version and the messages each claims, and the boards. "
                           "No results and no ranking; use compare_protobuf for those.",
            "inputSchema": {"type": "object", "additionalProperties": False},
        },
        {
            "name": "compare_protobuf",
            "title": "Compare Protocol Buffers encoders and decoders",
            "description": "The table of verified-libs.org/compare-protobuf.html: on one board and one message, every "
                           "configuration that claims the message with its licence, flash and static RAM, the stack of "
                           "encode and decode, the cycles of encode and of decode-then-read (cache on or off), the "
                           "checks on the board, the host tests and fuzzing, and the link to the record (with its own date and tools where it is a dated placed record); our reference beside them. Optional "
                           "weights give a score range, as the page; without them there is no ranking.",
            "inputSchema": {
                "type": "object", "additionalProperties": False,
                "properties": {
                    "board": board,
                    "message": {"type": "string", "enum": [m["id"] for m in P["msgs"]], "default": P["msgs"][0]["id"],
                                "description": "; ".join(f"{m['id']}: {m['name']}" for m in P["msgs"])},
                    "cache": {"type": "string", "enum": ["on", "off"], "default": "on"},
                    "language": {"type": "string", "enum": ["any"] + pq.LANGS, "default": "any"},
                    "weights": {"type": "object", "additionalProperties": False,
                                "properties": {w: {"type": "integer", "minimum": 0, "maximum": 10}
                                               for w in pq.weight_ids()},
                                "description": "How much each value matters to the user, 0 (ignore) to 10: flash, ram "
                                               "(static RAM), stack (encode and decode of the message), encode, decode "
                                               "(their cycles for the message and cache). With a weight above 0 each "
                                               "row gets a score range (as the page) and the rows are ordered by its "
                                               "highest end; leave out for no ranking. The checks and the licence are "
                                               "in no score."},
                },
            },
        },
    ]


def tool_list_protobuf(args, check_args):
    check_args(args, [])
    P, prov = protobuf_data()
    claims = {}
    for b in P["boards"]:
        for a, row in b["rows"].items():
            claims.setdefault(a, row["supported"])
    return {
        "published": bool(P["boards"]),
        "what": "Protocol Buffers encoders and decoders without a heap, one configuration per library, the libraries "
                "by name; this is not a ranking.",
        "configurations": [{"adapter": c["adapter"], "name": c["name"], "language": c["lang"],
                            "licence": c["licence"], "licence_note": c["licence_note"] or None,
                            "repository": c["url"], "commit": c["commit"],
                            "method_notes": [{"text": n["text"], "where": n["where"]} for n in c.get("method_notes") or []],
                            "declared_use": pq.declared_use(c),
                            "messages_claimed": claims.get(c["adapter"], []), "note": c["note"] or None,
                            "host_tests": (c.get("host") or {}).get("summary", {}).get("text")}
                           for c in P["configs"]],
        "messages": P["msgs"],
        "boards": [{"name": b["name"], "core": b["core"], "clock_mhz": b["mhz"]} for b in P["boards"]],
        "not_measured_yet": P.get("not_measured", []),
        "notes": NOTES,
        "data": prov,
    }


def tool_compare_protobuf(args, check_args, choice):
    P, prov = protobuf_data()
    check_args(args, ["board", "message", "cache", "language", "weights"])
    if not P["boards"]:
        return {"published": False, "what": "The series has no records yet.", "rows": [], "notes": NOTES, "data": prov}
    st = pq.default_state(P)
    st["board"] = choice(args, "board", _boards(P), _boards(P)[0])
    st["msg"] = choice(args, "message", [m["id"] for m in P["msgs"]], P["msgs"][0]["id"])
    st["cache"] = choice(args, "cache", ["on", "off"], "on")
    lg = choice(args, "language", ["any"] + pq.LANGS, "any")
    st["lang"] = "" if lg == "any" else lg
    w = args.get("weights", {})
    if not isinstance(w, dict):
        raise ToolError("'weights' must be an object, e.g. {\"flash\": 5, \"decode\": 5}.")
    check_args(w, pq.weight_ids())
    for k, v in w.items():
        if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 10:
            raise ToolError(f"Weight '{k}' must be a whole number from 0 to 10. Got {v!r}.")
        st["w"][k] = v
    view = pq.page_view(P, st)
    rs, nots = pq.rows(P, st)
    b = pq.board(P, st)
    out = []
    for c, row, score, ov in rs:
        cy = row["cycles"].get(st["cache"], {}).get(st["msg"], {})
        o = {"configuration": c["name"], "language": c["lang"], "licence": c["licence"],
             "licence_note": c["licence_note"] or None, "flash_bytes": row["sizes"]["flash"],
             "flash_by_part": row["sizes"]["flash_by_owner"], "static_ram_bytes": row["sizes"]["ram_static"],
             "stack_bytes": row["stack"].get(st["msg"]),
             "encode_cycles": cy.get("encode", {}).get("text"), "decode_then_read_cycles": cy.get("decode", {}).get("text"),
             "encode_cycles_range": cy.get("encode", {}).get("range"),
             "decode_then_read_cycles_range": cy.get("decode", {}).get("range"),
             "encoded_bytes": row["enc_len"].get(st["msg"]),
             "checks": {"host_cases": row["checks"]["host"], "guard_words": row["checks"]["guards"]["text"],
                        "read_check": row["checks"]["read"]["text"]},
             "record": pq.REPO + row["record"], "record_dated": row.get("dated"), "note": c["note"] or None,
             "host_tests": host_out(c.get("host")), "declared_use": pq.declared_use(c)}
        if score:
            o["score"] = pq.score_text(score)
            if ov:
                o["overlaps_above"] = True
        out.append(o)
    ref = (b.get("reference") or {}).get(st["cache"], {}).get(st["msg"], {})
    return {
        "page": SITE + "/compare-protobuf.html" + view["written"],
        "board": {"name": b["name"], "core": b["core"], "clock_mhz": b["mhz"]},
        "message": pq.msg_name(P, st["msg"]), "cache": st["cache"],
        "order": view["count"],
        "rows": out,
        "our_reference": {"name": P["ref_name"], "stack_bytes": (b.get("reference_stack") or {}).get(st["msg"]),
                          "encode_cycles": ref.get("encode", {}).get("text"),
                          "decode_then_read_cycles": ref.get("decode", {}).get("text")},
        "controls": {c["name"]: b["controls"][c["adapter"]]["text"] for c in P["controls"] if c["adapter"] in b["controls"]},
        "not_claimed_by": nots,
        "source": view["src"],
        "notes": NOTES,
        "data": prov,
    }
