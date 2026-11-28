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
Usage: python3 -I site/timers_tables.py [--records DIR] [--write|--check site/content/results-timers.md]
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

RECORDS = os.path.join(ROOT, "records/timers-isr")
SCHEMA = "timers-isr/1"
CLAIMS = os.path.join(ROOT, "kinds/timers/claims.tsv")
PAGE = "site/content/results-timers.md"
MARK_A, MARK_B = "<!-- table:timers -->\n", "<!-- /table:timers -->"

# the configurations in the page's order (the bundle's), with the names of kinds/timers/README.md
LIBS = [("adapter_multitimer", "MultiTimer (C)"), ("adapter_lwip", "lwIP timeouts, NO_SYS (C)"),
        ("adapter_riot_ztimer", "RIOT ztimer (C)"), ("adapter_zephyr", "Zephyr k_timer, timeout queue DLIST (C)"),
        ("adapter_zephyr_minheap", "Zephyr k_timer, timeout queue MINHEAP (C)"),
        ("adapter_nuttx", "NuttX watchdog timers (C)"), ("adapter_threadx", "ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)"),
        ("adapter_contiki", "Contiki-NG ctimer (C)"), ("adapter_embassy", "embassy-time-queue-utils, generic queue (Rust)"),
        ("adapter_rtic", "rtic-time timer queue (Rust)")]
OURS = [("adapter_ref_primask", "reference sorted list, interrupts off (ours; not a library)"),
        ("adapter_ref", "reference sorted list, no lock (our control)"),
        ("adapter_broken_unmask", "broken: interrupts on one store early (our control)")]
NAMES = dict(LIBS + OURS)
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
    lines += ["| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | "
              "Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |",
              "|---|---|---|---:|---:|"]
    by = {r["adapter"]: (f, r) for f, r in recs}
    for a, name in LIBS + OURS:
        if a not in by:
            lines.append(f"| {name} | – | – | – | – |")
            continue
        f, r = by[a]
        rel = None if smoke else os.path.relpath(f, page_dir)
        lines.append(f"| {name} | {scen_cell(r, 'S1', rel)} | {scen_cell(r, 'S2', rel)} | {wait_cell(r)} | {cover_cell(r)} |")
    lines.append("")
    return fold(slug(board), f"<strong>{board}</strong>: the interrupt sweep", lines)


def claims_fold(rows):
    """what each library documents of each point, and the class that gives it (kinds/timers/claims.tsv)"""
    lines = ["Each point of the contract is judged where the library documents it, and otherwise observed and "
             "reported, never failed ([method](method-timers.md#the-contract)). The source of each row is at the "
             "pinned version ([`kinds/timers/claims.tsv`](../../kinds/timers/claims.tsv)).\n",
             "| Configuration | Point | What it documents | Source | Class |", "|---|---|---|---|---|"]
    order = [a for a, _ in LIBS]
    for a, point, doc, src, cls in sorted(rows, key=lambda x: (order.index(x[0]) if x[0] in order else 99,)):
        if a not in NAMES:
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


def page_text(path, rdir=None):
    s = open(path).read()
    i, j = s.index(MARK_A) + len(MARK_A), s.index(MARK_B)
    return s, s[:i] + "\n" + block(rdir, os.path.dirname(os.path.abspath(path))) + "\n" + s[j:]


def main():
    a = sys.argv[1:]
    rdir = None
    if "--records" in a:
        i = a.index("--records")
        rdir, a = a[i + 1], a[:i] + a[i + 2:]
    if a[:1] in (["--write"], ["--check"]) and len(a) == 2:
        s, new = page_text(a[1], rdir)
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
