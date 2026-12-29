#!/usr/bin/env python3
"""The committed generator output of a release tree is what the generators make from it (the reviewer's ruling,
2026-12-08: release-3's RESULTS.md and results pages carried the tools cells of an older run, while the site, built from
the gate's regenerated copy, was right). A committed file is one the tree has before the generators run; the
generators are the release gate's steps join-pages, contract and generators (site/gate/release-gate.sh), which write
into the tree. Files they make that the tree did not have (site/data/*.json and the like) are build output, not
committed, and are not compared. .git and __pycache__ are skipped.
Usage:
  generated_same.py snapshot TREE FILE    the sha256 and mtime of every file of TREE into FILE (before the generators)
  generated_same.py compare TREE FILE     after the generators: exit 1 if a file of FILE changed or is gone; it names
                                          the committed files the generators wrote again (the generated files)
  generated_same.py copy-back TREE NEW    the release (site/gate/regenerate.sh): each file of TREE that differs in
                                          NEW (TREE regenerated) is copied from NEW into TREE and named
"""
import hashlib, os, shutil, sys

SKIP = {".git", "__pycache__"}


def files(root):
    for d, dirs, names in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP)
        for n in sorted(names):
            p = os.path.join(d, n)
            if os.path.isfile(p) and not os.path.islink(p):
                yield os.path.relpath(p, root)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def snapshot(root, out):
    n = 0
    with open(out, "w", encoding="utf-8") as f:
        for p in files(root):
            f.write(f"{sha(os.path.join(root, p))}\t{os.stat(os.path.join(root, p)).st_mtime_ns}\t{p}\n")
            n += 1
    print(f"{n} committed files of {root}")


def compare(root, snap):
    if not os.path.isfile(snap):
        print(f"no snapshot {snap}: the committed files were not recorded before the generators")
        return 2
    bad, written = [], []
    for line in open(snap, encoding="utf-8"):
        h, mt, p = line.rstrip("\n").split("\t", 2)
        q = os.path.join(root, p)
        if not os.path.isfile(q):
            bad.append(f"gone: {p}")
            continue
        if os.stat(q).st_mtime_ns != int(mt):
            written.append(p)
            if sha(q) != h:
                bad.append(f"differs from what the generators make: {p}")
    for p in written:
        print(f"generated: {p}")
    for b in bad:
        print("FAIL " + b)
    print(f"{len(written)} committed file(s) written by the generators, {len(bad)} not as committed"
          + ("; run site/gate/regenerate.sh at the release" if bad else ""))
    return 1 if bad else 0


def copy_back(root, new):
    n = 0
    for p in files(root):
        q = os.path.join(new, p)
        if os.path.isfile(q) and sha(q) != sha(os.path.join(root, p)):
            shutil.copyfile(q, os.path.join(root, p))
            print(f"regenerated: {p}")
            n += 1
    print(f"{n} committed file(s) regenerated")


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("snapshot", "compare", "copy-back"):
        sys.exit(__doc__)
    mode, a, b = sys.argv[1:]
    if mode == "snapshot":
        snapshot(a, b)
    elif mode == "compare":
        sys.exit(compare(a, b))
    else:
        copy_back(a, b)


if __name__ == "__main__":
    main()
