#!/usr/bin/env python3
"""compare_crc.py TREE OUT CRC_JSON: every value of a crc.json (site/crc_data.py's file, as published) looked up in the
configurations write_configs.py --kind crc wrote under OUT, as compare_pools.py and compare_timers.py do for their kinds:
the configurations (name, language, library, CRC, class, table, role, the CRC unit's note), each row's cycles, per byte,
flash and RAM bytes and record, each baseline, and each board's name, description, core and clock from the records the
results name. Prints what differs, what is missing and each result file nothing uses; exit 0 only with none. Read only."""
import glob, json, os, sys

tree, out, cj = sys.argv[1], sys.argv[2], sys.argv[3]
D = json.load(open(cj))
DIRS = ("libs/*/crc/*/configs/*", "kinds/crc/ours/configs/*")
uses, res = {}, {}
for f in [g for d in DIRS for g in glob.glob(os.path.join(out, d, "use.json"))]:
    u = json.load(open(f))
    uses[u["config"]] = u
for f in [g for d in DIRS for g in glob.glob(os.path.join(out, d, "results", "*.json"))]:
    r = json.load(open(f))
    res[(r["config"], r["test"], r["board"])] = (os.path.relpath(f, out), r)
used, bad, missing = set(), [], []


def get(ad, test, board):
    k = (uses[ad]["id"] if ad in uses else None, test, board)
    if k not in res:
        return None
    used.add(k)
    return res[k][1]


def eq(path, want, got):
    if want != got:
        bad.append((path, want, got))


for c in D["configurations"]:
    ad, p = c["adapter"], f"configurations[{c['adapter']}]"
    u = uses.get(ad)
    if not u:
        missing.append(p); continue
    eq(p + ".name", c["name"], u["full_name"])
    for k in ("lang", "library", "crc", "class", "table"):
        eq(f"{p}.{k}", c[k], u.get(k))
    eq(p + ".role", c["role"], "hardware" if u.get("role") == "row" else "library")
    if c["role"] == "hardware":
        eq(p + ".note", c.get("note"), (u.get("notes") or [{}])[0].get("text"))
for row in D["rows"]:
    ad, b = row["adapter"], row["board"]
    p = f"rows[{b},{ad}]"
    cy = get(ad, "cycles", b)
    if cy is None:
        missing.append(p); continue
    eq(p + ".cycles", row["cycles"], cy["values"]["cycles"])
    eq(p + ".per_byte", row["per_byte"], cy["values"]["per_byte"])
    eq(p + ".record", row["record"], cy["source"][0])
    sz = get(ad, "size", b)
    if sz is None:
        missing.append(p + ".size")
    else:
        eq(p + ".flash_bytes", row["flash_bytes"], sz["values"]["flash_bytes"])
        eq(p + ".ram_bytes", row["ram_bytes"], sz["values"]["ram_bytes"])
refs = {u.get("crc"): c for c, u in uses.items() if u.get("role") == "baseline"}
for x in D["baseline"]:
    p = f"baseline[{x['board']},{x['crc']}]"
    r = get(refs.get(x["crc"]), "cycles", x["board"]) if x["crc"] in refs else None
    if r is None:
        missing.append(p); continue
    # our reference's range is the page's own, made from the records in the tree (site/ref_rows.py): its stored result has no values
    if "values" in r:
        eq(p + ".cycles", x["cycles"], r["values"]["cycles"])
        eq(p + ".per_byte", x["per_byte"], r["values"]["per_byte"])
for b in D["boards"]:
    runs = {json.dumps([r["run"]["board"], r["run"]["board_decoded"], r["run"]["core"], r["run"]["clock_hz"]])
            for (cid, t, bb), (_, r) in res.items() if bb == b["id"] and t == "cycles"}
    eq(f"boards[{b['id']}]", [json.dumps([b["name"], b["board_decoded"], b["core"], b["clock_hz"]])], sorted(runs))
extra = sorted(res[k][0] for k in res if k not in used)
for p, w, g in bad:
    print(f"DIFFERS  {p}: published {json.dumps(w, ensure_ascii=False)[:300]} / result {json.dumps(g, ensure_ascii=False)[:300]}")
for p in missing:
    print(f"MISSING  {p}: no configuration or result file")
for p in extra:
    print(f"UNUSED   {p}")
print(f"compare_crc: {len(D['configurations'])} configurations, {len(D['boards'])} boards, {len(D['rows'])} rows, "
      f"{len(used)} result files used of {len(res)}; differs {len(bad)}, missing {len(missing)}, unused {len(extra)}")
sys.exit(1 if bad or missing or extra else 0)
