#!/usr/bin/env python3
"""A test that site/data/pools.json gives, for every table of the pools
results page, what site/pools_tables.py prints: per board the results
page's one table (bytes, init, the pattern pair, what each library
documents), and on the page of every pattern the bytes-and-init table and
each pattern's table, every configuration's cells in the same order (the
label of our row in its name cell), and the reference free list, the
baseline, as the last row; each board's fold-out "Use from interrupts" as the
data says, "not applicable" for a library that documents no use from
interrupts. Also that the committed file is up to date (pools_data.py).

Usage: python3 -I site/test_pools_data.py      exit 0: every cell equal
"""
import json
import re
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import pools_data      # noqa: E402
import pools_tables as t   # noqa: E402
import tools_version   # noqa: E402


def cells(line):
    return [x.strip() for x in line.strip().strip("|").split("|")]


def sections(block):
    """board -> {"" (the board's table) / "Bytes and init" / a pattern -> [cells of each data row]}, read from the
    fold-outs: a board's fold-out has the summary "<strong>Board</strong>, ...", its nested one every pattern,
    whose tables follow the bold labels "**Bytes and init.**" and "**`<pattern>`**"."""
    out, cur, sub, depth, tools_col = {}, None, "", 0, False
    for line in block.splitlines():
        if line.startswith("| Configuration"):   # the Tools column, when the tree has a RELEASE: left out here
            tools_col = cells(line)[1] == "Tools"
        if line.startswith("<details"):
            depth += 1
        elif line.startswith("</details>"):
            depth -= 1
            sub = ""
        elif line.startswith("<summary><strong>") and depth == 1:
            cur = re.match(r"<summary><strong>(.+?)</strong>", line).group(1)
            out[cur], sub = {"": []}, ""
        elif cur and depth == 2 and line.startswith("**Use from interrupts.**"):
            sub = "Use from interrupts"; out[cur][sub] = []
        elif cur and depth == 2 and line.startswith("**Bytes and init.**"):
            sub = "Bytes and init"; out[cur][sub] = []
        elif cur and depth == 2 and line.startswith("**`"):
            sub = re.match(r"\*\*`(\w+)`\*\*", line).group(1); out[cur][sub] = []
        elif line.startswith("| ") and cur and depth >= 1 and not line.startswith("| Configuration") and not line.startswith("|---"):
            c = cells(line)
            if tools_col:
                del c[1]
            out[cur][sub].append(c)
    return out


def compare(data, summary, every):
    """(cells compared, failures) of data against the page block: per board its table (the pattern t.SUMMARY) and,
    in its nested fold-out, every pattern (summary and every are the same block: the page holds both)."""
    fails, n = [], 0
    if not data["published"]:
        for b in (summary, every):
            if data["boards"] or data["rows"] or data["configurations"] or "not published yet" not in b:
                fails.append("no records: the file or a page does not say the series is not published")
        return n, fails
    cfg = {c["adapter"]: c for c in data["configurations"]}
    claim = lambda c: t.claim_cell(c)   # noqa: E731
    sec_s, sec_a = sections(summary), sections(every)
    for b in data["boards"]:
        if b["name"] not in sec_s or b["name"] not in sec_a:
            fails.append(f"{b['id']}: no section on a page")
            continue
        rows = [r for r in data["rows"] if r["board"] == b["id"] and r["cycles"]]   # the tables: the timed rows
        base = next(x for x in data["baseline"] if x["board"] == b["id"])
        bc = claim(data.get("baseline_documented"))
        rng = lambda cyc, keys: [t.range_text(cyc[c][k]) for c, k in keys]   # noqa: E731
        init = [("on", "init"), ("off", "init")]
        pat = lambda s: [(c, f"{s}/{o}") for c in ("on", "off") for o in t.OPS]   # noqa: E731
        # the results page: one table
        page = sec_s[b["name"]][""]
        if len(page) != len(rows) + 1:
            fails.append(f"{b['id']}: {len(page)} rows in the results page's table, {len(rows)} + 1 in the file")
        else:
            for got, r in zip(page, rows):
                c = cfg[r["adapter"]]
                want = [c["lock"], "?" if r["flash_bytes"] is None else str(r["flash_bytes"]),
                        "?" if r["ram_bytes"] is None else str(r["ram_bytes"])] + rng(r["cycles"], init + pat(t.SUMMARY)) \
                    + [claim(c["documented_interrupts"])]
                n += len(want) + 1
                if got[1:] != want:
                    fails.append(f"{b['id']} {r['adapter']} results page: page {got[1:]}, file {want}")
                if not got[0].startswith("[" + c["name"] + "]") or (c["pin"] and not got[0].endswith(" · " + c["pin"])) \
                        or (not c["pin"] and " · " in got[0]):
                    fails.append(f"{b['id']} {r['adapter']}: name or pin differs ({got[0][:70]})")
                if (t.OURS_LABEL in got[0]) != (c["role"] == "ours"):
                    fails.append(f"{b['id']} {r['adapter']}: the label of our row is wrong")
            want = [t.BASE_LABEL, "none", "–", "–"] + rng(base["cycles"], init + pat(t.SUMMARY)) + [bc]
            n += len(want)
            if page[-1] != want:
                fails.append(f"{b['id']}: the baseline row of the results page differs ({page[-1]} / {want})")
        # the page of every pattern: bytes and init, then each pattern
        page = sec_a[b["name"]].get("Bytes and init", [])
        if len(page) != len(rows) + 1:
            fails.append(f"{b['id']}: {len(page)} rows in the bytes table, {len(rows)} + 1 in the file")
            continue
        for got, r in zip(page, rows):
            c = cfg[r["adapter"]]
            want = [c["library"] or "–", c["pin"] or "–", c["lock"], "?" if r["flash_bytes"] is None else str(r["flash_bytes"]),
                    "?" if r["ram_bytes"] is None else str(r["ram_bytes"])] + rng(r["cycles"], init) + [claim(c["documented_interrupts"])]
            n += len(want)
            if got[1:] != want:
                fails.append(f"{b['id']} {r['adapter']} bytes/init: page {got[1:]}, file {want}")
            if not got[0].startswith("[" + c["name"] + "]"):
                fails.append(f"{b['id']} {r['adapter']}: row order differs ({got[0][:50]})")
            if (t.OURS_LABEL in got[0]) != (c["role"] == "ours"):
                fails.append(f"{b['id']} {r['adapter']}: the label of our row is wrong")
        if page[-1][0] != t.BASE_LABEL or page[-1][-3:] != rng(base["cycles"], init) + [bc]:
            fails.append(f"{b['id']}: the baseline row of the bytes table differs ({page[-1]})")
        for s in data["scenarios"][1:]:
            page = sec_a[b["name"]].get(s["key"], [])
            want_rows = [(cfg[r["adapter"]]["name"], r["cycles"]) for r in rows] + [(t.BASE_LABEL, base["cycles"])]
            if len(page) != len(want_rows):
                fails.append(f"{b['id']} {s['key']}: {len(page)} rows on the page, {len(want_rows)} in the file")
                continue
            for got, (name, cyc) in zip(page, want_rows):
                want = rng(cyc, pat(s["key"]))
                n += len(want)
                if got[1:] != want or not (got[0] == name or got[0].startswith("[" + name + "]")):
                    fails.append(f"{b['id']} {s['key']} {name}: page {got}, file {want}")
    return n, fails


def main():
    fails = []
    if open(pools_data.OUT).read() != pools_data.text():
        fails.append("site/data/pools.json is not up to date")
    for pg in t.PAGES.values():
        if len(set(t.page_text(os.path.join(ROOT, pg)))) != 1:
            fails.append(f"{pg} is not up to date")
    data = json.load(open(pools_data.OUT))
    blk = t.block()
    n0, f0 = compare(data, blk, blk)
    fails += f0
    if {r["adapter"] for r in data["rows"] if r["board"] in ("nucleo-g0b1re", "sam-d20-xpro")} & {"adapter_heapless"}:
        fails.append("heapless on a Cortex-M0+ board")
    # each board's fold-out "Use from interrupts" says what the data says
    if "isr_source" in data:
        sec = sections(blk)
        cfg = {c["adapter"]: c for c in data["configurations"]}
        for b in data["boards"]:
            rows = sec.get(b["name"], {}).get("Use from interrupts", [])
            want = []
            for r in data["rows"]:
                if r["board"] == b["id"]:   # every configuration with a result on the board, in the data's order
                    c = cfg[r["adapter"]]
                    # a dated placed record's own date and tools follow its link (tools_version.dated_text)
                    want += [(c["name"], r["isr"]["text"] + (f" ({tools_version.dated_text(r['isr']['dated'])})"
                                                             if r["isr"].get("dated") else ""), r["isr"]["tone"])
                             if r.get("isr") else
                             (c["name"], "not applicable" if c["role"] == "library" and not c["use"]["interrupts"] else "–", "")]
            base = next(x for x in data["baseline_isr"] if x["board"] == b["id"])
            want.append((t.BASE_LABEL, base["text"], base["tone"]))
            want += [(x["name"], x["text"], x["tone"]) for x in data["isr_controls"] if x["board"] == b["id"]]
            if len(rows) != len(want):
                fails.append(f"{b['id']}: {len(rows)} rows in 'Use from interrupts', {len(want)} in the data")
                continue
            for got, (name, text, tone) in zip(rows, want):
                n0 += 1
                # the cell links to its record; its colour (site/verdicts.py) is a span inside the link, the data's tone
                m = re.search(r'<span class="v-(ok|note|bad)">([^<]*)</span>', got[2])
                cell, got_tone = (got[2][:m.start()] + m.group(2) + got[2][m.end():], m.group(1)) if m else (got[2], "")
                cell = re.sub(r"^\[(.*)\]\([^)]*\)( \(\d{4}-\d\d-\d\d, tools v[\d.]+\))?$", r"\1\2", cell)
                if m and not re.fullmatch(r"NOT CAUGHT|nothing observed|observed|caught|passed|FAILED", m.group(2)):
                    fails.append(f"{b['id']} {name}: the badge {m.group(2)!r} is not a verdict's words")
                if not got[0].startswith(("[" + name + "]", name)) or cell != text.replace("|", "\\|"):
                    fails.append(f"{b['id']} {name}: 'Use from interrupts' says {cell[:80]!r}, the data {text[:80]!r}")
                if got_tone != tone:
                    fails.append(f"{b['id']} {name}: 'Use from interrupts' coloured {got_tone!r}, the data {tone!r}")
        for c in data["configurations"]:
            for n in c["notes"] if c.get("variant_of") else []:
                if n["md"] not in blk:
                    fails.append(f"{c['id']}: its note is not on the results page")
        if [x for x in data["rows"] if x.get("isr") and x["isr"]["class"] == "outside"
                and any(w in x["isr"]["text"] for w in ("pass", "FAIL", "fail", "caught"))]:
            fails.append("a verdict word for a library outside its documentation")
    # the comparison page's short form (site/pools_isr.py short) carries the same verdict as the full text: the same
    # badge words, its class at the end where not within, "–"-free; in the committed data
    cd = json.load(open(pools_data.OUT))
    ns = 0
    for v in ([r["isr"] for r in cd["rows"] if r.get("isr")]
              + cd.get("baseline_isr", []) + cd.get("isr_controls", [])):
        ns += 1
        b, sb = v["badge"], v["short_badge"]
        if (b is None) != (sb is None) or (b and v["text"][b[0]:b[1]] != v["short"][sb[0]:sb[1]]):
            fails.append(f"short form {v['short']!r}: not the verdict of {v['text'][:60]!r}")
        want = {"outside": " (outside its documentation)", "control": " (our control)", "ours": " (ours)"}.get(v["class"], "")
        if want and not v["short"].endswith(want):
            fails.append(f"short form {v['short']!r}: its class {v['class']} not said")
        if v["class"] == "outside" and any(w in v["short"] for w in ("pass", "FAIL", "caught")):
            fails.append(f"short form {v['short']!r}: a verdict word outside the documentation")
    print(f"{ns} short forms checked")
    for f in fails:
        print("FAIL " + f)
    print(f"{n0} cells compared; {len(fails)} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
