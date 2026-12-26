#!/usr/bin/env python3
"""The fixed slots of the timers concurrency series (../isr-slots.txt, tools-v1.2) against every record of the series in
this tree: each record's image_base and bundle are its configuration's slot on its board. Run from the repository root
(a joined tree); exit 1 on a record without a slot or at another place."""
import glob, json, os, sys
t = {}
for line in open(os.path.join("kinds", "timers", "isr-slots.txt")):
    f = line.split()
    if f and not line.startswith("#") and f[0] != "slot":
        t[(f[0], f[1], int(f[2]))] = int(f[3], 16)   # a control has a row per bundle of its board
n = bad = 0
for r in sorted(glob.glob("records/timers-isr/**/*.json", recursive=True)):
    d = json.load(open(r))
    if "image_base" not in d:
        continue
    n += 1
    if t.get((d["adapter"], d["board"], d["bundle"])) != int(d["image_base"], 16):
        bad += 1
        print(f"{r}: slot {t.get((d['adapter'], d['board'], d['bundle']))} in bundle {d['bundle']}, the record's {d['image_base']}")
print(f"test_isr_slots: {n} records, {bad} not at their slot")
sys.exit(1 if bad else 0)
