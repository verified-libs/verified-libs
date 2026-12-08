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
site/data/libs.json (the release gate runs it after the generators)"""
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
    elif sr.get("value") == "with the application's lock":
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
    r = cap.get("two_cores") or {}
    if not l.get("two_cores_documented"):
        if r.get("value") == "another configuration":
            p.append(("two cores", other(r)))
            if r.get("quote"): p.append(("two cores", "its documentation: " + r["quote"]))
        elif l.get("two_cores_docs") and r.get("text"):
            p.append(("two cores", r["text"]))
    if l.get("genmc"): p.append(("genmc", l["genmc"]))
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
p = os.path.join(ROOT, "site/data/libs.json")
if not os.path.exists(p):
    print("note: no site/data/libs.json in this tree (made by site/gen_libdata.py): the rows were not read")
else:
    libs = json.load(open(p, encoding="utf-8"))["libs"]
    for l in libs:
        f = twice(l)
        check(f"{l['name']}: each fact once", not f, "; ".join(f))
    for k, n in sorted(ALLOWED):
        check(f"ALLOWED row still on the page: {k}", any(l["name"] == k for l in libs))
print(f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
