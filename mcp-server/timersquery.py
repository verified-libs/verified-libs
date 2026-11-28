#!/usr/bin/env python3
"""A port of the software-timers comparison page's script (site/compare-timers.js) to Python, for the MCP
server's timer tools (timerstools.py), tested against the script itself (tests/test_parity_timers.py): for a
state (board, configuration, language, class) the same header, rows, count, note, source line and address.
Python 3.9 or newer, standard library only.
"""
import hashlib
import json
import os
import re
from urllib.parse import quote, unquote

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "https://github.com/verified-libs/verified-libs/blob/main/"
SITE = "https://verified-libs.org"
ALL = "*"
KEYS = ["board", "config", "lang", "class"]
HEAD = ["S1: the timer interrupt runs the expiry", "S2: the interrupt starts or stops",
        "Longest wait of an interrupt, cache off / on (cycles)", "Instructions reached by an interrupt", ""]
LANGS = ["C", "Rust"]
CLASSES = {"within": "within its documentation", "outside": "outside its documentation",
           "ours": "ours and our controls"}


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
            "config": T["configs"][0]["adapter"] if T["configs"] else "", "lang": "", "class": ""}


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
    return {"board": h["board"] if "board" in h else d["board"], "config": h["config"] if "config" in h else d["config"],
            "lang": h.get("lang") or "", "class": h.get("class") or ""}


def _enc(v):
    # encodeURIComponent
    return quote(v, safe="-_.!~*'()")


def frag(st):
    return "#" + "&".join(k + "=" + _enc(st[k]) for k in KEYS)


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
    n = bd["n_max"]
    return "1, 10 and 100 pending alarms" if n == 100 else "1 pending alarm only" if n == 1 else f"up to {n} pending alarms"


def rows(T, st):
    """[(first cell, configuration, board, cell)] as the page shows them"""
    out = []
    if st["board"] == ALL:
        c = next((x for x in T["configs"] if x["adapter"] == st["config"]), None)
        if c:
            for bd in T["boards"]:
                cell = T["cells"].get(bd["name"], {}).get(c["adapter"])
                if keep(st, c, cell):
                    out.append((bd["name"] + (" (1 pending alarm)" if bd["n_max"] == 1 else ""), c, bd, cell))
    else:
        bd = next((x for x in T["boards"] if x["name"] == st["board"]), None)
        for c in T["configs"]:
            cell = T["cells"].get(st["board"], {}).get(c["adapter"])
            if keep(st, c, cell):
                out.append((c["name"], c, bd, cell))
    return out


def note(T, st):
    if st["board"] == ALL:
        c = next((x for x in T["configs"] if x["adapter"] == st["config"]), None)
        return c["name"] + " on every board." if c else ""
    bd = next((x for x in T["boards"] if x["name"] == st["board"]), None)
    if not bd:
        return ""
    return (f"{bd['desc']} at {bd['mhz']} MHz; the sweep at {sweep(bd)}, the cache off and on."
            + (" Preview: these rows are from the smoke runs, not the series." if bd["preview"] else ""))


def page_view(T, st):
    """what the page shows: {written, header, rows (the cells' texts), count, src, note}"""
    rs = rows(T, st)
    n = len(rs)
    body = []
    for first, _c, _b, cell in rs:
        body.append([[first], [cell["S1"]["text"] if cell else "–"], [cell["S2"]["text"] if cell else "–"],
                     [cell["wait"] if cell else "–"], [cell["coverage"] if cell else "–"],
                     ["record"] if cell and cell.get("record") else []])
    return {"written": frag(st), "header": ["Board" if st["board"] == ALL else "Configuration"] + HEAD, "rows": body,
            "count": (f"{n} row" + ("" if n == 1 else "s")) if T["boards"] else "The series has no records yet.",
            "src": f"Rows from the records under records/timers-isr ({T['series']}).", "note": note(T, st)}


def view_url(st):
    return SITE + "/compare-timers.html" + frag(st)
