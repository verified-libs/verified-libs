#!/usr/bin/env python3
"""The gate's --contract-same-as check (site/gate/release-gate.sh, step contract): site/data/contract.json as the
pages had it before the model (OLD, bbfebf3's) must be what the release's file (NEW) is, byte for byte. With later
stored runs (tools-v1.3.5: contract.json "runs", the reviewer, 2026-12-09) NEW less "runs" and less the entries of
every run after the first must be byte-identical to OLD: what was there is unchanged, only the later runs'
configurations are added. Written as verify/contract/summary.py writes it (indent 1, UTF-8, no final newline).
--left PREV_TREE RELEASE: a configuration of a library not in this release (RELEASE's "lib" lines; its use.json "name"
under PREV_TREE/libs/<lib>/) may leave: OLD less its entry and its trials (the reviewer, 2026-12-16). So may one of a
unit not in this release whose library stays (no libs/<lib>/<kind>/<unit>/ beside RELEASE). A name with or without
its language suffix, as verify/contract/summary.py's allowed_names(). One that is not in PREV_TREE's contract.json left
with an earlier release, whose own gate checked it.
Usage: contract_same.py NEW OLD LABEL [--left PREV_TREE RELEASE]   exit 1 if not"""
import glob, json, os, re, sys

a = sys.argv[1:]
if len(a) not in (3, 6) or (len(a) == 6 and a[3] != "--left"):
    sys.exit(__doc__)
new, old, label = a[:3]
d = json.load(open(new, encoding="utf-8"))
runs = d.pop("runs", None)
added = [n for r in (runs or [])[1:] for n in r["configs"]]
if runs is not None and not added:
    sys.exit(f"{new}: a \"runs\" list without a later run")
for n in added:
    if n not in d["configs"]:
        sys.exit(f"{new}: {n!r} of a later run has no entry")
    del d["configs"][n]
want, left = open(old, "rb").read(), []
if len(a) == 6:   # the configurations of a library not in this release may leave
    prev, rel = a[4], a[5]
    libs = {l.split()[1] for l in open(rel, encoding="utf-8") if l.startswith("lib ")}
    here = os.path.join(os.path.dirname(os.path.abspath(rel)), "libs")
    def unit(u): return os.path.relpath(u, os.path.join(prev, "libs")).split(os.sep)[:3]
    gone = {json.load(open(u, encoding="utf-8")).get("name")
            for u in glob.glob(os.path.join(prev, "libs", "*", "*", "*", "configs", "*", "use.json"))
            if unit(u)[0] not in libs or not os.path.isdir(os.path.join(here, *unit(u)))}
    p = os.path.join(prev, "site", "data", "contract.json")
    before = json.load(open(p, encoding="utf-8"))["configs"] if os.path.exists(p) else None
    o = json.loads(want.decode("utf-8"))
    left = [n for n in o["configs"] if n not in d["configs"] and
            (n in gone or re.sub(r" \((C\+\+|C|Rust)\)$", "", n) in gone or before is not None and n not in before)]
    for n in left:
        o["trials"] -= o["configs"].pop(n)["trials"]
    if left:
        want = json.dumps(o, indent=1, ensure_ascii=False).encode("utf-8")
if json.dumps(d, indent=1, ensure_ascii=False).encode("utf-8") != want:
    sys.exit(f"site/data/contract.json differs from {label}'s" + (" (less the later runs' configurations)" if added else ""))
print(f"site/data/contract.json is byte-identical to {label}'s" +
      (f" less the later runs' {len(added)} configuration(s): " + ", ".join(added) if added else "") +
      (f"; {len(left)} configuration(s) of a library or unit not in this release left" if left else ""))
