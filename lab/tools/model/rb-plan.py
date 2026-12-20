#!/usr/bin/env python3
"""rb-plan.py WT LIB ONLY RUNS ADS: the ring buffers' planner (kinds/rb/update.tsv; tools-v1.21.25, moved verbatim from
update.sh's boards stage): the board plan from the records the update replaces, read from every record form (bench v2,
the ISR stress campaigns and their source campaigns, ~/lab-runs' runs.tsv for the older forms, MP stress), one line per
board: labboard, fwboard, bench adapters, ISR groups, ISR codes, MP configurations, MP codes (update-board.sh's
arguments). ONLY: --only's boards (empty: all); RUNS: the lab's run archive; ADS: the library's adapters. Prints the plan;
exits non-zero on a record it cannot read (update.sh: "the board plan")."""
import csv, glob, json, os, sys
wt, lib, only, runs, ads = sys.argv[1:]; ads = set(ads.split(",")) - {""}
LAB = {"nRF5340 DK": "nrf5340dk", "NUCLEO-G0B1RE": "nucleo-g0b1re", "NUCLEO-G474RE": "nucleo-g474re",
       "NUCLEO-H723ZG": "nucleo-h723zg", "SAM D20 Xplained Pro": "sam-d20-xpro", "Raspberry Pi Pico 2 H": "pico2"}
FW = {"nrf5340dk": "nrf5340", "nucleo-g0b1re": "stm32g0b1", "nucleo-g474re": "stm32g474", "nucleo-h723zg": "stm32h723",
      "sam-d20-xpro": "samd20", "pico2": "rp2350"}
OF = {v: k for k, v in FW.items()}
P = {b: {"bench": set(), "isr": {}, "mp": {}} for b in FW}   # isr/mp: config id -> {code: runs}
# ISR's source campaigns (the reviewer, 2026-12-16: one campaign per stored source campaign; a shared-image source becomes
# the library's own campaign of the same configurations and code locations): (board, config id) -> [(stamp, source, codes)]
SRC = {}
def src(b, cid, key, codes):
    import re as _re
    st = max(_re.findall(r"\d{8}T\d{6}Z", key) or _re.findall(r"\d{8}", key) or [""])
    SRC.setdefault((b, cid), []).append((st, key, set(codes)))
U = os.path.join(wt, "libs", lib)
def add(kind, b, cid, code, n):
    d = P[b][kind].setdefault(cid, {}); d[code] = max(d.get(code, 0), n)
# bench v2: configs/<id>/records/bench-v2-<date>/<fwboard>.json and the unit's files/records/bench-v2/<fwboard>/<adapter>.json
for f in glob.glob(os.path.join(U, "*", "*", "configs", "*", "records", "bench-v2-*", "*.json")):
    a = json.load(open(f)).get("adapter"); b = OF.get(os.path.basename(f)[:-5])
    if b and a: P[b]["bench"].add(a)
for f in glob.glob(os.path.join(U, "*", "*", "files", "records", "bench-v2", "*", "*.json")):
    b = OF.get(os.path.basename(os.path.dirname(f))); a = os.path.basename(f)[:-5]
    if b and (not ads or a in ads): P[b]["bench"].add(a)
for cfg in glob.glob(os.path.join(U, "*", "*", "configs", "*")):
    cid = os.path.basename(cfg)
    # ISR stress, the newest form: each record names its board and code location; the newest campaign per (board, code)
    camp = {}
    for f in glob.glob(os.path.join(cfg, "records", "overnight-*", "*-stress-*.json")):
        d = json.load(open(f)); b = LAB.get(d.get("board"))
        if b and d.get("code_location"): camp.setdefault((b, d["code_location"]), {}).setdefault(os.path.dirname(f), 0)
    for (b, c), ds in camp.items():
        newest = sorted(ds)[-1]
        n = sum(1 for f in glob.glob(os.path.join(newest, "*-stress-*.json")) if json.load(open(f)).get("code_location") == c)
        add("isr", b, cid, c, n); src(b, cid, os.path.basename(newest), [c])
    # ISR stress, the older forms (a shared image's campaign): per-board summaries naming their campaign directories;
    # the code locations and run counts from those directories' runs.tsv (the lab's run archive)
    olds = sorted(glob.glob(os.path.join(cfg, "records", "campaign-*")))
    for f in (glob.glob(os.path.join(olds[-1], "*.json")) if olds else []):
        b = os.path.basename(f)[:-5]
        if b not in FW: continue
        for c in json.load(open(f)).get("campaigns", []):
            rt = os.path.join(runs, c, "runs.tsv")
            if not os.path.exists(rt): sys.exit(f"{f}: campaign {c} has no runs.tsv in {runs}")
            for code, n in __import__("collections").Counter(r["code"] for r in csv.DictReader(open(rt), delimiter="\t")).items():
                add("isr", b, cid, code, n); src(b, cid, "+".join(sorted(json.load(open(f)).get("campaigns", []))), [code])
    # MP stress (rb-mp-stress/campaign.sh): records with board and code location; the newest campaign per (board, code)
    camp = {}
    for f in glob.glob(os.path.join(cfg, "records", "mp-campaign-*", "*-rb-mp-stress-*.json")):
        if f.endswith(".cov.json"): continue
        d = json.load(open(f)); b = LAB.get(d.get("board"))
        if b and d.get("code_location"): camp.setdefault((b, d["code_location"]), set()).add(os.path.dirname(f))
    for (b, c), ds in camp.items():
        newest = sorted(ds)[-1]
        n = sum(1 for f in glob.glob(os.path.join(newest, "*-rb-mp-stress-*.json"))
                if not f.endswith(".cov.json") and json.load(open(f)).get("code_location") == c)
        add("mp", b, cid, c, n)
# a unit's files/records/campaign/<date>/<lib>/<board>.json (the shared image's member summaries): their configurations
for f in glob.glob(os.path.join(U, "*", "*", "files", "records", "campaign", "*", "*", "*.json")):
    b = os.path.basename(f)[:-5]
    if b not in FW: continue
    d = json.load(open(f))
    # only the ISR summaries: the MP ones ("two interrupts (MPSC/SPMC)", campaign/mp-<date>/) are read from the
    # configurations' mp-campaign records above
    if not str(d.get("test", "")).startswith("ISR"): continue
    # each entry: its key the configuration's full name (a use file's "config", exact), its "configuration" an older
    # short name (lwrb's summaries: "lwrb" for "lwrb + PRIMASK lock (C)"): the full name first
    names = {(k, v.get("configuration")) for m in d.get("modes", {}).values() for k, v in m.get("libraries", {}).items()}
    # the summaries name a configuration by its display name or its id: the id of the use file whose name is or begins with it
    ids = {}
    for u in glob.glob(os.path.join(U, "*", "*", "configs", "*", "use.json")):
        ids[os.path.basename(os.path.dirname(u))] = json.load(open(u)).get("config", "")
    cids = set()
    for k, n in names:
        hit = [i for i, c in ids.items() if c == k]
        if not hit and n: hit = [i for i, c in ids.items() if n == i or c == n or c.startswith(n + " ")]
        if len(hit) != 1: sys.exit(f"{f}: configuration {k!r} ({n!r}): {len(hit)} use files match")
        cids.add(hit[0])
    for c in d.get("campaigns", []):
        rt = os.path.join(runs, c, "runs.tsv")
        if not os.path.exists(rt): sys.exit(f"{f}: campaign {c} has no runs.tsv in {runs}")
        for code, n in __import__("collections").Counter(r["code"] for r in csv.DictReader(open(rt), delimiter="\t")).items():
            for cid in cids: add("isr", b, cid, code, n); src(b, cid, "+".join(sorted(d.get("campaigns", []))), [code])
for b in sorted(P):
    if only and b not in only.split(","): continue
    v = P[b]
    if not (v["bench"] or v["isr"] or v["mp"]): continue
    codes = sorted({c for d in v["isr"].values() for c in d}); mpc = sorted({c for d in v["mp"].values() for c in d})
    mpn = ",".join(f"{c}:{max(d.get(c, 0) for d in v['mp'].values())}" for c in mpc)
    # the ISR field: one group per source campaign, "cid,cid@code+code;..." (each configuration in its newest source only)
    grp = {}
    for cid in v["isr"]:
        ss = SRC.get((b, cid), [])
        if not ss: sys.exit(f"{b} {cid}: an ISR configuration without a source campaign")
        st = max(s[0] for s in ss); keys = {s[1] for s in ss if s[0] == st}
        codes_c = set().union(*[s[2] for s in ss if s[1] in keys])
        g = grp.setdefault("+".join(sorted(keys)), [set(), set()]); g[0].add(cid); g[1] |= codes_c
    isrf = ";".join(",".join(c) + "@" + "+".join(k) for c, k in sorted((sorted(c), sorted(k)) for c, k in grp.values()))
    print("\t".join([b, FW[b], ",".join(sorted(v["bench"])), isrf, " ".join(codes) or "-",
                     ",".join(sorted(v["mp"])) or "-", mpn or "-"]))
