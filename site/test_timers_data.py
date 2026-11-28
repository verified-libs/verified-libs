#!/usr/bin/env python3
"""A test that the timers pages say what the records say: every cell of site/data/timers.json (and so of the
comparison page) and every row of the results page, computed again here from the records' own fields
(records/timers-isr, schema timers-isr/1), not with site/timers_tables.py's code:
  - each scenario's class is the record's class, and its words fit it: "passed" only where the verdict is pass
    within its documentation or ours; "caught" only for a control the verdict caught; for a library outside its
    documentation the observed count and kinds, never a verdict word; "–" where the scenario does not apply;
  - the trial counts are the sums of the record's blocks; the observed counts the sums of its faults;
  - the longest wait of an interrupt is the largest irq_wait_cycles of each cache state, where the configuration
    takes interrupts off, and "–" where not; the coverage is the record's;
  - every record is in the data and on the results page, linked; nothing else is;
  - no configuration but the series' listed ones appears in the data.
And on records made here in a temporary directory: a record whose verdict is changed changes its cell.
Usage: python3 -I site/test_timers_data.py      exit 0: every cell equal
"""
import copy
import glob
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import timers_data   # noqa: E402
import timers_tables as t   # noqa: E402

fails = []
cells = 0


def check(cond, what):
    if not cond:
        fails.append(what)
        print("FAIL " + what)


def expected(r, scen):
    """the cell's text, from the record's fields"""
    k = r["class"][scen]
    if k == "na":
        return None
    blocks = [c for c in r["result"]["r"] if c["scenario"] == scen]
    trials = sum(c["trials"] for c in blocks)
    seen = {}
    for c in blocks:
        for kind, n in c["faults"].items():
            seen[kind] = seen.get(kind, 0) + n
    n = sum(seen.values())
    v = r["verdict"][scen]
    if k == "outside":
        return f"observed in {n} of {trials} trials: " + "; ".join(sorted(seen)) if n else f"nothing observed in {trials} trials"
    if k == "control":
        return f"caught in {n} of {trials} trials" if v == "caught" else "NOT CAUGHT"
    return f"passed, {trials} trials" if v == "pass" else f"FAIL: {n} of {trials} trials: " + "; ".join(sorted(seen))


def wait(r):
    if r["adapter"] not in t.MASKS:
        return "–"
    out = []
    for cache in ("off", "on"):
        w = [c["irq_wait_cycles"] for c in r["result"]["r"] if c["cache"] == cache and c["irq_wait_cycles"] is not None]
        out.append(str(max(w)) if w else "–")
    return " / ".join(out)


def compare(rdir, data, page=None, label=""):
    global cells
    recs = []
    for f in sorted(glob.glob(os.path.join(rdir, "*", "*", "adapter_*.json"))):
        recs.append((f, json.load(open(f))))
    listed = {a for a, _ in t.LIBS + t.OURS}
    check({c["adapter"] for c in data["configs"]} == listed, f"{label}the configurations are the series' listed ones")
    seen = set()
    for f, r in recs:
        b = next((x["name"] for x in data["boards"] if (r.get("board_decoded") or "").startswith(x["name"])), None)
        check(b is not None, f"{label}{f}: its board in the data")
        cell = data["cells"].get(b, {}).get(r["adapter"])
        check(cell is not None, f"{label}{f}: its cell in the data")
        if cell is None:
            continue
        seen.add((b, r["adapter"]))
        for scen in ("S1", "S2"):
            want = expected(r, scen)
            got = cell[scen]["text"]
            k = r["class"][scen]
            check(cell[scen]["class"] == k, f"{label}{f} {scen}: class {cell[scen]['class']} is the record's {k}")
            if want is None:
                check(got.startswith("–"), f"{label}{f} {scen}: not applicable is shown as '–' ({got})")
            else:
                check(got.startswith(want), f"{label}{f} {scen}: {got!r} begins with {want!r}")
            if k == "outside":
                check(not any(w in got for w in ("passed", "FAIL", "caught")), f"{label}{f} {scen}: no verdict word outside")
            cells += 1
        check(cell["wait"] == wait(r), f"{label}{f}: wait {cell['wait']} is {wait(r)}")
        cv = r.get("coverage") or {}
        check(cell["coverage"] == (f"{cv['reached']} of {cv['instructions']}" if cv.get("instructions") else "–"),
              f"{label}{f}: coverage")
        if page is not None:
            check(os.path.relpath(f, os.path.join(ROOT, "site/content")) in page, f"{label}{f}: linked on the results page")
    n_cells = sum(len(v) for v in data["cells"].values())
    check(n_cells == len(seen) == len(recs), f"{label}{n_cells} cells for {len(recs)} records")


# the committed data and page, against the committed records
data = json.load(open(timers_data.OUT))
compare(t.RECORDS, data, open(os.path.join(ROOT, t.PAGE)).read())
check(open(timers_data.OUT).read() == timers_data.text(), "site/data/timers.json is up to date")
check(len(set(t.page_text(os.path.join(ROOT, t.PAGE)))) == 1, "the results page is up to date")

# a changed record changes its cell
recs = sorted(glob.glob(os.path.join(t.RECORDS, "*", "*", "adapter_*.json")))
within = next((f for f in recs if json.load(open(f))["class"]["S1"] == "within"), None)
if within:
    with tempfile.TemporaryDirectory() as d:
        for f in recs:
            dst = os.path.join(d, os.path.relpath(f, t.RECORDS))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            r = json.load(open(f))
            if f == within:
                r = copy.deepcopy(r)
                r["verdict"]["S1"] = "FAIL"
                r["result"]["r"][0]["faults"] = {"an alarm fired twice": 1}
            json.dump(r, open(dst, "w"))
        d2 = timers_data.data(d)
        compare(d, d2, label="changed: ")
        b = next(x["name"] for x in d2["boards"] if json.load(open(within))["board_decoded"].startswith(x["name"]))
        txt = d2["cells"][b][json.load(open(within))["adapter"]]["S1"]["text"]
        check(txt.startswith("FAIL: 1 of"), f"changed: the changed record's cell says FAIL ({txt})")
else:
    print("no record within its documentation in S1: the changed-record case is not run")

print(f"{cells} cells compared; {len(fails)} failed")
sys.exit(1 if fails else 0)
