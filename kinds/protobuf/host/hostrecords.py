#!/usr/bin/env python3
"""The host records of the Protocol Buffers kind (lab/plans/2026-11-29-protobuf-kind.md, sections 4 and 12): one per
configuration, from step A's host results (host/cases.py through host/harness.c: res_<library>.json), its fuzzing
(host/fuzz.sh: summary.tsv and the logs), the generators run twice, the board build's provenance (bench/onepb.py's
configs-p1.json: the configuration's own pins and generated code) and the classed differences (host/differences.tsv,
and ../held/differences.tsv for a held configuration). Schema "protobuf-host/1" (the shape agreed with the pages,
2026-11-30). Nothing is judged anew: the verdicts are the reviewer's, in differences.tsv; a difference that is not
there stops this program, so none is left unclassed.

Usage: python3 -I hostrecords.py STEPA_DIR RESULTS_DIR BUILD_DIR OUT_DIR [ADAPTER...]
  STEPA_DIR    step A's work directory (fuzz/, the generators' two runs);
  RESULTS_DIR  the host results (res_<library>.json, run at COMMIT below);
  BUILD_DIR    a board build of the configurations (build/p1/<board>: configs-p1.json, build.json);
  OUT_DIR      records go to OUT_DIR/host/<adapter>.json, a held configuration's to OUT_DIR/held/host/.
Environment: VL_STEPA_COMMIT (the commit the host results were made at), VL_FUZZ_COMMIT (the fuzzing's), VL_FUZZ_DIRS
(the fuzzing runs' directories in STEPA_DIR, default "fuzz"; the held configurations' run apart is named there too).
"""
import csv
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
HELD = os.path.join(KIND, "held")
SCHEMA = "protobuf-host/1"
SETS = ("valid", "accept", "malformed", "capacity")
NAMES = ["reading", "config", "nested", "choice", "table", "reading2", "config2"]
# what is not a configuration of configs.txt: our reference and the host-only controls (plan section 7)
EXTRA = {"pb_ref": ("control", "our reference (C)", "ref"),
         "pb_ctl1": ("control", "control 1: the length check removed (caught by the read check)", "ctl1"),
         "pb_ctl2": ("control", "control 2: a fifth Point written past Config's storage (caught by the guards)", "ctl2"),
         "pb_ctl3": ("control", "control 3: a varint of 11 bytes accepted (caught by the malformed set)", "ctl3"),
         "pb_ctl4": ("control", "control 4: a sign error in a decoded field (caught by the valid set)", "ctl4")}
LICENCE = {"pb_nanopb": "Zlib", "pb_pbview": "Apache-2.0 OR MIT", "pb_micropb_cpp": "BSD-3-Clause"}


def tsv(path):
    return [r for r in csv.reader((ln for ln in open(path) if not ln.startswith("#")), delimiter="\t") if r]


def configs():
    out = {}
    for path in (os.path.join(KIND, "configs.txt"), os.path.join(HELD, "configs.txt")):
        if os.path.isfile(path):
            for ln in open(path):
                f = ln.split("#")[0].split(None, 3)
                if f:
                    out[f[0]] = {"kind": f[1], "name": f[3].strip(), "held": path.startswith(HELD)}
    return out


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    stepa, results, build, out = sys.argv[1:5]
    cfg = configs()
    want = sys.argv[5:] or [a for a in cfg if not cfg[a]["held"]] + [a for a in EXTRA if a not in cfg]
    diffs = tsv(os.path.join(HERE, "differences.tsv"))
    if os.path.isfile(os.path.join(HELD, "differences.tsv")):
        diffs += tsv(os.path.join(HELD, "differences.tsv"))
    claims = tsv(os.path.join(KIND, "claims.tsv"))
    if os.path.isfile(os.path.join(HELD, "claims.tsv")):
        claims += tsv(os.path.join(HELD, "claims.tsv"))
    licence = dict(LICENCE)
    resname = {}
    if os.path.isfile(os.path.join(HELD, "hostrun.json")):
        resname.update(json.load(open(os.path.join(HELD, "hostrun.json"))))
    if os.path.isfile(os.path.join(HELD, "licences.json")):
        licence.update(json.load(open(os.path.join(HELD, "licences.json"))))
    prov = json.load(open(os.path.join(build, "configs-p1.json")))
    bj = json.load(open(os.path.join(build, "build.json")))
    exp = json.load(open(os.path.join(KIND, "bench", "expected-sets.json")))["configs"]
    if os.path.isfile(os.path.join(HELD, "expected-sets.json")):
        exp.update(json.load(open(os.path.join(HELD, "expected-sets.json")))["configs"])
    dirs = os.environ.get("VL_FUZZ_DIRS", "fuzz").split()   # step A's fuzzing runs (a library run apart: its own dir)
    fuzz = [(os.path.join(stepa, d), r) for d in dirs for r in tsv(os.path.join(stepa, d, "summary.tsv"))]
    bad = 0
    for a in want:
        lib = a[3:]
        c = cfg.get(a)
        kind, name, short = (c["kind"], c["name"], lib) if c else EXTRA[a]
        held = bool(c and c["held"])
        res = json.load(open(os.path.join(results, resname.get(a, f"res_{short}.json"))))
        rows = [d for d in diffs if d[0] == a]
        claim_text = {r[1].split()[0]: r[2] for r in claims if r[0] in (a, "adapter_" + lib)}
        rec = {"schema": SCHEMA, "kind": "protobuf", "adapter": a, "name": name, "lang": kind,
               "licence": licence.get(a, "MIT"), "commit": os.environ.get("VL_STEPA_COMMIT", "unknown"),
               "toolchain_image": bj["toolchain_image"], "compiler": bj["toolchain"].get("clang")}
        if c:
            p = prov["configurations"][a]
            rec["libs_pinned"] = [x for x in bj["libs_pinned"] if x.split()[0] in p["libs"]] + p.get("crates", [])
            rec["gen_dirs"], rec["gen_sha256"] = p["gen_dirs"], p["gen_sha256"]
        sets, unclassed = {}, []
        for s in SETS:
            entries = res[s]
            ok = {"valid": "pass", "accept": "same", "malformed": "refused", "capacity": "refused"}[s]
            claimed = [e for e in entries if e["result"] != "not claimed"]
            st = {"cases": len(entries), "not_claimed": len(entries) - len(claimed),
                   "as_reference": sum(e["result"] == ok for e in claimed), "differs": []}
            if s in ("malformed", "capacity"):
                st["refused"] = sum(e["result"] == "refused" for e in claimed)
                st["accepted"] = sum(e["result"] == "accepted" for e in claimed)
            for e in claimed:
                if e["result"] == ok:
                    continue
                case = e.get("case") or e.get("values", "")
                row = next((d for d in rows if d[1] == s and d[2] in (case, "*")), None)
                if row is None and kind == "control" and a != "pb_ref":   # a control is there to be caught
                    row = [a, s, case, "-", "caught", e["result"]]
                if row is None:
                    unclassed.append(f"{s}: {case}")
                    continue
                st["differs"].append({"case": case, "msg": e["msg"], "result": e["result"], "what": row[5],
                                       "claim": row[3], "verdict": row[4], "claim_text": claim_text.get(row[3])})
            sets[s] = st
        rec["sets"] = sets
        rec["stopped"] = res.get("stopped", [])
        if kind == "control" and a != "pb_ref":
            by = [f"the sanitizers, in the {x['part']} set (at \"{x['at_case']}\")" for x in rec["stopped"]] + \
                 [f"the {s} set ({len(sets[s]['differs'])} case{'s' if len(sets[s]['differs']) != 1 else ''})" for s in SETS if sets[s]["differs"]]
            rec["caught"], rec["caught_by"] = bool(by), by
        valid = [e for e in res["valid"] if e["result"] != "not claimed"]
        rec["wire_identical"] = {"same_bytes": sum(e.get("bytes") == "identical" for e in valid), "of": len(valid),
                                 "judged": claim_text.get("V2", "").startswith('"')}
        rec["readcheck"] = exp.get(a, {}).get("readcheck")
        rec["sanitizers"] = {"asan_ubsan": "clean" if not res.get("stopped") else "stopped (below)"}
        targets = []
        for fdir, r in fuzz:
            if r[0] != lib:
                continue
            log = os.path.join(fdir, "log", f"{r[0]}-{r[1]}.log")
            text = open(log).read() if os.path.exists(log) else ""
            secs = re.search(r"Done \d+ runs in (\d+) second", text)
            cov = re.findall(r"cov: (\d+)", text)
            cdir = os.path.join(fdir, "corpus", f"{r[0]}-{r[1]}")
            files = sorted(glob.glob(os.path.join(cdir, "*")))
            h = hashlib.sha256("".join(hashlib.sha256(open(f, "rb").read()).hexdigest() + "\n" for f in files).encode())
            targets.append({"msg": r[1], "seconds": int(secs.group(1)) if secs else None, "execs": int(r[3]),
                            "corpus_files": int(r[4]), "corpus_sha256": h.hexdigest(),
                            "coverage": int(cov[-1]) if cov else None, "exit": int(r[2]),
                            "findings": "none" if r[5] == "0" and r[2] == "0" else f"{r[5]} crash files, exit {r[2]}"})
        if targets:
            rec["fuzz"] = {"targets": targets, "total_s": sum(t["seconds"] or 0 for t in targets),
                           "executions": sum(t["execs"] for t in targets),
                           "commit": os.environ.get("VL_FUZZ_COMMIT", "unknown")}
        if unclassed:
            bad += 1
            print(f"{a}: differences not in differences.tsv: " + "; ".join(unclassed[:6]))
            continue
        d = os.path.join(out, "held", "host") if held else os.path.join(out, "host")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f"{a}.json"), "w") as fh:
            json.dump(rec, fh, indent=1)
            fh.write("\n")
        n = sum(len(sets[s]["differs"]) for s in SETS)
        print(f"{a}: {n} differences, {len(targets)} fuzz targets -> {d}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
