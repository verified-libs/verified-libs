#!/usr/bin/env python3
"""A port of the Protocol Buffers comparison page's script (site/compare-protobuf.js) for the MCP server: the same
state from an address, the same rows in the same order with the same cell texts, the same score and marks, count, note
and source lines, over site/data/protobuf.json (site/protobuf_data.py). Tested against the script itself
(tests/test_parity_protobuf.py, under gjs). Python 3.9 or newer, standard library only.
"""
import hashlib
import json
import os
import urllib.parse
from decimal import ROUND_HALF_UP, Decimal

import vlquery as q


def tools_text(t):
    """The tools tag as the page shows it: "tools v1.0" for tools-v1.0 (compare-protobuf.js toolsText)."""
    return "tools " + t[len("tools-"):] if t.startswith("tools-") else t

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://verified-libs.org"
REPO = "https://github.com/verified-libs/verified-libs/blob/main/"
KEYS = ["board", "msg", "cache", "lang"]
LANGS = ["C", "C++", "Rust"]
WEIGHTS = [("flash", "Flash bytes", ["flash"]), ("ram", "Static RAM bytes", ["ram"]),
           ("stack", "Stack bytes (encode and decode)", ["stack_encode", "stack_decode"]),
           ("encode", "Cycles, encode", ["encode"]), ("decode", "Cycles, decode then read", ["decode"])]
HEAD = ["Licence", "Flash (bytes)", "Static RAM (bytes)", "Stack, encode / decode (bytes)", "Encode (cycles)",
        "Decode, then read (cycles)", "Checks", ""]


def default_path():
    return os.path.join(ROOT, "site", "data", "protobuf.json")


def load(path=None):
    """(data, provenance) of protobuf.json"""
    path = path or default_path()
    with open(path, "rb") as fh:
        raw = fh.read()
    return json.loads(raw), {"file": os.path.relpath(path, ROOT) if path.startswith(ROOT) else path,
                             "sha256": hashlib.sha256(raw).hexdigest()}


def weight_ids():
    return [w for w, _, _ in WEIGHTS]


def parse(fragment):
    h = {}
    for kv in fragment.lstrip("#").split("&"):
        p = kv.split("=")
        if p[0]:
            h[p[0]] = urllib.parse.unquote(p[1] if len(p) > 1 else "")
    return h


def default_state(D):
    return state(D, "")


def state(D, fragment):
    h, s = parse(fragment), {}
    names = [b["name"] for b in D["boards"]]
    s["board"] = h["board"] if h.get("board") in names else (names[0] if names else "")
    s["msg"] = h["msg"] if h.get("msg") in [m["id"] for m in D["msgs"]] else D["msgs"][0]["id"]
    s["cache"] = "off" if h.get("cache") == "off" else "on"
    s["lang"] = h["lang"] if h.get("lang") in LANGS else ""
    s["w"] = {w: 0 for w in weight_ids()}
    if "w" in h and len(h["w"].split(",")) <= len(WEIGHTS):
        for i, x in enumerate(h["w"].split(",")):
            v = js_parse_int(x)
            s["w"][WEIGHTS[i][0]] = max(0, min(10, v))
    return s


def js_parse_int(x):
    """parseInt(x, 10) || 0: leading spaces, a sign, the digits up to the first other character"""
    t = x.lstrip(" \t\n\r\v\f")
    sign = -1 if t[:1] == "-" else 1
    t = t[1:] if t[:1] in "+-" else t
    d = ""
    for ch in t:
        if not ch.isdigit() or not ch.isascii():
            break
        d += ch
    return sign * int(d) if d else 0


def weighted(s):
    return any(s["w"][w] > 0 for w in weight_ids())


def quote(v):
    return urllib.parse.quote(v, safe="-_.!~*'()")   # encodeURIComponent


def frag(s):
    return "#" + "&".join(f"{k}={quote(s[k])}" for k in KEYS) + (
        "&w=" + ",".join(str(s["w"][w]) for w in weight_ids()) if weighted(s) else "")


def board(D, s):
    return next((b for b in D["boards"] if b["name"] == s["board"]), None)


def msg_name(D, mid):
    return next(m["name"] for m in D["msgs"] if m["id"] == mid)


def values_of(row, s):
    c = (row.get("cycles") or {}).get(s["cache"], {}).get(s["msg"], {})
    st = (row.get("stack") or {}).get(s["msg"], {})
    z = row.get("sizes")
    return {"flash": [z["flash"]] * 2 if z else None, "ram": [z["ram_static"]] * 2 if z else None,
            "stack_encode": [st["encode"]] * 2 if "encode" in st else None,
            "stack_decode": [st["decode"]] * 2 if "decode" in st else None,
            "encode": c["encode"]["range"] if "encode" in c else None,
            "decode": c["decode"]["range"] if "decode" in c else None}


def score(xs, s):
    wsum = sum(s["w"][w] for w in weight_ids())
    best = {}
    for x in xs:
        x["v"] = values_of(x["row"], s)
    for _, _, parts in WEIGHTS:
        for p in parts:
            for x in xs:
                v = x["v"][p]
                if v and v[0] > 0 and (p not in best or v[0] < best[p]):
                    best[p] = v[0]
    for x in xs:
        lo = hi = 0.0
        for w, _, parts in WEIGHTS:
            if not s["w"][w]:
                continue
            glo = ghi = 0.0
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
            lo += s["w"][w] * glo / n
            hi += s["w"][w] * ghi / n
        x["score"] = [100 * lo / wsum, 100 * hi / wsum]


def overlap(a, b):
    return bool(a) and bool(b) and a[0] <= b[1] and b[0] <= a[1]


def dec1(n):
    """Number.prototype.toFixed(1): the exact value, halves rounded up (vlquery.to_fixed)"""
    return str(Decimal(n).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def score_text(r):
    a, b = dec1(r[0]), dec1(r[1])
    return a if a == b else f"{a}–{b}"


def cyc(row, s, op):
    c = (row.get("cycles") or {}).get(s["cache"], {}).get(s["msg"])
    return c[op]["text"] if c and op in c else "–"


def stack_text(st):
    return f"{st['encode']} / {st['decode']}" if st else "–"


def rows(D, s):
    """[(config or None for our reference, row, score or None, overlaps above)], and the names not claiming the
    message"""
    b, xs, nots = board(D, s), [], []
    if b:
        for i, c in enumerate(D["configs"]):
            row = b["rows"].get(c["adapter"])
            if not row or (s["lang"] and c["lang"] != s["lang"]):
                continue
            if s["msg"] not in row["supported"]:
                nots.append(c["name"])
                continue
            xs.append({"c": c, "i": i, "row": row})
    if weighted(s):
        score(xs, s)
        xs.sort(key=lambda x: (-x["score"][1], x["i"]))
    out = [(x["c"], x["row"], x.get("score"), j > 0 and weighted(s) and overlap(xs[j - 1]["score"], x["score"]))
           for j, x in enumerate(xs)]
    return out, nots


def more_lines(c):
    """a row's "more" (compare-protobuf.js): what it documents of each point, the library's own words in quotation
    marks and ours as they are, each with where; then the method notes"""
    out, seen = [], {}
    for p in c.get("claims") or []:
        lb = p["name"] + " (" + p["class"] + ")"
        n = p.get("note")
        if p.get("quote"):
            out.append(q.said([(lb, p["where"], p["quote"].replace("`", ""))], seen) + ("; ours: " + n["text"] if n else ""))
        else:
            out.append(lb + (": " + n["text"] + (" (" + n["where"] + ")" if n["where"] and n["where"] not in n["text"] else "")
                             if n else ""))
    return out + [n["text"] + ("" if n["where"] in n["text"] else " (" + n["where"] + ")") for n in c.get("method_notes") or []]


def declared_use(c):
    """what the configuration's use file declares: each point of the host tests (its class, the library's own words
    (quote) and where, or our note), its read check's class, the boards it declares"""
    cl = {}
    for p in c.get("claims") or []:
        e = {k: p[k] for k in ("name", "class", "quote", "where") if p.get(k)}
        if p.get("note"):
            e["note"] = {"text": p["note"]["text"], "where": p["note"]["where"]}
        cl[p["point"]] = e
    return {"claims": cl, "read_class": c.get("read_class"), "boards": c.get("boards") or []}


def page_view(D, s):
    """what the page shows for state s: address, header, rows (each cell's text), count, note, note_more, src"""
    b = board(D, s)
    sc = weighted(s)
    header = ["Configuration"] + (["Score (your weights)"] if sc else []) + HEAD
    rs, nots = rows(D, s)
    body = []
    for c, row, score_, ov in rs:
        more = more_lines(c)
        name = c["name"] + (c["note"] or "") + (tools_text(c["tools"]) if c.get("tools") else "") + \
            ("more" + "".join(more) if more else "")   # its "more" (compare-protobuf.js)
        lic = c["licence"] + (c["licence_note"] or "")
        g, r = row["checks"]["guards"], row["checks"]["read"]
        cells = [name] + ([score_text(score_) + ("overlaps above" if ov else "")] if sc else []) + [
            lic, str(row["sizes"]["flash"]), str(row["sizes"]["ram_static"]), stack_text(row["stack"].get(s["msg"])),
            cyc(row, s, "encode"), cyc(row, s, "decode"), "guard words: " + g["text"] + "read check: " + r["text"] +
            ("host tests: " + c["host"]["summary"]["text"] if c.get("host") else ""),
            ("record" + (" (" + q.dated_text(row["dated"]) + ")" if row.get("dated") else "")) if row.get("record") else ""]
        body.append(cells)
    if b:
        r = (b.get("reference") or {}).get(s["cache"], {}).get(s["msg"], {})
        body.append([D["ref_name"] + ", timed in the same images"] + (["–"] if sc else []) + [
            "MIT", "–", "–", stack_text((b.get("reference_stack") or {}).get(s["msg"])),
            r["encode"]["text"] if "encode" in r else "–", r["decode"]["text"] if "decode" in r else "–", "–", ""])
    n = len(rs)
    return {
        "written": frag(s), "header": header, "rows": body,
        "count": (f"{n} row{'' if n == 1 else 's'} and our reference, " + (
            "ordered by the score of your weights, its highest end first; a score marked “overlaps above” is not "
            "told apart from the row above by this series" if sc else
            "the libraries by name; this is not a ranking") + ".") if b else
        "The series has no records yet.",
        "note": (f"{b['name']}, {b['core']}, at {b['mhz']} MHz; {msg_name(D, s['msg'])}, the cache {s['cache']}."
                 if b else ""),
        "note_more": f"Not claimed by {', '.join(nots)}: not compared on this message." if nots else "",
        "src": (f"Rows from the records under records/protobuf (commit {', '.join(b['commits'])}"
                + (f", measure {b['measure']}" if b.get("measure") else "") + ", toolchain image "
                f"{b['toolchain_image']}).") if b else "",
    }
