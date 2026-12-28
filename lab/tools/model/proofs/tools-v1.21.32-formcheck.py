#!/usr/bin/env python3
"""formcheck.py REPO LIB KIND UNIT OUT: by form, for a library split from the shared files (its lines partly in the
.tools files, partly its branch's frag). Each line the starter laid, looked for in that path's lines (the tools' .tools
lines and lib/LIB's frag lines): there verbatim, there with other spacing, or not there (printed: the tools write it
in a line shared with other libraries, the history). Also the file sets."""
import os, re, subprocess, sys

repo, lib, kind, unit, out = sys.argv[1:6]
def git(*a):
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""
base = f"libs/{lib}/{kind}/{unit}"
br = {p[len(base) + 1:] for p in git("ls-tree", "-r", "--name-only", f"lib/{lib}", base).split()}
br = {p for p in br if "/records/" not in p and "/results/" not in p and not p.startswith("configs/")}
laid = set()
for root, _, fs in os.walk(os.path.join(out, base)):
    for f in fs: laid.add(os.path.relpath(os.path.join(root, f), os.path.join(out, base)))
print(f"files: {len(laid)} laid, {len(br)} on the branch; laid only: {' '.join(sorted(laid - br)) or '-'}; "
      f"branch only: {' '.join(sorted(br - laid)) or '-'}")
sq = lambda s: re.sub(r"\s+", " ", s.strip())
for p in sorted(laid):
    if not p.startswith("frag/"):
        print(f"{p}: {'byte-equal' if p in br and git('show', f'lib/{lib}:{base}/{p}') == open(os.path.join(out, base, p)).read() else 'differs (the library own content, or by hand)'}")
        continue
    path = p[5:]
    have = [l.split("\t", 1)[-1] for l in (git("show", f"refs/heads/tools:{path}.tools") + git("show", f"lib/{lib}:{base}/{p}")).splitlines()]
    n = {"verbatim": 0, "spacing": 0, "absent": 0}; miss = []
    for l in open(os.path.join(out, base, p)).read().splitlines():
        t = l.split("\t", 1)[1]
        if t.startswith("# ") and "slot lines" in t: continue
        if t in have: n["verbatim"] += 1
        elif sq(t) in {sq(h) for h in have}: n["spacing"] += 1
        else: n["absent"] += 1; miss.append(t)
    print(f"{path}: {n['verbatim']} verbatim, {n['spacing']} with other spacing, {n['absent']} not as one line")
    for t in miss: print(f"    {t[:140]}")
