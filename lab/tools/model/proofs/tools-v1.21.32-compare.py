#!/usr/bin/env python3
"""compare.py REPO LIB KIND UNIT OUT: the starter's unit (OUT/libs/LIB/KIND/UNIT) against lib/LIB's in REPO. Per file:
the same set; a frag file's lines without their keys byte-equal (and in order), its keys equal or not; the unit's own
files byte-equal or not. Prints one line per file and the differing lines."""
import os, subprocess, sys

repo, lib, kind, unit, out = sys.argv[1:6]
base = f"libs/{lib}/{kind}/{unit}"
def git(*a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout
theirs = {p[len(base) + 1:] for p in git("ls-tree", "-r", "--name-only", f"lib/{lib}", base).split()}
theirs = {p for p in theirs if "/records/" not in p and "/results/" not in p and not p.startswith("configs/")}
mine = set()
for root, _, fs in os.walk(os.path.join(out, base)):
    for f in fs: mine.add(os.path.relpath(os.path.join(root, f), os.path.join(out, base)))
for p in sorted(theirs - mine): print(f"only on the branch: {p}")
for p in sorted(mine - theirs): print(f"only the starter's: {p}")
for p in sorted(theirs & mine):
    a = git("show", f"lib/{lib}:{base}/{p}").splitlines(); b = open(os.path.join(out, base, p)).read().splitlines()
    if p.startswith("frag/"):
        ka = [l.split("\t", 1) for l in a]; kb = [l.split("\t", 1) for l in b]
        ta = [x[1] for x in ka]; tb = [x[1] for x in kb]
        keys = "keys equal" if [x[0] for x in ka] == [x[0] for x in kb] else "keys differ"
        if ta == tb: print(f"{p}: lines byte-equal, {keys}" + ("" if keys == "keys equal" else f" ({ka[0][0]}.. -> {kb[0][0]}..)"))
        else:
            print(f"{p}: lines differ ({len(ta)} on the branch, {len(tb)} laid), {keys}")
            for x in ta:
                if x not in tb: print(f"    branch: {x[:150]}")
            for x in tb:
                if x not in ta: print(f"    laid:   {x[:150]}")
    else:
        print(f"{p}: " + ("byte-equal" if a == b else f"differs ({len(a)} lines on the branch, {len(b)} laid)"))
