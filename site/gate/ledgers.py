#!/usr/bin/env python3
"""The release gate's ledgers step: every unit of every RELEASE library passed its own check at the tools tag RELEASE
names for it. One ledger per unit (LAYOUT.md: libs/<lib>/<kind>/<unit>/ledger.tsv, copied by the release to
records/ledger/libs/<lib>/<kind>/<unit>.tsv). A ledger is append-only, one line per record per passed check, so a
library rolled to newer tools keeps its older lines (the reviewer, 2026-12-09):
  1. every line is MATCH, at a tools tag that exists: a tools-v* tag of REPO that is an ancestor of (or is) the tools
     commit RELEASE names (the MATCH line is itself the proof; the reviewer, 2026-12-16);
  2. every unit has at least one line.
A record stays valid at the tools version it names (the owner's rule of 2026-12-12): its last line may be at an older
tag than the one RELEASE gives its library, which is the newest tools the library rolled to.
For a library never rolled this decides what the step decided before (every line MATCH, at a known tag).
Columns: record, image checksum, measured with, rebuilds identical at, tools tag, result, ELF, wall s, date.
Usage: site/gate/ledgers.py TREE REPO   exit 1 on a fault"""
import glob, os, subprocess, sys


def known_tags(tree, repo):
    """the tools-v* tags of repo that are ancestors of, or are, the tools commit RELEASE names"""
    tools = [l.split() for l in open(os.path.join(tree, "RELEASE")) if l.startswith("tools ")]
    if len(tools) != 1 or len(tools[0]) < 3:
        sys.exit("ledgers: RELEASE has no line \"tools <tag> <commit>\"")
    tags = subprocess.run(["git", "-C", repo, "tag", "-l", "tools-v*"], capture_output=True, text=True, check=True).stdout.split()
    return {t for t in tags if subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", t + "^{commit}",
                                               tools[0][2]], capture_output=True).returncode == 0}


def main(tree, repo):
    tags, bad, n = known_tags(tree, repo), 0, 0
    libs = [l.split() for l in open(os.path.join(tree, "RELEASE")) if l.startswith("lib ")]
    for _, lib, _, _ in libs:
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
            n += 1
    print(f"{n} unit ledgers")
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
