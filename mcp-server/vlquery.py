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
FLAGS = ["clean", "permissive", "block", "zc", "genmc", "contract", "nounsafe", "nosingle"]
TOPOS = ["SPSC", "MPSC", "SPMC", "MPMC"]
LANGS = ["C", "C++", "Rust"]
# The sort keys the page's columns offer.
SORT_KEYS = ["name", "score", "license", "lang", "push", "pop", "block", "dma", "size", "stress"]
# the stress groups: in a producer/consumer view by the mode's own result (twoirq, elsewhere), else by the SPSC test's
GROUP = {"clean": 0, "twoirq": 1, "elsewhere": 2, "untested": 3, "observed": 4, "errors": 5}
GROUP_TEXT = {
    "clean": "0 errors in the ISR stress test, on every board tested",
    "twoirq": "{mode}: in the two-interrupt stress test",
    "elsewhere": "{mode}: no stress result of its own",
    "untested": "Not in the ISR stress campaign shown here",
    "observed": "No statement on concurrency: results observed, no verdict",
    "errors": "Errors in the ISR stress test, on this or another board",
}
COLS = [("name", "Library"), ("license", "License"), ("lang", "Lang."), ("push", "1 byte push"), ("pop", "1 byte pop"),
        ("block", "64-byte block, cycles/byte"), ("dma", "Zero-copy write / read, cycles"), ("size", "Code / RAM, bytes"),
        ("stress", "ISR stress errors, this board"), (None, "Two cores (Pico 2)"), (None, "GenMC (C11)"),
        (None, "One-core contract, every instruction")]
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
    if not v or v.get("tone") not in ("ok", "note", "bad") or not v.get("badge"):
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

def stress_state(lib):
    """Stress result over all boards: "clean", "errors" or "untested"; "observed" where the library's
    documentation makes no statement on concurrency (no verdict)."""
    if lib.get("no_concurrency_claim"):
        return "observed"
    runs = sum(s["runs"] for s in lib["stress"].values())
    errs = sum(s["errors"] for s in lib["stress"].values())
    tc = two_cores_only(lib)
    if tc:
        runs, errs = tc["runs"], tc["errors"]
    return "errors" if errs else "clean" if runs else "untested"


def two_cores_only(lib):
    """compare.js twoCoresOnly: a row whose form is two cores and that has no one-core ISR count (pxq's
    Topology::CrossCore; the reviewer, 2026-12-09): its Pico 2 two-core count"""
    return lib["smp"]["pico2"] if not lib["stress"] and lib.get("two_cores_documented") and lib["smp"].get("pico2") else None


def two_cores_pointer(x, sub, more):
    """compare.js twoCoresPointer"""
    c = ["two cores: " + _runs_text(x)] if x["errors"] else ["two cores: ", "0", " in " + js_str(x["runs"]) + " runs"]
    return c + [sub] + (["more"] + more if more else [])


def mp_mode(st):
    return st["topo"] if st["topo"] and st["topo"] != "SPSC" else ""


def group_text(st, state):
    """A group's line as the page words it in this view (the mode named in a producer/consumer view)."""
    return GROUP_TEXT[state].replace("{mode}", mp_mode(st))


# Every result stands on the configuration it was measured on (the owner, 2026-12-09): in a view of another
# configuration of the row (another producer/consumer mode) its cell names the configurations tested, with no number;
# "not tested" only where no configuration of the row has the test (compare.js).
CONFS = ["SPSC", "MPSC", "SPMC", "MPMC"]


def view_conf(st):
    return mp_mode(st) or "SPSC"


def tested_on(on):
    return "tested on " + ", ".join(on)


def genmc_res(lib, st):
    """GenMC: the row's result is of the configurations libs-meta genmc_of names (SPSC where it names none); a mode's own
    is in mp.genmc. {"text"} for the shown configuration's result, {"on"} for the others tested, or None (genmcRes)."""
    c, own, of = view_conf(st), (lib.get("mp") or {}).get("genmc") or {}, lib.get("genmc_of") or ["SPSC"]
    if own.get(c):
        return {"text": own[c]}
    if lib.get("genmc") and c in of:
        return {"text": lib["genmc"]}
    on = [x for x in CONFS if (lib.get("genmc") and x in of) or own.get(x)]
    return {"on": on} if on else None


def contract_on(lib, st):
    """The configurations of the row the one-core contract check ran on, other than the one shown (contractOn)."""
    c = view_conf(st)
    return [x for x in CONFS if x != c and (lib.get("contract") or {}).get(x)]


def in_two_irq(lib, mode, nomode):
    """A mode of the row in the two-interrupt stress test (libs-meta mp.two_interrupt_test), on a board whose core runs it."""
    return not nomode and mode in ((lib.get("mp") or {}).get("two_interrupt_test") or [])


def mode_state(lib, st, nomode):
    """In a producer/consumer view: the row's stress group, by the result of the mode shown (compare.js modeState)."""
    if lib.get("no_interrupt_checks"):
        return "untested"
    m2 = not nomode and (((lib.get("mp") or {}).get("stress_two_cores") or {}).get("pico2") or {}).get(mp_mode(st))
    return "twoirq" if in_two_irq(lib, mp_mode(st), nomode) or m2 else "elsewhere"


def stress_on(lib, st, nomode):
    """In a producer/consumer view: the configurations of the row the ISR stress tests ran on, on this board."""
    return ((["SPSC"] if lib["stress"].get(st["board"]) else []) +
            [x for x in CONFS if x != mp_mode(st) and in_two_irq(lib, x, nomode)])


def in_view(lib, st):
    """The choice of the view (producers and consumers, cores): does the configuration have numbers for it? (inView)"""
    if st["topo"] == "SPSC" or not st["topo"]:
        if st["topo"] and lib.get("single_context"):
            return False
        if st["cores"] == "2" and not lib.get("two_cores_documented") and not lib.get("two_cores_form"):
            return False
    else:
        if not lib.get("mp") or st["topo"] not in lib["mp"]["modes"]:
            return False
        if st["cores"] == "2" and lib["mp"]["cores"] < 2:
            return False
    return True


def plain_keep(lib, st):
    """The filters that are not on a result: board, licence, documentation, variant, language (plainKeep)."""
    f = st["f"]
    if lib.get("boards_only") and st["board"] not in lib["boards_only"]:
        return False     # tested on these boards only (its licence)
    if f.get("permissive") and not any(PERMISSIVE.match(x) for x in lib["license"].split(" OR ")):
        return False     # a dual licence counts if one choice is permissive
    if f.get("nounsafe") and lib.get("unsafe_by_own_docs"):
        return False
    if f.get("nosingle") and lib.get("single_context"):
        return False
    if st["lang"] and lib["lang"] != st["lang"]:
        return False
    return True


def support_of(lib, st):
    """Supported, not tested (the owner, 2026-12-09): in a view of a producer/consumer mode or of two cores, what the
    configuration's capability readings offer for that choice, {"line", "where"}, or None (compare.js supportOf)."""
    mode, two2, c = mp_mode(st), st["cores"] == "2", lib.get("capabilities") or {}
    if not mode and not two2:
        return None
    if mode and not two2:
        r = c.get("several") or {}
        if r.get("value") == "with the application's lock":
            return {"line": "only with the application's own lock: " + r["config"] + " (" + r["where"] + ")", "where": r["where"],
                    "lock": True}
        if r.get("value") == "this configuration":
            return {"line": "this configuration (" + r["where"] + ")", "where": r["where"]}
        if r.get("value") == "another configuration" and not r.get("row") and not r.get("modes"):
            return {"line": r["config"] + " (" + r["where"] + ")", "where": r["where"]}
    if not mode and two2:
        r = c.get("two_cores") or {}
        if r.get("value") == "another configuration" and not r.get("row") and not r.get("form"):
            return {"line": r["config"] + " (" + r["where"] + ")", "where": r["where"]}
    ao = next((x for x in lib.get("also_offers") or [] if x.get("modes") and mode in x["modes"]
               and (not two2 or x.get("cores", 1) >= 2)), None) if mode else None
    return {"line": ao["what"] + " (" + ao["where"] + ")", "where": ao["where"]} if ao else None


def supported_rows(D, st, shown):
    """The supported rows of the view (compare.js supportedRows): none while a filter on results is set; none for a
    library with a row in the view; one per library and form, a configuration that is not single-context, in a view of
    two cores the one whose documentation names two cores. By name. Each {"lib", "line"}."""
    f = st["f"]
    if f.get("clean") or f.get("block") or f.get("zc") or f.get("genmc") or f.get("contract"):
        return []
    has = {r["lib"].get("library") or r["lib"]["name"] for r in shown}
    at, out = {}, []
    for lib in D["libs"]:
        if lib.get("single_context") or in_view(lib, st) or not plain_keep(lib, st):
            continue
        s, name = support_of(lib, st), lib.get("library") or lib["name"]
        if not s or name in has:
            continue
        k = name + "\n" + s["where"]
        if k in at:
            if st["cores"] == "2" and lib.get("two_cores_documented") and not out[at[k]]["lib"].get("two_cores_documented"):
                out[at[k]] = {"lib": lib, "line": s["line"], "lock": bool(s.get("lock"))}
            continue
        at[k] = len(out)
        out.append({"lib": lib, "line": s["line"], "lock": bool(s.get("lock"))})
    return sorted(out, key=functools.cmp_to_key(lambda a, b: locale_compare(a["lib"]["name"], b["lib"]["name"])))


SUPPORTED_TEXT = "Supported, not tested: no numbers"


def supported_cells(D, st, x):
    """The texts of a supported row, cell by cell, as compare.html shows them: no number, no verdict."""
    lib = x["lib"]
    name = ([lib["name"]] + version_line(lib, "") +
            ["supported, not tested: " + (mp_mode(st) or "SPSC") + (" on two cores" if st["cores"] == "2" else "") +
             (" with app's lock" if x.get("lock") else ""), "more"] + more_lines(D, st, lib) + ["its documentation: " + x["line"]])
    return [name] + ([["–"]] if weighted(st) else []) + [[lib["license"]], [lib["lang"]]] + [["–"] for _ in COLS[3:]]


def form_of(lib, st):
    """A library whose form for two cores is a configuration of its own, timed (libs.json two_cores_form): in the view
    of two cores its row shows that form's numbers."""
    return (lib["two_cores_form"] if st["cores"] == "2" and not mp_mode(st) and not lib.get("two_cores_documented")
            and lib.get("two_cores_form") else None)


def contract_of(lib, st):
    if form_of(lib, st):
        return form_of(lib, st).get("contract") or None
    c = lib.get("contract")
    return c.get(mp_mode(st) or "SPSC") if c else None


def two(st):
    """Is the view one of benchmark version 2? The page shows it for every board that has it; version 1
    (archived) is shown for a board without it, and where the server's `benchmark` argument asks for it
    (st["series"] == "1", which the page's address cannot say)."""
    return st.get("series") != "1" and st["board"] in st.get("boards2", ())


def speed_of(lib, st):
    """The speeds that apply to the chosen use: those of the mode, or the SPSC ones."""
    mode, key = mp_mode(st), "speed2" if two(st) else "speed"
    if form_of(lib, st):
        return (form_of(lib, st).get(key) or {}).get(st["board"]) or None
    if not mode:
        return (lib.get(key) or {}).get(st["board"]) or None
    mp = lib.get("mp")
    if not mp or mode not in mp["modes"]:
        return None
    return ((mp.get(key) or {}).get(st["board"]) or {}).get(mode) or None


def size_of(lib, st):
    mode = mp_mode(st)
    if form_of(lib, st):
        return (form_of(lib, st).get("size") or {}).get(st["board"]) or None
    if not mode:
        return (lib.get("size") or {}).get(st["board"]) or None
    mp = lib.get("mp")
    if not mp or not mp.get("size") or mode not in mp["modes"]:
        return None
    return (mp["size"].get(st["board"]) or {}).get(mode) or None


def metric(s, m):
    if m == "dma":
        w, r = s.get("dma_w"), s.get("dma_r")
        return (w + r) / 2 if w and r else None
    return s.get(m)


def fastest(D, st):
    """Per metric, the lowest value among ALL configurations on the board (in the chosen mode)."""
    best = {}
    for m in METRIC_IDS:
        for lib in D["libs"]:
            s = speed_of(lib, st)
            v = metric(s, m) if s else None
            if v and (not best.get(m) or v < best[m]):
                best[m] = v
    return best


def _keep(lib, st):
    mode = mp_mode(st)
    f = st["f"]
    s = speed_of(lib, st) or {}
    if not plain_keep(lib, st) or not in_view(lib, st):
        return False
    if f.get("clean") and (mode or stress_state(lib) != "clean"):
        return False     # no mode has a stress count on this page
    if f.get("block") and not s.get("block"):
        return False
    if f.get("zc") and (not s.get("dma_w") if mode else not lib.get("zero_copy")):
        return False     # zero-copy is not timed in the MP modes
    if f.get("genmc") and not (genmc_res(lib, st) or {}).get("text"):
        return False
    if f.get("contract") and not ((contract_of(lib, st) or {}).get("verdict") == "pass"):
        return False
    return True


def rows(D, st):
    """The rows of the table, filtered and scored, in the order of the data (not sorted yet)."""
    best = fastest(D, st)
    wsum = sum(st["w"][m] for m in METRIC_IDS)
    out = []
    for lib in D["libs"]:
        if not _keep(lib, st):
            continue
        s = speed_of(lib, st) or {}
        nomode = bool(mp_mode(st) and not speed_of(lib, st))
        r = {"lib": lib, "s": s, "state": mode_state(lib, st, nomode) if mp_mode(st) else stress_state(lib), "score": None,
             "missing": [], "nomode": nomode}
        for m in METRIC_IDS:
            r[m] = metric(s, m)
        r["z"] = size_of(lib, st)
        r["size"] = r["z"]["flash"] if r["z"] else None
        if wsum:
            acc = 0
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
    k, d, w = st["sort"], st["dir"], weighted(st)

    def by_name(a, b):
        return locale_compare(a["lib"]["name"], b["lib"]["name"])

    def cmp(a, b):
        # Whatever the order, the table is in three groups: error-free, not tested, with errors.
        if GROUP[a["state"]] != GROUP[b["state"]]:
            return GROUP[a["state"]] - GROUP[b["state"]]
        if k == "score" and w:
            c = d * (b["score"] - a["score"])
            return (c > 0) - (c < 0) or by_name(a, b)
        if k in ("name", "license", "lang"):
            return d * locale_compare(a["lib"][k].lower(), b["lib"][k].lower()) or by_name(a, b)
        if k == "stress" and mp_mode(st):
            x = y = None
        elif k == "stress":
            x = (a["lib"]["stress"].get(st["board"]) or {}).get("errors")
            y = (b["lib"]["stress"].get(st["board"]) or {}).get("errors")
        elif k in ("push", "pop", "block", "dma", "size"):
            x, y = a[k], b[k]
        else:
            x = y = None
        if x is None and y is None:
            return by_name(a, b)
        if x is None:
            return 1            # no value: always last
        if y is None:
            return -1
        c = d * (x - y)
        return (c > 0) - (c < 0) or by_name(a, b)

    return sorted(rs, key=functools.cmp_to_key(cmp))


def compare(D, st):
    """Filtered, scored and sorted rows for a state."""
    return sort_rows(st, rows(D, st))


def board_of(D, st):
    return next(b for b in D["boards"] if b["id"] == st["board"])


# --- The texts of the page -------------------------------------------------------

def stress_tested(lib):
    """The stress cell's line under its count when the campaign tested another commit of the library than the row
    shows (compare.js stressTested): the version is part of what was measured."""
    return "measured on " + ("v" + lib["stress_tested_version"] if lib.get("stress_tested_version") else
                             "commit " + ", ".join(lib["stress_tested_commits"]))


def other_conf(r):
    """A form documented for another configuration (site/data/capabilities.json), as the page names it."""
    return ("another configuration (" + r["config"] + ")" +
            (", a row of its own" if r.get("row") else ", in the producer/consumer modes" if r.get("modes") else
             ", timed as a configuration of its own: choose two cores above" if r.get("form") else ""))


def app_lock(r):
    """Not a form of the library: its documentation gives it only with the application's own lock."""
    return "no; its documentation: only with the application's own lock (" + r["config"] + ", " + r["where"] + ")"


def also_offers(lib):
    """The line "also offers, not measured" under a library's name, or None."""
    a = lib.get("also_offers") or []
    return ("also offers, not measured: " + "; ".join(x["what"] for x in a)) if a else None


def _errs(x):
    return (num(x["errors"]) + " errors in " + js_str(x["runs_with_errors"]) + " of " + js_str(x["runs"]) + " runs"
            if x["errors"] else "0 errors in " + js_str(x["runs"]) + " runs")


def _runs_text(x):
    """A count as the two-cores cell words it (compare.js runsText)."""
    return (num(x["errors"]) + " in " + js_str(x["runs_with_errors"]) + " of " + js_str(x["runs"]) + " runs"
            if x["errors"] else "0 in " + js_str(x["runs"]) + " runs")


def short_conf(c):
    """A configuration's short name: no template arguments, no namespace (compare.js shortConf)."""
    return re.sub(r"^.*::", "", re.sub(r"<.*$", "", c))


def two_cores_cell(lib, sm):
    """The Pico 2 two-core cell of a configuration not documented for two cores itself (the owner, 2026-12-08: the
    value first, one short line, the rest in the cell's "more"; a count stands on the row it was measured on)."""
    r = (lib.get("capabilities") or {}).get("two_cores") or {}
    more = []
    observed = "observed: " + _runs_text(sm) if sm and lib.get("two_cores_docs") else None
    if r.get("value") == "another configuration":
        if r.get("row"):
            c = ["see " + short_conf(r["config"])] + (["this one, " + observed] if observed else [])
        else:
            c = [observed or r["config"] + ": not measured"] + ([r["config"] + ": not measured"] if observed else [])
        if r.get("quote"):
            more.append("its documentation: " + r["quote"])
        return c + (["more"] + more if more else [])
    if not sm:
        return ["–"]
    if lib.get("two_cores_docs"):
        txt = "its documentation: one core" if lib["two_cores_docs"] == "restricted" else (r.get("text") or "not in its documentation")
        if len(txt) > 40 and txt.find(": ") > 0:
            more.append(txt)
            txt = txt[:txt.find(": ")]
        return [observed, txt] + (["more"] + more if more else [])
    return ["its documentation: one core" if r.get("value") == "no" else "not in its documentation"]


def two_cores_spsc(lib, sm):
    """What the row's two-core count or reading is of, SPSC, as a producer/consumer view's sub line names it (compare.js
    twoCoresSpsc), or None."""
    r = (lib.get("capabilities") or {}).get("two_cores") or {}
    if lib.get("two_cores_documented"):
        return "tested on SPSC" if sm else None
    if r.get("value") == "another configuration":
        return ("SPSC: see " + short_conf(r["config"]) if r.get("row") else
                "tested on SPSC" if sm and lib.get("two_cores_docs") else "SPSC: " + r["config"] + ": not measured")
    if not sm:
        return None
    if lib.get("two_cores_docs"):
        return "tested on SPSC"
    return "SPSC: " + ("its documentation: one core" if r.get("value") == "no" else "not in its documentation")


def summary_line(paths):
    """A count's unit summary in the cell's "more" (compare.js summaryLine): the summary's path, and its line that the
    runs' records are not in this release."""
    out = ["the test's summary: "]
    for i, p in enumerate(paths):
        out += ([", "] if i else []) + [p]
    return out + [" (the runs' records are not in this release)"]


def count_cell(x):
    """compare.js countCell: a count of a stress test, 0 in bold"""
    return [_runs_text(x)] if x["errors"] else ["0", " in " + js_str(x["runs"]) + " runs"]


def mode_stress_cell(lib, cnt, also=None, mode=None):
    """A mode's count in the two-interrupt test on this board (compare.js modeStressCell): the form whose speeds the
    view shows; the row's other forms in that mode's runs and the summary in the cell's "more"."""
    c = count_cell(cnt)
    if lib["mp"].get("other_code") or cnt["form"].endswith(" OneCoreLock"):
        c.append(cnt["form"])
    if cnt.get("exact_order_check"):
        c.append("exact order check")
    more = ["also in these runs: " + x["form"] + ", " + _runs_text(x) for x in also or []]
    if cnt.get("not_valid_starved"):
        more.append(starved_line(cnt))
    more += summary_line([cnt["summary"]])
    if cnt.get("earlier"):
        more += [earlier_line(cnt["earlier"])] + summary_line([cnt["earlier"]["summary"]])
    if cnt.get("exact_rerun"):
        x = cnt["exact_rerun"]
        more += [("run again under the exact order check: " if mode == "SPMC" else "run again, " + x["measured"] + ": ") +
                 _runs_text(x) + ("; " + starved_line(x) if x.get("not_valid_starved") else "")] + \
            summary_line([x["summary"]])
    return c + ["more"] + more


def earlier_line(x):
    """compare.js earlierLine: the earlier SPMC order check's errors where the exact check's run has none"""
    n = re.sub(r";.*$", "", re.sub(r"^order errors under the earlier check: ", "", x.get("note") or ""))
    return ("the earlier order check, " + x["measured"] + ": " + _runs_text(x) + ", " + n +
            ": that check's limit (method page, change log), not counted")


def starved_line(x):
    """compare.js starvedLine"""
    return _runs(x["not_valid_starved"]) + " not valid: starved (the library did not finish at this interrupt rate)"


def two_cores_mode_cell(lib, sm, mode, board):
    """The two-cores cell in a producer/consumer view (the reviewer, 2026-12-09): a count of that mode on two cores where
    the row was measured so (pxq CrossCore with OneCoreLock), else none; the sub line names what the row's count or
    reading is of (compare.js twoCoresModeCell)."""
    m2 = ((lib["mp"].get("stress_two_cores") or {}).get(board) or {}).get(mode)
    if m2:
        return mode_stress_cell(lib, m2, mode=mode)
    t = two_cores_spsc(lib, sm)
    c = [mode + ": not measured on two cores"] + ([t] if t else [])
    tres = ((lib.get("capabilities") or {}).get("two_cores") or {}).get("result")
    if sm and lib.get("two_cores_documented") and tres and tres.get("records"):
        c += ["more", "the stress test's records: ", tres["records"]] + ([" [" + tres["note"] + "]"] if tres.get("note") else [])
    return c


def version_line(lib, tools):
    """The row's version line as the page shows it (compare.js versionLine): "<version> · tools vX.Y", and the owner's mark
    on it in words (a text of its own); the commit and the version's notes are in "more"."""
    v = lib["version"].split(", ")[0] if lib.get("version") else js_str(lib["commit"])
    return [v + (" · " + tools[2:] if tools else "") + (" · " if lib.get("own") else "")] + (["⚠ owner's library"] if lib.get("own") else [])


def row_line(lib, st, r):
    """At most one short visible line under the name, only to tell the row from another of its library (rowLine)."""
    mode = mp_mode(st)
    if mode:
        return (mode + ": not on this board's core" if r["nomode"] else
                mode + " mode" + ("" if lib["mp"].get("other_code") else ", the same code as SPSC"))
    if form_of(lib, st):
        return "speeds: its two-core form " + short_conf(lib["two_cores_form"]["config"])
    if lib.get("single_context") and "single-context" not in lib["name"]:
        return "single-context variant (no ISR safety claimed)"
    if (lib.get("not_available") or {}).get(st["board"]):
        return "not measured on this board"
    return None


def more_lines(D, st, lib):
    """What goes in the row's "more" before its documentation's readings (compare.js moreLines)."""
    out, vn = [], lib["version"].split(", ")[1:] if lib.get("version") else []
    if lib.get("version"):
        out.append("commit " + js_str(lib["commit"]) + ("; " + ", ".join(vn) if vn else ""))
    if lib.get("own"):
        out.append(OWN_TEXT)
    if lib.get("contract_tested_version"):
        out.append("One-core contract column: checked on v" + lib["contract_tested_version"] + ", not on " +
                   js_str(lib.get("version")))
    if lib.get("size_tested_version"):
        out.append("Code / RAM column: measured on v" + lib["size_tested_version"] + ", not on " +
                   js_str(lib.get("version")))
    if lib.get("boards_only"):
        names = [next((b["name"] for b in D["boards"] if b["id"] == i), i) for i in lib["boards_only"]]
        out.append("tested on " + ", ".join(names) + " only: " + js_str(lib.get("boards_only_why")))
    if lib.get("unsafe_by_own_docs"):
        out.append("not ISR-safe in this configuration by its own documentation")
    if lib.get("no_concurrency_claim"):
        out.append("its documentation makes no statement on concurrency: results observed")
    if form_of(lib, st):
        out.append("its form for two cores, " + lib["two_cores_form"]["config"] + ", is a configuration of its own")
    if (lib.get("not_available") or {}).get(st["board"]):
        out.append(lib["not_available"][st["board"]])
    return out


def tags(D, st, r):
    """The lines under a library's name after its version line, as the page words them: at most one visible line, then
    "more" and the lines in that fold (the owner, 2026-12-09)."""
    lib, mode = r["lib"], mp_mode(st)
    one = row_line(lib, st, r)
    out = [one] if one else []
    fold = more_lines(D, st, lib)
    sr = (lib.get("capabilities") or {}).get("several") or {}
    if not lib.get("mp") and sr.get("value") == "another configuration":
        fold.append("more than one producer or consumer: " + other_conf(sr) + ("" if sr.get("row") else ", not measured"))
    elif not lib.get("mp") and sr.get("value") == "with the application's lock":
        fold.append("more than one producer or consumer: " + app_lock(sr))
    ao = also_offers(lib)
    if ao:
        fold.append(ao)
    mp = lib.get("mp")
    if mp:
        fold.append("also " + ("" if all(m in mp["via"] for m in mp["modes"]) else ", ".join(mp["modes"]) + ": ") + mp["via"] +
                    ("; one core" if mp["cores"] < 2 else "; also two cores") +
                    ("; speeds shown are for SPSC, choose a mode above for its speeds" if not mode and mp.get("other_code") else ""))
        li = (mp.get("lock_isr") or {}).get(st["board"]) if mode else None
        if li:   # the lock form, the configuration this view shows, in the ISR test (compare.js)
            fold.append("the lock form in the ISR test (SPSC): " + _runs_text(li) +
                        ("; " + _runs(li["not_counted"]) + " not counted: starved by the interrupt load" if li.get("not_counted") else ""))
            fold += summary_line([li["summary"]])
    if fold:
        out += ["more"] + fold
    return out


def _speed_cell(v, rng, fmt):
    cell = [fmt(v) if v else "–"]
    if v and rng and fmt(rng[0]) != fmt(rng[1]):
        cell.append(fmt(rng[0]) + "–" + fmt(rng[1]))
    return cell


def _runs(n):
    return js_str(n) + (" runs" if n > 1 else " run")


def tools_text(t):
    """The tools tag as the page shows it: "tools v1.0" for tools-v1.0 (compare.js toolsText)."""
    return "tools " + t[len("tools-"):] if t.startswith("tools-") else t


def tools_cell(D, st, lib):
    """Version 2's numbers: the library's tools version; version 1's: the archive (compare.js toolsOf)."""
    if two(st):
        return ", " + tools_text(lib["tools"]) if lib.get("tools") else ""
    b = board_of(D, st)
    return ", archive v1" if b and (b.get("bench") or {}).get("tools") else ""


def page_cells(D, st, r):
    """The texts of one table row, cell by cell, exactly as compare.html shows them."""
    lib, s = r["lib"], r["s"]
    cells = [[lib["name"]] + version_line(lib, tools_cell(D, st, lib)) + tags(D, st, r)]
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
    c = [num(z["flash"]) + " / " + num(z["ram"]) if z else "–"]
    if z and z.get("heap"):
        c.append("+ heap")
    cells.append(c)
    sb, nic = lib["stress"].get(st["board"]), lib.get("no_interrupt_checks")
    if nic:
        c = ["not applicable", nic["why"] + " (" + nic["where"] + ")"]
    elif mp_mode(st):   # the SPSC count is not this mode's: the mode's own count where it was tested, else no number
        ms = None if r["nomode"] else ((lib["mp"].get("stress") or {}).get(st["board"]) or {}).get(mp_mode(st))
        m2 = None if r["nomode"] else ((lib["mp"].get("stress_two_cores") or {}).get("pico2") or {}).get(mp_mode(st))
        if ms:
            c = mode_stress_cell(lib, ms, ((lib["mp"].get("stress_also") or {}).get(st["board"]) or {}).get(mp_mode(st)),
                                 mp_mode(st))
        elif m2:
            c = two_cores_pointer(m2, "Pico 2, " + re.sub(r"^(MPSC|SPMC), ", "", m2["form"]), summary_line([m2["summary"]]))
        else:
            on = stress_on(lib, st, r["nomode"])
            c = [tested_on(on) if on else "not tested"]
    elif not sb and two_cores_only(lib):
        tr2 = ((lib.get("capabilities") or {}).get("two_cores") or {}).get("result") or {}
        more = []
        if tr2.get("records"):
            more += ["the stress test's records: ", tr2["records"]] + ([" [" + tr2["note"] + "]"] if tr2.get("note") else [])
        if tr2.get("one_core"):
            more.append("also run on one core in the same campaign: " + _runs_text(tr2["one_core"]))
        c = two_cores_pointer(two_cores_only(lib), "Pico 2", more)
    elif not sb:
        c = ["not tested"]
    elif lib.get("no_concurrency_claim"):
        c = ["observed: " + (num(sb["errors"]) + " errors in " + js_str(sb["runs_with_errors"]) + " of " + js_str(sb["runs"])
                             + " runs" if sb["errors"] else "0 errors in " + js_str(sb["runs"]) + " runs")]
    elif sb["errors"]:
        c = [num(sb["errors"]) + " in " + js_str(sb["runs_with_errors"]) + " of " + js_str(sb["runs"]) + " runs"]
    else:
        c = ["0", " in " + js_str(sb["runs"]) + " runs"]
        if r["state"] == "errors":
            c.append("errors on another board")
    if not mp_mode(st) and not nic and sb and lib.get("stress_tested_commits"):
        c.append(stress_tested(lib))
    if not mp_mode(st) and sb and sb.get("not_counted"):
        c.append(_runs(sb["not_counted"]) + " not counted: starved by the interrupt load")
    if not mp_mode(st) and not nic and sb and (lib.get("stress_summaries") or {}).get(st["board"]):
        c += ["more"] + summary_line(lib["stress_summaries"][st["board"]])
    cells.append(c)
    sm = lib["smp"].get("pico2")
    if mp_mode(st):
        c = two_cores_mode_cell(lib, sm, mp_mode(st), "pico2")   # the column is the Pico 2's in every view
    elif not lib.get("two_cores_documented"):
        c = two_cores_cell(lib, sm)
    elif not sm:
        c = ["–"]
    elif sm["errors"]:
        c = [num(sm["errors"]) + " in " + js_str(sm["runs_with_errors"]) + " of " + js_str(sm["runs"]) + " runs"]
    else:
        c = ["0", " in " + js_str(sm["runs"]) + " runs"]
    tres = ((lib.get("capabilities") or {}).get("two_cores") or {}).get("result")
    if not mp_mode(st) and sm and lib.get("two_cores_documented") and tres and tres.get("records"):   # its records, in the cell's "more"
        c += ["more", "the stress test's records: ", tres["records"]] + ([" [" + tres["note"] + "]"] if tres.get("note") else [])
    if not mp_mode(st) and sm and lib.get("two_cores_documented") and sm.get("not_counted"):
        c.append(_runs(sm["not_counted"]) + " not counted: starved")
    cells.append(c)
    g = genmc_res(lib, st)
    cells.append([g["text"] if g and g.get("text") else tested_on(g["on"]) if g else "not tested"])
    ct = contract_of(lib, st)
    if ct and lib.get("no_concurrency_claim"):
        c = ["observed: " + ("passes" if ct["verdict"] == "pass" else "fails"), num(ct["trials"]) + " trials"]
    elif ct:
        c = [ct["verdict"], num(ct["trials"]) + " trials"]
        rc = lib["contract"].get("MPSC reserve/commit") if mp_mode(st) == "MPSC" else None
        if rc:
            c.append("reserve/commit: " + rc["verdict"] + ", " + num(rc["trials"]) + " trials")
    elif lib.get("no_interrupt_checks"):
        c = ["not applicable"]   # the stress cell gives the reason (compare.js)
    elif lib.get("single_context"):
        c = ["not claimed"]
    else:
        on = contract_on(lib, st) if not form_of(lib, st) else []
        c = [tested_on(on) if on else "not tested"]
    cells.append(c)
    return cells


def header(st):
    cols = [COLS[0], ("score", "Score (your weights)")] + COLS[1:] if weighted(st) else COLS
    return [label + ((" ▲" if st["dir"] > 0 else " ▼") if key and st["sort"] == key else "") for key, label in cols]


def count_text(D, st, n, sup=0):
    """The line under the table; sup: the number of supported rows (supported_rows)."""
    mode = mp_mode(st)
    return (f"{n} of {len(D['libs'])} configurations shown" + (f"; {sup} supported, not tested" if sup else "") +
            (". Speeds: each library's " + mode + " mode, one caller at a time" if mode else ""))


def source_text(D, st):
    """Which records the numbers of this view come from (the line under the table)."""
    b, mode = board_of(D, st), mp_mode(st)
    bench, rust = b["bench"], b.get("rust_bench")
    if two(st):
        b2 = b["bench2"]
        t = (b["name"] + " (" + b["core"] + ", " + js_str(b2["clock_mhz"]) + " MHz). " +
             (b2["method_text"] + " " if b2.get("method_text") else "") + "Speed: " +
             "benchmark version 2, each configuration in an image of its own (" + js_str(b2["records"]) + ", commit " +
             b2["commit"] + ", " + js_str(b2["passes"]) + " passes" + (", measure " + b2["measure"] if b2.get("measure") else "") + "), " + b2["compiler"] + " " + b2["opt"] + " (Rust: " + b2["rustc"] +
             ", same opt-level), code in flash" + (", library code that is not inlined at least " + js_str(b2["far_bytes"]) +
             " bytes from its caller" if b2.get("far_bytes") else "") + "; small numbers: lowest and highest mean " +
             "with the image at " + str(len(b2["placements"])) + " placements. No other library's code is in the image, " +
             "so with a cache this is the best case")
        return _source_tail(D, b, t)
    if mode:
        speed = b["mp_bench"]["record"] if b.get("mp_bench") else "no record of the modes on this board"
    else:
        speed = (bench["record"] + (" and, for the Rust libraries, " + rust["record"] if rust else "") +
                 ("; for Nordic's nrf_ringbuf, " + b["nordic_bench"]["record"] if b.get("nordic_bench") else ""))
    speed += " (" + bench["tools"] + ")" if bench.get("tools") else ""   # version 1's records: the archive
    t = (b["name"] + " (" + b["core"] + ", " + js_str(b["clock_mhz"]) + " MHz). Speed: " + speed + ", " +
         bench["compiler"] + " " + bench["opt"] +
         (" (Rust: " + rust["rustc"].split(" (")[0] + ", same opt-level)" if rust and rust.get("rustc") else "") +
         ", code in flash")
    pl = bench.get("placement")
    if not mode and pl:
        t += ("; small numbers: lowest and highest mean with the library code at " + str(len(pl["shifts"])) +
              " placements (moved by " + js_str(pl["shifts"][0]) + " to " + js_str(pl["shifts"][-1]) + " bytes)")
    return _source_tail(D, b, t)


def _source_tail(D, b, t):
    if b.get("size"):
        t += ". Code and RAM: " + b["size"]["record"] + (" (" + b["size"]["tools"] + ")" if b["size"].get("tools") else "")
    t += ". ISR stress: "
    st = b.get("stress")
    t += (js_str(st["valid_runs"]) + " valid runs"
          + (" in " + js_str(st["parts"]) + " parts, each library in one" if st.get("parts") else "")
          + ", campaign " + st["campaign"]) if st else "no campaign"
    t += "."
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
