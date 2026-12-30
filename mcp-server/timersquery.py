#!/usr/bin/env python3
"""A port of the software-timers comparison page's script (site/compare-timers.js) to Python, for the MCP
server's timer tools (timerstools.py), tested against the script itself (tests/test_parity_timers.py): for a
state (board, configuration, language, class; the view, operation, cache and pending alarms of the one-context
series; the weights) the same header, rows in the same order with the same text in every cell (the score and its
marks included), count, note, source line and address.
Python 3.9 or newer, standard library only.
"""
import hashlib
import json
import os
import re
from urllib.parse import quote, unquote

import vlquery as q

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "https://github.com/verified-libs/verified-libs/blob/main/"
SITE = "https://verified-libs.org"
ALL = "*"
KEYS = ["board", "config", "lang", "class"]
COST_KEYS = ["view", "op", "cache", "n"]
# the page's weights (compare-timers.js WEIGHTS): (id, label, parts); a group's parts are its operations
WEIGHTS = [("flash", "Flash bytes", ["flash"]), ("ram", "RAM bytes at the pending alarms chosen", ["ram"]),
           ("start", "Cycles, start", ["start_first", "start_middle", "start_last"]),
           ("stop", "Cycles, stop", ["stop_first", "stop_middle", "stop_last"]),
           ("expiry", "Cycles, expiry and poll", ["expire_nothing_due", "expire_one_due", "poll_nothing_due", "poll_one_due"])]
BASE = "adapter_ref"
NO_SCORE = "Your weights score the view of bytes and cycles per call on one board; this view has no score."
RANGE_NOTE = ("Cycles per call: the range of the means over the eight placements, first pass; two rows differ "
              "only where their ranges do not overlap.")
S_HEAD = ["Timer interrupt runs the expiry", "Interrupt starts or stops an alarm"]   # the data's S1 and S2
GROUP_HEAD = ["Start (cycles)", "Stop (cycles)", "Expiry and poll (cycles)"]   # N and the cache are in the note
# the sweep's two record-level columns carry a title (compare-timers.js TITLE): over the whole run, a scenario not
# shown included; the page's column name in full is that title
RUN = ": over all trials of the series' run on that board, the trials of a scenario not shown included"
HEAD = (["Flash (bytes)", "RAM, static (bytes)", "RAM per alarm (bytes)",
         "Longest wait of an interrupt, cache off / on (cycles)" + RUN, "Instructions reached by an interrupt" + RUN]
        + S_HEAD + [""])
LANGS = ["C", "Rust"]
CLASSES = {"within": "within its documentation", "ours": "ours and our controls"}
POINT = {"stop": "stop's answer"}


def more_lines(c):
    """a configuration's "more", as compare-timers.js moreLines: what its documentation says of use from interrupts,
    of each point of the contract and of each scenario (the library's own words in quotation marks, with where; ours
    as they are), its notes"""
    u, out, seen = c.get("use") or {}, [], set()

    def reading(label, v):
        if not v:
            return
        lb = label + (f" ({v['class']})" if v.get("class") else "")
        if v.get("note"):
            out.append(lb + ": " + v["note"]["text"] + (f" ({v['note']['where']})" if v["note"].get("where") not in (None, "", "-") else ""))
        elif v.get("quote"):
            out.append(q.said([(lb, v.get("where"), v["quote"])], seen))
        else:
            out.append(lb)
    if not c.get("ours"):
        out.append(q.said([("use from interrupts", u["interrupts"]["where"], u["interrupts"]["quote"])], seen)
                   if u.get("interrupts") else "no use from interrupts documented")
    if u.get("concurrent_contexts"):
        v = u["concurrent_contexts"]
        out.append(q.said([("concurrent use", v["where"], v["quote"])], seen))
    for k, v in (u.get("contract") or {}).items():
        reading(POINT.get(k, k), v)
    for k, v in (u.get("scenarios") or {}).items():
        reading(k, v)
    out += [n["text"] + ("" if n["where"] in n["text"] else " (" + n["where"] + ")") for n in c.get("notes") or []]
    return out


def first_cell(first, c, named):
    """the first cell: the name, and with a configuration's row its "more" (compare-timers.js nameCell)"""
    more = more_lines(c) if named else []
    return [first] + ([c["version"]] if named and c.get("version") else []) + (["more"] + more if more else [])


OURS = ["Our reference, not a library", "Our controls, which must be caught"]


def group_of(c, cost):
    """0 a library, 1 our reference, 2 a control of ours (compare-timers.js groupOf)"""
    return 0 if not c.get("ours") else 2 if c["name"].endswith("(our control)") and not (cost and c["adapter"] == BASE) else 1


def default_data_path():
    return os.path.join(os.path.dirname(HERE), "site", "data", "timers.json")


def load(path=None):
    """(data, provenance) of site/data/timers.json"""
    path = path or default_data_path()
    with open(path, "rb") as fh:
        raw = fh.read()
    return json.loads(raw), {"file": "site/data/timers.json", "sha256": hashlib.sha256(raw).hexdigest()}


def lang(c):
    return "Rust" if re.search(r"\(Rust\)$", c["name"]) else "C"


def default_state(T):
    return {"board": T["boards"][0]["name"] if T["boards"] else "",
            "config": T["configs"][0]["adapter"] if T["configs"] else "", "lang": "", "class": "",
            "view": "", "op": T["ops"][0]["op"] if T.get("ops") else "", "cache": "on",
            "n": str(T["ns"][0]) if T.get("ns") else "", "w": {m: 0 for m in weight_ids(T)}}


def weights(T=None):
    """[(id, label)] of the page's weights"""
    return [(m, lab) for m, lab, _ in WEIGHTS]


def weight_ids(T=None):
    return [m for m, _, _ in WEIGHTS]


def weighted(st):
    return any(v > 0 for v in (st.get("w") or {}).values())


def scored(st):
    """the score is in the one-context view of one board"""
    return st.get("view") == "cost" and st["board"] != ALL and weighted(st)


def parse(fragment):
    h = {}
    for kv in (fragment or "").lstrip("#").split("&"):
        p = kv.split("=")
        if p[0]:
            h[p[0]] = unquote(p[1] if len(p) > 1 else "")
    return h


def state_of(T, fragment):
    """the state the page takes from an address fragment"""
    h, d = parse(fragment), default_state(T)
    ops = [o["op"] for o in T.get("ops") or []]
    ids = weight_ids(T)
    w = {m: 0 for m in ids}
    if "w" in h and len(h["w"].split(",")) <= len(ids):   # more values: another set of weights, not a guess
        for i, x in enumerate(h["w"].split(",")):
            w[ids[i]] = max(0, min(10, q._parse_int(x)))
    return {"board": h["board"] if "board" in h else d["board"], "config": h["config"] if "config" in h else d["config"],
            "lang": h.get("lang") or "", "class": h.get("class") or "",
            "view": h["view"] if h.get("view") in ("cost", "op") else "",
            "op": h["op"] if h.get("op") in ops else d["op"], "cache": "off" if h.get("cache") == "off" else "on",
            "n": h["n"] if h.get("n") in [str(n) for n in T.get("ns") or []] else d["n"], "w": w}


def _enc(v):
    # encodeURIComponent
    return quote(v, safe="-_.!~*'()")


def frag(st):
    """the address fragment the page writes: the one-context keys only in that view, the weights only when one is
    above 0 (in the order of weights())"""
    return ("#" + "&".join(k + "=" + _enc(st[k]) for k in KEYS + (COST_KEYS if st.get("view") else []))
            + ("&w=" + ",".join(str(v) for v in st["w"].values()) if weighted(st) else ""))


def keep(st, c, cell):
    if st["lang"] and lang(c) != st["lang"]:
        return False
    if not st["class"]:
        return True
    if not cell:
        return False
    ks = [cell["S1"]["class"], cell["S2"]["class"]]
    return ("ours" in ks or "control" in ks) if st["class"] == "ours" else st["class"] in ks


def sweep(bd):
    """a board's sweep, as the page's line above the table says it"""
    return bd["sweep"] + "." + (" " + bd["sweep_more"] if bd["sweep_more"] else "")


def swept(cell, always=False):
    """what a row's sweep was, where it is not the whole one, after its name (compare-timers.js swept)"""
    return f" ({cell['sweep']})" if cell and cell["sweep"] and (always or cell["marked"]) else ""


def bytes_of(T, board, adapter):
    """the bytes of a configuration on a board (the one-context series), None where there are none"""
    z = (T.get("sizes") or {}).get(board)
    return z["rows"].get(adapter) if z else None


def bytes_src(T, shown):
    z = [x for x in ((T.get("sizes") or {}).get(b) for b in shown) if x]
    if not z:
        return " Bytes: not measured yet."
    return (" Bytes: preview, from the host build of the per-call images, before their records exist."
            if any(x["preview"] for x in z) else " Bytes from each configuration's size record (the series of cycles per call).")


def op_name(T, op):
    return next((o["name"] for o in T.get("ops") or [] if o["op"] == op), op)


def cyc(T, board, adapter, st):
    """the cycles of the view's operation and cache, [N = 1, 10, 100]; or "not timed", "not its operation"; or
    None where there are none"""
    cb = (T.get("cycles") or {}).get(board)
    if not cb:
        return None
    if adapter == "adapter_ref":
        six = cb["reference"].get(st["op"])
    else:
        six = cb["rows"][adapter]["ops"].get(st["op"]) if adapter in cb["rows"] else None
    if not six:
        return "not timed" if adapter in cb["not_timed"] else "not its operation" if adapter in cb["rows"] else None
    return six[:3] if st["cache"] == "on" else six[3:6]


def in_cost(T, board, adapter):
    cb = (T.get("cycles") or {}).get(board)
    return bool(bytes_of(T, board, adapter) or (cb and (adapter in cb["rows"] or adapter in cb["not_timed"])))


def values_of(T, board, adapter, st):
    """a row's value of each part of a weight as [lower end, upper end], None where it has none: flash and RAM exact
    (RAM at the view's N: static + N x per alarm, with our adapter's own storage per alarm), the cycles of an
    operation at the view's N and cache (compare-timers.js valuesOf)"""
    z = bytes_of(T, board, adapter)
    cb = (T.get("cycles") or {}).get(board)
    r = cb["rows"].get(adapter) if cb else None
    ns = [str(n) for n in T.get("ns") or []]
    k = (0 if st["cache"] == "on" else len(ns)) + (ns.index(st["n"]) if st["n"] in ns else -1)
    zv = z.get("values") if z else None
    ram = zv["ram_static"] + int(st["n"]) * zv["ram_per_alarm"] if zv else None
    v = {}
    for _, _, parts in WEIGHTS:
        for p in parts:
            if p == "flash":
                v[p] = [zv["flash"], zv["flash"]] if zv else None
            elif p == "ram":
                v[p] = [ram, ram] if zv else None
            else:
                v[p] = r["values"][p][k] if r and r["values"].get(p) else None
    return v


def score(T, st, board, xs):
    """the score as on the other comparison pages, as a range (compare-timers.js score): per part the smallest lower
    end among the rows scored over the row's own ends; a group's value the plain mean over the operations the row
    has; a row with none of a group's operations (or no flash or RAM value) counts 0 for it. x["score"] = [lo, hi]"""
    wsum = sum(st["w"].values())
    best = {}
    for x in xs:
        x["v"] = values_of(T, board, x["c"]["adapter"], st)
    for _, _, parts in WEIGHTS:
        for p in parts:
            for x in xs:
                v = x["v"][p]
                if v and v[0] > 0 and (best.get(p) is None or v[0] < best[p]):
                    best[p] = v[0]
    for x in xs:
        lo = hi = 0
        for m, _, parts in WEIGHTS:
            if not st["w"][m]:
                continue
            glo = ghi = 0
            n = 0
            for p in parts:
                v = x["v"][p]
                if not v or not v[0] > 0:
                    continue
                glo += best[p] / v[1]
                ghi += best[p] / v[0]
                n += 1
            if not n:
                continue
            lo += st["w"][m] * glo / n
            hi += st["w"][m] * ghi / n
        x["score"] = [100 * lo / wsum, 100 * hi / wsum]


def score_text(r):
    a, b = q.to_fixed(r[0], 1), q.to_fixed(r[1], 1)
    return a if a == b else a + "–" + b


def overlap(a, b):
    return bool(a) and bool(b) and a[0] <= b[1] and b[0] <= a[1]


def rows(T, st):
    """[(first cell, configuration, board, cell, score)] as the page shows them, in its order; score: [lo, hi] in
    the scored view (None for the baseline, which stays last), else None"""
    out = []
    cost = bool(st.get("view"))   # either view of the one-context series
    if st["board"] == ALL:
        c = next((x for x in T["configs"] if x["adapter"] == st["config"]), None)
        if c:
            for bd in T["boards"]:
                cell = T["cells"].get(bd["name"], {}).get(c["adapter"])
                if keep(st, c, cell) and not (cost and not in_cost(T, bd["name"], c["adapter"])):
                    out.append((bd["name"] if cost else bd["name"] + swept(cell, True),
                                c, bd, cell, None))
    else:
        bd = next((x for x in T["boards"] if x["name"] == st["board"]), None)
        xs = []
        for i, c in enumerate(T["configs"]):
            cell = T["cells"].get(st["board"], {}).get(c["adapter"])
            if keep(st, c, cell) and not (cost and not in_cost(T, st["board"], c["adapter"])):
                xs.append({"c": c, "i": i, "cell": cell, "score": None})
        if scored(st):   # the baseline apart: no score, never the smallest value, last
            base = [x for x in xs if x["c"]["adapter"] == BASE]
            xs = [x for x in xs if x["c"]["adapter"] != BASE]
            score(T, st, st["board"], xs)
            xs = sorted(xs, key=lambda x: (-x["score"][1], x["i"])) + base
        xs = sorted(xs, key=lambda x: group_of(x["c"], cost))   # stable: the libraries, our reference, our controls
        for x in xs:
            c = x["c"]
            out.append((T["ref_name"] if cost and c["adapter"] == BASE else c["name"] + ("" if cost else swept(x["cell"])), c, bd, x["cell"], x["score"]))
    return out


def _note(T, st):
    """(the line above the table, the rest the page writes into its fold "How to read this page")"""
    cost = bool(st.get("view"))   # either view of the one-context series
    cyc_all = T.get("cycles") or {}
    if st["board"] == ALL:
        c = next((x for x in T["configs"] if x["adapter"] == st["config"]), None)
        if not c:
            return "", ""
        if not cost:
            return c["name"] + " on every board.", ""
        why = []
        for bd in T["boards"]:
            w = cyc_all.get(bd["name"], {"not_timed": {}})["not_timed"].get(c["adapter"])
            if w is not None and w not in why:
                why.append(w)
        return c["name"] + " on every board.", RANGE_NOTE + "".join(" Not timed: " + w + "." for w in why)
    bd = next((x for x in T["boards"] if x["name"] == st["board"]), None)
    cb = cyc_all.get(st["board"])
    if cost:
        return ((cb["desc"] + " at " + str(cb["mhz"]) + " MHz.") if cb else (bd["desc"] + ".") if bd else ""), \
            RANGE_NOTE + ("".join(" Not timed: " + w + "." for w in cb["not_timed"].values()) if cb else "")
    if not bd:
        return "", ""
    return (f"{bd['desc']} at {bd['mhz']} MHz; the sweep at {sweep(bd)}"
            + (" Preview: these rows are from the smoke runs, not the series." if bd["preview"] else "")), ""


def _short(T, st):
    n = _note(T, st)[0]
    if st.get("view") == "cost":   # N and the cache, said once above the table
        n = f"N = {st['n']} pending alarm{'' if st['n'] == '1' else 's'}, the cache {st['cache']}." + (" " + n if n else "")
    return n


def _no_score(st):
    return NO_SCORE if weighted(st) and not scored(st) else ""


def note(T, st):
    """the line above the table (#cmp-note)"""
    n, x = _short(T, st), _no_score(st)
    return n + ((" " if n else "") + x if x else "")


def note_more(T, st):
    """what the page writes into its fold "How to read this page" for the view (#cmp-note-more)"""
    return _note(T, st)[1]


def full_note(T, st):
    """the line and the fold's part together, as the MCP tool gives them"""
    parts = [p for p in (_short(T, st), note_more(T, st), _no_score(st)) if p]
    return " ".join(parts)


def tools_sub(c):
    """The configuration's tools version under its record (compare-timers.js toolsSub)."""
    return [q.tools_text(c["tools"])] if c.get("tools") else []


def cycles_src(T, shown):
    z = [x for x in ((T.get("cycles") or {}).get(b) for b in shown) if x]
    if not z:
        return " Cycles: not measured yet."
    return (" Cycles: preview, from records made before the series' records are committed." if any(x["preview"] for x in z)
            else " Cycles from the records under records/timers (the series of cycles per call): the range over the eight "
                 "placements, first pass" + ("; measure " + ", ".join(x["measure"] for x in z if x.get("measure"))
                                             if any(x.get("measure") for x in z) else "") + ".")


LABEL = {"start_first": "first", "start_middle": "middle", "start_last": "last", "stop_first": "first",
         "stop_middle": "middle", "stop_last": "last", "expire_nothing_due": "tick", "expire_one_due": "one due",
         "poll_nothing_due": "poll nothing", "poll_one_due": "poll one"}


def ram_text(z, n):
    """RAM at N as the page writes it: static + N x per alarm (our adapter's part named) = the total"""
    v = z.get("values") if z else None
    if not v:
        return "–"
    ad = v.get("adapter_per_alarm") or 0
    per = f"({v['ram_per_alarm'] - ad} + {ad})" if ad else str(v["ram_per_alarm"])   # the library's + our adapter's
    return f"{v['ram_static']} + {n} × {per} = {v['ram_static'] + int(n) * v['ram_per_alarm']}"


def group_cell(T, board, adapter, st, parts):
    """a group's cell: each operation the configuration has, "label: range", one a line; else "not timed" or "–"
    """
    cb = (T.get("cycles") or {}).get(board)
    if not cb:
        return ["–"]
    ns = [str(x) for x in T.get("ns") or []]
    k = (0 if st["cache"] == "on" else len(ns)) + (ns.index(st["n"]) if st["n"] in ns else -1)
    ops = cb["reference"] if adapter == BASE else cb["rows"][adapter]["ops"] if adapter in cb["rows"] else None
    out = [LABEL[p] + ": " + ops[p][k] for p in parts if ops and ops.get(p)]
    return out or (["not timed"] if adapter in cb["not_timed"] else ["–"])


def group_values(T, board, adapter, st):
    """{weight id: {label: range text}} of the cycle groups, as the page shows them (None where it shows none)"""
    out = {}
    for m, _, parts in WEIGHTS[2:]:
        cells = group_cell(T, board, adapter, st, parts)
        out[m] = dict(x.split(": ", 1) for x in cells) if ": " in cells[0] else None
    return out


def short_cells(T, board, adapter):
    """the sweep's verdicts in short for the one-context views (compare-timers.js shortCells)"""
    cell = T["cells"].get(board, {}).get(adapter)
    return [q.verdict_pieces("", {"text": cell[k]["short"], "tone": cell[k]["tone"], "badge": cell[k]["short_badge"]}
                             if cell else None) for k in ("S1", "S2")]


def page_view(T, st):
    """what the page shows: {written, header, rows (the cells' texts), count, src, note}"""
    rs = rows(T, st)
    n = len(rs)
    cost = bool(st.get("view"))   # either view of the one-context series
    body = []
    shown = []
    sc_on = scored(st)
    seps = []
    for j, (first, c, b, cell, sc) in enumerate(rs):
        g = group_of(c, cost)
        new = not j or group_of(rs[j - 1][1], cost) != g
        if g and new and st["board"] != ALL:
            seps.append([j, OURS[g - 1]])
        board = b["name"] if st["board"] == ALL else st["board"]
        fc = first_cell(first, c, st["board"] != ALL)
        z = bytes_of(T, board, c["adapter"])
        zc = [[z["flash"] if z else "–"], [z["ram_static"] if z else "–"], [z["ram_per_alarm"] if z else "–"]]
        if st.get("view") == "cost":
            cb = (T.get("cycles") or {}).get(board)
            rec = cb["rows"][c["adapter"]]["record"] if cb and c["adapter"] in cb["rows"] else None
            sct = []
            if sc_on:
                sct = [[score_text(sc) if sc else "–"]
                       + (["overlaps above"] if sc and not new and overlap(rs[j - 1][4], sc) else [])]
            body.append([fc] + sct + [[z["flash"] if z else "–"], [ram_text(z, st["n"])]]
                        + [group_cell(T, board, c["adapter"], st, parts) for _, _, parts in WEIGHTS[2:]]
                        + short_cells(T, board, c["adapter"]) + [(["record"] if rec else []) + tools_sub(c)])
        elif cost:
            y = cyc(T, board, c["adapter"], st)
            cb = (T.get("cycles") or {}).get(board)
            rec = cb["rows"][c["adapter"]]["record"] if cb and c["adapter"] in cb["rows"] else None
            body.append([fc] + zc
                        + [["–" if y is None else y if isinstance(y, str) else y[i]] for i in range(3)]
                        + short_cells(T, board, c["adapter"]) + [(["record"] if rec else []) + tools_sub(c)])
        else:
            body.append([fc] + zc + [[cell["wait"] if cell else "–"], [cell["coverage"] if cell else "–"],
                                          q.verdict_pieces("", cell["S1"] if cell else None),
                                          q.verdict_pieces("", cell["S2"] if cell else None)]
                        + [(["record"] if cell and cell.get("record") else []) + tools_sub(c)])
        if st["board"] == ALL:
            shown.append(board)
    if st["board"] != ALL:
        shown.append(st["board"])
    head = ((["Flash (bytes)", f"RAM at N = {st.get('n')} (bytes)"] + GROUP_HEAD + S_HEAD + [""])
            if st.get("view") == "cost" else
            (["Flash (bytes)", "RAM, static (bytes)", "RAM per alarm (bytes)"]
             + [f"{op_name(T, st['op'])}: N = {k}, cache {st['cache']} (cycles)" for k in T.get("ns") or []] + S_HEAD
             + [""])
            if cost else HEAD)
    order = ""
    if cost and st["board"] != ALL:
        order = ", " + ("ordered by the score of your weights, its highest end first; a score marked “overlaps above” "
                        "is not told apart from the row above by this series" if sc_on else
                        "the libraries by name, then ours; this is not a ranking") + "."
    return {"written": frag(st), "header": ["Board" if st["board"] == ALL else "Configuration"]
            + (["Score (your weights)"] if sc_on else []) + head, "rows": body, "seps": seps,
            "count": (f"{n} row" + ("" if n == 1 else "s") + order) if T["boards"] else "The series has no records yet.",
            "src": (bytes_src(T, shown)[1:] + cycles_src(T, shown)) if cost else
            f"Rows from the records under records/timers-isr ({T['series']})." + bytes_src(T, shown),
            "note": note(T, st), "note_more": note_more(T, st)}


def view_url(st):
    return SITE + "/compare-timers.html" + frag(st)
