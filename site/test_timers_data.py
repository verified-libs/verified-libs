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

The bytes of the one-context series (records/timers/sizes, schema timers-sizes/1), from the records' own fields:
  - every row of every board's sizes record is in the data and in the board's table on the results page, and
    nothing else is: flash, static RAM, RAM per alarm (with our adapter's own storage named apart) and the kernel
    stubs (code and RAM; "named, not linked" where the library names stubs the linker left out; "–" only where it
    names none), the reference without a lock under its own name;
  - sizes from outside records/ are marked preview, with no record link, and the page says so;
  - a changed size changes its cell.
The sizes are checked on the committed records and, if it exists, on a directory of record-shaped files outside
the tree (VL_TIMERS_SIZES_PREVIEW, default ~/vl-scratch/timers-sizes-preview: the host build's).

The cycles of the one-context series (records/timers/<board>, schema timers-bench/1), from the records' own fields:
  - every operation of every record has its six cells in the data and its row in the board's table on the results
    page: per cache (on, then off) and N = 1, 10, 100 the lowest and highest "mean" of the first pass over the
    placements, as one number where they round the same; the reference's from the baselines of all the board's
    records; an operation a record does not have is not shown for it;
  - a configuration whose sizes say on_boards false is listed as not timed, with why; cycles from outside records/
    are marked preview, without a record link;
  - a changed mean changes its cell.
Checked on the committed records and, if they exist, on records outside the tree (VL_TIMERS_CYCLES_PREVIEW,
default ~/vl-scratch/timers-cost-a/records-preview, with the sizes of VL_TIMERS_SIZES_PREVIEW).
Usage: python3 -I site/test_timers_data.py      exit 0: every cell equal
"""
import copy
import glob
import json
import os
import re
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


PHRASES = re.compile(r"NOT CAUGHT|nothing observed|observed|caught|passed|FAIL")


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
            # the colour says what the text says (site/verdicts.py): green, amber outside only, red, none for "–"
            tone = ("" if got.startswith("–") else "ok" if got.startswith(("passed", "nothing observed", "caught"))
                    else "note" if k == "outside" and got.startswith("observed") else "bad")
            check(cell[scen]["tone"] == tone, f"{label}{f} {scen}: coloured {cell[scen]['tone']!r}, the text says {tone!r}")
            sh, sb = cell[scen]["short"], cell[scen]["short_badge"]
            b0 = cell[scen]["badge"]
            check((sb is None) == (not tone) and (not sb or (b0 and got[b0[0]:b0[1]] == sh[sb[0]:sb[1]])),
                  f"{label}{f} {scen}: the short form {sh!r} has the same verdict as the cell")
            check(sh.startswith("–") == got.startswith("–"), f"{label}{f} {scen}: the short form is '–' where the cell is")
            bd = cell[scen]["badge"]
            check((bd is None) == (not tone) and (not bd or PHRASES.fullmatch(got[bd[0]:bd[1]])),
                  f"{label}{f} {scen}: its badge {bd} is the verdict's words")
            if page is not None and bd:
                frag = f'<span class="v-{tone}">{got[bd[0]:bd[1]]}</span>{got[bd[1]:bd[1] + 12]}'
                check(frag in page, f"{label}{f} {scen}: the results page has the badge {frag!r}")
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
        check(d2["cells"][b][json.load(open(within))["adapter"]]["S1"]["tone"] == "bad", "changed: the FAIL is red")
else:
    print("no record within its documentation in S1: the changed-record case is not run")



def size_texts(z):
    """a row's bytes as the page gives them, from the record's fields"""
    per = str(z["ram_per_alarm_bytes"])
    if z.get("adapter_per_alarm_bytes"):
        per += f" + {z['adapter_per_alarm_bytes']} (our adapter)"
    stubs = []
    if z.get("stub_code_bytes"):
        stubs.append(f"{z['stub_code_bytes']} code")
    if z.get("stub_ram_bytes"):
        stubs.append(f"{z['stub_ram_bytes']} RAM")
    unlinked = [sec for what, sec in z.get("apart_not_linked") or [] if what == "stub"]
    if stubs:
        st = ", ".join(stubs) + ("; others named, not linked" if unlinked else "")
    else:
        st = "named, not linked" if unlinked else "–"
    return [str(z["flash_bytes"]), str(z["ram_static_bytes"]), per, st]


size_cells = 0


def compare_sizes(sdir, label):
    global size_cells
    files = sorted(glob.glob(os.path.join(sdir, "*.json")))
    d = timers_data.data(None, sdir)
    with tempfile.TemporaryDirectory() as tmp:
        pg = os.path.join(tmp, "results-timers.md")
        open(pg, "w").write(open(os.path.join(ROOT, t.PAGE)).read())
        page = t.page_text(pg, None, sdir)[1]
    sizes_part = page[page.index(t.MARK_SA):page.index(t.MARK_SB)]
    check(len(d["sizes"]) == len(files), f"{label}one board in the data per sizes file ({len(d['sizes'])} of {len(files)})")
    inside = os.path.abspath(sdir).startswith(t.SIZES + os.sep) or os.path.abspath(sdir) == t.SIZES
    for f in files:
        r = json.load(open(f))
        b = t.SIZE_BOARD.get(r["board"])
        zb = d["sizes"].get(b)
        check(zb is not None, f"{label}{f}: its board in the data")
        if zb is None:
            continue
        check(zb["preview"] == (not inside), f"{label}{f}: preview {zb['preview']} as its directory")
        check((zb["record"] is None) == (not inside), f"{label}{f}: a record link only for a record")
        # a sizes record holds every configuration's row; the shown ones only are in the data and on the page
        want_rows = {a: z for a, z in dict(r["rows"], adapter_ref=r["reference"]).items() if a in t.SIZE_ROWS}
        check(set(zb["rows"]) == set(want_rows), f"{label}{f}: the rows of the data are the record's shown ones")
        fold = sizes_part[sizes_part.index(f'<details id="{t.slug(b)}-bytes"'):]
        fold = fold[:fold.index("</details>")]
        for a, name in t.ALL_LIBS:
            if a not in t.SIZE_ROWS:
                check(f"| {name} |" not in fold, f"{label}{f} {a}: a configuration not shown has no row")
        check(("*PREVIEW" in fold) == (not inside), f"{label}{f}: the page says preview where it is one")
        for a, z in want_rows.items():
            want = size_texts(z)
            got = zb["rows"].get(a) or {}
            check([got.get(k) for k in ("flash", "ram_static", "ram_per_alarm", "stubs")] == want,
                  f"{label}{f} {a}: the data's bytes {got} are the record's {want}")
            name = t.SIZE_REF_NAME if a == "adapter_ref" else t.NAMES[a]
            # (the Tools column, when the tree has a RELEASE, follows the name: timers_tables.tc)
            check(f"| {name} |{t.tc(a)} " + " | ".join(want) + " |" in fold, f"{label}{f} {a}: the page's row is the record's")
            size_cells += 4
        check(fold.count("\n| ") - 1 == len(want_rows), f"{label}{f}: the page's table has the record's rows only")
    return d


compare_sizes(t.SIZES, "")
other = os.environ.get("VL_TIMERS_SIZES_PREVIEW", os.path.expanduser("~/vl-scratch/timers-sizes-preview"))
if os.path.isdir(other) and glob.glob(os.path.join(other, "*.json")):
    compare_sizes(other, "preview: ")
    # a changed size changes its cell
    with tempfile.TemporaryDirectory() as d:
        fs = sorted(glob.glob(os.path.join(other, "*.json")))
        for f in fs:
            r = json.load(open(f))
            if f == fs[0]:
                r["rows"]["adapter_lwip"]["flash_bytes"] += 1000
            json.dump(r, open(os.path.join(d, os.path.basename(f)), "w"))
        r0 = json.load(open(fs[0]))
        got = timers_data.data(None, d)["sizes"][t.SIZE_BOARD[r0["board"]]]["rows"]["adapter_lwip"]["flash"]
        check(got == str(r0["rows"]["adapter_lwip"]["flash_bytes"] + 1000), f"changed: the changed size's cell ({got})")
else:
    print(f"no sizes outside the tree at {other}: the preview case is not run")



def six(runs, part, op):
    out = []
    for cache in ("on", "off"):
        for n in (1, 10, 100):
            v = [ru[part][f"{op}/n{n}/cache_{cache}"]["mean"] for ru in runs if f"{op}/n{n}/cache_{cache}" in (ru.get(part) or {})]
            if not v:
                out.append("–")
                continue
            lo, hi = f"{min(v):.0f}", f"{max(v):.0f}"
            out.append(lo if lo == hi else f"{lo}–{hi}")
    return out


def firsts(r):
    return [min(im["runs"], key=lambda x: x["pass"]) for im in r["images"]]


cycle_cells = 0


def compare_cycles(cdir, sdir, label):
    global cycle_cells
    files = sorted(glob.glob(os.path.join(cdir, "*", "adapter_*.json")))
    d = timers_data.data(None, sdir, cdir)
    with tempfile.TemporaryDirectory() as tmp:
        pg = os.path.join(tmp, "results-timers.md")
        open(pg, "w").write(open(os.path.join(ROOT, t.PAGE)).read())
        page = t.page_text(pg, None, sdir, cdir)[1]
    part = page[page.index(t.MARK_CA):page.index(t.MARK_CB)]
    inside = os.path.abspath(cdir).startswith(t.CYCLES + os.sep) or os.path.abspath(cdir) == t.CYCLES
    by = {}
    for f in files:
        r = json.load(open(f))
        by.setdefault(r["board"], []).append((f, r))
    check(set(d["cycles"]) == set(by), f"{label}the boards of the data are the records' ({sorted(d['cycles'])})")
    sizes_by = {t.SIZE_BOARD[json.load(open(f))["board"]]: json.load(open(f)) for f in glob.glob(os.path.join(sdir or t.SIZES, "*.json"))}
    for b, recs in by.items():
        cb = d["cycles"].get(b)
        if cb is None:
            continue
        fold = part[part.index(f'<details id="{t.slug(b)}-cycles"'):]
        fold = fold[:fold.index("</details>")]
        check(("*PREVIEW" in fold) == (not inside or any(r["mode"] != "series" for _, r in recs)),
              f"{label}{b}: the page says preview where it is one")
        check(set(cb["rows"]) == {r["adapter"] for _, r in recs}, f"{label}{b}: the data's rows are the records'")
        for f, r in recs:
            row = cb["rows"][r["adapter"]]
            check(set(row["ops"]) == set(r["ops"]), f"{label}{f}: the data's operations are the record's")
            check((row["record"] is None) == (not inside), f"{label}{f}: a record link only for a record")
            for op in r["ops"]:
                want = six(firsts(r), "results", op)
                check(row["ops"][op] == want, f"{label}{f} {op}: {row['ops'][op]} is {want}")
                sec = fold[fold.index(f"(`{op}`)"):]
                sec = sec[:sec.index("\n\n", sec.index("|---"))]
                check(f"{t.NAMES[r['adapter']]}" in sec and " | ".join(want) + " |" in sec,
                      f"{label}{f} {op}: the page's row is the record's")
                cycle_cells += 6
            for op, _ in t.OPS:
                if op in r["ops"]:
                    continue
                if f"(`{op}`)" in fold:
                    sec = fold[fold.index(f"(`{op}`)"):]
                    sec = sec[:sec.index("\n\n", sec.index("|---"))]
                    check(f"| {t.NAMES[r['adapter']]}" not in sec and f"[{t.NAMES[r['adapter']]}]" not in sec,
                          f"{label}{f}: no row for {op}, not its operation")
        runs = [ru for _, r in recs for ru in firsts(r)]
        for op, _ in t.OPS:
            want = six(runs, "baseline", op)
            if all(c == "–" for c in want):
                check(op not in cb["reference"], f"{label}{b}: no reference row for {op}")
                continue
            check(cb["reference"].get(op) == want, f"{label}{b} reference {op}: {cb['reference'].get(op)} is {want}")
            cycle_cells += 6
        meta = sizes_by.get(b, {}).get("rows", {})
        off = sorted(a for a, z in meta.items() if z.get("on_boards") is False)
        check(sorted(cb["not_timed"]) == off and all(cb["not_timed"].values()),
              f"{label}{b}: not timed: {sorted(cb['not_timed'])} as the sizes say ({off}), each with why")
        for a in off:
            check("Not timed: " + t.NOT_ON_BOARDS[a] in fold, f"{label}{b}: the page says why {a} is not timed")
    return d


compare_cycles(t.CYCLES, None, "")
cother = os.environ.get("VL_TIMERS_CYCLES_PREVIEW", os.path.expanduser("~/vl-scratch/timers-cost-a/records-preview"))
if os.path.isdir(cother) and glob.glob(os.path.join(cother, "*", "adapter_*.json")):
    sp = other if os.path.isdir(other) else None
    compare_cycles(cother, sp, "cycles preview: ")
    with tempfile.TemporaryDirectory() as d:
        fs = sorted(glob.glob(os.path.join(cother, "*", "adapter_*.json")))
        for f in fs:
            r = json.load(open(f))
            if f == fs[0]:
                for im in r["images"]:
                    for ru in im["runs"]:
                        k = f"{r['ops'][0]}/n10/cache_on"
                        ru["results"][k]["mean"] += 5000
            dst = os.path.join(d, os.path.relpath(f, cother))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            json.dump(r, open(dst, "w"))
        r0 = json.load(open(fs[0]))
        got = timers_data.data(None, sp, d)["cycles"][r0["board"]]["rows"][r0["adapter"]]["ops"][r0["ops"][0]][1]
        want = six(firsts(r0), "results", r0["ops"][0])[1]
        check(got != want and int(got.split("–")[0]) >= 5000, f"changed: the changed mean's cell ({want} -> {got})")
else:
    print(f"no cycle records outside the tree at {cother}: the cycles preview case is not run")

print(f"{cells} cells compared, {size_cells} cells of bytes, {cycle_cells} cells of cycles; {len(fails)} failed")
sys.exit(1 if fails else 0)
