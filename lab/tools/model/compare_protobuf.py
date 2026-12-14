#!/usr/bin/env python3
"""compare_protobuf.py TREE OUT PROTOBUF_JSON: every value of a protobuf.json (site/protobuf_data.py's file, as published)
looked up in the configurations write_configs.py --kind protobuf wrote under OUT, as the other kinds' compares do. The
cells' words are made from the result values with the site's own functions (site/protobuf_data.py: checks, control,
host_row, host_control, ctext, the owners' labels) and compared. Exit 0 only with no difference, nothing missing and
no result file unused. Read only."""
import glob, json, os, sys

tree, out, pj = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, os.path.join(tree, "site"))
import protobuf_data as t   # noqa: E402

FW = {"nrf5340": "nrf5340dk", "rp2350": "pico2", "samd20": "sam-d20-xpro", "stm32g0b1": "nucleo-g0b1re",
      "stm32g474": "nucleo-g474re", "stm32h723": "nucleo-h723zg"}
BNAME = {name: FW[d] for d, name in t.BOARDS}
D = json.load(open(pj))
DIRS = ("libs/*/protobuf/*/configs/*", "kinds/protobuf/ours/configs/*")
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


def cyc_cells(v):
    out = {}
    for cache, ms in v.items():
        for m, ops in ms.items():
            for op, c in ops.items():
                cell = {"text": t.ctext(c["raw"]), "range": c["range"]}
                if c.get("flags"):
                    cell["flags"] = c["flags"]
                    cell["text"] += " ⚑ (" + "; ".join(f"placement {f['place']}: pass 1 {f['means'][0]:.1f}, pass 2 "
                                                       f"{f['means'][1]:.1f}" for f in c["flags"]) + ")"
                out.setdefault(cache, {}).setdefault(m, {})[op] = cell
    return out


def host_of(ad, r):
    return t.host_row(ad, os.path.join(t.ROOT, r["source"][0]), r["values"])


pins = t.pins()
for c in D["configs"]:
    ad, p = c["adapter"], f"configs[{c['adapter']}]"
    u = uses.get(ad)
    if not u:
        missing.append(p); continue
    eq(p + ".name", c["name"], u["full_name"])
    eq(p + ".lang", c["lang"], u["lang"])
    eq(p + ".licence", [c["licence"], c["licence_note"], c["url"]], [u.get("licence"), u.get("licence_note", ""), u.get("repository")])
    eq(p + ".note", c["note"], " ".join(n["text"] for n in u.get("notes", [])))
    eq(p + ".commit", c["commit"], pins.get(ad))
    h = get(ad, "host", None)
    if h is None:
        missing.append(p + ".host")
    else:
        eq(p + ".host", c["host"], host_of(ad, h))
eq("controls", D["controls"], [{"adapter": a, "name": uses[a]["full_name"]} for a in sorted(uses)
                               if uses[a].get("role") == "control" and get(a, "checks", "nrf5340dk")])
hc = []
for a in sorted(uses):
    if uses[a].get("role") == "control":
        h = get(a, "host", None)
        if h:
            hc.append(t.host_control(os.path.join(t.ROOT, h["source"][0]), h["values"]))
eq("host_controls", D["host_controls"], hc)
hr = get("pb_ref", "host", None)
eq("host_reference", D["host_reference"], {"record": hr["source"][0], "name": hr["values"]["name"],
                                           "sanitizers": "AddressSanitizer and UndefinedBehaviorSanitizer: "
                                                         + hr["values"]["sanitizers"]["asan_ubsan"]} if hr else None)
for b in D["boards"]:
    bid = BNAME[b["name"]]
    p = f"boards[{bid}]"
    for ad, row in b["rows"].items():
        q = f"{p}.rows[{ad}]"
        ck, sz, st, cy, wi = (get(ad, x, bid) for x in ("checks", "size", "stack", "cycles", "wire"))
        if None in (ck, sz, st, cy, wi):
            missing.append(q); continue
        eq(q + ".record", row["record"], ck["source"][0])
        eq(q + ".supported", row["supported"], ck["values"]["supported"])
        fake = {"verdicts": {"guard_broken": ck["values"]["guard_broken"], "readcheck": ck["values"]["readcheck"]}}
        eq(q + ".checks", row["checks"], t.checks(ad, fake))
        own = sz["values"]["flash_by_owner"]
        eq(q + ".sizes", row["sizes"], {"flash": sz["values"]["flash"], "ram_static": sz["values"]["ram_static"],
                                        "flash_by_owner": own,
                                        "flash_text": ", ".join(f"{label} {own[k]}" for k, label in t.OWNERS if k in own)})
        eq(q + ".stack", row["stack"], st["values"])
        eq(q + ".enc_len", row["enc_len"], wi["values"])
        eq(q + ".cycles", row["cycles"], cyc_cells(cy["values"]))
        eq(q + ".board", [b["core"], b["mhz"], b["toolchain_image"]],
           [ck["run"]["core"], round(ck["run"]["clock_hz"] / 1e6), ck["run"]["toolchain_image"]])
    for ad, cell in b["controls"].items():
        ck = get(ad, "checks", bid)
        if ck is None:
            missing.append(f"{p}.controls[{ad}]"); continue
        fake = {"verdicts": {"guard_broken": ck["values"]["guard_broken"], "readcheck": ck["values"]["readcheck"]}}
        eq(f"{p}.controls[{ad}]", cell, dict(t.control(ad, fake), record=ck["source"][0]))
    rc, rs = get("pb_ref", "cycles", bid), get("pb_ref", "stack", bid)
    if rc is None or rs is None:
        missing.append(p + ".reference"); continue
    # our reference's range is the page's own, made from the records in the tree (site/ref_rows.py): its stored result has no values
    if "values" in rc:
        eq(p + ".reference", b["reference"], {cache: {m: {op: {"text": t.ctext(c["raw"]), "range": c["range"]} for op, c in ops.items()}
                                                      for m, ops in ms.items()} for cache, ms in rc["values"].items()})
    if "values" in rs:
        eq(p + ".reference_stack", b["reference_stack"], rs["values"])
extra = sorted(res[k][0] for k in res if k not in used)
for p, w, g in bad:
    print(f"DIFFERS  {p}: published {json.dumps(w, ensure_ascii=False)[:300]} / result {json.dumps(g, ensure_ascii=False)[:300]}")
for p in missing:
    print(f"MISSING  {p}: no configuration or result file")
for p in extra:
    print(f"UNUSED   {p}")
print(f"compare_protobuf: {len(D['configs'])} configurations, {len(D['boards'])} boards, {len(used)} result files used of "
      f"{len(res)}; differs {len(bad)}, missing {len(missing)}, unused {len(extra)}")
sys.exit(1 if bad or missing or extra else 0)
