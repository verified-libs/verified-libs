#!/usr/bin/env python3
"""The MCP server's tools for the software-timers kind: list_timer_configurations and compare_timers, over
site/data/timers.json (site/timers_data.py), with timersquery.py, the port of the comparison page's own script
(site/compare-timers.js, tested against it). server.py registers them; the other tools do not change.

What a row says is in the class the library's own documentation gives it: within its documentation (passed, or a
finding), outside it (only what was observed, never failing), ours, our control (must be caught). There is no
score and no ranking. The time is virtual: nothing says how accurate a timer is.
Python 3.9 or newer, standard library only.
"""
import timersquery as tq

SITE = tq.SITE
_T = {}
CLASS_ARG = {"any": "", "within": "within", "outside": "outside", "ours": "ours"}
NOTES = [
    "No score and no ranking: the rows are in the order of the configuration list; do not present one.",
    "Each cell is in the class the library's own documentation gives it (kinds/timers/claims.tsv): 'within' its "
    "documentation (passed, or a finding), 'outside' it (the library documents nothing about this use: only what was "
    "observed is given; never call it failing), 'ours' (our reference with interrupts off), 'control' (a broken build "
    "of ours that must be caught), 'na' (the scenario does not apply: the expiry runs in the main loop).",
    "S1: the timer interrupt runs the expiry while the main context starts or stops an alarm; S2: the interrupt starts "
    "or stops an alarm itself. An interrupt at every cycle of main's call, the cache off and on.",
    "The time is virtual: the test's own count, no board timer, so nothing here says how accurate a timer is.",
    "The longest wait of an interrupt is for these calls only, where the configuration takes interrupts off; it is not "
    "a bound for every use. On the Raspberry Pi Pico 2 the sweep is at 1 pending alarm only.",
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
                           "where the configuration takes interrupts off, the coverage, and the link to the record. No "
                           "score and no ranking.",
            "inputSchema": {
                "type": "object", "additionalProperties": False,
                "properties": {
                    "board": board,
                    "configuration": {"type": "string",
                                      "description": "With board 'every': the configuration, by its adapter name or its "
                                                     "name (" + ", ".join(c["name"] for c in T["configs"]) + ")."},
                    "language": {"type": "string", "enum": ["any"] + tq.LANGS, "default": "any"},
                    "class": {"type": "string", "enum": list(CLASS_ARG), "default": "any",
                              "description": "Keep the rows with a scenario in this class: 'within' or 'outside' the "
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
                "an interrupt at every cycle of a start or a stop. In the order of the configuration list; this is not "
                "a ranking.",
        "configurations": [{"adapter": c["adapter"], "name": c["name"], "language": tq.lang(c),
                            "ours_not_a_library": c["ours"], "takes_interrupts_off_as_built": c["masks"]}
                           for c in T["configs"]],
        "boards": [{"name": b["name"], "board": b["desc"], "clock_mhz": b["mhz"],
                    "sweep": tq.sweep(b), "preview_only": b["preview"]} for b in T["boards"]],
        "documented": T["claims"],
        "notes": NOTES,
        "data": prov,
    }


def _config(T, v):
    for c in T["configs"]:
        if v in (c["adapter"], c["name"]):
            return c
    raise ToolError(f"'configuration' must be one of: {', '.join(c['adapter'] for c in T['configs'])}. Got {v!r}.")


def tool_compare_timers(args, check_args, choice):
    T, prov = timers_data()
    check_args(args, ["board", "configuration", "language", "class"])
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
    view = tq.page_view(T, st)
    out_rows = []
    for first, c, bd, cell in tq.rows(T, st):
        o = {"board": bd["name"] if bd else None, "configuration": c["name"], "language": tq.lang(c),
             "ours_not_a_library": c["ours"]}
        if cell:
            for scen in ("S1", "S2"):
                o[scen] = {"class": cell[scen]["class"], "as_on_the_page": cell[scen]["text"]}
            o["longest_wait_of_an_interrupt_cycles_off_on"] = cell["wait"]
            o["instructions_reached_by_an_interrupt"] = cell["coverage"]
            o["record"] = tq.REPO + cell["record"] if cell.get("record") else None
        else:
            o["no_record"] = True
        out_rows.append(o)
    return {"published": True, "header": view["header"], "rows": out_rows, "count": view["count"], "note": view["note"],
            "source": view["src"], "same_view_on_the_site": tq.view_url(st), "notes": NOTES, "data": prov}
