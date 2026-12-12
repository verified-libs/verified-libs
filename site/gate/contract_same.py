#!/usr/bin/env python3
"""The gate's --contract-same-as check (site/gate/release-gate.sh, step contract): site/data/contract.json as the
pages had it before the model (OLD, bbfebf3's) must be what the release's file (NEW) is, byte for byte. With later
stored runs (tools-v1.3.5: contract.json "runs", the reviewer, 2026-12-09) NEW less "runs" and less the entries of
every run after the first must be byte-identical to OLD: what was there is unchanged, only the later runs'
configurations are added. Written as verify/contract/summary.py writes it (indent 1, UTF-8, no final newline).
Usage: contract_same.py NEW OLD LABEL   exit 1 if not"""
import json, sys

if len(sys.argv) != 4:
    sys.exit(__doc__)
new, old, label = sys.argv[1:]
d = json.load(open(new, encoding="utf-8"))
runs = d.pop("runs", None)
added = [n for r in (runs or [])[1:] for n in r["configs"]]
if runs is not None and not added:
    sys.exit(f"{new}: a \"runs\" list without a later run")
for n in added:
    if n not in d["configs"]:
        sys.exit(f"{new}: {n!r} of a later run has no entry")
    del d["configs"][n]
if json.dumps(d, indent=1, ensure_ascii=False).encode("utf-8") != open(old, "rb").read():
    sys.exit(f"site/data/contract.json differs from {label}'s" + (" (less the later runs' configurations)" if added else ""))
print(f"site/data/contract.json is byte-identical to {label}'s" +
      (f" less the later runs' {len(added)} configuration(s): " + ", ".join(added) if added else ""))
