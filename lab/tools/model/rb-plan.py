#!/usr/bin/env python3
"""rb-plan.py WT LIB ONLY RUNS ADS [MODE]: the ring buffers' planner (kinds/rb/update.tsv; tools-v1.21.25, moved verbatim
from update.sh's boards stage): the board plan from the records the update replaces, read from every record form (bench
v2, the ISR stress campaigns and their source campaigns, ~/lab-runs' runs.tsv for the older forms, MP stress), one line
per board: labboard, fwboard, bench adapters, ISR groups, ISR codes, MP configurations, MP codes (update-board.sh's
arguments). ONLY: --only's boards (empty: all); RUNS: the lab's run archive; ADS: the library's adapters. Prints the plan;
exits non-zero on a record it cannot read (update.sh: "the board plan").
MODE add (update.sh add; tools-v1.21.31, the owner's yes of 2026-12-21 through the reviewer): a new ring buffer, no
record to read; the standard plan from what the tools and the library's use files already hold: every adapter's bench
on every board; one ISR campaign per configuration the ISR test takes (firmware/common/use_modes.py isr, alone), at the
code locations of overnight.sh's ROTATION as the board has them (sram only where its board.mk has LD_SRAM: overnight.sh
eff_code), its runs overnight.sh's own (one pass over ROTATION: 13, 17 with a declared zero-copy interface, a second-core
pass on the Pico 2 where two cores are declared); one MP campaign of the configurations the two-interrupt test takes
(use_modes.py mp, each alone), flash, 24 runs, in the one standard form only (the one-core layout, MPSC, SPMC and MPMC
declared): any other MP configuration is refused (exit 2), as no stored record shows a standard for it.
An update that brings new configurations (tools-v1.21.35, the reviewer's ruling of 2026-12-22, micoring's three further
modes): an adapter with a bench slot and a use file, and a configuration the ISR test takes, neither with any record, get the standard
plan of MODE add; and the library's ISR configurations, those with records too, then run as one campaign, from one
bundle per code location, when use_modes.py takes them together (the same declared cores and zero-copy); when it does
not, each new one runs alone. Without a new configuration the plan is read from the records, as before. A new MP
configuration in an update is refused (measured by hand, RUNBOOK 4.7)."""
import csv, glob, json, os, sys
wt, lib, only, runs, ads = sys.argv[1:6]; ads = set(ads.split(",")) - {""}
mode = sys.argv[6] if len(sys.argv) > 6 else "update"
if mode not in ("update", "add"): sys.exit(f"rb-plan: mode {mode!r}: update or add")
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
import re, shlex, subprocess
def use_modes(test, cid):   # (exit code, its assignments, its reason)
    r = subprocess.run([sys.executable, "-I", os.path.join(wt, "firmware", "common", "use_modes.py"), test, wt, cid],
                       capture_output=True, text=True)
    return r.returncode, dict(shlex.split(l)[0].split("=", 1) for l in r.stdout.splitlines() if "=" in l), r.stderr.strip()
def frag(name):   # a frag file's lines without their order field ("<order>\t<line>"), the comments dropped
    return [l.split("\t", 1)[1].split("#")[0].split() for f in glob.glob(os.path.join(U, "*", "*", "frag", "firmware", "nrf5340-rb-bench", name))
            for l in open(f) if "\t" in l and l.split("\t", 1)[1].split("#")[0].split()]
def bcodes(fb):   # ROTATION's code locations by overnight.sh's eff_code: sram only where the board's board.mk names LD_SRAM; its order
    rot = re.search(r"^ROTATION=\(\n(.*?)^\)", open(os.path.join(wt, "firmware", "nrf5340-rb-stress", "overnight.sh")).read(), re.M | re.S)
    if not rot: sys.exit("rb-plan: no ROTATION in firmware/nrf5340-rb-stress/overnight.sh")
    rcodes = {l.strip().strip('"').split()[3] for l in rot.group(1).splitlines() if l.strip().startswith('"')}
    sram = any(l.startswith("LD_SRAM") for l in open(os.path.join(wt, "firmware", "common", fb, "board.mk")))
    return [c for c in ("flash", "sram", "ccm", "itcm") if c in {x if x != "sram" or sram else "flash" for x in rcodes}]
if mode == "add":
    # MP's one standard form, as every MP record of the shown libraries has it (2026-12-11 to -16: flash only, two passes
    # of campaign.sh's rotation with MPMC, 8 runs per mode, on every board)
    MP_MODES, MP_CODES = {"mpsc", "spmc", "mpmc"}, "flash:24"
    isr, mp = [], []
    for u in sorted(glob.glob(os.path.join(U, "rb", "*", "configs", "*", "use.json"))):
        cid = os.path.basename(os.path.dirname(u))
        rc, _, why = use_modes("isr", cid)
        if rc == 0: isr.append(cid)
        else: print(f"rb-plan: {cid}: no ISR campaign ({why})", file=sys.stderr)
        rc, v, why = use_modes("mp", cid)
        if rc == 0:
            got = set(v.get("MP_MODES", "").split())
            if got != MP_MODES or v.get("MP_LAYOUT") != "one":
                sys.exit(f"rb-plan: add: {cid}: MP modes {' '.join(sorted(got))}, layout {v.get('MP_LAYOUT')}: outside the one "
                         f"standard MP form (the one-core layout, MPSC, SPMC and MPMC declared): measured by hand (RUNBOOK 4.7)")
            mp.append(cid)
        else: print(f"rb-plan: {cid}: no MP campaign ({why})", file=sys.stderr)
    # the bench: the adapters with a bench slot in the library's own frag slots.txt (an adapter with a size line only,
    # as diffstorm cb's performance modes, has no bench record); a Nordic one on the Nordic chip only (onebundle.py on_board)
    slotted = {w[0] for w in frag("slots.txt")}
    kind = {w[0]: w[1] for w in frag("configs.txt") if len(w) > 1}
    ads = ads & slotted
    if not (ads or isr or mp): sys.exit(0)   # no ring buffer in the library
    for b in sorted(FW):
        if only and b not in only.split(","): continue
        cs = bcodes(FW[b])
        bads = sorted(a for a in ads if kind.get(a) != "nordic" or FW[b] == "nrf5340")
        print("\t".join([b, FW[b], ",".join(bads),";".join(f"{c}@{'+'.join(sorted(cs))}" for c in isr) or "",
                         " ".join(cs) if isr else "-", ",".join(mp) or "-", MP_CODES if mp else "-"]))
    sys.exit(0)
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
# a board a configuration's use file leaves out with its reason ("why"): not in the plan (its stored bench record there says
# "available": false, and no image is built for it)
cfgad = {" ".join(w[2:]): w[0] for w in frag("configs.txt") if len(w) > 2}
for u in glob.glob(os.path.join(U, "rb", "*", "configs", "*", "use.json")):
    d = json.load(open(u)); cid = os.path.basename(os.path.dirname(u))
    for x in d.get("boards", []):
        if x.get("why") and x["id"] in P:
            v = P[x["id"]]; v["bench"].discard(cfgad.get(d.get("config"))); v["isr"].pop(cid, None); v["mp"].pop(cid, None)
# an update's new configurations (see above)
kind = {w[0]: w[1] for w in frag("configs.txt") if len(w) > 1}
uses = {json.load(open(u)).get("config"): os.path.basename(os.path.dirname(u)) for u in sorted(glob.glob(os.path.join(U, "rb", "*", "configs", "*", "use.json")))}
named = {w[0] for w in frag("configs.txt") if " ".join(w[2:]) in uses}   # an adapter whose configuration has a use file
newads = {a for a in ads & named & {w[0] for w in frag("slots.txt")} if not any(a in v["bench"] for v in P.values())}
for a in newads:
    for b in FW:
        if kind.get(a) != "nordic" or FW[b] == "nrf5340": P[b]["bench"].add(a)
ids = sorted(uses.values())
newisr = [i for i in ids if not any(i in v["isr"] for v in P.values()) and use_modes("isr", i)[0] == 0] if newads else []
for i in ids if newads else []:
    if not any(i in v["mp"] for v in P.values()) and use_modes("mp", i)[0] == 0 and i in newisr:
        sys.exit(f"rb-plan: {i}: a new MP configuration in an update: measured by hand (RUNBOOK 4.7)")
if newisr:
    old = sorted({i for v in P.values() for i in v["isr"]}); every = sorted(old + newisr)
    rc, _, why = use_modes("isr", ",".join(every))
    if rc: print(f"rb-plan: {','.join(every)}: not in one campaign ({why}): each new one alone", file=sys.stderr)
    for b in FW:
        cs = bcodes(FW[b])
        for i in newisr if rc else every:
            P[b]["isr"][i] = {c: 1 for c in cs}
            SRC[(b, i)] = [("99999999T999999Z", i if rc else "one campaign of the library", set(cs))]
for b in sorted(P):
    if only and b not in only.split(","): continue
    v = P[b]
    if not (v["bench"] or v["isr"] or v["mp"]): continue
    codes = sorted({c for d in v["isr"].values() for c in d}); mpc = sorted({c for d in v["mp"].values() for c in d})
    mpn = ",".join(f"{c}:{max(d.get(c, 0) for d in v['mp'].values())}" for c in mpc)
    # the ISR field: one group per source campaign, "cid,cid@code+code;..." (each configuration and code location in its
    # newest source only)
    grp = {}
    for cid in v["isr"]:
        ss = SRC.get((b, cid), [])
        if not ss: sys.exit(f"{b} {cid}: an ISR configuration without a source campaign")
        # the newest source per configuration AND code location (tools-v1.21.31, the reviewer, 2026-12-21): diffstorm cb
        # 1.5's flash and SRAM campaigns of 2026-12-15 were two sources; the newest per configuration alone dropped flash
        keys = set()
        for c in set().union(*[s[2] for s in ss]):
            sc = [s for s in ss if c in s[2]]; st = max(s[0] for s in sc); keys |= {s[1] for s in sc if s[0] == st}
        codes_c = set().union(*[s[2] for s in ss if s[1] in keys])
        g = grp.setdefault("+".join(sorted(keys)), [set(), set()]); g[0].add(cid); g[1] |= codes_c
    isrf = ";".join(",".join(c) + "@" + "+".join(k) for c, k in sorted((sorted(c), sorted(k)) for c, k in grp.values()))
    print("\t".join([b, FW[b], ",".join(sorted(v["bench"])), isrf, " ".join(codes) or "-",
                     ",".join(sorted(v["mp"])) or "-", mpn or "-"]))
