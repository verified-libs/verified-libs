#!/usr/bin/env python3
"""The fixed slots of the pools concurrency series (slots.txt, tools-v1.2) against every record of the series in this
tree: each record's image_base is its configuration's slot on its board in its bundle. Run from the repository root
(a joined tree); exit 1 on a record without a slot or at another address."""
import glob, json, os, sys
sys.path.insert(0, os.path.join("kinds", "pools-isr"))
HERE = os.path.join("kinds", "pools-isr")
t = {}
for line in open(os.path.join(HERE, "slots.txt")):
    f = line.split()
    if f and not line.startswith("#"):
        t[(f[0], f[1], int(f[2]))] = int(f[3], 16)
n = bad = 0
for r in sorted(glob.glob("records/pools-isr/**/*.json", recursive=True)):
    d = json.load(open(r))
    if "image_base" not in d:
        continue
    n += 1
    k = (d["adapter"], d["board"], d["bundle"])
    if t.get(k) != int(d["image_base"], 16):
        bad += 1
        print(f"{r}: slot {t.get(k) and hex(t[k])}, the record's {d['image_base']}")
print(f"test_slots: {n} records, {bad} not at their slot")
sys.exit(1 if bad else 0)
