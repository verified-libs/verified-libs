#!/usr/bin/env python3
"""compare_timers.py TREE OUT TIMERS_JSON: every value of a timers.json (site/timers_data.py's file, as published) looked up
in the configurations write_configs.py --kind timers wrote under OUT, as compare_pools.py does for the pools kind. The
cells' words are made from the result files with the site's own functions (site/timers_tables.py scen_cell, scen_short,
size_cells, range_text) and compared. A published concurrency cell of a library's scenario outside its documentation or
not applicable has no result file (the reviewer's ruling of 2026-12-12): NOT APPLICABLE, not a fault; so are the wait
and coverage cells of a record none of whose scenarios has a file. Exit 0 only with no difference, nothing missing and
no result file unused. Read only."""
import glob, json, os, re, sys

tree, out, tj = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, os.path.join(tree, "site"))
import timers_tables as t   # noqa: E402
import timers_data as td    # noqa: E402

FW = {"nrf5340": "nrf5340dk", "rp2350": "pico2", "samd20": "sam-d20-xpro", "stm32g0b1": "nucleo-g0b1re",
      "stm32g474": "nucleo-g474re", "stm32h723": "nucleo-h723zg"}
# the boards by the name the records and the page give them (timers_tables.SIZE_BOARD until the pages moved to the
# configurations model, site adcc78d9; since then this compare did not run)
BID = {"nRF5340 DK": "nrf5340dk", "NUCLEO-G0B1RE": "nucleo-g0b1re", "NUCLEO-G474RE": "nucleo-g474re",
       "NUCLEO-H723ZG": "nucleo-h723zg", "Raspberry Pi Pico 2 H": "pico2", "SAM D20 Xplained Pro": "sam-d20-xpro"}
D = json.load(open(tj))
DIRS = ("libs/*/timers/*/configs/*", "kinds/timers/ours/configs/*")
uses, res = {}, {}
for f in [g for d in DIRS for g in glob.glob(os.path.join(out, d, "use.json"))]:
    u = json.load(open(f))
    uses[u["config"]] = u
for f in [g for d in DIRS for g in glob.glob(os.path.join(out, d, "results", "*.json"))]:
    r = json.load(open(f))
    res[(r["config"], r["test"], r["board"], r["mode"])] = (os.path.relpath(f, out), r)
used, bad, missing, notappl = set(), [], [], []


def get(ad, test, board, mode=None):
    k = (uses[ad]["id"] if ad in uses else None, test, board, mode)
    if k not in res:
        return None
    used.add(k)
    return res[k][1]


def eq(path, want, got):
    if want != got:
        bad.append((path, want, got))


for c in D["configs"]:
    ad, p = c["adapter"], f"configs[{c['adapter']}]"
    u = uses.get(ad)
    if not u:
        missing.append(p); continue
    eq(p + ".name", c["name"], u["full_name"])
    eq(p + ".ours", c["ours"], bool(u.get("role")))
    eq(p + ".masks", c["masks"], bool(u.get("masks")))
    eq(p + ".own", False, u["own"])
for cl in D["claims"]:
    ad, pt = cl["adapter"], cl["point"]
    p = f"claims[{ad},{pt}]"
    u = uses.get(ad)
    x = (u or {}).get("scenarios" if pt in ("S1", "S2") else "contract", {}).get({"stop's answer": "stop"}.get(pt, pt))
    if not x:
        missing.append(p); continue
    # since the quote rule (2026-12-12): the published words are the note where we added words of ours, else the
    # library's words in quotation marks; a quote alone is the library's words, never ours
    n = x.get("note")
    parts = [re.sub(r'\\"', '"', q) for q in re.findall(r'"((?:[^"\\]|\\.)*)"', cl["documented"])]
    eq(p + ".class", cl["class"], x["class"])
    eq(p + ".quote", " ... ".join(parts) if parts else None, x.get("quote"))   # the library's words only
    if n:
        eq(p + ".note", [cl["documented"], cl["source"]], [n["text"], n["where"]])
    else:   # no words of ours: the published words are the quote alone, in quotation marks, with the same source
        eq(p + ".words", [cl["documented"], cl["source"]], ["; ".join(f'"{q}"' for q in parts), x["where"]])
for bname, cells in D["cells"].items():
    b = BID[bname]
    for ad, cell in cells.items():
        p = f"cells[{b},{ad}]"
        u = uses.get(ad)
        if not u:
            missing.append(p); continue
        rs = {s: get(ad, "isr", b, s) for s in ("S1", "S2")}
        for s in ("S1", "S2"):
            r, pub = rs[s], cell[s]
            if r is None:
                st = u["scenarios"].get(s) or {}
                if pub["class"] in ("na", "outside") and st.get("class") in ("not applicable", "outside its documentation"):
                    notappl.append((f"{p}.{s}", pub["text"]))
                else:
                    missing.append(f"{p}.{s}")
                continue
            v = r["values"]
            fake = {"adapter": ad, "class": {s: v["class"]}, "verdict": {s: v["verdict"]} if v["verdict"] is not None else {},
                    "result": {"r": [{"scenario": s, "trials": v["trials"], "faults": v["faults"]}]}}
            eq(f"{p}.{s}.class", pub["class"], v["class"])
            eq(f"{p}.{s}.text", pub["text"], t.scen_cell(fake, s, None))
            eq(f"{p}.{s}.short", pub["short"], t.scen_short(fake, s))
            eq(f"{p}.{s}.tone", pub["tone"], t.scen_tone(fake, s))
        any_r = next((r for r in rs.values() if r), None)
        if any_r is None:
            notappl.append((f"{p}.wait", cell["wait"])); notappl.append((f"{p}.coverage", cell["coverage"]))
            continue
        w = any_r["values"]["irq_wait_cycles"]
        eq(p + ".wait", cell["wait"], " / ".join("–" if w[c] is None else str(w[c]) for c in ("off", "on")) if u.get("masks") else "–")
        cv = any_r["values"]["coverage"]
        eq(p + ".coverage", cell["coverage"], f"{cv[0]} of {cv[1]}" if cv else "–")
        eq(p + ".record", cell["record"], any_r["source"][0])
for bname, sz in D["sizes"].items():
    b = BID[bname]
    for ad, row in sz["rows"].items():
        p = f"sizes[{b},{ad}]"
        r = get(ad, "size", b)
        if r is None:
            missing.append(p); continue
        z = r["values"]
        eq(p + ".texts", {k: row[k] for k in ("flash", "ram_static", "ram_per_alarm", "stubs")}, t.size_cells(z))
        eq(p + ".values", row["values"], td.size_values(z))
        eq(p + ".record", sz["record"], r["source"][0])
for bname, cy in D["cycles"].items():
    b = BID[bname]
    for ad, row in cy["rows"].items():
        p = f"cycles[{b},{ad}]"
        r = get(ad, "cycles", b)
        if r is None:
            missing.append(p); continue
        eq(p + ".values", row["values"], {op: [x[c][str(n)] for c in ("on", "off") for n in t.CYCLE_NS] for op, x in r["values"].items()})
        eq(p + ".ops", row["ops"], {op: [t.range_text(x[c][str(n)]) for c in ("on", "off") for n in t.CYCLE_NS] for op, x in r["values"].items()})
        eq(p + ".record", row["record"], r["source"][0])
        eq(p + ".board", [cy["desc"], cy["mhz"]], [r["run"]["board_decoded"], round(r["run"]["clock_hz"] / 1e6)])
    r = get("adapter_ref", "cycles", b)
    if r is None:
        missing.append(f"cycles[{b}].reference")
    elif "values" in r:   # our reference's range is the page's own, made from the records in the tree (site/ref_rows.py): its stored result has no values
        eq(f"cycles[{b}].reference", cy["reference"],
           {op: [t.range_text(x[c][str(n)]) for c in ("on", "off") for n in t.CYCLE_NS] for op, x in r["values"].items()})
    for ad, why in cy["not_timed"].items():
        u = uses.get(ad) or {}
        eq(f"cycles[{b}].not_timed[{ad}]", why, (u.get("not_timed") or {}).get("text", ""))
        s = get(ad, "size", b)
        eq(f"cycles[{b}].not_timed[{ad}].on_boards", False, s["values"]["on_boards"] if s else None)
extra = sorted(res[k][0] for k in res if k not in used)
for p, w, g in bad:
    print(f"DIFFERS  {p}: published {json.dumps(w, ensure_ascii=False)[:300]} / result {json.dumps(g, ensure_ascii=False)[:300]}")
for p in missing:
    print(f"MISSING  {p}: no configuration or result file")
for p in extra:
    print(f"UNUSED   {p}")
for p, was in notappl:
    print(f"NOT APPLICABLE  {p}: published: {was[:160]}")
print(f"compare_timers: {len(D['configs'])} configurations, {len(D['cells'])} boards, {len(used)} result files used of "
      f"{len(res)}; differs {len(bad)}, missing {len(missing)}, unused {len(extra)}; not applicable now {len(notappl)}")
sys.exit(1 if bad or missing or extra else 0)
