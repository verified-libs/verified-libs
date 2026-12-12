#!/usr/bin/env python3
"""The pools concurrency series' results (each configuration's results/isr-*.json, vl-result/1, written from
records/pools-isr by the tools) as the pools pages and their data show them (method-pools.html#use-from-interrupts).

What a row shows, in the three classes of the plan (section 2), never as a
score and never in the order of the rows:
  - within its documentation, and ours: "passed" with the trials, or what
    was observed (a finding);
  - outside its documentation: only what was observed, "observed in N of M
    trials: ..." or "nothing observed in M trials", never a verdict word
    (a library's result outside what its documentation covers has no result
    file: its cell is "not applicable", the reviewer's ruling, 2026-12-12);
  - a control of ours: caught, or not.
and, where the configuration takes interrupts off as built (its use file's
"masks", on the boards it names, else on every board), the longest time an
interrupt waited (irq_wait_cycles, cache off and on).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import verdicts   # noqa: E402  (the colour of a verdict cell)

SERIES = "the concurrency series"


# What the cells of one board need beside them (site/content/method-pools.md, "What it cannot show").
BOARD_NOTE = {"rp2350": "On this board with the cache off, a call longer than about 2,900 cycles is interrupted only "
                         "in its first part: the sweep moves the interrupt up to 4,096 cycles after it is armed, and "
                         "about 1,200 of those come before the call. The record's coverage per function names the "
                         "instructions no interrupt landed on."}


# The verdict texts of kinds/pools-isr/verdict.h (FAULT_TEXT), shortened for a table cell.
SHORT = {
    "no order of the calls gives these answers: a block handed out while it is held (a block twice)": "a block twice",
    "no order of the calls gives these answers: an alloc gave no block while fewer than 32 were held":
        "no block although blocks were free",
    "no order of the calls gives these answers: an alloc gave a block while all 32 were held": "a block although none was free",
    "afterwards fewer than 32 blocks: blocks lost": "blocks lost",
    "afterwards a block given twice": "a block twice, afterwards",
    "afterwards more than 32 blocks": "more than 32 blocks, afterwards",
    "a held block's pattern changed: a block shared": "a block shared",
    "a canary around the pool's memory changed": "a write outside the pool",
    "a canary changed while giving every block back": "a write outside the pool",
    "a block outside the region or misaligned": "a block outside the pool or misaligned",
    "interrupts off after main's call": "interrupts left off",
    "interrupts off after an interrupt's call": "interrupts left off",
    "a free did not answer 1": "a free refused",
    "a free refused when giving every block back": "a free refused",
    "the program crashed: a call followed the pool's corrupted state outside memory": "a crash",
    "a call did not return": "a call that did not return",
}


def masks(use, board):
    """whether the configuration takes interrupts off as built on this board: its use file's masks, on the boards it
    names, else on every board"""
    m = use.get("masks")
    return bool(m) and (not m.get("boards") or board in m["boards"])


def summary(v, record, masks_here):
    """What the pages and the data show of one result's values (an isr result file's), its record's path beside."""
    seen = v.get("faults") or {}
    n_seen = v["observed_trials"]
    cls, trials = v["class"], v["trials"]
    s = {"class": cls, "trials": trials, "inside": v["inside"],
         "observed": sorted({SHORT.get(k, k) for k in seen}), "observed_trials": n_seen, "record": record}
    if cls == "outside":
        s["result"] = (f"outside its documentation; observed in {n_seen} of {trials} trials: " + "; ".join(s["observed"])
                       if n_seen else f"outside its documentation; nothing observed in {trials} trials")
    elif cls == "control":
        s["result"] = (f"caught in {n_seen} of {trials} trials" if n_seen else f"NOT CAUGHT in {trials} trials")
    else:
        s["result"] = (f"passed: nothing observed in {trials} trials" if not n_seen
                       else f"FAILED: observed in {n_seen} of {trials} trials: " + "; ".join(s["observed"]))
    st = v.get("stopped")
    if st:   # the sweep stopped (kinds/pools-isr/run-isr.py --stall): where, and what was not run
        s["stopped"] = {k: st.get(k) for k in ("trial", "cache", "where", "desc", "pc_symbol")}
        s["result"] += (f"; the sweep stopped at trial {st['trial']} with the cache {st['cache']}, in {st['where']}"
                        + ("; cache on not run" if st["cache"] == "off" else ""))
    if masks_here:
        w = v.get("irq_wait_cycles") or {}
        s["irq_wait_cycles"] = {"off": w.get("off"), "on": w.get("on")}
    s["coverage"] = list(v["coverage"]) if v.get("coverage") else None
    s["text"] = cell(s)
    s["passed"] = cls in ("within", "ours") and not n_seen
    # the cell's colour beside its text (site/verdicts.py): nothing observed or caught; observed outside; a failure
    s["tone"] = verdicts.tone(cls, bool(n_seen) if cls == "control" else not n_seen)
    s["badge"] = verdicts.badge(s["text"], s["tone"])
    s["short"] = short(s)
    s["short_badge"] = verdicts.badge(s["short"], s["tone"])
    return s


def short(s):
    """The short form of a cell, for the comparison page (as the timers page's S1 and S2): the verdict and the few
    words it needs, no trial counts, the longest wait compact, the class last where it is not within; the full text
    stays on the results tables."""
    cls, seen, obs = s["class"], s["observed_trials"], "; ".join(s["observed"])
    if cls == "outside":
        t = f"observed: {obs}" if seen else "nothing observed"
    elif cls == "control":
        t = "caught" if seen else "NOT CAUGHT"
    else:
        t = "passed" if not seen else f"FAILED: {obs}"
    if s.get("stopped"):
        t += "; the sweep stopped"
    w = s.get("irq_wait_cycles")
    if w and w["off"] is not None and w["on"] is not None:
        t += f"; an interrupt waited at most {w['off']} / {w['on']} cycles, cache off / on"
    return t + {"outside": " (outside its documentation)", "control": " (our control)", "ours": " (ours)"}.get(cls, "")


def cell(s):
    """One cell's text (the pages; the comparison page and its port show the data's "text")."""
    if not s:
        return "–"
    t = s["result"]
    w = s.get("irq_wait_cycles")
    if w and w["off"] is not None and w["on"] is not None:
        t += f"; an interrupt waited at most {w['off']} cycles with the cache off, {w['on']} with it on"
    return t
