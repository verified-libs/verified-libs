#!/usr/bin/env python3
"""No rule list weakened unseen (the old pre-flight's check 1b, lab/tools/preflight.py at bbfebf3; it guarded every
publication): against the lists at BASE (the last commit whose lists a publication was made with: bbfebf3 for the
first release, then the lab commit of the previous release), a line taken off site/embargo.txt, site/session-names.txt,
site/held-names.txt, site/embargo-paths.txt, site/internal-paths.txt, lab/held/held-tokens.tsv or
lab/held/output-lock-plain.tsv (the output lock's tokens and plain files, 2026-12-09), or a row added to
lab/held/output-lock-allow.tsv, must be on the reviewed list REVIEWED (lab/held/lists-reviewed.tsv:
list<TAB>reason<TAB>line, the line last as it stands in the list, tabs and all; the reviewer's word). A reviewed row that is no such change is an error, as is a list
missing from LAB (a list BASE has).
Usage: lists.py REPO BASE LAB REVIEWED   exit 1 on a change not reviewed or a wrong row, 2 if a file is missing
"""
import os, subprocess, sys

WEAKER_IF_REMOVED = ("site/embargo.txt", "site/session-names.txt", "site/held-names.txt", "site/embargo-paths.txt",
                     "site/internal-paths.txt", "lab/held/held-tokens.tsv", "lab/held/output-lock-plain.tsv")
WEAKER_IF_ADDED = ("lab/held/output-lock-allow.tsv",)


def rows(text):
    return {l.rstrip("\r") for l in text.split("\n") if l.strip() and not l.startswith("#")}


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    repo, base, lab, reviewed = sys.argv[1:]
    if not os.path.isfile(reviewed):
        print(f"lists: {reviewed} is missing")
        sys.exit(2)
    rev = {}
    bad = []
    for n, l in enumerate(open(reviewed, encoding="utf-8"), 1):
        if not l.strip() or l.startswith("#"):
            continue
        f = l.rstrip("\n").split("\t", 2)
        if len(f) != 3 or not f[1].strip():
            bad.append(f"{os.path.basename(reviewed)}:{n}: not list<TAB>reason<TAB>line")
            continue
        rev[(f[0], f[2])] = n
    changes = []
    for lst in WEAKER_IF_REMOVED + WEAKER_IF_ADDED:
        r = subprocess.run(["git", "-C", repo, "show", f"{base}:{lst}"], capture_output=True)
        if r.returncode:
            continue   # a list BASE does not have: nothing to weaken
        p = os.path.join(lab, lst)
        if not os.path.isfile(p):
            print(f"lists: {lst} is missing on lab")
            sys.exit(2)
        old, new = rows(r.stdout.decode()), rows(open(p, encoding="utf-8").read())
        diff = (old - new) if lst in WEAKER_IF_REMOVED else (new - old)
        changes += [(lst, line, "taken off" if lst in WEAKER_IF_REMOVED else "added") for line in sorted(diff)]
    seen = set()
    for lst, line, how in changes:
        if (lst, line) in rev:
            seen.add((lst, line))
        else:
            bad.append(f"{lst}: a line {how} since {base}, not reviewed (line {len(line)} characters long)")
    bad += [f"{os.path.basename(reviewed)}:{n}: {k[0]}: reviewed, but no such change since {base}"
            for k, n in rev.items() if k not in seen]
    for b in bad:
        print("FAIL " + b)
    print(f"{len(changes)} change(s) that weaken a list since {base}, {len(seen)} reviewed; {len(bad)} problem(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
