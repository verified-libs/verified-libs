#!/usr/bin/env python3
"""A test that the timers pages say what the records say: every cell of site/data/timers.json (and so of the
comparison page) and every row of the results page, computed again here from the records' own fields
(records/timers-isr, schema timers-isr/1; each row's size record; records/timers/<board>; or a configuration's dated
records, configs/<id>/records/timers-isr-<date>/ and timers-<date>/), not with
site/timers_tables.py's code, while the data itself is read from each configuration's own files:
  - each scenario's class is the record's class, and its words fit it: "passed" only where the verdict is pass
    within its documentation or ours; "caught" only for a control the verdict caught; a scenario the library's
    documentation does not cover (the record's class outside, or not applicable) is "not applicable" with its use
    file's reason, never a verdict word (the reviewer's ruling, 2026-12-12);
  - the trial counts are the sums of the record's blocks; the observed counts the sums of its faults;
  - the longest wait of an interrupt is the largest irq_wait_cycles of each cache state over the record (both
    scenarios), where the configuration takes interrupts off, and "–" where not; the coverage is the record's; a configuration
    with neither scenario shown says "not applicable" for both;
  - every record has its cell in the data, and the results page links each one shown; nothing else is there. Of a
    configuration's records on one board (a fixed one and dated ones after a library update), the one the data names
    is checked and the others are history; where the data names none of them there must be one (pick()).
The bytes of the one-context series: every row of every board that the data shows is its size record's
(flash, static RAM, RAM per alarm with our adapter's own storage named apart, the kernel stubs counted apart), on
the results page too. Its cycles: every operation of every record has its six cells as the record's first pass gives
them (per cache and N, the lowest and highest mean over the placements), the reference's from the baselines of all
the board's records; a configuration its sizes say is not on the boards is listed as not timed, with why.
Usage: python3 -I site/test_timers_data.py      exit 0: every cell equal
"""
import glob
import json
import os
import re
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import timers_data   # noqa: E402
import timers_tables as t   # noqa: E402

RECORDS = os.path.join(ROOT, "records/timers-isr")
CYCLES = os.path.join(ROOT, "records/timers")
DATED = os.path.join(ROOT, "libs", "*", "timers", "*", "configs", "*", "records")
fails = []
cells = 0


def fixed(v, digits):
    """a record's value (never negative) as text with so many decimals, an exact half upwards: counted in whole last
    digits with exact fractions, the test's own way and not the pages' (site/kindgen.py), so that it can disagree"""
    n = str((2 * Fraction(v) * 10 ** digits + 1) // 2).rjust(digits + 1, "0")
    return n[:len(n) - digits] + ("." + n[-digits:] if digits else "")


def check(cond, what):
    if not cond:
        fails.append(what)
        print("FAIL " + what)


def expected(r, scen):
    """the cell's text, from the record's fields"""
    blocks = [c for c in r["result"]["r"] if c["scenario"] == scen]
    trials = sum(c["trials"] for c in blocks)
    seen = {}
    for c in blocks:
        for kind, n in c["faults"].items():
            seen[kind] = seen.get(kind, 0) + n
    n = sum(seen.values())
    k, v = r["class"][scen], r["verdict"][scen]
    if k == "control":
        return f"caught in {n} of {trials} trials" if v == "caught" else "NOT CAUGHT"
    return f"passed, {trials} trials" if v == "pass" else f"FAIL: {n} of {trials} trials: " + "; ".join(sorted(seen))


def wait(r, scens):
    out = []
    for cache in ("off", "on"):
        w = [c["irq_wait_cycles"] for c in r["result"]["r"]
             if c["cache"] == cache and c["scenario"] in scens and c["irq_wait_cycles"] is not None]
        out.append(str(max(w)) if w else "–")
    return " / ".join(out)


def pick(found, named, key):
    """found: [(file, record)], a configuration's records on a board possibly several (fixed and dated): of each
    key's records the one the data names (named: paths from ROOT); with none named, the key's only record"""
    groups = {}
    for f, r in found:
        groups.setdefault(key(r), []).append((f, r))
    out = []
    for k, g in groups.items():
        shown = [x for x in g if os.path.relpath(x[0], ROOT) in named]
        check(len(shown) == 1 or (not shown and len(g) == 1), f"{k}: one record shown of {[os.path.relpath(f, ROOT) for f, _ in g]}")
        out += shown or g
    return sorted(out)


PHRASES = re.compile(r"NOT CAUGHT|nothing observed|observed|caught|passed|FAIL")
data = json.load(open(timers_data.OUT))
page = open(os.path.join(ROOT, t.PAGE)).read()
cfg = {c["adapter"]: c for c in data["configs"]}
recs = pick([(f, json.load(open(f))) for f in sorted(glob.glob(os.path.join(RECORDS, "*", "*", "adapter_*.json"))
                                                    + glob.glob(os.path.join(DATED, "timers-isr-*", "*.json")))],
            {c["record"] for cb in data["cells"].values() for c in cb.values() if c.get("record")},
            lambda r: (r.get("board_decoded"), r["adapter"]))
check(set(cfg) <= {r["adapter"] for _, r in recs}, "every configuration of the data has records")
n_seen = 0
for f, r in recs:
    if r["adapter"] not in cfg:
        continue
    b = next((x["name"] for x in data["boards"] if (r.get("board_decoded") or "").startswith(x["name"])), None)
    cell = data["cells"].get(b, {}).get(r["adapter"])
    check(cell is not None, f"{f}: its cell in the data")
    if cell is None:
        continue
    n_seen += 1
    shown = []
    for scen in ("S1", "S2"):
        k, got = r["class"][scen], cell[scen]["text"]
        if cell[scen]["class"] == "na":
            check(k in ("na", "outside"), f"{f} {scen}: not applicable only where the record is outside or not applicable ({k})")
            check(got.startswith("not applicable (") and got.endswith(")"), f"{f} {scen}: not applicable with its reason ({got[:60]})")
            check(cell[scen]["tone"] == "na" and cell[scen]["badge"] == [0, len("not applicable")],
                  f"{f} {scen}: not applicable is a neutral badge, no colour")
            cells += 1
            continue
        shown.append(scen)
        check(cell[scen]["class"] == k, f"{f} {scen}: class {cell[scen]['class']} is the record's {k}")
        want = expected(r, scen)
        check(got.startswith(want), f"{f} {scen}: {got!r} begins with {want!r}")
        tone = "ok" if got.startswith(("passed", "caught")) else "bad"
        check(cell[scen]["tone"] == tone, f"{f} {scen}: coloured {cell[scen]['tone']!r}, the text says {tone!r}")
        bd, sh, sb = cell[scen]["badge"], cell[scen]["short"], cell[scen]["short_badge"]
        check(bool(bd) and bool(PHRASES.fullmatch(got[bd[0]:bd[1]])), f"{f} {scen}: its badge {bd} is the verdict's words")
        check(bool(sb) and bool(bd) and got[bd[0]:bd[1]] == sh[sb[0]:sb[1]], f"{f} {scen}: the short form {sh!r} has the cell's verdict")
        if bd:
            frag = f'<span class="v-{tone}">{got[bd[0]:bd[1]]}</span>{got[bd[1]:bd[1] + 12]}'
            check(frag in page, f"{f} {scen}: the results page has the badge {frag!r}")
        cells += 1
    if shown:
        # the wait and the coverage are the record's, over the whole sweep (both scenarios), as published
        check(cell["wait"] == (wait(r, ("S1", "S2")) if cfg[r["adapter"]]["masks"] else "–"), f"{f}: wait {cell['wait']}")
        cv = r.get("coverage") or {}
        check(cell["coverage"] == (f"{cv['reached']} of {cv['instructions']}" if cv.get("instructions") else "–"), f"{f}: coverage")
        check(os.path.relpath(f, os.path.join(ROOT, "site/content")) in page, f"{f}: linked on the results page")
    else:
        check(cell["wait"] == cell["coverage"] == "not applicable" and not cell["record"], f"{f}: neither scenario shown")
check(sum(len(v) for v in data["cells"].values()) == n_seen, "every cell of the data is a record's")
check(open(timers_data.OUT).read() == timers_data.text(), "site/data/timers.json is up to date")
check(len(set(t.page_text(os.path.join(ROOT, t.PAGE)))) == 1, "the results page is up to date")


def size_texts(z):
    """a row's bytes as the page gives them, from the record's fields"""
    per = str(z["ram_per_alarm_bytes"]) + (f" + {z['adapter_per_alarm_bytes']} (our adapter)" if z.get("adapter_per_alarm_bytes") else "")
    stubs = [f"{z[k]} {w}" for k, w in (("stub_code_bytes", "code"), ("stub_ram_bytes", "RAM")) if z.get(k)]
    unlinked = [sec for what, sec in z.get("apart_not_linked") or [] if what == "stub"]
    st = (", ".join(stubs) + ("; others named, not linked" if unlinked else "")) if stubs else \
        ("named, not linked" if unlinked else "–")
    return [str(z["flash_bytes"]), str(z["ram_static_bytes"]), per, st]


size_cells = 0
sizes_part = page[page.index(t.MARK_SA):page.index(t.MARK_SB)]
size_recs = {}   # board: {configuration: its row} over the records the board's rows name
for b, zb in data["sizes"].items():
    fold = sizes_part[sizes_part.index(f'<details id="{t.slug(b)}-bytes"'):]
    fold = fold[:fold.index("</details>")]
    rows = size_recs.setdefault(b, {})
    for a, got in zb["rows"].items():
        f = os.path.join(ROOT, got["record"])
        r = json.load(open(f))
        rows.update(r["rows"])
        z = r["reference"] if a == "adapter_ref" else r["rows"][a]
        want = size_texts(z)
        check([got[k] for k in ("flash", "ram_static", "ram_per_alarm", "stubs")] == want, f"{f} {a}: the data's bytes are the record's {want}")
        name = t.SIZE_REF_NAME if a == "adapter_ref" else cfg[a]["name"]
        link = os.path.relpath(f, os.path.join(ROOT, "site/content"))
        check(f"| [{name}]({link}) |{t.tc(a)} " + " | ".join(want) + " |" in fold, f"{f} {a}: the page's row is the record's, linked to it")
        size_cells += 4
    check(fold.count("\n| ") - 1 == len(zb["rows"]), f"{b}: the page's table has the data's rows only")


def six(runs, part, op):
    out = []
    for cache in ("on", "off"):
        for n in (1, 10, 100):
            v = [ru[part][f"{op}/n{n}/cache_{cache}"]["mean"] for ru in runs if f"{op}/n{n}/cache_{cache}" in (ru.get(part) or {})]
            lo, hi = (fixed(min(v), 0), fixed(max(v), 0)) if v else ("–", "–")
            out.append(lo if lo == hi else f"{lo}–{hi}")
    return out


def firsts(r):
    return [min(im["runs"], key=lambda x: x["pass"]) for im in r["images"]]


cycle_cells = 0
part = page[page.index(t.MARK_CA):page.index(t.MARK_CB)]
by = {}
for f, r in pick([(f, json.load(open(f))) for f in sorted(glob.glob(os.path.join(CYCLES, "*", "adapter_*.json"))
                                                          + glob.glob(os.path.join(DATED, "timers-2*", "*.json")))],
                 {row["record"] for cb in data["cycles"].values() for row in cb["rows"].values()},
                 lambda r: (t.board_name(r)[0], r["adapter"])):
    by.setdefault(t.board_name(r)[0], []).append((f, r))
check(set(data["cycles"]) == set(by), f"the boards of the data are the cycle records' ({sorted(data['cycles'])})")
for b, rs in by.items():
    cb = data["cycles"].get(b)
    if cb is None:
        continue
    fold = part[part.index(f'<details id="{t.slug(b)}-cycles"'):]
    fold = fold[:fold.index("</details>")]
    check(set(cb["rows"]) == {r["adapter"] for _, r in rs if r["adapter"] in cfg}, f"{b}: the data's rows are the records'")
    for f, r in rs:
        if r["adapter"] not in cfg:
            continue
        row = cb["rows"][r["adapter"]]
        check(set(row["ops"]) == set(r["ops"]), f"{f}: the data's operations are the record's")
        check(row["record"] == os.path.relpath(f, ROOT), f"{f}: the data links the record")
        for op in r["ops"]:
            want = six(firsts(r), "results", op)
            check(row["ops"][op] == want, f"{f} {op}: {row['ops'][op]} is {want}")
            sec = fold[fold.index(f"(`{op}`)"):]
            sec = sec[:sec.index("\n\n", sec.index("|---"))]
            check(cfg[r["adapter"]]["name"] in sec and " | ".join(want) + " |" in sec, f"{f} {op}: the page's row is the record's")
            cycle_cells += 6
    runs = [ru for _, r in rs for ru in firsts(r)]
    for op, _ in t.OPS:
        want = six(runs, "baseline", op)
        if all(c == "–" for c in want):
            check(op not in cb["reference"], f"{b}: no reference row for {op}")
            continue
        check(cb["reference"].get(op) == want, f"{b} reference {op}: {cb['reference'].get(op)} is {want}")
        cycle_cells += 6
    off = sorted(a for a, z in size_recs.get(b, {}).items() if z.get("on_boards") is False and a in cfg)
    check(sorted(cb["not_timed"]) == off and all(cb["not_timed"].values()), f"{b}: not timed {sorted(cb['not_timed'])} as the sizes say ({off}), each with why")
    for a in off:
        check("Not timed: " + cb["not_timed"][a] in fold, f"{b}: the page says why {a} is not timed")

print(f"{len(recs)} ISR records, {sum(len(v) for v in by.values())} cycle records; "
      f"{cells} cells compared, {size_cells} cells of bytes, {cycle_cells} cells of cycles; {len(fails)} failed")
sys.exit(1 if fails else 0)
