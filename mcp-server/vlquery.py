#!/usr/bin/env python3
"""The comparison of site/compare.js as a Python module.

The website's comparison page (compare.html) and the MCP server must give the
same answer to the same question ("the same query for people and
AIs"). This module is therefore a line-by-line port of site/compare.js, not a
second design: the same filters, the same score, the same three groups, the
same order, and the same address of the view. tests/test_parity.py runs
site/compare.js itself and compares every cell of the table with this port.

When site/compare.js changes, this file changes with it, and the parity test
says where they differ.

Standard library only.
"""
import functools
import hashlib
import json
import math
import os
import re
from decimal import ROUND_HALF_UP, Decimal
from urllib.parse import quote, unquote

SITE_URL = "https://verified-libs.org"

# (id, label, as in compare.js)
METRICS = [("push", "1-byte push"), ("pop", "1-byte pop"), ("block", "64-byte block"),
           ("dma", "Zero-copy (DMA) transfer")]
METRIC_IDS = [m for m, _ in METRICS]
PERMISSIVE = re.compile(r"^(MIT|BSD-2-Clause|BSD-3-Clause|Apache-2\.0|CC0-1\.0)$")
FLAGS = ["clean", "permissive", "block", "zc", "genmc", "contract", "nosingle"]
TOPOS = ["SPSC", "MPSC", "SPMC", "MPMC"]
LANGS = ["C", "C++", "Rust"]
# The sort keys the page's columns offer.
SORT_KEYS = ["name", "score", "license", "lang", "push", "pop", "block", "dma", "size", "stress"]
GROUP = {"clean": 0, "untested": 1, "na": 2, "errors": 3, "supported": 4}
GROUP_TEXT = {
    "clean": "0 errors in the stress tests, on every board tested",
    "untested": "Not stress-tested yet",
    "na": "No interrupt use documented: no stress test applies",
    "errors": "Errors in a stress test, on this or another board",
    "supported": "Supported, not tested: no numbers",
}
COLS = [("name", "Library"), ("license", "License"), ("lang", "Lang."), ("push", "1-byte push, cycles"), ("pop", "1-byte pop, cycles"),
        ("block", "64-byte block, cycles/byte"), ("dma", "Zero-copy write / read, cycles"), ("size", "Code / RAM, bytes"),
        ("stress", "ISR stress, this board"), (None, "Two interrupts, this board"), (None, "Two cores, this board"),
        (None, "GenMC (C11)"), (None, "One-core contract, every instruction")]
OWN_TEXT = "⚠ written by the project owner"


def default_data_path():
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site", "data", "libs.json")


def load(path=None):
    """Read libs.json. Returns (data, provenance)."""
    path = path or default_data_path()
    with open(path, "rb") as fh:
        raw = fh.read()
    data = json.loads(raw.decode("utf-8"))
    for key in ("boards", "libs"):
        if not isinstance(data.get(key), list) or not data[key]:
            raise ValueError(f"{path}: no '{key}' list; not the comparison data of site/gen_libdata.py")
    prov = {"file": os.path.basename(path), "sha256": hashlib.sha256(raw).hexdigest()}
    # The tree's provenance: a release tree (the branch model) names its tools version and site commit in RELEASE;
    # a tree exported before it named its commit in EXPORTED_FROM (lab/tools/public-export.py), still read for one
    # version beside the new key (0.17.0: "release"; "exported_from_commit" only where EXPORTED_FROM is).
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(path))))
    rel = os.path.join(root, "RELEASE")
    if os.path.isfile(rel):
        with open(rel) as fh:
            lines = [l.split() for l in fh if l.strip()]
        prov["release"] = {"tools": next((l[1] for l in lines if l[0] == "tools" and len(l) > 1), None),
                           "site": next((l[1] for l in lines if l[0] == "site" and len(l) > 1), None)}
    marker = os.path.join(root, "EXPORTED_FROM")
    if os.path.isfile(marker):
        with open(marker) as fh:
            prov["exported_from_commit"] = fh.read().strip()[:40]
    return data, prov


# --- JavaScript's formatting and ordering, reproduced -------------------------

def js_str(v):
    """String(v) for the values that occur in the data."""
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def to_fixed(n, digits):
    """Number.prototype.toFixed: the exact value, halves rounded up."""
    return str(Decimal(n).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP))


def num(n):
    """Rounded to a whole number, thousands separated by a narrow no-break space (U+202F), as on the page."""
    return f"{math.floor(n + 0.5):,}".replace(",", "\u202f")


def dec1(n):
    return to_fixed(n, 1)


# The order of the printable ASCII characters in the root collation that
# String.prototype.localeCompare uses (CLDR root; checked against the engine in
# tests/test_parity.py). Letters follow, case-insensitive at the first level.
_PUNCT = " _-,;:!?.'\"()[]{}@*/\\&#%`^+<=>|~$0123456789"


def _coll_key(s):
    prim, case = [], []
    for ch in s:
        lo = ch.lower()
        if ch in _PUNCT:
            prim.append((0, _PUNCT.index(ch)))
            case.append(0)
        elif len(lo) == 1 and "a" <= lo <= "z":
            prim.append((1, ord(lo)))
            case.append(0 if ch == lo else 1)   # lower case first
        else:
            prim.append((2, ord(ch)))           # outside ASCII: by code point (none in the data today)
            case.append(0)
    return prim, case


def locale_compare(a, b):
    ka, kb = _coll_key(a), _coll_key(b)
    return (ka > kb) - (ka < kb)


def verdict_pieces(prefix, v):
    """A verdict cell's texts as the comparison pages draw it (compare-timers.js and compare-pools.js verdict()):
    with a colour and a badge (site/verdicts.py) the text before the verdict's words, the words, the rest; else the
    whole text. v: the data's {text, tone, badge}, or None ("–")."""
    text = prefix + (v["text"] if v else "–")
    if not v or v.get("tone") not in ("ok", "note", "bad", "na") or not v.get("badge"):
        return [text]
    i, j = len(prefix) + v["badge"][0], len(prefix) + v["badge"][1]
    return ([text[:i]] if i > 0 else []) + [text[i:j]] + ([text[j:]] if j < len(text) else [])


def _parse_int(x):
    m = re.match(r"\s*([+-]?\d+)", x)
    return int(m.group(1)) if m else 0


# --- State: what the page keeps in the address --------------------------------

def has2(D):
    """Does the data hold benchmark version 2 (one image per configuration) for some board?"""
    return any(b.get("bench2") for b in D["boards"])


def default_state(D):
    return {"series": "2" if has2(D) else "1", "has2": has2(D),
            "boards2": [b["id"] for b in D["boards"] if b.get("bench2")], "board": D["boards"][0]["id"], "w": {m: 0 for m in METRIC_IDS}, "f": {"nosingle": True},
            "lang": "", "topo": "", "cores": "", "sort": "name", "dir": 1}


def weighted(st):
    return any(st["w"][m] > 0 for m in METRIC_IDS)


def state_from_hash(D, fragment):
    """The state the page is in after loading this address fragment (load() and readHash())."""
    st = default_state(D)
    st["sort"] = None
    for kv in re.sub(r"^#", "", fragment).split("&"):
        p = kv.split("=")
        k, v = p[0], unquote(p[1] if len(p) > 1 else "", errors="strict")
        if k == "board" and any(b["id"] == v for b in D["boards"]):
            st["board"] = v
        elif k == "w":
            for i, x in enumerate(v.split(",")):
                if i < len(METRIC_IDS):
                    st["w"][METRIC_IDS[i]] = max(0, min(10, _parse_int(x)))
        elif k == "f":
            for x in v.split(","):
                if x in FLAGS:
                    st["f"][x] = True
                elif x == "two":
                    st["cores"] = "2"
                elif x == "single":
                    st["f"]["nosingle"] = False
        elif k == "topo" and v in TOPOS:
            st["topo"] = v
        elif k == "cores" and v in ("1", "2"):
            st["cores"] = v
        elif k == "lang" and v in LANGS:
            st["lang"] = v
        elif k == "sort":
            st["sort"] = re.sub(r"^-", "", v)
            st["dir"] = -1 if v[:1] == "-" else 1
    if st["sort"] is None:      # an address with weights and no sort key is ranked by them
        st["sort"] = "score" if weighted(st) else "name"
        st["dir"] = 1
    if st["sort"] == "score" and not weighted(st):
        st["sort"] = "name"
    return st


def hash_of(st):
    """The address fragment the page writes for this state (writeHash())."""
    parts = ["board=" + st["board"]]
    w = [st["w"][m] for m in METRIC_IDS]
    if any(w):
        parts.append("w=" + ",".join(str(x) for x in w))
    f = [x for x in FLAGS if x != "nosingle" and st["f"].get(x)]
    if not st["f"].get("nosingle"):
        f.append("single")
    if f:
        parts.append("f=" + ",".join(f))
    if st["topo"]:
        parts.append("topo=" + st["topo"])
    if st["cores"]:
        parts.append("cores=" + st["cores"])
    if st["lang"]:
        parts.append("lang=" + quote(st["lang"], safe="-_.!~*'()"))
    if weighted(st) or st["sort"] != "name" or st["dir"] != 1:
        parts.append("sort=" + ("-" if st["dir"] < 0 else "") + st["sort"])
    return "#" + "&".join(parts)


def view_url(st):
    return SITE_URL + "/compare.html" + hash_of(st)


# --- The comparison ------------------------------------------------------------

# --- What a configuration declares and what it has (compare.js) ---------------------------------------------------


def declares_mode(lib, m):
    return bool((lib["use"].get("modes") or {}).get(m))


def declares_cores(lib, c):
    return bool((lib["use"].get("cores") or {}).get(str(c)))


def interrupts(lib):
    return bool(lib["use"].get("interrupts"))


def result(lib, test, board, mode, cores):
    return lib["results"].get("|".join([test, board or "", mode or "", str(cores or 1)]))


def declared(lib, test, mode, cores):
    """compare.js declared: a test the configuration's use file declares"""
    if test in ("speed", "size"):
        return True
    if cores and not declares_cores(lib, cores):
        return False
    if test == "genmc":   # threads: concurrent use declared
        return bool(lib["use"].get("concurrent")) and declares_mode(lib, mode)
    if test == "contract":   # one check of the configuration's calls, whatever its modes
        return interrupts(lib)
    if test == "isr" and mode != "SPSC":   # the ISR test: one producer, one consumer
        return False
    if test == "two-irq" and mode == "SPSC":   # two interrupts: two producers or two consumers
        return False
    return interrupts(lib) and declares_mode(lib, mode)


def stress_results(lib):
    return [r for r in lib["results"].values() if r["test"] in ("isr", "two-irq")]


def stress_items(lib, st, tests, cores, every=False):
    """compare.js stressItems: a stress cell's items on the chosen board, (test, board, mode, cores, label): each mode
    the configuration declares for the tests with these cores (only the chosen mode, when one is chosen, unless every)"""
    return [(t, st["board"] if st else None, m, cores, m) for m in TOPOS if every or mode_shown(st, m)
            for t in tests if declared(lib, t, m, cores)]


def any_declared_stress(lib):
    return any(stress_items(lib, None, ["isr", "two-irq"], c, True) for c in (1, 2))


def chosen(st):
    """compare.js chosen: cores and/or a mode chosen"""
    return bool(st and (st["cores"] or st["topo"]))


def matches(st, r):
    """compare.js matches: with a choice, a stress result on the chosen board with the chosen cores (and mode, when
    one is chosen); without one, every stress result"""
    return (not chosen(st) or (r.get("board") == st["board"] and (not st["cores"] or str(r.get("cores") or 1) == st["cores"]) and
                               (not st["topo"] or r.get("mode") == st["topo"])))


def state_of(lib, st=None):
    """compare.js stateOf: the row's group; with cores and/or a mode chosen (st), by the stress results of that
    choice only; without st, by every stress result"""
    if not lib["results"]:
        return "supported"
    rs = [r for r in stress_results(lib) if matches(st, r)]
    if any(r["errors"] for r in rs):
        return "errors"
    if rs:
        return "clean"
    return "untested" if any_declared_stress(lib) else "na"


def stress_state(lib):
    return state_of(lib)


def mp_mode(st):
    """kept for the answers: the producer/consumer mode chosen, if any other than SPSC"""
    return st["topo"] if st["topo"] and st["topo"] != "SPSC" else ""


GROUP_TEXT_CHOSEN = {
    "clean": "0 errors in the stress tests for this choice on this board",
    "untested": "Supported, no stress result for this choice on this board",
    "errors": "Errors in a stress test for this choice on this board",
}


def group_text(st, state):
    """compare.js groupText"""
    return (chosen(st) and GROUP_TEXT_CHOSEN.get(state)) or GROUP_TEXT[state]


def num_text(n):
    return num(n)


def _errors_text(n):
    """compare.js errorsText"""
    return num(n) + (" error" if n == 1 else " errors")


def _runs_in(x):
    """the runs after the errors, as compare.js countText writes them"""
    return " in " + (js_str(x["runs_with_errors"]) + " of " if x["errors"] else "") + js_str(x["runs"]) + " runs"


def _runs_text(x):
    """compare.js runsText"""
    return _errors_text(x["errors"]) + _runs_in(x)


def _runs(n):
    return js_str(n) + (" runs" if n > 1 else " run")


def tools_text(t):
    """The tools tag as the page shows it: "tools v1.0" for tools-v1.0 (compare.js toolsText)."""
    return "tools " + t[len("tools-"):] if t.startswith("tools-") else t


def dated_text(d):
    """A dated placed record's own date and tools as the page shows them beside its link (compare-core.js datedText)."""
    return d["date"] + ", " + tools_text(d["tools"])


def source_line(r):
    """compare.js sourceLine: a result's date, tools, file, and that its runs' records are not in the release"""
    return ([r["date"] + (", " + tools_text(r["tools"]) if r.get("tools") else "") + ": ", r["file"]] +
            ([" (the runs' records are not in this release)"] if r.get("records_in_release") is False else []))


def count_pieces(lib, r, label):
    """compare.js countText: the cell's pieces (the order check goes to the cell's "more", order_check_piece)"""
    out = [label + ": "] if label else []
    out += [_errors_text(r["errors"]), _runs_in(r)]
    if r.get("starved"):
        out.append(_runs(r["starved"]) + " " + r["starved_how"] + ": starved")
    return out


def order_check_piece(r, label):
    """compare.js countText: the order check that ran, as the result file says, in the cell's more"""
    return [(label + " " if label else "") + "order check: " + r["order_check"]] if r.get("order_check") else []


def stress_cell(lib, items):
    """compare.js stressCell: the cell's texts; items: (test, board, mode, cores, label)"""
    shown = [x for x in items if declared(lib, x[0], x[2], x[3])]
    if not shown:
        return ["not applicable"]
    out, more, label = [], [], len(shown) > 1
    for test, board, mode, cores, lab in shown:
        r = result(lib, test, board, mode, cores)
        if r:
            out += count_pieces(lib, r, lab if label else None)
            more += order_check_piece(r, lab if label else None) + source_line(r)
        else:
            out += ([lab + ": "] if label else []) + ["not tested"]
    return out + (["more"] + more if more else [])


def verdict_cell(lib, test):
    """compare.js verdictCell"""
    keys = ([(None, 1)] if declared(lib, test, None, 1) else []) if test == "contract" else \
        [(m, c) for m in TOPOS for c in (1, 2) if declared(lib, test, m, c)]
    if not keys:
        return ["not applicable"]
    out, more = [], []
    for m, c in keys:
        r = result(lib, test, None, m, c)
        if not r:
            continue
        if len(keys) > 1:
            out.append(m + (", two cores" if c == 2 else "") + ": ")
        out.append(r["verdict"])
        if test == "genmc":
            out.append((js_str(len(r["scenarios"])) + " scenarios, " if len(r["scenarios"]) > 1 else "") +
                       num(r["executions"]) + " executions")
            more += [s["scenario"] + ": " + s["verdict"] + ", " + num(s["executions"]) + " executions" for s in r["scenarios"]]
        else:
            out.append(num(r["trials"]) + " trials")
        more += source_line(r)
    if not out:
        return ["not tested"]
    return out + (["more"] + more if more else [])


def version_line(lib):
    """compare.js versionLine"""
    v = lib["version"].split(", ")[0] if lib.get("version") else js_str(lib["commit"])
    return ([v + (" · " + tools_text(lib["tools"]) if lib.get("tools") else "") + (" · " if lib.get("own") else "")] +
            (["⚠ owner's library"] if lib.get("own") else []))


def word(lib, test, board, mode, cores):
    """compare.js word: a cell in words"""
    r = result(lib, test, board, mode, cores)
    if not declared(lib, test, mode, cores):
        return "not applicable"
    if not r:
        return "not tested"
    return r["verdict"] if test in ("genmc", "contract") else _runs_text(r)


def result_words(lib, st, D):
    """compare.js resultWords: the row's results in words, one line per result column"""
    b = st["board"]

    def lst(items):
        on = [x for x in items if declared(lib, x[0], x[2], x[3])]
        return (", ".join(((x[2] + ((" (two cores)" if x[3] == 2 else " (one core)") if x[0] == "genmc" else "") + " ")
                           if len(on) > 1 or x[0] != "isr" else "") + word(lib, *x) for x in on)
                if on else "not applicable")
    return ["ISR stress: " + lst([("isr", b, "SPSC", 1)]),
            "two interrupts: " + lst([x[:4] for x in stress_items(lib, st, ["two-irq"], 1, True)]),
            "two cores: " + ("not applicable" if board_cores(D, st) < 2 else
                             lst([x[:4] for x in stress_items(lib, st, ["isr", "two-irq"], 2, True)])),
            "GenMC: " + lst([("genmc", None, m, c) for m in TOPOS for c in (1, 2)]),
            "one-core contract: " + word(lib, "contract", None, None, 1)]


def said(items, seen):
    """compare.js said: readings (label, where, quote); with quotes, the labels of one sentence at one place together;
    a sentence once per row (seen), then its where only"""
    items = [(n, w, q if q and (q, w) not in seen else None) for n, w, q in items]
    seen.update((q, w) for _, w, q in items if q)
    if not any(q for _, _, q in items):
        return ", ".join(f"{n} ({w})" for n, w, _ in items)
    g = []
    for n, w, q in items:
        h = next((x for x in g if q and x[2] == q and x[1] == w), None)
        if h:
            h[0].append(n)
        else:
            g.append(([n], w, q))
    return "; ".join(", ".join(ns) + (f": \u201c{q}\u201d" if q else "") + f" ({w})" for ns, w, q in g)


def more_lines(lib, st, D):
    """compare.js moreLines"""
    out, vn, u = result_words(lib, st, D), lib["version"].split(", ")[1:] if lib.get("version") else [], lib["use"]
    if lib.get("version"):
        out.append("commit " + js_str(lib["commit"]) + ("; " + ", ".join(vn) if vn else ""))
    if lib.get("own"):
        out.append(OWN_TEXT)
    Q, seen = u.get("quotes") or {}, set()
    modes = [m for m in TOPOS if declares_mode(lib, m)]
    if modes:
        out.append("its documentation: " + said([(m, u["modes"][m], (Q.get("modes") or {}).get(m)) for m in modes], seen))
    cores = [c for c in ("1", "2") if (u.get("cores") or {}).get(c)]
    if cores:
        out.append(said([("one core" if c == "1" else "two cores", u["cores"][c], (Q.get("cores") or {}).get(c)) for c in cores], seen))
    if u.get("concurrent"):
        out.append(said([("concurrent use", u["concurrent"], Q.get("concurrent"))], seen))
    out.append(said([("interrupt use", u["interrupts"], Q.get("interrupts"))], seen) if u.get("interrupts") else "no interrupt use documented" +
               (" (" + u["interrupts_not"] + ")" if u.get("interrupts_not") else ""))
    return out


# --- Rows (compare.js keep, rows, sortRows) ------------------------------------------------------------------------
def on_board(lib, st):
    # a board with a "why" is one the configuration does not apply to (the why says why not)
    return any(b["id"] == st["board"] and not b.get("why") for b in lib["use"].get("boards") or [])


def board_cores(D, st):
    """compare.js boardCores: how many cores the chosen board has (the boards data; 1 where it does not say)"""
    return next((b.get("cores") or 1 for b in D["boards"] if b["id"] == st["board"]), 1)


def mode_shown(st, m):
    """compare.js modeShown: with a mode chosen, the stress cells show that mode only"""
    return not st or not st["topo"] or st["topo"] == m



def speed_of(lib, st):
    return result(lib, "speed", st["board"], None, 1)


def size_of(lib, st):
    return result(lib, "size", st["board"], None, 1)


def metric(s, m):
    if m == "dma":
        return (s["dma_w"] + s["dma_r"]) / 2 if s.get("dma_w") and s.get("dma_r") else None
    return s.get(m)


def _pass(lib, test):
    return any((result(lib, test, None, m, c) or {}).get("verdict") == "pass" for m in TOPOS + [None] for c in (1, 2))


def keep(D, lib, st):
    f = st["f"]
    if not on_board(lib, st):
        return False
    if st["topo"] and not declares_mode(lib, st["topo"]):
        return False
    if st["cores"] and not declares_cores(lib, st["cores"]):
        return False
    if st["cores"] and board_cores(D, st) < int(st["cores"]):
        return False
    if f.get("permissive") and not any(PERMISSIVE.match(x) for x in lib["license"].split(" OR ")):
        return False
    if f.get("nosingle") and not interrupts(lib):
        return False
    if st["lang"] and lib["lang"] != st["lang"]:
        return False
    s = speed_of(lib, st) or {}
    if f.get("clean") and state_of(lib, st) != "clean":
        return False
    if f.get("block") and not s.get("block"):
        return False
    if f.get("zc") and not lib["use"].get("zero_copy"):
        return False
    if f.get("genmc") and not _pass(lib, "genmc"):
        return False
    if f.get("contract") and not _pass(lib, "contract"):
        return False
    return True


def fastest(D, st):
    best = {}
    for lib in D["libs"]:
        if not keep(D, lib, st):
            continue
        s = speed_of(lib, st)
        for m in METRIC_IDS:
            v = metric(s, m) if s else None
            if v and (m not in best or v < best[m]):
                best[m] = v
    return best


def rows(D, st):
    best, wsum, out = fastest(D, st), sum(st["w"][m] for m in METRIC_IDS), []
    for lib in D["libs"]:
        if not keep(D, lib, st):
            continue
        s = speed_of(lib, st) or {}
        r = {"lib": lib, "s": s, "state": state_of(lib, st), "score": None, "missing": []}
        for m in METRIC_IDS:
            r[m] = metric(s, m)
        r["z"] = size_of(lib, st)
        r["size"] = r["z"]["flash"] if r["z"] else None
        sr = result(lib, "isr", st["board"], "SPSC", 1)
        r["stress"] = sr["errors"] if sr else None
        if wsum:
            acc = 0.0
            for m, label in METRICS:
                if not st["w"][m]:
                    continue
                if r[m]:
                    acc += st["w"][m] * best[m] / r[m]
                else:
                    r["missing"].append(label)
            r["score"] = 100 * acc / wsum
        out.append(r)
    return out


def sort_rows(st, rs):
    k, d = st["sort"], st["dir"]

    def cmp(a, b):
        if GROUP[a["state"]] != GROUP[b["state"]]:
            return GROUP[a["state"]] - GROUP[b["state"]]
        if k == "score" and weighted(st):
            v = d * (b["score"] - a["score"])
            return (1 if v > 0 else -1) if v else locale_compare(a["lib"]["name"], b["lib"]["name"])
        if k in ("name", "license", "lang"):
            v = d * locale_compare(a["lib"][k].lower(), b["lib"][k].lower())
            return v or locale_compare(a["lib"]["name"], b["lib"]["name"])
        x, y = a.get(k), b.get(k)
        if x is None and y is None:
            return locale_compare(a["lib"]["name"], b["lib"]["name"])
        if x is None:
            return 1
        if y is None:
            return -1
        v = d * (x - y)
        return (1 if v > 0 else -1) if v else locale_compare(a["lib"]["name"], b["lib"]["name"])
    return sorted(rs, key=functools.cmp_to_key(cmp))


def compare(D, st):
    """Filtered, scored and sorted rows for a state."""
    return sort_rows(st, rows(D, st))


def board_of(D, st):
    return next(b for b in D["boards"] if b["id"] == st["board"])


def _speed_cell(v, rng, fmt):
    cell = [fmt(v) if v else "–"]
    if v and rng and fmt(rng[0]) != fmt(rng[1]):
        cell.append(fmt(rng[0]) + "–" + fmt(rng[1]))
    return cell


def page_cells(D, st, r):
    """The texts of one table row, cell by cell, exactly as compare.html shows them."""
    lib, s = r["lib"], r["s"]
    cells = [[lib["name"]] + version_line(lib) + ["more"] + more_lines(lib, st, D)]
    if weighted(st):
        c = [to_fixed(r["score"], 0)]
        if r["missing"]:
            c.append("no " + ", no ".join(r["missing"]))
        cells.append(c)
    cells.append([lib["license"]] + ([lib["license_note"]] if lib.get("license_note") else []))
    cells.append([lib["lang"]])
    rg = s.get("range") or {}
    cells.append(_speed_cell(r["push"], rg.get("push"), num))
    cells.append(_speed_cell(r["pop"], rg.get("pop"), num))
    cells.append(_speed_cell(r["block"], rg.get("block"), dec1))
    c = [num(s["dma_w"]) + " / " + num(s["dma_r"]) if r["dma"] else "–"]
    w, rd = rg.get("dma_w"), rg.get("dma_r")
    if r["dma"] and w and rd and (num(w[0]) != num(w[1]) or num(rd[0]) != num(rd[1])):
        c.append(num(w[0]) + "–" + num(w[1]) + " / " + num(rd[0]) + "–" + num(rd[1]))
    cells.append(c)
    z = r["z"]
    c = [num(z["flash"]) + " / " + num(z["ram"]) if z else "not tested"]   # compare.js: the size is always declared
    if z and z.get("heap"):
        c.append("+ heap")
    cells.append(c)
    b = st["board"]
    cells.append(stress_cell(lib, [("isr", b, "SPSC", 1, None)]))
    cells.append(stress_cell(lib, stress_items(lib, st, ["two-irq"], 1)))
    cells.append(["not applicable"] if board_cores(D, st) < 2 else stress_cell(lib, stress_items(lib, st, ["isr", "two-irq"], 2)))
    cells.append(verdict_cell(lib, "genmc"))
    cells.append(verdict_cell(lib, "contract"))
    return cells


def header(st):
    cols = [COLS[0], ("score", "Score (your weights)")] + COLS[1:] if weighted(st) else COLS
    return [label + ((" ▲" if st["dir"] > 0 else " ▼") if key and st["sort"] == key else "") for key, label in cols]


def count_text(D, st, n):
    """The line under the table (compare.js countText): how many are shown, how many the default filter hides and why."""
    if st["cores"] and board_cores(D, st) < int(st["cores"]):
        return "This board has one core."
    hidden = 0
    if st["f"].get("nosingle"):
        hidden = sum(1 for lib in D["libs"] if keep(D, lib, dict(st, f=dict(st["f"], nosingle=False)))) - n
    return (f"{n} of {len(D['libs'])} configurations shown" +
            (f"; {hidden} hidden: no interrupt use documented (clear the box to show them)" if hidden else ""))


def source_text(D, st):
    """Where the numbers of this view come from (the line under the table)."""
    b = board_of(D, st)
    b2 = b["bench2"]
    t = (b["name"] + " (" + b["core"] + ", " + js_str(b2["clock_mhz"]) + " MHz). " +
         (b2["method_text"] + " " if b2.get("method_text") else "") +
         "Speed: benchmark version 2, each configuration in an image of its own (" + js_str(b2["records"]) + ", commit " +
         b2["commit"] + ", " + js_str(b2["passes"]) + " passes" + (", measure " + b2["measure"] if b2.get("measure") else "") +
         "), " + b2["compiler"] + " " + b2["opt"] + " (Rust: " + b2["rustc"] + ", same opt-level), code in flash" +
         (", library code that is not inlined at least " + js_str(b2["far_bytes"]) + " bytes from its caller"
          if b2.get("far_bytes") else "") + "; small numbers: lowest and highest mean with the image at " +
         str(len(b2["placements"])) + " placements. No other library's code is in the image, so with a cache this is " +
         "the best case. Every other cell: the configuration's own result file, in its \"more\".")
    c = D.get("contract")
    if c:
        rr = c.get("runs") or [c]
        t += (" One-core contract check (same for every board): " + ("runs of " if len(rr) > 1 else "run of ") +
              " and ".join(x["date"] + " at commit " + x["commit"] + " (" + num(x["trials"]) + " trials)" for x in rr) +
              ", up to " + js_str(c["interrupts_per_call"]) + " interrupts per call.")
    return t


def split_source(s):
    """A source line as a page lists it in its fold "Where these numbers come from": short items, at each sentence and
    before "small numbers" (compare.js srcItems; setSrc on the other kinds' pages); no empty item."""
    p, out = re.split(r"(\. (?=[A-Z])|; (?=small numbers))", s), []
    for i in range(0, len(p), 2):
        t = p[i] + (p[i + 1].rstrip(" ") if i + 1 < len(p) else "")
        if t:
            out.append(t)
    return out


def source_items(D, st):
    """The ring buffers' source line as the page lists it (compare.js srcItems)."""
    return split_source(source_text(D, st))


# --- The capability matrix (capabilities.html, site/capability_pages.py) ------------------------------------------
# The same readings and the same symbols as the page; tests/test_server.py compares every cell with
# site/capability_pages.py itself.
CAP_COLS = [("two_cores", "two cores", "a producer and a consumer on two cores"),
            ("several", "several producers or consumers", "MPSC, SPMC or MPMC"),
            ("overwrite", "overwrite when full", "a write on a full buffer replaces the oldest data"),
            ("blocking", "blocking or async calls", "a call that waits for space or data, or an async call"),
            ("element_types", "element types beyond bytes", "elements other than bytes"),
            ("zero_copy", "zero-copy (DMA)", "an area of the buffer handed out to write or read in place, as for DMA")]
CAP_MEANING = {
    "timed": "documented; tested and timed here",
    "tested": "documented; tested here, not timed",
    "docs": "documented; not measured",
    "applock": "only with the application's own lock around the calls",
    "no": "its documentation says no",
    "not stated": "its documentation says nothing",
    "not read": "not read yet",
}
CAP_ORDER = ["timed", "tested", "docs", "applock", "no", "not stated", "not read"]
CAP_ROW_TIMED = ("two_cores", "several")


def cap_key(r, k):
    """The symbol of one configuration's reading k: as capability_pages.reading_key."""
    v = r.get("value", "not read")
    if v in ("this configuration", "another configuration"):
        if r.get("timed") or (k in CAP_ROW_TIMED and (v == "this configuration" or r.get("row") or r.get("modes") or r.get("form"))):
            return "timed"
        if r.get("result") or (r.get("tested") and r.get("tested") != "none"):
            return "tested"
        return "docs"
    return {"with the application's lock": "applock", "no": "no", "not stated": "not stated"}.get(v, "not read")


def cap_words(r, k):
    """What a cell says: as capability_pages.words (a "no" that is our reading of the calls says so)."""
    if r.get("value") == "no":
        return r["text"] if r.get("by") == "calls" else CAP_MEANING["no"]
    return CAP_MEANING[cap_key(r, k)]


def cap_slug(library):
    return "lib-" + re.sub(r"[^a-z0-9]+", "-", library.lower()).strip("-") + ".html"


def cap_matrix(D):
    """[(library, [configurations], {key: (symbol key, words, configuration it comes from)})], in name order."""
    groups = {}
    for lib in D["libs"]:
        if lib.get("capabilities"):   # a configuration with documentation readings (site/capability_pages.py)
            groups.setdefault(lib["library"], []).append(lib)
    out = []
    for name in sorted(groups, key=str.lower):
        confs = groups[name]
        cells = {}
        for k, _, _ in CAP_COLS:
            best = min(confs, key=lambda l: CAP_ORDER.index(cap_key(l["capabilities"][k], k)))
            r = best["capabilities"][k]
            cells[k] = (cap_key(r, k), cap_words(r, k), best["name"])
        out.append((name, confs, cells))
    return out
