#!/usr/bin/env python3
"""The tables of the timers results page (site/content/results-timers.md, between its markers), from the
records of the timers concurrency series (records/timers-isr/<bundle>/<board>/<adapter>.json, schema
"timers-isr/1", kinds/timers/bench/records.py) and what each library documents (kinds/timers/claims.tsv).

What a row shows, per scenario (S1: the timer interrupt runs the expiry while main starts or stops; S2: the
interrupt starts or stops), in the class the library's documentation gives it, never as a score:
  - within its documentation, and ours: "passed" with the trials, or what failed (a finding);
  - outside its documentation: only what was observed, never a verdict word;
  - a control of ours: caught, or not;
  - not applicable: the library's expiry runs in the main loop (no S1).
and, where the configuration takes interrupts off as built, the longest time an interrupt waited (cache off and
on), and how many of the configuration's instructions an interrupt landed on.

Records from a run of mode "smoke" (N = 1, the check before a series) are shown only with a banner saying so,
for a preview; from a directory outside records/ the same.

And the bytes of the one-context series (between the page's second pair of markers), from its sizes records
(records/timers/sizes/<board>.json, schema "timers-sizes/1", kinds/timers/bench/onetimer.py): per board and
configuration, flash, static RAM and RAM per alarm against a null image, and the kernel stubs counted apart.
Sizes from a directory outside records/ are shown only with a banner saying so, for a preview.

And the cycles of the one-context series (between the page's third pair of markers), from its records
(records/timers/<board>/<adapter>.json, schema "timers-bench/1", kinds/timers/bench/costrecords.py): per board and
operation, each configuration's cycles per call at 1, 10 and 100 pending alarms, cache on and off, as the range of
the means over the eight placements, first pass, and our reference without a lock timed in the same images as the
last row. Records from outside records/ or of a smoke are shown only with a banner saying so, for a preview.
Usage: python3 -I site/timers_tables.py [--records DIR] [--sizes DIR] [--cycles DIR]
                                        [--write|--check site/content/results-timers.md]
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import crc_tables   # noqa: E402  (the board order)
import verdicts   # noqa: E402  (the colour of a verdict cell)
import tools_version   # noqa: E402  (a row's tools version, when the tree has a RELEASE)


def tc(adapter):
    """A results table's Tools cell for a timers configuration ("" when the tree has no RELEASE: no column)."""
    v = tools_version.cell(ROOT, "timers", adapter)
    return "" if v is None else f" {v} |"


def th():
    """The Tools column's head and its separator part ("" without a RELEASE)."""
    return ("", "") if tools_version.cell(ROOT, "timers", "adapter_ref") is None else (" Tools |", "---|")

RECORDS = os.path.join(ROOT, "records/timers-isr")
SCHEMA = "timers-isr/1"
CLAIMS = os.path.join(ROOT, "kinds/timers/claims.tsv")
PAGE = "site/content/results-timers.md"
MARK_A, MARK_B = "<!-- table:timers -->\n", "<!-- /table:timers -->"
SIZES = os.path.join(ROOT, "records/timers/sizes")
SIZES_SCHEMA = "timers-sizes/1"
MARK_SA, MARK_SB = "<!-- table:timers-sizes -->\n", "<!-- /table:timers-sizes -->"
# the page's name of a sizes record's board (its "board", the directory name of the records)
SIZE_BOARD = {"nrf5340": "nRF5340 DK", "rp2350": "Raspberry Pi Pico 2 H", "stm32g474": "NUCLEO-G474RE",
              "stm32h723": "NUCLEO-H723ZG", "stm32g0b1": "NUCLEO-G0B1RE", "samd20": "SAM D20 Xplained Pro"}

# the configurations in the page's order (the bundle's), with the names of kinds/timers/README.md
ALL_LIBS = [("adapter_multitimer", "MultiTimer (C)"), ("adapter_lwip", "lwIP timeouts, NO_SYS (C)"),
        ("adapter_riot_ztimer", "RIOT ztimer (C)"), ("adapter_zephyr", "Zephyr k_timer, timeout queue DLIST (C)"),
        ("adapter_zephyr_minheap", "Zephyr k_timer, timeout queue MINHEAP (C)"),
        ("adapter_nuttx", "NuttX watchdog timers (C)"), ("adapter_threadx", "ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)"),
        ("adapter_contiki", "Contiki-NG ctimer (C)"), ("adapter_embassy", "embassy-time-queue-utils, generic queue (Rust)"),
        ("adapter_rtic", "rtic-time timer queue (Rust)")]
OURS = [("adapter_ref_primask", "reference sorted list, interrupts off (ours; not a library)"),
        ("adapter_ref", "reference sorted list, no lock (our control)"),
        ("adapter_broken_unmask", "broken: interrupts on one store early (our control)")]



def _with_records():
    """the configurations that have a record of the concurrency or the one-context series in the tree"""
    found = {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(ROOT, "records/timers-isr", "*", "*", "adapter_*.json"))}
    found |= {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(ROOT, "records/timers", "*", "adapter_*.json"))}
    return found


# the configurations shown: those with records in the tree (a configuration held from publication has its records
# under a held path, records/timers*/held/, which the export leaves out: 2026-12-04, so it is shown in neither tree);
# before any record exists, all of them
_SHOWN = _with_records()
LIBS = [x for x in ALL_LIBS if x[0] in _SHOWN] if _SHOWN else list(ALL_LIBS)
NAMES = dict(ALL_LIBS + OURS)
# the rows of the bytes tables: the configurations with images, then the reference without a lock, which is in the
# fixed part of every image (the record's "reference", shown under adapter_ref's name in its sizes role)
SIZE_ROWS = [a for a, _ in LIBS] + ["adapter_ref_primask", "adapter_ref"]
ALL_SIZE_ROWS = [a for a, _ in ALL_LIBS] + ["adapter_ref_primask", "adapter_ref"]   # a sizes record holds all of them
SIZE_REF_NAME = "reference sorted list, no lock (ours; the baseline in every image)"
CYCLES = os.path.join(ROOT, "records/timers")
CYCLES_SCHEMA = "timers-bench/1"
MARK_CA, MARK_CB = "<!-- table:timers-cycles -->\n", "<!-- /table:timers-cycles -->"
# the operations of the one-context series (kinds/timers/bench/costdecode.py OPS), in the page's order; a
# configuration has only its own ("ops" of its record)
OPS = [("start_first", "start: the new alarm due first"), ("start_middle", "start: the new alarm due in the middle"),
       ("start_last", "start: the new alarm due last"), ("stop_first", "stop: of the alarm due first"),
       ("stop_middle", "stop: of the alarm in the middle"), ("stop_last", "stop: of the alarm due last"),
       ("expire_nothing_due", "expiry: a tick with nothing due (a periodic tick)"),
       ("expire_one_due", "expiry: one alarm due"),
       ("poll_nothing_due", "poll: nothing due (an expiry in the main loop)"), ("poll_one_due", "poll: one alarm due")]
CYCLE_NS = [1, 10, 100]
CYCLE_ROWS = [a for a, _ in LIBS] + ["adapter_ref_primask"]
CYCLE_REF_NAME = "reference sorted list, no lock (ours; timed in the same images)"
COST_REF_NAME = "reference sorted list, no lock (ours; in every image)"   # the comparison page's one-context view
NOT_ON_BOARDS = {"adapter_ref_primask": "our reference with interrupts off, which is ours, not a library: its cost "
                                        "here is the reference's plus a save and restore of the interrupt mask, and "
                                        "the interrupt sweep tests it on the boards"}
# where the configuration takes interrupts off as built (its port, driver or library: kinds/timers/README.md)
MASKS = {"adapter_lwip", "adapter_riot_ztimer", "adapter_zephyr", "adapter_zephyr_minheap", "adapter_nuttx",
         "adapter_threadx", "adapter_embassy", "adapter_rtic", "adapter_ref_primask", "adapter_broken_unmask"}
CLASS_TEXT = {"within": "within its documentation", "ours": "ours", "control": "our control",
              "outside": "outside its documentation"}
NA_TEXT = "– (its expiry runs in the main loop)"
NA_OTHER = {"adapter_broken_unmask": "– (a control of S1's path only)"}


def load(rdir=None):
    """[(path, record)] of the series' records, the last bundle of a board if there are several"""
    rdir = rdir or RECORDS
    out = []
    for f in sorted(glob.glob(os.path.join(rdir, "*", "*", "adapter_*.json"))):
        with open(f) as fh:
            r = json.load(fh)
        if r.get("schema") != SCHEMA:
            sys.exit(f"{f}: not of schema {SCHEMA}")
        out.append((f, r))
    return out


def load_sizes(sdir=None):
    """[(path, record)] of the one-context series' sizes records, in the page's board order; none if the
    directory does not exist yet"""
    sdir = sdir or SIZES
    out = []
    for f in sorted(glob.glob(os.path.join(sdir, "*.json"))):
        with open(f) as fh:
            r = json.load(fh)
        if r.get("schema") != SIZES_SCHEMA:
            sys.exit(f"{f}: not of schema {SIZES_SCHEMA}")
        if r["board"] not in SIZE_BOARD:
            sys.exit(f"{f}: board {r['board']!r} is not one of the page's")
        missing = [a for a in ALL_SIZE_ROWS[:-1] if a not in r["rows"]]
        extra = [a for a in r["rows"] if a not in ALL_SIZE_ROWS[:-1]]
        if missing or extra or "reference" not in r:
            sys.exit(f"{f}: rows not those of the series (missing {missing}, not listed {extra})")
        out.append((f, r))
    return sorted(out, key=lambda x: crc_tables.PAGE_ORDER.index(SIZE_BOARD[x[1]["board"]]))


def size_row(rec, adapter):
    """the sizes of one row of a sizes record (adapter_ref: the record's reference)"""
    return rec["reference"] if adapter == "adapter_ref" else rec["rows"][adapter]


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


def sizes_preview(f):
    return not os.path.abspath(f).startswith(SIZES + os.sep)


def sizes_fold(f, r, page_dir):
    board = SIZE_BOARD[r["board"]]
    preview = sizes_preview(f)
    src = ("from the build output, not from records" if preview else
           f"[`records/timers/sizes/{r['board']}.json`]({os.path.relpath(f, page_dir)})")
    lines = [f"{board}, built for `{r['cpu']}` at `{r['opt']}`; RAM per alarm from {r['timer_n']} alarm objects; {src}.\n"]
    if preview:
        lines.append("*PREVIEW: these bytes are from the host build of the per-call images, before their "
                     "records exist.*\n")
    lines += [f"| Configuration |{th()[0]} Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |",
              "|---|" + th()[1] + "---:|---:|---:|---:|"]
    for a in SIZE_ROWS:
        c = size_cells(size_row(r, a))
        name = SIZE_REF_NAME if a == "adapter_ref" else NAMES[a]
        lines.append(f"| {name} |{tc(a)} {c['flash']} | {c['ram_static']} | {c['ram_per_alarm']} | {c['stubs']} |")
    lines.append("")
    return fold(slug(board) + "-bytes", f"<strong>{board}</strong>: flash and RAM", lines)


def sizes_block(sdir=None, page_dir=None):
    page_dir = page_dir or os.path.join(ROOT, "site/content")
    recs = load_sizes(sdir)
    if not recs:
        return "*The bytes have not been measured yet.*\n"
    lines = []
    for f, r in recs:
        lines += sizes_fold(f, r, page_dir)
    return "\n".join(lines)


def load_cycles(cdir=None):
    """{board: [(path, record)]} of the one-context series' cycle records (the page's board names)"""
    cdir = cdir or CYCLES
    out = {}
    for f in sorted(glob.glob(os.path.join(cdir, "*", "adapter_*.json"))):
        with open(f) as fh:
            r = json.load(fh)
        if r.get("schema") != CYCLES_SCHEMA:
            sys.exit(f"{f}: not of schema {CYCLES_SCHEMA}")
        if r["adapter"] not in CYCLE_ROWS:
            sys.exit(f"{f}: {r['adapter']} is not one of the series' configurations")
        if any(o not in dict(OPS) for o in r["ops"]):
            sys.exit(f"{f}: an operation not on the page: {r['ops']}")
        b, _ = board_name({"board": r["board"], "board_decoded": r.get("board_decoded")})
        out.setdefault(b, []).append((f, r))
    return out


def cycles_preview(f, r):
    return r.get("mode") != "series" or not os.path.abspath(f).startswith(CYCLES + os.sep)


def first_pass(r):
    """placement -> the first pass's run"""
    return {im["place"]: sorted(im["runs"], key=lambda x: x["pass"])[0] for im in r["images"]}


def cycle_range(runs, part, key):
    """[lo, hi] of the means of key over the runs (part: results or baseline), None where none has it"""
    vals = [ru[part][key]["mean"] for ru in runs if (ru.get(part) or {}).get(key)]
    return [min(vals), max(vals)] if vals else None


def range_text(rg):
    if not rg:
        return "–"
    lo, hi = f"{rg[0]:.0f}", f"{rg[1]:.0f}"
    return lo if lo == hi else f"{lo}–{hi}"


def cycle_cells(runs, part, op):
    """the six cells of one operation: N = 1, 10, 100 with the cache on, then off"""
    return [range_text(cycle_range(runs, part, f"{op}/n{n}/cache_{c}")) for c in ("on", "off") for n in CYCLE_NS]


def cycles_fold(board, recs, sizes_rec, page_dir):
    by = {r["adapter"]: (f, r) for f, r in recs}
    first = recs[0][1]
    preview = any(cycles_preview(f, r) for f, r in recs)
    lines = [f"{first['board_decoded']} at {round(first['clock_hz'] / 1e6)} MHz, code in {first['code_location']}. "
             "Cycles per call: the range of the means over the eight placements, first pass, the counter-read "
             "overhead subtracted. Two rows differ only where their ranges do not overlap.\n"]
    if preview:
        lines.append("*PREVIEW: these cycles are from records made before the series' records are committed.*\n")
    ref_runs = [ru for _, r in recs for ru in first_pass(r).values()]
    for op, text in OPS:
        rows = [a for a in CYCLE_ROWS if a in by and op in by[a][1]["ops"]]
        if not rows:
            continue
        lines += [f"**{text}** (`{op}`)\n",
                  f"| Configuration |{th()[0]} N = 1, cache on | N = 10, cache on | N = 100, cache on | "
                  "N = 1, cache off | N = 10, cache off | N = 100, cache off |",
                  "|---|" + th()[1] + "---:|---:|---:|---:|---:|---:|"]
        for a in rows:
            f, r = by[a]
            name = NAMES[a] if cycles_preview(f, r) else f"[{NAMES[a]}]({os.path.relpath(f, page_dir)})"
            lines.append(f"| {name} |{tc(a)} " + " | ".join(cycle_cells(list(first_pass(r).values()), "results", op)) + " |")
        ref = cycle_cells(ref_runs, "baseline", op)
        if any(c != "–" for c in ref):
            lines.append(f"| {CYCLE_REF_NAME} |{tc('adapter_ref')} " + " | ".join(ref) + " |")
        lines.append("")
    rows_meta = (sizes_rec or {}).get("rows", {})
    off = [a for a in CYCLE_ROWS if rows_meta.get(a, {}).get("on_boards") is False]
    for a in off:
        lines.append(f"Not timed: {NOT_ON_BOARDS.get(a, NAMES[a] + ' is not timed per call')}.\n")
    missing = [NAMES[a] for a in CYCLE_ROWS if a not in by and a not in off]
    if missing:
        lines.append("Not measured on this board yet: " + "; ".join(missing) + ".\n")
    return fold(slug(board) + "-cycles", f"<strong>{board}</strong>: cycles per call", lines)


def cycles_block(cdir=None, sdir=None, page_dir=None):
    page_dir = page_dir or os.path.join(ROOT, "site/content")
    by = load_cycles(cdir)
    if not by:
        return "*The cycles have not been measured yet.*\n"
    sizes = {SIZE_BOARD[r["board"]]: r for _, r in load_sizes(sdir)}
    lines = []
    for b in sorted(by, key=lambda k: (crc_tables.PAGE_ORDER.index(k) if k in crc_tables.PAGE_ORDER else 99, k)):
        recs = sorted(by[b], key=lambda x: CYCLE_ROWS.index(x[1]["adapter"]))
        lines += cycles_fold(b, recs, sizes.get(b), page_dir)
    return "\n".join(lines)


def claims(path=None):
    """[(adapter, point, documented, source, class)] of the claims file"""
    rows = []
    for ln in open(path or CLAIMS, encoding="utf-8"):
        if not ln.strip() or ln.startswith("#"):
            continue
        f = ln.rstrip("\n").split("\t")
        if f[0] == "adapter":
            continue
        if len(f) != 5:
            sys.exit(f"{path or CLAIMS}: not five columns: {ln.strip()!r}")
        rows.append(tuple(f))
    return rows


def slug(text):
    t = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", t)


def fold(fid, summary, lines):
    return [f'<details id="{fid}" markdown="1">', f"<summary>{summary}</summary>\n"] + lines + ["</details>\n"]


def board_name(r):
    """the page's name of the record's board (crc_tables.PAGE_ORDER) and the record's longer description"""
    d = r.get("board_decoded") or r["board"]
    for b in crc_tables.PAGE_ORDER:
        if d.startswith(b):
            return b, d
    return d, d


def scen_tone(r, scen):
    """the colour of one scenario's cell (site/verdicts.py): passed, nothing observed or caught; observed outside
    the documentation; a failure or a control not caught; none where the scenario does not apply"""
    k = r["class"][scen]
    v = r["verdict"].get(scen, "–")
    seen = any(n for c in r["result"]["r"] if c["scenario"] == scen for n in c["faults"].values())
    return verdicts.tone(k, not seen if k == "outside" else v == "caught" if k == "control" else v == "pass")


def scen_short(r, scen):
    """the short form of a scenario's cell, for the comparison page's one-context view (as compare-pools' last
    column): the verdict and the few words it needs, no trial counts; the class where it is not within"""
    k = r["class"][scen]
    if k == "na":
        return NA_OTHER.get(r["adapter"], NA_TEXT)
    v = r["verdict"].get(scen, "–")
    seen = sorted({t for c in r["result"]["r"] if c["scenario"] == scen for t, n in c["faults"].items() if n})
    if k == "outside":
        return (f"observed: {'; '.join(seen)}" if seen else "nothing observed") + f" ({CLASS_TEXT[k]})"
    if k == "control":
        return ("caught" if v == "caught" else "NOT CAUGHT") + f" ({CLASS_TEXT[k]})"
    text = "passed" if v == "pass" else "FAIL: " + "; ".join(seen)
    return text + (f" ({CLASS_TEXT[k]})" if k == "ours" or v != "pass" else "")


def scen_cell(r, scen, rel):
    """the cell of one scenario: its verdict in its class, linked to the record"""
    k = r["class"][scen]
    if k == "na":
        return NA_OTHER.get(r["adapter"], NA_TEXT)
    v = r["verdict"].get(scen, "–")
    blocks = [c for c in r["result"]["r"] if c["scenario"] == scen]
    trials = sum(c["trials"] for c in blocks)
    seen = {}
    for c in blocks:
        for t, n in c["faults"].items():
            seen[t] = seen.get(t, 0) + n
    if k == "outside":
        text = (f"observed in {sum(seen.values())} of {trials} trials: " + "; ".join(sorted(seen))) if seen else \
            f"nothing observed in {trials} trials"
    elif k == "control":
        text = f"caught in {sum(seen.values())} of {trials} trials" if v == "caught" else "NOT CAUGHT"
    else:
        text = f"passed, {trials} trials" if v == "pass" else \
            f"FAIL: {sum(seen.values())} of {trials} trials: " + "; ".join(sorted(seen))
    return f"[{text}]({rel}) ({CLASS_TEXT[k]})" if rel else f"{text} ({CLASS_TEXT[k]})"


def wait_cell(r):
    """the longest wait of an interrupt because the configuration had interrupts off, cache off / on (both
    scenarios), or "–" where the configuration does not take interrupts off as built"""
    if r["adapter"] not in MASKS:
        return "–"
    out = []
    for cache in ("off", "on"):
        w = [c["irq_wait_cycles"] for c in r["result"]["r"] if c["cache"] == cache and c["irq_wait_cycles"] is not None]
        out.append(str(max(w)) if w else "–")
    return " / ".join(out)


def cover_cell(r):
    c = r.get("coverage") or {}
    return f"{c['reached']} of {c['instructions']}" if c.get("instructions") else "–"


def board_fold(board, desc, recs, page_dir):
    """the fold-out of one board"""
    first = recs[0][1]
    mhz = round(first["clock_hz"] / 1e6)
    n_max = max(r["n_max"] for _, r in recs)
    smoke = any(r["mode"] == "smoke" for _, r in recs)
    pending = "1, 10 and 100 pending alarms" if n_max == 100 else "1 pending alarm only" if n_max == 1 else f"up to {n_max} pending alarms"
    lines = [f"{desc} at {mhz} MHz; the sweep at {pending}, the cache off and on; bundle {first['bundle']}.\n"]
    if smoke:
        lines.append("*PREVIEW: these rows are from the smoke runs (1 pending alarm, the check before the series), "
                     "not from the series.*\n")
    if board == "Raspberry Pi Pico 2 H" and n_max == 1 and not smoke:
        lines.append("On this board the sweep is at 1 pending alarm only: with the cache off its code runs from the "
                     "QSPI flash, and the full sweep would take days ([method](method-timers.md)).\n")
    lines += [f"| Configuration |{th()[0]} S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | "
              "Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |",
              "|---|" + th()[1] + "---|---|---:|---:|"]
    by = {r["adapter"]: (f, r) for f, r in recs}
    for a, name in LIBS + OURS:
        if a not in by:
            lines.append(f"| {name} |{tc(a)} – | – | – | – |")
            continue
        f, r = by[a]
        rel = None if smoke else os.path.relpath(f, page_dir)
        lines.append(f"| {name} |{tc(a)} {verdicts.md(scen_cell(r, 'S1', rel), scen_tone(r, 'S1'))} | "
                     f"{verdicts.md(scen_cell(r, 'S2', rel), scen_tone(r, 'S2'))} | {wait_cell(r)} | {cover_cell(r)} |")
    lines += ["", f"<p class=\"mute\">Colours: {verdicts.LEGEND}</p>", ""]
    return fold(slug(board), f"<strong>{board}</strong>: the interrupt sweep", lines)


def claims_fold(rows):
    """what each library documents of each point, and the class that gives it (kinds/timers/claims.tsv)"""
    lines = ["Each point of the contract is judged where the library documents it, and otherwise observed and "
             "reported, never failed ([method](method-timers.md#the-contract)). The source of each row is at the "
             "pinned version ([`kinds/timers/claims.tsv`](../../kinds/timers/claims.tsv)).\n",
             "| Configuration | Point | What it documents | Source | Class |", "|---|---|---|---|---|"]
    order = [a for a, _ in LIBS]
    for a, point, doc, src, cls in sorted(rows, key=lambda x: (order.index(x[0]) if x[0] in order else 99,)):
        if a not in NAMES or (a in dict(ALL_LIBS) and a not in dict(LIBS)):   # a configuration not shown: none
            continue
        esc = lambda s: s.replace("|", "\\|")
        lines.append(f"| {NAMES[a]} | {point} | {esc(doc)} | {esc(src)} | {cls} |")
    lines.append("")
    return fold("what-each-library-documents", "<strong>What each library documents</strong>: the point, the "
                "source, the class", lines)


def block(rdir=None, page_dir=None, claims_path=None):
    page_dir = page_dir or os.path.join(ROOT, "site/content")
    recs = load(rdir)
    by = {}
    for f, r in recs:
        b, desc = board_name(r)
        by.setdefault((b, desc), []).append((f, r))
    lines = []
    for (b, desc) in sorted(by, key=lambda k: (crc_tables.PAGE_ORDER.index(k[0]) if k[0] in crc_tables.PAGE_ORDER else 99, k[0])):
        lines += board_fold(b, desc, by[(b, desc)], page_dir)
    if not recs:
        lines.append("*The series has not run yet.*\n")
    lines += claims_fold(claims(claims_path))
    return "\n".join(lines)


def page_text(path, rdir=None, sdir=None, cdir=None):
    s = open(path).read()
    page_dir = os.path.dirname(os.path.abspath(path))
    new = s
    for (ma, mb), text in (((MARK_A, MARK_B), lambda: block(rdir, page_dir)),
                           ((MARK_SA, MARK_SB), lambda: sizes_block(sdir, page_dir)),
                           ((MARK_CA, MARK_CB), lambda: cycles_block(cdir, sdir, page_dir))):
        i, j = new.index(ma) + len(ma), new.index(mb)
        new = new[:i] + "\n" + text() + "\n" + new[j:]
    return s, new


def main():
    a = sys.argv[1:]
    rdir = sdir = None
    if "--records" in a:
        i = a.index("--records")
        rdir, a = a[i + 1], a[:i] + a[i + 2:]
    if "--sizes" in a:
        i = a.index("--sizes")
        sdir, a = a[i + 1], a[:i] + a[i + 2:]
    cdir = None
    if "--cycles" in a:
        i = a.index("--cycles")
        cdir, a = a[i + 1], a[:i] + a[i + 2:]
    if a[:1] in (["--write"], ["--check"]) and len(a) == 2:
        s, new = page_text(a[1], rdir, sdir, cdir)
        if a[0] == "--check":
            print(f"{a[1]}: " + ("up to date" if new == s else "not up to date (python3 -I site/timers_tables.py --write)"))
            return 0 if new == s else 1
        open(a[1], "w").write(new)
        return 0
    if a:
        sys.exit(__doc__)
    print(block(rdir), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
