#!/usr/bin/env python3
"""joinorder.py REPO LIB KIND UNIT OUT [SLOTANCHOR]: for each frag file of the starter's unit, the joined file (the
tools' .tools lines and every lib/* branch's frag lines of that path, sorted by key as join.py sorts them) with lib/LIB's
lines as its branch has them, and with the starter's keys on the branch's lines (the same texts in their order).
SLOTANCHOR: the slot table's path; the branch's slot lines re-keyed as kinds.py slots would key them from the starter's
comment line. Prints per file: the joined file the same, or the first lines where it differs."""
import glob, os, subprocess, sys

repo, lib, kind, unit, out = sys.argv[1:6]
slotpath = sys.argv[6] if len(sys.argv) > 6 else None
def git(*a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout
branches = [b for b in git("for-each-ref", "--format=%(refname:short)", "refs/heads/lib/").split()]
base = f"libs/{lib}/{kind}/{unit}"
for f in sorted(glob.glob(os.path.join(out, base, "frag", "**", "*"), recursive=True)):
    if not os.path.isfile(f): continue
    path = os.path.relpath(f, os.path.join(out, base, "frag"))
    tools = [tuple(l.split("\t", 1)) for l in git("show", f"refs/heads/tools:{path}.tools").splitlines()]
    others, mine_branch = [], []
    for b in branches:
        for p in git("ls-tree", "-r", "--name-only", b, "libs/").split():
            if p.endswith("/frag/" + path):
                ls = [tuple(l.split("\t", 1)) for l in git("show", f"{b}:{p}").splitlines()]
                (mine_branch if b == f"lib/{lib}" and p.startswith(base + "/") else others).extend(ls)
    laid = [tuple(l.split("\t", 1)) for l in open(f).read().splitlines()]
    if path == slotpath:
        anchor = laid[0][0][:6]
        mine_new = [(f"{anchor}-{lib}-{i + 1:02d}", t) for i, (_, t) in enumerate(mine_branch)]
    else:
        if [t for _, t in laid] != [t for _, t in mine_branch]:
            print(f"{path}: the starter's lines are not the branch's: not compared"); continue
        mine_new = [(k, t) for (k, _), (_, t) in zip(laid, mine_branch)]
    a = [t for _, t in sorted(tools + others + mine_branch, key=lambda x: x[0])]
    b = [t for _, t in sorted(tools + others + mine_new, key=lambda x: x[0])]
    if a == b: print(f"{path}: the joined file the same ({len(a)} lines)")
    else:
        i = next(i for i in range(min(len(a), len(b))) if a[i] != b[i])
        print(f"{path}: the joined file differs from line {i + 1} ({len(a)} lines):")
        for j in range(i, min(i + 4, len(a))): print(f"    today:   {a[j][:120]}\n    starter: {b[j][:120]}")
