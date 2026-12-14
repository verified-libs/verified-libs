#!/usr/bin/env python3
"""stays.py PARTS RECORD: the tools tag of RECORD's last MATCH line in the ledgers of a library check's parts
(PARTS/*/libs/<lib>/<kind>/<unit>/ledger.tsv and PARTS/*/libs/<lib>/common/ledger.tsv), or nothing when no ledger has a
MATCH line of it. The owner's rule of 2026-12-12: a record stays valid at the tools version it names, so a record that
does not rebuild identically under newer tools stays at the tag of its last MATCH line (check-lib.sh: "stays at
<tag>"); a record with no MATCH line anywhere fails as before. Exit 0 either way; 2 on bad arguments."""
import glob, os, sys


def last_match(parts, record):
    tag = None
    for f in sorted(glob.glob(os.path.join(parts, "*", "libs", "*", "*", "*", "ledger.tsv")) +
                    glob.glob(os.path.join(parts, "*", "libs", "*", "common", "ledger.tsv"))):
        for l in open(f):
            w = l.rstrip("\n").split("\t")
            if not l.startswith("#") and len(w) >= 6 and w[0] == record and w[5] == "MATCH":
                tag = w[4]   # append only: the last line read is the newest
    return tag


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    t = last_match(sys.argv[1], sys.argv[2])
    if t:
        print(t)
