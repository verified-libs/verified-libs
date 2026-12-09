#!/usr/bin/env python3
"""The release tree against the previous public tree: nothing public disappears or changes unseen (the reviewer's
ruling, 2026-12-07, after release-1's gate). Every path of the previous public tree must be in the release tree with
the same bytes, unless the reviewed list names it:
  <path>\tdropped\t<reason>     the path is not in the release
  <path>\tchanged\t<reason>     the path is there with other bytes
A row whose path is in the release with the same bytes, or a row of the wrong kind, is an error, as is a row twice:
the list is made for one pair of trees and holds exactly their differences. Paths only in the release are counted
by their first two parts (new paths are the output lock's to judge), never refused here.
The previous public tree: for the first release the export of bbfebf3 (lab/tools/public-export.py at bbfebf3, the
tree of today's public site), after that the previous release's tree. The list is in two files, read as one (a path
in both is a row twice): site/gate/public-tree-changes.tsv, public, so a reader sees what left the tree and why; and
lab/held/public-tree-changes.tsv on lab, the rows about paths of held libraries (the reviewer's ruling, 2026-12-07).
Usage: public_tree.py PREVIOUS_TREE RELEASE_TREE LIST [LIST ...]   exit 1 on a path the lists do not cover or a wrong row
"""
import collections, hashlib, os, sys


def files(root):
    out = {}
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in (".git", "__pycache__")]
        for f in fs:
            p = os.path.join(d, f)
            out[os.path.relpath(p, root)] = p
    return out


def digest(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    prev, rel, lists = sys.argv[1], sys.argv[2], sys.argv[3:]
    a, b = files(prev), files(rel)
    rows, bad = {}, []
    for listfile in lists:
        for n, line in enumerate(open(listfile, encoding="utf-8"), 1):
            if not line.strip() or line.startswith("#"):
                continue
            f = line.rstrip("\n").split("\t")
            if len(f) != 3 or f[1] not in ("dropped", "changed") or not f[2].strip():
                bad.append(f"{listfile}:{n}: not 'path<TAB>dropped|changed<TAB>reason'")
                continue
            if f[0] in rows:
                bad.append(f"{listfile}:{n}: {f[0]} twice")
            rows[f[0]] = (f[1], f"{os.path.basename(os.path.dirname(listfile))}/{os.path.basename(listfile)}:{n}")
    dropped = sorted(set(a) - set(b))
    changed = sorted(p for p in set(a) & set(b) if digest(a[p]) != digest(b[p]))
    seen = {}
    for kind, paths in (("dropped", dropped), ("changed", changed)):
        for p in paths:
            r = rows.get(p)
            if r is None:
                bad.append(f"{kind} and not on the list: {p}")
            elif r[0] != kind:
                bad.append(f"{p}: {kind}, but the list says {r[0]} ({r[1]})")
            seen[p] = kind
    for p, (kind, n) in rows.items():
        if p not in seen:
            bad.append(f"{n}: {p} is listed {kind} but is in the release with the same bytes"
                       if p in a and p in b else f"{n}: {p} is listed {kind} but is not in the previous tree")
    new = collections.Counter("/".join(p.split("/")[:2]) for p in set(b) - set(a))
    print(f"previous {len(a)} paths, release {len(b)}: {len(a) - len(dropped) - len(changed)} the same, "
          f"{len(dropped)} dropped and {len(changed)} changed (each on the list), {sum(new.values())} new")
    for k, v in sorted(new.items()):
        print(f"  new {v:5} {k}")
    for e in bad:
        print("FAIL " + e)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
