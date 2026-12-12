#!/usr/bin/env python3
"""The MCP server's tools for the software-timers kind: list_timer_configurations and compare_timers, over
site/data/timers.json (site/timers_data.py), with timersquery.py, the port of the comparison page's own script
(site/compare-timers.js, tested against it). server.py registers them; the other tools do not change.

What a row says is in the class the library's own documentation gives it: within its documentation (passed, or a
finding), ours, our control (must be caught), a column and a filter, never part of a score; a library is tested only
in the use its documentation covers, so a scenario it does not cover is "not applicable" with the reason. No ranking
of ours: optional weights on the bytes and cycles of the one-context view of one board give a score range, as the
page does; without them the rows are the libraries by name, then ours. The time is virtual:
nothing says how accurate a timer is.
Python 3.9 or newer, standard library only.
"""
import timersquery as tq

SITE = tq.SITE
_T = {}
CLASS_ARG = {"any": "", "within": "within", "ours": "ours"}
NOTES = [
    "No ranking of ours: without weights the rows are the libraries by name, then ours; do not present one. "
    "Only the caller's weights give a score (view 'one_context', one board), as the page does.",
    "Each cell is in the class the library's own documentation gives it (each configuration's use file, its "
    "declared_use): 'within' its documentation (passed, or a finding), 'ours' (our reference with interrupts off), "
    "'control' (a broken build of ours that must be caught), 'na': not applicable, with the reason (a library is "
    "tested only in the use its documentation covers; a library whose expiry runs in the main loop has no S1). "
    "declared_use gives each point and scenario: its class, the library's own sentence (quote) and where, or our "
    "note where it states nothing.",
    "S1: the timer interrupt runs the expiry while the main context starts or stops an alarm; S2: the interrupt starts "
    "or stops an alarm itself. An interrupt at every cycle of main's call, the cache off and on.",
    "The time is virtual: the test's own count, no board timer, so nothing here says how accurate a timer is.",
    "The longest wait of an interrupt is for these calls only, where the configuration takes interrupts off; it is not "
    "a bound for every use. On the Raspberry Pi Pico 2 the sweep is at 1 pending alarm only.",
    "Bytes (the series of the cost per call: one call nothing interrupts, as opposed to the interrupt sweep): what a configuration adds to the board's own images at -O2 against a null image "
    "whose timer calls do nothing. Flash is the library's code and constants with our adapter, port and shim (for the "
    "Rust rows also what they pull in from core and compiler_builtins); static RAM its data less the alarm objects; "
    "RAM per alarm the library's alarm object with any storage per alarm it keeps elsewhere. Kernel stubs are counted "
    "apart, not in flash. 'preview' bytes come from the host build before their records exist.",
    "Cycles per call (the same series; the pages call it the cost per call): one call where nothing interrupts it, the cache on or off: in view "
    "'one_context' at pending_alarms, per group (start: first, middle, last; stop: first, middle, last; expiry: tick, "
    "one due, poll nothing, poll one), each operation the configuration has; in view 'one_operation' one operation at "
    "1, 10 and 100 pending alarms. Each the range of the means over eight code placements, first pass. Two rows "
    "differ only where their ranges do not overlap; never rank them. A timed call includes the library's calls into "
    "the test's time source (it stands where a board's timer driver would be). Our reference with interrupts off is "
    "not timed per call ('not timed', with why in the note).",
    "Method: " + SITE + "/method-timers.html; results: " + SITE + "/results-timers.html.",
]


class ToolError(Exception):
    """A problem with the arguments (server.py turns it into its own ToolError)."""


def timers_data(path=None):
    if "data" not in _T or path:
        _T["data"] = tq.load(path)
    return _T["data"]


def _boards(T):
    return [b["name"] for b in T["boards"]]


def tool_defs():
    T = timers_data()[0]
    boards = _boards(T)
    board = {"type": "string",
             "description": ("The board whose rows are shown, or 'every' for one configuration on every board. "
                             + ("Boards: " + "; ".join(f"{b['name']} ({b['desc']}, {b['mhz']} MHz)" for b in T["boards"])
                                + f". Default: {boards[0]}." if boards else "No board yet: the series has no records."))}
    if boards:
        board["enum"] = boards + ["every"]
    return [
        {
            "name": "list_timer_configurations",
            "title": "List the software timer configurations",
            "description": "The tested configurations of software-timer libraries (many one-shot alarms on one hardware "
                           "timer), our rows (not libraries), the boards with the sweep each ran, and what each library "
                           "documents of each point of the contract with its source. No results and no ranking; use "
                           "compare_timers for those.",
            "inputSchema": {"type": "object", "additionalProperties": False},
        },
        {
            "name": "compare_timers",
            "title": "Compare software timer configurations",
            "description": "The table of verified-libs.org/compare-timers.html: for one board every configuration (or "
                           "for one configuration every board), what the interrupt sweep found or observed in S1 and S2, "
                           "each in its class from the library's own documentation, the longest wait of an interrupt "
                           "where the configuration takes interrupts off, the coverage, the flash and RAM it takes "
                           "on the board (the cost per call), and the link to the record. Optional weights on "
                           "the bytes and cycles of view 'one_context' on one board give a score range, as the page; "
                           "without them there is no ranking.",
            "inputSchema": {
                "type": "object", "additionalProperties": False,
                "properties": {
                    "board": board,
                    "configuration": {"type": "string",
                                      "description": "With board 'every': the configuration, by its adapter name or its "
                                                     "name (" + ", ".join(c["name"] for c in T["configs"]) + ")."},
                    "language": {"type": "string", "enum": ["any"] + tq.LANGS, "default": "any"},
                    "view": {"type": "string", "enum": ["sweep", "one_context", "one_operation"], "default": "sweep",
                             "description": "'sweep': the interrupt sweep (with the bytes); 'one_context' (on the page "
                                            "'bytes and cycles per call'): the values the "
                                            "weights score, at pending_alarms and cache: flash, RAM at N (static + N x "
                                            "per alarm), and the cycles of one call where nothing interrupts it for "
                                            "each operation of start, stop, and expiry and poll; 'one_operation': the "
                                            "bytes and one operation's cycles at 1, 10 and 100 pending alarms."},
                    "operation": {"type": "string", "enum": [o["op"] for o in T.get("ops") or []],
                                  "description": "With view 'one_operation': the operation ("
                                                 + "; ".join(f"{o['op']}: {o['name']}" for o in T.get("ops") or [])
                                                 + "). Default: the first."},
                    "cache": {"type": "string", "enum": ["on", "off"], "default": "on"},
                    "pending_alarms": {"type": "integer", "enum": T.get("ns") or [1],
                                       "default": (T.get("ns") or [1])[0],
                                       "description": "With view 'one_context': the number of pending alarms "
                                                      "whose RAM (static + N x per alarm) and cycles are shown and "
                                                      "scored."},
                    "weights": {"type": "object", "additionalProperties": False,
                                "properties": {m: {"type": "integer", "minimum": 0, "maximum": 10}
                                               for m in tq.weight_ids(T)},
                                "description": "How much each value matters to the user, 0 (ignore) to 10, with view "
                                               "'one_context' on one board: flash: flash bytes; ram: static RAM + "
                                               "pending_alarms x RAM per alarm; start, stop: the cycles of the three "
                                               "start or stop operations; expiry: the expiry and poll operations (a "
                                               "group: the mean of its operations the configuration has, at "
                                               "pending_alarms and cache). With a weight above 0 "
                                               "each row gets a score range (as the page) and the rows are ordered by "
                                               "its highest end; leave out for no ranking. The S1/S2 classes and the "
                                               "kernel stubs counted apart are in no score."},
                    "class": {"type": "string", "enum": list(CLASS_ARG), "default": "any",
                              "description": "Keep the rows with a scenario in this class: 'within' the "
                                             "library's documentation, or 'ours' (our rows and controls). A filter, "
                                             "never a score."},
                },
            },
        },
    ]


def tool_list_timers(args, check_args):
    check_args(args, [])
    T, prov = timers_data()
    return {
        "published": bool(T["boards"]),
        "what": "Configurations of software-timer libraries: many one-shot alarms on one hardware timer, checked with "
                "an interrupt at every cycle of a start or a stop. The libraries by name, then ours; this is not "
                "a ranking.",
        "configurations": [{"adapter": c["adapter"], "name": c["name"], "language": tq.lang(c),
                            "ours_not_a_library": c["ours"], "takes_interrupts_off_as_built": c["masks"],
                            "declared_use": _declared(c), "notes": [{"text": n["text"], "where": n["where"]} for n in c.get("notes") or []]}
                           for c in T["configs"]],
        "boards": [{"name": b["name"], "board": b["desc"], "clock_mhz": b["mhz"],
                    "sweep": tq.sweep(b), "preview_only": b["preview"]} for b in T["boards"]],
        "documented": T["claims"],
        "notes": NOTES,
        "data": prov,
    }


def _declared(c):
    """each reading of the configuration's use file: use from interrupts and concurrent use (quote, where), each point
    of the contract and each scenario (class, the library's quote and where, or our note), the boards it declares"""
    u = c.get("use") or {}
    out = {k: u[k] for k in ("interrupts", "concurrent_contexts", "masks", "not_timed") if u.get(k)}
    out.update(contract=u.get("contract") or {}, scenarios=u.get("scenarios") or {},
               boards=[dict({"id": b["id"]}, **({"not_applicable": b["why"]} if b.get("why") else {})) for b in u.get("boards") or []])
    return out


def _config(T, v):
    for c in T["configs"]:
        if v in (c["adapter"], c["name"]):
            return c
    raise ToolError(f"'configuration' must be one of: {', '.join(c['adapter'] for c in T['configs'])}. Got {v!r}.")


def tool_compare_timers(args, check_args, choice):
    T, prov = timers_data()
    check_args(args, ["board", "configuration", "language", "class", "view", "operation", "cache", "pending_alarms",
                      "weights"])
    st = tq.default_state(T)
    if not T["boards"]:
        return {"published": False, "what": "The series has no records yet.", "rows": [], "notes": NOTES, "data": prov}
    b = choice(args, "board", _boards(T) + ["every"], _boards(T)[0])
    st["board"] = tq.ALL if b == "every" else b
    if "configuration" in args:
        st["config"] = _config(T, args["configuration"])["adapter"]
    elif b == "every":
        raise ToolError("With board 'every' give a 'configuration'.")
    lg = choice(args, "language", ["any"] + tq.LANGS, "any")
    st["lang"] = "" if lg == "any" else lg
    st["class"] = CLASS_ARG[choice(args, "class", list(CLASS_ARG), "any")]
    st["view"] = {"sweep": "", "one_context": "cost", "one_operation": "op"}[
        choice(args, "view", ["sweep", "one_context", "one_operation"], "sweep")]
    ops = [o["op"] for o in T.get("ops") or []]
    if st["view"]:
        st["op"] = choice(args, "operation", ops, ops[0] if ops else "")
        st["cache"] = choice(args, "cache", ["on", "off"], "on")
        ns = T.get("ns") or []
        pa = args.get("pending_alarms", ns[0] if ns else 1)
        if isinstance(pa, bool) or pa not in ns:
            raise ToolError(f"'pending_alarms' must be one of: {', '.join(str(n) for n in ns)}. Got {pa!r}.")
        st["n"] = str(pa)
    w = args.get("weights", {})
    if not isinstance(w, dict):
        raise ToolError("'weights' must be an object, e.g. {\"flash\": 5, \"start\": 5}.")
    check_args(w, tq.weight_ids(T))
    for k, v in w.items():
        if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 10:
            raise ToolError(f"Weight '{k}' must be a whole number from 0 to 10. Got {v!r}.")
        st["w"][k] = v
    view = tq.page_view(T, st)
    out_rows = []
    rs = tq.rows(T, st)
    for j, (first, c, bd, cell, sc) in enumerate(rs):
        o = {"board": bd["name"] if bd else None, "configuration": c["name"], "language": tq.lang(c),
             "ours_not_a_library": c["ours"]}
        o["declared_use"] = _declared(c)
        if cell:
            for scen in ("S1", "S2"):
                o[scen] = {"class": cell[scen]["class"], "as_on_the_page": cell[scen]["text"],
                           "short_as_on_the_page": cell[scen]["short"]}
                if cell[scen]["class"] == "na":
                    o[scen]["not_applicable"] = True
            o["longest_wait_of_an_interrupt_cycles_off_on"] = cell["wait"]
            o["instructions_reached_by_an_interrupt"] = cell["coverage"]
            o["record"] = tq.REPO + cell["record"] if cell.get("record") else None
        else:
            o["no_record"] = True
        board = bd["name"] if bd else st["board"]
        if st["view"] == "cost":
            z = tq.bytes_of(T, board, c["adapter"])
            o["ram_at_pending_alarms"] = {"pending_alarms": int(st["n"]), "as_on_the_page": tq.ram_text(z, st["n"])}
            o["cycles"] = {"pending_alarms": int(st["n"]), "cache": st["cache"],
                           "groups": tq.group_values(T, board, c["adapter"], st),
                           "as_on_the_page": {m: tq.group_cell(T, board, c["adapter"], st, parts)
                                              for m, _, parts in tq.WEIGHTS[2:]}}
        elif st["view"]:
            y = tq.cyc(T, board, c["adapter"], st)
            o["cycles"] = {"operation": st["op"], "cache": st["cache"],
                           "pending_1_10_100": y if isinstance(y, list) else None,
                           "as_on_the_page": "–" if y is None else y if isinstance(y, str) else ", ".join(y)}
        z = tq.bytes_of(T, bd["name"] if bd else st["board"], c["adapter"])
        zb = (T.get("sizes") or {}).get(bd["name"] if bd else st["board"]) or {}
        if z:
            o["bytes"] = {"flash": z["flash"], "ram_static": z["ram_static"], "ram_per_alarm": z["ram_per_alarm"],
                          "kernel_stubs_counted_apart": z["stubs"], "preview": zb.get("preview"),
                          "record": tq.REPO + zb["record"] if zb.get("record") else None}
        if tq.scored(st):
            if sc:
                o["score"] = {"min": round(sc[0], 2), "max": round(sc[1], 2), "as_on_the_page": tq.score_text(sc)}
                o["score_not_told_apart_from_the_row_above"] = bool(j > 0 and tq.overlap(rs[j - 1][4], sc))
            else:
                o["score"] = None
                o["baseline_not_scored"] = True
        out_rows.append(o)
    notes = list(NOTES)
    if tq.scored(st):
        notes.insert(1, "Ordered by the score of the caller's weights (" + ", ".join(
            f"{k} {v}" for k, v in st["w"].items() if v) + f"; cycles at {st['n']} pending, cache {st['cache']}), its "
            "highest end first. The score is a range: per value the smallest lower end among the rows shown divided by "
            "the row's own value; its lowest end uses the row's upper ends, its highest end the lower ends. Flash and "
            "RAM (static + N x per alarm, with our adapter's storage per alarm) are exact. A group (start, stop, "
            "expiry) is the plain mean over the operations the configuration has: one it does not have by design is "
            "left out; a row with none of them (our reference with interrupts off, not timed) counts 0 for the group. "
            "Then the weighted mean over the weights, times 100. 'score_not_told_apart_from_the_row_above' marks a score whose range overlaps the one above, judged on "
            "the score before rounding (the page shows one decimal). The reference without a lock is the baseline: no "
            "score, last. The score does not judge the S1/S2 classes, the kernel stubs counted apart, what a library "
            "documents, language, licence or the API.")
    return {"published": True, "header": view["header"], "rows": out_rows, "count": view["count"], "note": tq.full_note(T, st),
            "source": view["src"], "same_view_on_the_site": tq.view_url(st), "notes": notes, "data": prov}
