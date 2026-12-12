#!/usr/bin/env python3
"""The release gate's ledgers step: every unit of every RELEASE library passed its own check at the tools tag RELEASE
names for it. One ledger per unit (LAYOUT.md: libs/<lib>/<kind>/<unit>/ledger.tsv, copied by the release to
records/ledger/libs/<lib>/<kind>/<unit>.tsv). A ledger is append-only, one line per record per passed check, so a
library rolled to newer tools keeps its older lines (the reviewer, 2026-12-09):
  1. every record a unit's ledger names has its LAST line MATCH at the tools tag RELEASE gives for its library;
  2. every earlier line is MATCH too, at a tools tag that exists (one the tree's lab/tools/model/proofs/ names);
  3. every unit has at least one line.
For a library never rolled this decides what the step decided before (every line MATCH at RELEASE's tag).
Columns: record, image checksum, measured with, rebuilds identical at, tools tag, result, ELF, wall s, date.
Usage: site/gate/ledgers.py TREE   exit 1 on a fault"""
import glob, os, re, sys


def known_tags(tree):
    # a tag is known by any proof file of it: tools-vX.tsv, -host-side.tsv, or -carried.tsv (a version that carries an
    # earlier tag's proof; the reviewer, 2026-12-10)
    return {re.sub(r"(-host-side|-carried)?\.tsv$", "", os.path.basename(p))
            for p in glob.glob(os.path.join(tree, "lab", "tools", "model", "proofs", "tools-v*.tsv"))}


def main(tree):
    tags, bad, n = known_tags(tree), 0, 0
    libs = [l.split() for l in open(os.path.join(tree, "RELEASE")) if l.startswith("lib ")]
    for _, lib, _, tag in libs:
        units = sorted(os.path.relpath(os.path.dirname(u), os.path.join(tree, "libs", lib))
                       for u in glob.glob(os.path.join(tree, "libs", lib, "*", "*", "unit.tsv")))
        if not units:
            print(f"{lib}: no unit (libs/{lib}/<kind>/<unit>/unit.tsv) in the tree")
            bad += 1
            continue
        for u in units:
            f = os.path.join(tree, "records", "ledger", "libs", lib, u + ".tsv")
            if not os.path.isfile(f):
                print(f"{lib}: no ledger records/ledger/libs/{lib}/{u}.tsv")
                bad += 1
                continue
            last, lines, wrong = {}, 0, 0
            for l in open(f):
                w = l.rstrip("\n").split("\t")
                if l.startswith("#") or not l.strip():
                    continue
                lines += 1
                if len(w) < 6 or w[5] != "MATCH" or w[4] not in tags:
                    wrong += 1
                    continue
                last[w[0]] = w[4]
            if not lines:
                print(f"{lib}: records/ledger/libs/{lib}/{u}.tsv has no line")
                bad += 1
            if wrong:
                print(f"{lib}: {wrong} ledger lines of {u} not MATCH at a known tools tag")
                bad += 1
            old = sorted(r for r, t in last.items() if t != tag)
            if old:
                print(f"{lib}: {len(old)} records of {u} whose last line is not at {tag} (e.g. {old[0]})")
                bad += 1
            n += 1
    print(f"{n} unit ledgers")
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
