#!/usr/bin/env python3
"""Compare a repeat's timers records with ours, configuration by configuration: SAME or DIFFERS.
Usage: python3 -I timerscompare.py [--part] OURS-DIR YOURS-DIR      (each a directory of one board's records,
       records/timers-isr/<bundle>/<board>/, schema timers-isr/1)
  --part   yours is a part of the sweep (kinds/timers/repeat.sh's quick level: 1 pending alarm, five
           configurations): only your configurations are compared, and the sweep is said, not compared

What is compared, per configuration and scenario (S1, S2):
  - the class (within or outside the library's documentation, ours, our control, not applicable): the same
    images give the same classes, so a difference says the images differ;
  - the sweep: the largest number of pending alarms (1 in a smoke or in the Pico 2's records before tools-v1.21.51,
    100 otherwise). Against such a record of the Pico 2 (mode "n1") a sweep with more is said, and its verdicts compared;
  - for a scenario judged (within its documentation, ours) or a control: the verdict (pass or FAIL; caught or
    not). That is what a record says about the library, and it must be the same.
What is reported and not compared:
  - for a scenario outside the library's documentation: what was observed (an interrupt that loses an alarm in
    one run may miss it in another: the documentation promises nothing, so neither result is the library's);
  - the trial counts and the longest wait of an interrupt: they depend on the board's clock and flash, and on
    the run.
A configuration in one directory and not the other is listed, and makes the result DIFFERS only if it is in ours.
Exit: 0 SAME for every configuration of ours, 1 DIFFERS, 2 could not compare.
"""
import glob
import json
import os
import sys

SCHEMA = "timers-isr/1"


def load(d):
    out = {}
    for f in sorted(glob.glob(os.path.join(d, "adapter_*.json"))):
        r = json.load(open(f))
        if r.get("schema") != SCHEMA:
            sys.exit(f"{f}: not of schema {SCHEMA}")
        out[r["adapter"]] = r
    return out


def observed(r, scen):
    n = sum(sum(c["faults"].values()) for c in r["result"]["r"] if c["scenario"] == scen)
    t = sum(c["trials"] for c in r["result"]["r"] if c["scenario"] == scen)
    return f"observed in {n} of {t} trials" if n else f"nothing observed in {t} trials"


def compare(ours, yours, part=False):
    """[(adapter, "SAME"|"DIFFERS"|"only in ours"|"only in yours", [notes])]"""
    rows = []
    for a in sorted(set(yours) if part else set(ours) | set(yours)):
        if a not in yours:
            rows.append((a, "only in ours", []))
            continue
        if a not in ours:
            rows.append((a, "only in yours", []))
            continue
        o, y, notes, same = ours[a], yours[a], [], True
        if o["n_max"] != y["n_max"]:
            more = o.get("mode") == "n1" and y["n_max"] > o["n_max"]
            same = same and (part or more)
            notes.append(f"the sweep: ours up to {o['n_max']} pending, yours up to {y['n_max']}"
                         + (" (a part of the sweep: not compared)" if part else " (a larger sweep than ours)" if more else ""))
        for scen in ("S1", "S2"):
            ko, ky = o["class"][scen], y["class"][scen]
            if ko != ky:
                same = False
                notes.append(f"{scen}: class ours {ko}, yours {ky}")
                continue
            if ko == "na":
                continue
            if ko == "outside":
                notes.append(f"{scen} (outside its documentation, not compared): ours {observed(o, scen)}; "
                             f"yours {observed(y, scen)}")
                continue
            vo, vy = o["verdict"].get(scen), y["verdict"].get(scen)
            if vo != vy:
                same = False
                notes.append(f"{scen} ({ko}): ours {vo}, yours {vy}")
            else:
                notes.append(f"{scen} ({ko}): {vo} in both")
        rows.append((a, "SAME" if same else "DIFFERS", notes))
    return rows


def main():
    a = sys.argv[1:]
    part = "--part" in a
    a = [x for x in a if x != "--part"]
    if len(a) != 2:
        sys.exit(__doc__)
    ours, yours = load(a[0]), load(a[1])
    if not ours or not yours:
        print("could not compare: no records in one of the directories")
        return 2
    rows = compare(ours, yours, part)
    bad = [a for a, s, _ in rows if s in ("DIFFERS", "only in ours")]
    shared = [a for a, s, _ in rows if s in ("SAME", "DIFFERS")]
    print(f"compared: class, sweep and the judged verdicts of {len(shared)} configurations; observations outside a "
          "library's documentation, trial counts and waits are reported, not compared")
    print(f"{'SAME' if not bad else 'DIFFERS'}: {len(shared) - len([a for a in bad if a in shared])} of {len(shared)} "
          f"configurations the same" + (f"; {len(bad)} not: {', '.join(bad)}" if bad else ""))
    for a, s, notes in rows:
        print(f"{a}: {s}")
        for n in notes:
            print(f"  {n}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
