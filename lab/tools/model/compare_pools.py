#!/usr/bin/env python3
"""compare_pools.py TREE OUT POOLS_JSON: every value of a pools.json (site/pools_data.py's file, as published) looked up
in the configurations write_configs.py --kind pools wrote under OUT (tools-v1.11, the pools trial). Prints each value
that does not match, each value of POOLS_JSON with no counterpart in OUT, and each result file in OUT that nothing in
POOLS_JSON uses; exit 0 only when there are none. The texts the site makes from the values (a cell's words, colours,
badges; site/pools_isr.py) are not values: the check makes the words "observed" with the site's own table (SHORT) and
compares those. A published concurrency cell of a library used outside its documentation (class outside) whose
configuration declares no use from interrupts has no result file since tools-v1.11 (the reviewer's ruling of
2026-12-12): listed as NOT APPLICABLE, not a fault. Read only."""
import glob, json, os, sys

tree, out, pj = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, os.path.join(tree, "site"))
import pools_isr   # noqa: E402  (SHORT only: the site's words for a fault)

D = json.load(open(pj))
uses, res = {}, {}
DIRS = ("libs/*/pools/*/configs/*", "kinds/pools/ours/configs/*")   # the pools configurations only
for f in [g for d in DIRS for g in glob.glob(os.path.join(out, d, "use.json"))]:
    u = json.load(open(f))
    uses[u["config"]] = u
every = {}
for f in sorted(g for d in DIRS for g in glob.glob(os.path.join(out, d, "results", "*.json"))):
    r = json.load(open(f))
    k = (r["config"], r["test"], r["board"])
    every.setdefault(k, []).append(os.path.relpath(f, out))
    # a configuration with a newer record placed beside the published one (option B's riders, tools-v1.18) has two
    # dated result files of a key: the page shows the newest, so the compare takes it (by date, then the file's name)
    if k not in res or (r.get("date") or "", os.path.basename(f)) > (res[k][1].get("date") or "", os.path.basename(res[k][0])):
        res[k] = (os.path.relpath(f, out), r)
used, bad, missing, notappl = set(), [], [], []


def get(ad, test, board):
    k = (uses[ad]["id"] if ad in uses else None, test, board)
    if k not in res:
        return None
    used.add(k)
    return res[k][1]


def eq(path, want, got):
    if want != got:
        bad.append((path, want, got))


def doc(u):
    d = u.get("documented")
    return {"text": d["quote"], "source": None if d["where"] in ("-", "") else d["where"]} if d else None


def masks(u, board):
    m = u.get("masks")
    return bool(m) and ("boards" not in m or board in m["boards"])


def isr_cmp(path, want, r, u, board):
    if r is None:
        missing.append(path); return
    v = r["values"]
    for k in ("class", "trials", "inside", "observed_trials", "coverage"):
        eq(f"{path}.{k}", want.get(k), v.get(k))
    eq(f"{path}.observed", want.get("observed"), sorted({pools_isr.SHORT.get(k, k) for k in v["faults"]}))
    eq(f"{path}.record", want.get("record"), r["source"][0])
    eq(f"{path}.stopped", want.get("stopped"), v.get("stopped"))
    eq(f"{path}.irq_wait_cycles", want.get("irq_wait_cycles"), v["irq_wait_cycles"] if masks(u, board) else None)


for c in D["configurations"]:
    ad, p = c["adapter"], f"configurations[{c['adapter']}]"
    u = uses.get(ad)
    if not u:
        missing.append(p); continue
    eq(p + ".name", c["name"], u["full_name"])
    eq(p + ".lang", c["lang"], u["lang"])
    for k in ("library", "pin", "licence", "lock"):
        eq(f"{p}.{k}", c[k], u[k])
    eq(p + ".role", c["role"], "ours" if u.get("role") else "library")
    eq(p + ".own", False, u["own"])
    eq(p + ".documented_interrupts", c["documented_interrupts"], doc(u))
boards = {b["id"]: b for b in D["boards"]}
for b in D["boards"]:
    for k in ("name", "board_decoded", "core", "clock_hz"):
        runs = {json.dumps(r["run"][{"name": "board"}.get(k, k)]) for (cid, t, bb), (_, r) in res.items() if "run" in r
                if bb == b["id"] and t == "cycles"}
        eq(f"boards[{b['id']}].{k}", [json.dumps(b[k])], sorted(runs))
for row in D["rows"]:
    ad, b = row["adapter"], row["board"]
    p = f"rows[{b},{ad}]"
    nt = set(row.get("not_tested") or [])   # a row the page shows with tests not done (e.g. a variant with its ISR result only)
    cy = None if "cycles" in nt else get(ad, "cycles", b)
    sz = None if "size" in nt else get(ad, "size", b)
    if ("cycles" not in nt and cy is None) or ("size" not in nt and sz is None):
        missing.append(p); continue
    if cy is not None:
        eq(p + ".cycles", row["cycles"], cy["values"])
        eq(p + ".record", row["record"], cy["source"][0])
    else:
        eq(p + ".cycles", row["cycles"], None)
        ir = get(ad, "isr", b)
        eq(p + ".record", row["record"], ir["source"][0] if ir else None)
    if sz is not None:
        eq(p + ".flash_bytes", row["flash_bytes"], sz["values"]["flash_bytes"])
        eq(p + ".ram_bytes", row["ram_bytes"], sz["values"]["ram_bytes"])
    if row.get("isr") is not None and row["isr"]["class"] == "outside" and not uses[ad].get("interrupts") \
            and get(ad, "isr", b) is None:   # tools-v1.11: tested only in the documented use; the page says "not applicable"
        notappl.append((p + ".isr", row["isr"]["result"]))
    elif row.get("isr") is not None:
        isr_cmp(p + ".isr", row["isr"], get(ad, "isr", b), uses[ad], b)
    elif get(ad, "isr", b) is not None:
        bad.append((p + ".isr", None, "a result file"))
    for va in row.get("isr_variants") or []:
        vp = f"{p}.isr_variants[{va['adapter']}]"
        vu = uses.get(va["adapter"])
        if not vu:
            missing.append(vp); continue
        eq(vp + ".variant_of", uses[ad]["id"], vu.get("variant_of"))
        eq(vp + ".name", va["name"], vu["full_name"])
        eq(vp + ".documented_interrupts", va["documented_interrupts"], doc(vu))
        isr_cmp(vp, va, get(va["adapter"], "isr", b), vu, b)
for x in D["baseline"]:
    r = get("adapter_ref", "cycles", x["board"])
    if r is None:
        missing.append(f"baseline[{x['board']}]")
    else:
        # our reference's range is the page's own, made from the records in the tree (site/ref_rows.py): its stored result has no values
        if "values" in r:
            eq(f"baseline[{x['board']}].cycles", x["cycles"], r["values"])
eq("baseline_documented", D.get("baseline_documented"), doc(uses["adapter_ref"]) if "adapter_ref" in uses else None)
for x in D.get("baseline_isr") or []:
    isr_cmp(f"baseline_isr[{x['board']}]", x, get("adapter_ref", "isr", x["board"]), uses["adapter_ref"], x["board"])
for x in D.get("isr_controls") or []:
    p = f"isr_controls[{x['board']},{x['adapter']}]"
    if x["adapter"] not in uses:
        missing.append(p); continue
    eq(p + ".name", x["name"], uses[x["adapter"]]["full_name"])
    isr_cmp(p, x, get(x["adapter"], "isr", x["board"]), uses[x["adapter"]], x["board"])
extra = sorted(res[k][0] for k in res if k not in used)
for p, w, g in bad:
    print(f"DIFFERS  {p}: published {json.dumps(w, ensure_ascii=False)[:300]} / result {json.dumps(g, ensure_ascii=False)[:300]}")
for p in missing:
    print(f"MISSING  {p}: no configuration or result file")
for p in extra:
    print(f"UNUSED   {p}")
for p, was in notappl:
    print(f"NOT APPLICABLE  {p}: no use from interrupts declared; published: {was[:160]}")
n = sum(1 for _ in D["rows"])
print(f"compare_pools: {len(D['configurations'])} configurations, {len(D['boards'])} boards, {n} rows, "
      f"{len(used)} result files used of {len(res)}; differs {len(bad)}, missing {len(missing)}, unused {len(extra)}; "
      f"not applicable now {len(notappl)}")
sys.exit(1 if bad or missing or extra else 0)
