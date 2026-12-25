#!/usr/bin/env python3
"""cmp.py LIB: the results and use files the chain committed on the clone's work ref (refs/work/update/LIB) against
lib/LIB's own in ~/vl-dev/newmodel: the same file names; in each result every field equal but source (the dated path),
and in a size result also tools and source_branch (the reviewer's ruling, step 2); every use.json byte-equal."""
import collections, json, subprocess, sys
lib = sys.argv[1]
E = "/home/erik/vl-scratch/update/e2e/repo.git"; N = "/home/erik/vl-dev/newmodel"
def ls(repo, ref):
    return set(subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", ref, "--", f"libs/{lib}"], capture_output=True, text=True, check=True).stdout.split())
def show(repo, ref, p):
    return subprocess.run(["git", "-C", repo, "show", f"{ref}:{p}"], capture_output=True, check=True).stdout
a = {p for p in ls(N, f"refs/heads/lib/{lib}") if "/results/" in p or p.endswith("/use.json")}
b = {p for p in ls(E, f"refs/work/update/{lib}") if "/results/" in p or p.endswith("/use.json")}
print(f"{lib}: lib/{lib} {len(a)} result and use files, the chain {len(b)}; only in lib/{lib}: {sorted(a - b)[:5]}; only in the chain: {sorted(b - a)[:5]}")
diffs = collections.Counter(); bad = []
for p in sorted(a & b):
    x, y = show(N, f"refs/heads/lib/{lib}", p), show(E, f"refs/work/update/{lib}", p)
    if x == y:
        diffs["byte-equal"] += 1; continue
    if p.endswith("use.json"):
        bad.append(p); continue
    o, n = json.loads(x), json.loads(y)
    k = tuple(sorted(f for f in set(o) | set(n) if o.get(f) != n.get(f)))
    allowed = {"source"} | ({"tools", "source_branch"} if o.get("test") == "size" else set())
    diffs[k] += 1
    if set(k) - allowed: bad.append(f"{p}: {k} " + "; ".join(f"{f}: {o.get(f)} -> {n.get(f)}" for f in k if f not in ("source",))[:200])
print(f"{lib}: {dict(diffs)}")
hist = sorted(b - a)
if lib == "app-timer":   # v0.9.0's results kept as history: byte-equal to lib/app-timer's before 5ae685c6 removed them
    hok = [p for p in hist if show(N, "5ae685c618^", p) == show(E, f"refs/work/update/{lib}", p)]
    print(f"{lib}: {len(hist)} results only in the chain, {len(hok)} of them byte-equal to lib/{lib}'s at 5ae685c618^ (v0.9.0's, history)")
    hist = [p for p in hist if p not in hok]
print(f"{lib}: {'every result as lib/' + lib + ' holds it but the allowed fields' if not bad and not (a - b) and not hist else 'NOT AS EXPECTED'}")
for x in bad[:8]: print("  " + x)
