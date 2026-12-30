#!/usr/bin/env python3
"""The tables of the timers results page (site/content/results-timers.md, between its markers), from the kind's
data (site/timers_data.py: each configuration's own files, use.json and results/*.json, the same files as the
comparison page's), and the texts both write (the cells of the interrupt sweep, the bytes, the cycles).

What a row shows, per scenario (S1: the timer interrupt runs the expiry while main starts or stops; S2: the
interrupt starts or stops), in the class the library's documentation gives it, never as a score:
  - within its documentation, and ours: "passed" with the trials, or what failed (a finding);
  - a control of ours: caught, or not;
  - not applicable, with the reason its use file gives: a library is tested only in the use its documentation
    covers (the reviewer's ruling, 2026-12-12), and one whose expiry runs in the main loop has no S1;
and, where the configuration takes interrupts off as built (its use file's masks), the longest time an interrupt
waited (cache off and on), and how many of the configuration's instructions an interrupt landed on.

And the bytes of the one-context series (between the page's second pair of markers): per board and configuration,
flash, static RAM and RAM per alarm against a null image, and the kernel stubs counted apart. And its cycles (between
the third pair): per board and operation, each configuration's cycles per call at 1, 10 and 100 pending alarms, cache
on and off, as the range of the means over the eight placements, first pass, and our reference without a lock timed
in the same images as the last row. And what each library documents of each point (its use file's contract and
scenarios). The rows: the libraries by name, then ours.
Usage: python3 -I site/timers_tables.py [--write|--check site/content/results-timers.md]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import crc_tables   # noqa: E402  (the board order)
import verdicts   # noqa: E402  (the colour of a verdict cell)
import kindgen   # noqa: E402  (the results page's writer, a row's tools version)
import library_parts as P   # noqa: E402  (the library pages' sentences and cells)


def tc(adapter):
    """A results table's Tools cell for a timers configuration ("" when the tree has no RELEASE: no column)."""
    return kindgen.tools_md("timers", adapter)


def th():
    """The Tools column's head and its separator part ("" without a RELEASE)."""
    return kindgen.tools_head("timers", "adapter_ref")

MARK_A, MARK_B = "<!-- table:timers -->\n", "<!-- /table:timers -->"
PAGE = "site/content/results-timers.md"
MARK_SA, MARK_SB = "<!-- table:timers-sizes -->\n", "<!-- /table:timers-sizes -->"
MARK_CA, MARK_CB = "<!-- table:timers-cycles -->\n", "<!-- /table:timers-cycles -->"
SIZE_REF_NAME = "reference sorted list, no lock (ours; the baseline in every image)"
# the operations of the one-context series (kinds/timers/bench/costdecode.py OPS), in the page's order; a
# configuration has only its own
OPS = [("start_first", "start: the new alarm due first"), ("start_middle", "start: the new alarm due in the middle"),
       ("start_last", "start: the new alarm due last"), ("stop_first", "stop: of the alarm due first"),
       ("stop_middle", "stop: of the alarm in the middle"), ("stop_last", "stop: of the alarm due last"),
       ("expire_nothing_due", "expiry: a tick with nothing due (a periodic tick)"),
       ("expire_one_due", "expiry: one alarm due"),
       ("poll_nothing_due", "poll: nothing due (an expiry in the main loop)"), ("poll_one_due", "poll: one alarm due")]
CYCLE_NS = [1, 10, 100]
CYCLE_REF_NAME = "reference sorted list, no lock (ours; timed in the same images)"
COST_REF_NAME = "reference sorted list, no lock (ours; in every image)"   # the comparison page's one-context view
CLASS_TEXT = {"within": "within its documentation", "ours": "ours", "control": "our control",
              "outside": "outside its documentation"}
# the points of a use file's contract as the page names them
POINT_TEXT = {"stop": "stop's answer"}
# what a reader needs to know of a configuration's flash, said wherever its flash is shown
FLASH_NOTE = {"adapter_wheel_machines": "8,080 bytes of the flash are the empty wheel for 128 alarms, which our adapter "
                                        "copies into RAM at the start."}


def size_cells(z):
    """the texts of one row's bytes: flash, static RAM, RAM per alarm (with our adapter's own storage per alarm
    named apart), and the kernel stubs counted apart: their bytes; "named, not linked" for stubs the library names
    that the linker left out (apart_not_linked); "–" only where it names none"""
    per = str(z["ram_per_alarm_bytes"]) + (f" + {z['adapter_per_alarm_bytes']} (our adapter)"
                                           if z.get("adapter_per_alarm_bytes") else "")
    stubs = [f"{z[k]} {w}" for k, w in (("stub_code_bytes", "code"), ("stub_ram_bytes", "RAM")) if z.get(k)]
    unlinked = any(w == "stub" for w, _ in z.get("apart_not_linked") or [])
    text = ", ".join(stubs) + ("; others named, not linked" if unlinked else "") if stubs else \
        "named, not linked" if unlinked else "–"
    return {"flash": str(z["flash_bytes"]), "ram_static": str(z["ram_static_bytes"]), "ram_per_alarm": per,
            "stubs": text}


range_text = kindgen.rtext   # a range in whole cycles, as the tables write it


slug, fold = kindgen.slug, kindgen.fold


def board_name(r):
    """the page's name of a board (crc_tables.PAGE_ORDER) and its longer description"""
    d = r.get("board_decoded") or r["board"]
    for b in crc_tables.PAGE_ORDER:
        if d.startswith(b):
            return b, d
    return d, d


def _seen(v):
    return {k: n for k, n in (v.get("faults") or {}).items() if n}


def scen_tone(v):
    """the colour of one scenario's cell (site/verdicts.py), from its result's values: passed, nothing observed or
    caught; observed outside the documentation; a failure or a control not caught"""
    k, verdict = v["class"], v.get("verdict", "–")
    return verdicts.tone(k, not _seen(v) if k == "outside" else verdict == "caught" if k == "control" else verdict == "pass")


def scen_short(v, use=None):
    """the short form of a scenario's cell, for the comparison page's one-context view (as compare-pools' last
    column): the verdict and the few words it needs, no trial counts; the class where it is not within"""
    k, verdict, seen = v["class"], v.get("verdict", "–"), sorted(_seen(v))
    if k == "outside":
        return (f"observed: {'; '.join(seen)}" if seen else "nothing observed") + f" ({CLASS_TEXT[k]})"
    if k == "control":
        return ("caught" if verdict == "caught" else "NOT CAUGHT") + f" ({CLASS_TEXT[k]})"
    text = "passed" if verdict == "pass" else "FAIL: " + "; ".join(seen)
    return text + (f" ({CLASS_TEXT[k]})" if k == "ours" or verdict != "pass" else "")


def scen_body(v):
    """the cell of one scenario without its class: its verdict, its trials"""
    k, verdict, trials, seen = v["class"], v.get("verdict", "–"), v["trials"], _seen(v)
    if k == "outside":
        return (f"observed in {sum(seen.values())} of {trials} trials: " + "; ".join(sorted(seen))) if seen else \
            f"nothing observed in {trials} trials"
    if k == "control":
        return f"caught in {sum(seen.values())} of {trials} trials" if verdict == "caught" else "NOT CAUGHT"
    return f"passed, {trials} trials" if verdict == "pass" else \
        f"FAIL: {sum(seen.values())} of {trials} trials: " + "; ".join(sorted(seen))


def scen_cell(v, scen, rel, use=None):
    """the cell of one scenario: its verdict in its class, linked to the record where rel is given"""
    body = scen_body(v)
    return f"[{body}]({rel}) ({CLASS_TEXT[v['class']]})" if rel else f"{body} ({CLASS_TEXT[v['class']]})"


def wait_cell(vs):
    """the longest wait of an interrupt because the configuration had interrupts off, cache off / on, over its
    scenarios' results"""
    out = []
    for cache in ("off", "on"):
        w = [v["irq_wait_cycles"][cache] for v in vs if (v.get("irq_wait_cycles") or {}).get(cache) is not None]
        out.append(str(max(w)) if w else "–")
    return " / ".join(out)


def swept(v):
    """what an isr result's sweep was, per cache state: the numbers of pending alarms, and the step between the places
    tried (1: an interrupt at every cycle). A result that does not say it swept up to its n_max at every cycle, the same
    with the cache off and on"""
    return v.get("swept") or {c: {"n": [n for n in CYCLE_NS if n <= v["n_max"]], "step": 1} for c in ("off", "on")}


def _alarms(ns):
    return "1 pending alarm" if ns == [1] else ", ".join(map(str, ns[:-1])) + f" and {ns[-1]} pending alarms"


def _state(s):
    return _alarms(s["n"]) + (f", every {s['step']}th cycle" if s["step"] > 1 else "")


def sweep_note(sw):
    """what a row's sweep was, where it is not the whole one (1, 10 and 100 pending alarms at every cycle, the cache off
    and on); None where it is"""
    if all(sw[c] == {"n": CYCLE_NS, "step": 1} for c in ("off", "on")):
        return None
    if sw["off"] == sw["on"]:
        return _state(sw["on"])
    off = _state(sw["off"]).replace(" pending alarms", "").replace(" pending alarm", "")
    return f"cache on: {_state(sw['on'])}; cache off: {off}"


def _thinned(sw):
    return any(s["step"] > 1 for s in sw.values())


def _sweep_words(sw):
    if sw["off"] == sw["on"]:
        return _state(sw["on"]) + (" only" if sw["on"] == {"n": [1], "step": 1} else "") + ", the cache off and on"
    return "; ".join(f"{_alarms(sw[c]['n'])} with the cache {c}, every {'cycle' if sw[c]['step'] == 1 else str(sw[c]['step']) + 'th cycle'}" for c in ("on", "off"))


THINNED_WAIT = "longest wait with the cache off is the longest over the places tried"


def board_sweep(sweeps):
    """(the words after "the sweep at", further sentences, whether each row carries its note) of the sweeps of a board's
    rows. With more than one, every row says its own (sweep_note)"""
    kinds = []
    for sw in sweeps:
        if sw not in kinds:
            kinds.append(sw)
    wait = [THINNED_WAIT[0].upper() + THINNED_WAIT[1:]] if any(map(_thinned, kinds)) else []
    if len(kinds) == 1:
        return _sweep_words(kinds[0]), "".join(f"{w}." for w in wait), False
    same = sorted((sw for sw in kinds if sw["off"] == sw["on"]), key=lambda sw: len(sw["on"]["n"]))
    more = [f"“{sweep_note(sw) or 'No note'}”: at every cycle, the cache off and on." for sw in same if sw["on"]["step"] == 1]
    more += [f"With “every {n}th cycle”, the {THINNED_WAIT}." for n in sorted({s["step"] for sw in kinds for s in sw.values()} - {1})]
    return "the pending alarms each row names", " ".join(more + ["Compare the longest waits of rows with the same alarms."]), True


def cover_cell(v):
    c = v.get("coverage")
    return f"{c[0]} of {c[1]}" if c and c[1] else "–"


def _names(D):
    return {c["adapter"]: c["name"] for c in D["configs"]}


def sizes_block(D, page_dir):
    if not D["sizes"]:
        return "*The bytes have not been measured yet.*\n"
    names, lines = _names(D), []
    for board, z in D["sizes"].items():
        body = [f"{board}, built for `{z['cpu']}` at `{z['opt']}`; RAM per alarm from {z['timer_n']} alarm objects.\n",
                f"| Configuration |{th()[0]} Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |",
                "|---|" + th()[1] + "---:|---:|---:|---:|"]
        for a, c in z["rows"].items():
            name = SIZE_REF_NAME if a == "adapter_ref" else names[a]
            body.append(f"| [{name}]({os.path.relpath(c['record'], page_dir)}) |{tc(a)} {c['flash']} | {c['ram_static']} | {c['ram_per_alarm']} | {c['stubs']} |")
        body.append("")
        for x in z["rows"]:
            if x in FLASH_NOTE:
                body += [f"{names[x]}: {FLASH_NOTE[x]}", ""]
        lines += fold(slug(board) + "-bytes", f"<strong>{board}</strong>: flash and RAM", body)
    return "\n".join(lines)


def cycles_block(D, page_dir):
    if not D["cycles"]:
        return "*The cycles have not been measured yet.*\n"
    names, lines = _names(D), []
    rows_order = [c["adapter"] for c in D["configs"] if not c["ours"]] + \
                 [c["adapter"] for c in D["configs"] if c["ours"] and c["adapter"] in
                  {a for cb in D["cycles"].values() for a in list(cb["rows"]) + list(cb["not_timed"])}]
    for board, cb in D["cycles"].items():
        body = [f"{cb['desc']} at {cb['mhz']} MHz, code in {cb['code']}. "
                "Cycles per call: the range of the means over the eight placements, first pass, the counter-read "
                "overhead subtracted. Two rows differ only where their ranges do not overlap.\n"]
        for op, text in OPS:
            rows = [a for a in rows_order if a in cb["rows"] and op in cb["rows"][a]["ops"]]
            if not rows:
                continue
            body += [f"**{text}** (`{op}`)\n",
                     f"| Configuration |{th()[0]} N = 1, cache on | N = 10, cache on | N = 100, cache on | "
                     "N = 1, cache off | N = 10, cache off | N = 100, cache off |",
                     "|---|" + th()[1] + "---:|---:|---:|---:|---:|---:|"]
            for a in rows:
                r = cb["rows"][a]
                body.append(f"| [{names[a]}]({os.path.relpath(r['record'], page_dir)}) |{tc(a)} " + " | ".join(r["ops"][op]) + " |")
            if op in cb["reference"]:
                body.append(f"| {CYCLE_REF_NAME} |{tc('adapter_ref')} " + " | ".join(cb["reference"][op]) + " |")
            body.append("")
        for a in [a for a in rows_order if a in cb["not_timed"]]:
            body.append(f"Not timed: {cb['not_timed'][a] or names[a] + ' is not timed per call'}.\n")
        missing = [names[a] for a in rows_order if a not in cb["rows"] and a not in cb["not_timed"]]
        if missing:
            body.append("Not measured on this board yet: " + "; ".join(missing) + ".\n")
        lines += fold(slug(board) + "-cycles", f"<strong>{board}</strong>: cycles per call", body)
    return "\n".join(lines)


def scen_md(cell, scen, page_dir):
    """a sweep cell on the results page: linked to its record, in its colour; "not applicable" with its reason as it is"""
    s = cell[scen]
    if s["class"] == "na" or not cell.get("record"):
        return s["text"]
    suffix = f" ({CLASS_TEXT[s['class']]})"
    body = s["text"][:-len(suffix)] if s["text"].endswith(suffix) else s["text"]
    return verdicts.md(f"[{body}]({os.path.relpath(cell['record'], page_dir)}){suffix}", s["tone"])


def board_fold(bd, D, page_dir):
    """the fold-out of one board's interrupt sweep"""
    board = bd["name"]
    lines = [f"{bd['desc']} at {bd['mhz']} MHz; the sweep at {bd['sweep']}; bundle {bd['bundle']}.\n"]
    if bd["preview"]:
        lines.append("*PREVIEW: these rows are from the smoke runs (1 pending alarm, the check before the series), "
                     "not from the series.*\n")
    if bd["sweep_more"]:
        lines.append(f"{bd['sweep_more']} [Why](method-timers.md#what-differs-per-board).\n")
    lines.append("The longest wait of an interrupt and the instructions reached are over all trials of the series' "
                 "run on this board, the trials of a scenario not shown for that library included.\n")
    lines += [f"| Configuration |{th()[0]} Timer interrupt runs the expiry (S1) | Interrupt starts or stops an alarm (S2) | "
              "Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |",
              "|---|" + th()[1] + "---|---|---:|---:|"]
    cells = D["cells"].get(board, {})
    for c in D["configs"]:
        a, cell = c["adapter"], cells.get(c["adapter"])
        if not cell:
            lines.append(f"| {c['name']} |{tc(a)} – | – | – | – |")
            continue
        mark = f" ({cell['sweep']})" if cell["marked"] else ""
        lines.append(f"| {c['name']}{mark} |{tc(a)} {scen_md(cell, 'S1', page_dir)} | {scen_md(cell, 'S2', page_dir)} | "
                     f"{cell['wait']} | {cell['coverage']} |")
    lines += ["", f"<p class=\"mute\">Colours: {verdicts.LEGEND}</p>", ""]
    return fold(slug(board), f"<strong>{board}</strong>: the interrupt sweep", lines)


def claims_fold(D):
    """what each library documents of each point, and the class that gives it (each configuration's use file)"""
    names = _names(D)
    lines = ["Each point of the contract is judged where the library documents it, and otherwise observed and "
             "reported, never failed ([method](method-timers.md#the-contract)). The source of each row is at the "
             "pinned version; the library's own words are in quotation marks, ours are not.\n",
             "| Configuration | Point | What it documents | Source | Class |", "|---|---|---|---|---|"]
    esc = lambda s: s.replace("|", "\\|")   # noqa: E731
    for r in D["claims"]:
        lines.append(f"| {names[r['adapter']]} | {r['point']} | {esc(r['documented'])} | {esc(r['source'])} | {r['class']} |")
    lines.append("")
    return fold("what-each-library-documents", "<strong>What each library documents</strong>: the point, the "
                "source, the class", lines)


def block(D, page_dir):
    lines = []
    for bd in D["boards"]:
        lines += board_fold(bd, D, page_dir)
    if not D["boards"]:
        lines.append("*The series has not run yet.*\n")
    lines += claims_fold(D)
    return "\n".join(lines)


def page_text(path):
    import timers_data
    D = timers_data.data()
    s = open(path).read()
    page_dir = os.path.relpath(os.path.dirname(os.path.abspath(path)), ROOT)
    new = s
    for (ma, mb), text in (((MARK_A, MARK_B), lambda: block(D, page_dir)),
                           ((MARK_SA, MARK_SB), lambda: sizes_block(D, page_dir)),
                           ((MARK_CA, MARK_CB), lambda: cycles_block(D, page_dir))):
        new = kindgen.between(new, ma, mb, "\n" + text() + "\n")
    return s, new


def main():
    a = sys.argv[1:]
    if a[:1] in (["--write"], ["--check"]) and len(a) == 2:
        s, new = page_text(a[1])
        return kindgen.settle(a[1], s, new, a[0] == "--check", "python3 -I site/timers_tables.py --write",
                              always=True)
    if a:
        sys.exit(__doc__)
    import timers_data
    print(block(timers_data.data(), "site/content"), end="")
    return 0


def library_part(D, cs, name):
    """a library's part of the library pages (site/library_pages.py) from this kind's data: the results page's tables, no sentence of their own"""
    ids, sweep, sizes, cycles = [c["adapter"] for c in cs], [], [], []
    nm = {c["adapter"]: P.short(c["name"], name) for c in cs}
    fact = {b["name"]: P.board_cell(b["name"], b["desc"][b["desc"].rfind("("):].strip("()").split(", ")[-1], b["mhz"]) for b in D["boards"]}
    for b in D["boards"]:
        for a in ids:
            c = D["cells"].get(b["name"], {}).get(a)
            if c:
                sweep.append([fact[b["name"]], nm[a], c["S1"]["text"], c["S2"]["text"], c["wait"], c["coverage"],
                              P.record(c["record"]) if c.get("record") else P.DASH])
            z = D["sizes"].get(b["name"], {}).get("rows", {}).get(a)
            if z:
                sizes.append([fact[b["name"]], nm[a], z["flash"], z["ram_static"], z["ram_per_alarm"], z["stubs"], P.record(z["record"])])
            t = D["cycles"].get(b["name"], {}).get("rows", {}).get(a)
            for op, text in OPS:
                if t and op in t["ops"]:
                    cycles.append([fact[b["name"]], nm[a], text] + t["ops"][op] + [P.record(t["record"])])
    ns = [f"{n} pending, cache {x}" for x in ("on", "off") for n in CYCLE_NS]
    said = [[nm[r["adapter"]], r["point"], r["documented"], r["source"], r["class"]] for r in D["claims"] if r["adapter"] in ids]
    less = {}   # {what a sweep has less than the whole one: its boards}
    for b in D["boards"]:
        for a in ids:
            c = D["cells"].get(b["name"], {}).get(a)
            if c and c["sweep"] and b["name"] not in less.setdefault((c["sweep"], c["thinned"]), []):
                less[(c["sweep"], c["thinned"])].append(b["name"])
    less = [f"The interrupt sweep on the {' and the '.join(bs)}: {s}" + (f"; the {THINNED_WAIT}." if thin else ".")
            for (s, thin), bs in less.items()]
    left = sorted({D["cycles"][b]["not_timed"][a] or f"{nm[a]} is not timed per call" for b in D["cycles"] for a in ids if a in D["cycles"][b]["not_timed"]})
    flash = [f"{nm[a]}: {FLASH_NOTE[a]}" for a in ids if a in FLASH_NOTE and any(a in z["rows"] for z in D["sizes"].values())]
    return [{"what": "software timers", "name": "Software timers", "lead": [],
             "intro": "What the library documents, with an interrupt at every cycle of a start or a stop. A point it documents is judged; "
                      "a point it says nothing about is only observed and reported.",
             "tables": [("The interrupt sweep", ["Board", "Configuration", "Timer interrupt runs the expiry (S1)", "Interrupt starts or stops an alarm (S2)",
                                                 "Longest wait of an interrupt, cache off / on (cycles)", "Instructions reached by an interrupt", "Record"], sweep),
                        ("Flash and RAM", ["Board", "Configuration", "Flash (bytes)", "RAM, static (bytes)", "RAM per alarm (bytes)",
                                           "Kernel stubs, counted apart (bytes)", "Record"], sizes),
                        ("Cycles per call", ["Board", "Configuration", "Operation"] + ns + ["Record"], cycles),
                        ("What the library documents", ["Configuration", "Point", "What it documents", "Source", "Class"], said)],
             "after": flash + less + [f"Not timed: {x}." for x in left], "built": P.built(cs, name)}]


if __name__ == "__main__":
    sys.exit(main())
