#!/usr/bin/env python3
"""Each fact once per row on the ring buffers' comparison page (the owner, 2026-12-08): the texts site/compare.js shows
in a row (its name cell with the tags and the fold "more", the licence note, the stress, two-cores, GenMC and contract
cells), read here from site/data/libs.json as compare.js builds them in its default view, must not name the same thing
twice: a C++ name (a::b), a macro (A_B), an identifier (a_b, CamelCase), a quoted phrase or one of the PHRASES below in
two places of one row. The rules of compare.js that keep it so (R1 to R3) are checked in its source too.
ALLOWED: what the owner kept (2026-12-08), each a different fact under the same name: pxq's CrossCore forms (its
two-core form in the two-cores cell, its MPSC form in the fold, beside the plain MPSC topology); ETL queue_mpmc_mutex's
etl::mutex as the modes' means (fold) and as the stress cell's reason, and its spin lock as what an RTOS lock replaces
(fold) and that reason; micoring's single-context mode named by an overwrite call it offers.
Usage: python3 -I site/test_compare_once.py   exit 1 on a fact twice in a row; 0 with a note when the tree has no
site/data/libs.json (the release gate runs it after the generators)
The Pico 2 two-cores cell (the owner, 2026-12-08): the value first, each visible line at most 45 characters, no plain
"no"; records, quotes and long readings in the cell's "more" (two_cores() mirrors compare.js's twoCoresCell). In a
producer/consumer view (the reviewer, 2026-12-09) its first line is "<mode>: not measured on two cores", the sub line
where the row was tested ("tested on SPSC", no count: a result stands only on the configuration it was measured on, the
owner, 2026-12-09) or its SPSC reading ("SPSC: ..."), both at most 45 characters (two_cores_mode()). The GenMC cell
in the default view names the configurations a result is of when they are not SPSC (genmc())."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PHRASES = ("single-context", "critical section", "spin lock", "block time")
ALLOWED = {("pxq RingBuffer_PackedState", "Topology::CrossCore"), ("pxq Topology::None, single-context", "Topology::CrossCore"),
           ("pxq RingBuffer_PackedState", "Topology::MPSC"), ("pxq Topology::None, single-context", "Topology::MPSC"),
           ("ETL queue_mpmc_mutex", "etl::mutex"), ("ETL queue_mpmc_mutex", "spin lock"),
           ("micoring default, single-context", "single-context")}
TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:::[A-Za-z_][A-Za-z0-9_]*)+|\b[A-Z][A-Z0-9]*_[A-Z0-9_]+\b|\b[a-z]+_[a-z0-9_]+\b"
                   r"|\b[A-Z][a-z]+(?:[A-Z][a-z0-9]+){2,}\b|“[^”]{12,}”")
bad = 0


def check(label, ok, detail=""):
    global bad
    print(f"{'ok  ' if ok else 'FAIL'} {label}" + (f": {detail}" if detail and not ok else ""))
    bad += not ok


def other(r):
    return ("another configuration (" + r["config"] + ")" + (", a row of its own" if r.get("row") else
            ", in the producer/consumer modes" if r.get("modes") else
            ", timed as a configuration of its own: choose two cores above" if r.get("form") else ""))


def runs(x):
    return f"{x['errors']:,}".replace(",", " ") + f" in {x['runs_with_errors']} of {x['runs']} runs" if x["errors"] else f"0 in {x['runs']} runs"


def two_cores(l):
    """The Pico 2 two-cores cell as compare.js's twoCoresCell builds it: (the visible lines, the lines in its "more")."""
    sm = (l.get("smp") or {}).get("pico2")
    r = (l.get("capabilities") or {}).get("two_cores") or {}
    if l.get("two_cores_documented"):
        return ([runs(sm)] if sm else ["–"]), []
    obs = "observed: " + runs(sm) if sm and l.get("two_cores_docs") else None
    if r.get("value") == "another configuration":
        res, more = r.get("result"), []
        if res:
            vis = [runs(res), "as " + re.sub(r"^.*::", "", re.sub(r"<.*$", "", r["config"]))]
            more = ["the stress test's records: " + res["records"] + (f" [{res['note']}]" if res.get("note") else ""),
                    "its speeds: choose two cores above" if r.get("form") else "its speeds: not measured"]
        elif r.get("row"):
            vis = ["see " + re.sub(r"^.*::", "", re.sub(r"<.*$", "", r["config"]))] + (["this one, " + obs] if obs else [])
        else:
            vis = [obs, r["config"] + ": not measured"] if obs else [r["config"] + ": not measured"]
        return vis, more + (["its documentation: " + r["quote"]] if r.get("quote") else [])
    if not sm:
        return ["–"], []
    if l.get("two_cores_docs"):
        txt = "its documentation: one core" if l["two_cores_docs"] == "restricted" else r.get("text") or "not in its documentation"
        if len(txt) > 40 and ": " in txt:
            return [obs, txt.split(": ")[0]], [txt]
        return [obs, txt], []
    return ["its documentation: one core" if r.get("value") == "no" else "not in its documentation"], []


def two_cores_mode(l, mode):
    """The two-cores cell's visible lines in a producer/consumer view (compare.js twoCoresModeCell, the reviewer,
    2026-12-09): the mode not measured on two cores, then what the row's count or reading is of, SPSC."""
    sm = (l.get("smp") or {}).get("pico2")
    r = (l.get("capabilities") or {}).get("two_cores") or {}
    if l.get("two_cores_documented"):
        t = "tested on SPSC" if sm else None
    elif r.get("value") == "another configuration":
        t = ("SPSC: see " + re.sub(r"^.*::", "", re.sub(r"<.*$", "", r["config"])) if r.get("row") else
             "tested on SPSC" if sm and l.get("two_cores_docs") else "SPSC: " + r["config"] + ": not measured")
    elif not sm:
        t = None
    else:
        t = "tested on SPSC" if l.get("two_cores_docs") else "SPSC: " + ("its documentation: one core" if r.get("value") == "no"
                                                                          else "not in its documentation")
    return [mode + ": not measured on two cores"] + ([t] if t else [])


def genmc(l):
    """The GenMC cell in the default view (compare.js genmcRes): the row's result where it is of SPSC (libs-meta
    genmc_of), else the configurations it is of, or "not tested"."""
    of, own = l.get("genmc_of") or ["SPSC"], (l.get("mp") or {}).get("genmc") or {}
    if l.get("genmc") and "SPSC" in of:
        return l["genmc"]
    on = [x for x in ("SPSC", "MPSC", "SPMC", "MPMC") if (l.get("genmc") and x in of) or own.get(x)]
    return "tested on " + ", ".join(on) if on else "not tested"


def parts(l):
    """The row's texts in compare.js's default view, each a separate place (the version line left out)."""
    p = [("name", l["name"])]
    if l.get("unsafe_by_own_docs"): p.append(("tag", "not ISR-safe in this configuration by its own documentation"))
    if l.get("no_concurrency_claim"): p.append(("tag", "its documentation makes no statement on concurrency: results observed"))
    if l.get("single_context") and "single-context" not in l["name"]:   # R1
        p.append(("tag", "single-context variant (no ISR safety claimed)"))
    cap = l.get("capabilities") or {}
    sr = cap.get("several") or {}
    if not l.get("mp") and sr.get("value") == "another configuration":
        p.append(("more", "more than one producer or consumer: " + other(sr)))
    elif not l.get("mp") and sr.get("value") == "with the application's lock":   # the mp line says it (2026-12-09)
        p.append(("more", "more than one producer or consumer: no; its documentation: only with the application's own lock ("
                  + sr["config"] + ", " + sr["where"] + ")"))
    if l.get("also_offers"):
        p.append(("more", "also offers, not measured: " + "; ".join(x["what"] for x in l["also_offers"])))
    if l.get("mp"):
        m = l["mp"]
        head = "" if all(x in m["via"] for x in m["modes"]) else ", ".join(m["modes"]) + ": "   # R2
        p.append(("more", "also " + head + m["via"]))
    if l.get("license_note"): p.append(("licence", l["license_note"]))
    nic = l.get("no_interrupt_checks")
    if nic: p.append(("stress", "not applicable: " + nic["why"] + " (" + nic["where"] + ")"))
    p += [("two cores", x) for x in two_cores(l)[0]] + [("two cores, more", x) for x in two_cores(l)[1]]
    p.append(("genmc", genmc(l)))
    if nic and not l.get("contract"): p.append(("contract", "not applicable"))   # R3: the stress cell gives the reason
    elif not l.get("contract") and l.get("single_context"): p.append(("contract", "not claimed"))
    return p


def twice(l):
    seen, out = {}, []
    for i, (where, text) in enumerate(parts(l)):
        keys = {k.split("<")[0] for k in TOKEN.findall(text)} | {ph for ph in PHRASES if ph in text}
        for k in keys:
            if k in seen and seen[k][0] != i and (l["name"], k) not in ALLOWED:
                out.append(f"{k!r} in {seen[k][1]} and in {where}")
            seen.setdefault(k, (i, where))
    return out


src = open(os.path.join(HERE, "compare.js"), encoding="utf-8").read()
check("R1 in compare.js: no single-context tag when the name says it", "l.single_context && !/single-context/.test(l.name)" in src)
check("R2 in compare.js: the modes' label left out when the line names them",
      "l.mp.modes.every(function (m) { return l.mp.via.indexOf(m) >= 0; })" in src)
check("R3 in compare.js: the contract cell without the stress cell's reason",
      'cc = el("td", "not applicable", "mute")' in src and "its lock is not for an interrupt" not in src)
check("compare.js: in a producer/consumer view the two-cores cell is twoCoresModeCell",
      "if (mpMode()) tc = twoCoresModeCell(l, sm);" in src and 'mpMode() + ": not measured on two cores"' in src)
check("compare.js: a result of another configuration is named, not shown (the owner, 2026-12-09)",
      "function testedOn(on)" in src and 'testedOn(gr.on)' in src and "testedOn(contractOn(l))" in src
      and "testedOn(stressOn(l, r.nomode))" in src and "SPSC: \" + t" not in src)
check("compare.js: a supported row has no number, no verdict, no colour",
      '"supported, not tested: " + (mpMode() || "SPSC")' in src and '"its documentation: " + x.line' in src and 'for (var i = 3; i < COLS.length; i++) tr.appendChild(el("td", "–", "mute"));' in src)
check("compare.js: under a name the version line and at most one short line (rowLine); the rest in more (the owner, 2026-12-09)",
      "name.appendChild(versionLine(l, toolsOf(l)));" in src and "var one = rowLine(l, r);" in src
      and "var fold = moreLines(l)" in src and '"⚠ owner\'s library"' in src)
check("compare.js: no application's-lock line in the fold when the mp line says it",
      'else if (!l.mp && sr.value === "with the application\'s lock")' in src)
p = os.path.join(ROOT, "site/data/libs.json")
if not os.path.exists(p):
    print("note: no site/data/libs.json in this tree (made by site/gen_libdata.py): the rows were not read")
else:
    libs = json.load(open(p, encoding="utf-8"))["libs"]
    READS = {"name", "single_context", "two_cores_documented", "two_cores_docs", "smp", "capabilities", "also_offers", "mp",
             "no_interrupt_checks", "contract", "genmc", "license_note"}   # what the checks below read, on every row
    for l in libs:
        check(f"{l['name']}: the fields compare.js reads are there", READS <= set(l), ", ".join(sorted(READS - set(l))))
    for l in libs:
        f = twice(l)
        check(f"{l['name']}: each fact once", not f, "; ".join(f))
    for l in libs:
        vis = two_cores(l)[0]
        check(f"{l['name']}: the two-cores cell reads at a glance ({' / '.join(vis)})",
              max(len(x) for x in vis) <= 45 and not re.match(r"no\b", vis[0]), "longer than 45 characters or a plain no")
    for l in libs:
        for mode in (l.get("mp") or {}).get("modes", []):
            vis = two_cores_mode(l, mode)
            check(f"{l['name']}, {mode} view: no two-core count in it ({' / '.join(vis)})",
                  max(len(x) for x in vis) <= 45 and not any(re.search(r"\d+ in \d+|^observed", x) for x in vis),
                  "a count, or longer than 45")
    for k in sorted({k for k, _ in ALLOWED}):
        check(f"ALLOWED row still on the page: {k}", any(l["name"] == k for l in libs))
print(f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
