#!/usr/bin/env python3
"""same_as_tree.py OUT TREE KIND: the files write_configs.py --kind KIND wrote under OUT (each configuration's use.json
and results/*.json) compared byte for byte with TREE's own: what the pages read is what the writer makes of the tree's
records now (the reviewer, 2026-12-14: this replaces the compare of the timers and Protocol Buffers pages' data, which
read the pages' own code and stopped running when that code changed). Prints DIFFERS (both have it, other bytes), NEW
(OUT only) and GONE (TREE only, except an older dated result of a key the writer writes a newer one of: the history a
branch keeps, counted apart), and a count line; exit 0 only with none. Read only."""
import glob, os, re, sys


def files(root, kind):
    out = set()
    for pat in (f"libs/*/{kind}/*/configs/*/use.json", f"libs/*/{kind}/*/configs/*/results/*.json",
                f"kinds/{kind}/ours/configs/*/use.json", f"kinds/{kind}/ours/configs/*/results/*.json"):
        out |= {os.path.relpath(f, root) for f in glob.glob(os.path.join(root, pat))}
    return out


def key(f):
    """a result file's key: its directory, test and board (the name without its date and what follows it)"""
    return re.sub(r"-[0-9]{4}-[0-9]{2}-[0-9]{2}[^/]*[.]json$", "", f)


def main(out, tree, kind):
    a, b = files(out, kind), files(tree, kind)
    diff = sorted(f for f in a & b if open(os.path.join(out, f), "rb").read() != open(os.path.join(tree, f), "rb").read())
    # a result file of the tree that the writer no longer writes, where it writes a newer one of the same key: the
    # history a branch keeps (a configuration measured again, its older dated result kept), not a fault
    written = {key(f) for f in a}
    gone = sorted(f for f in b - a if not (f.endswith(".json") and "/results/" in f and key(f) in written
                                           and any(key(g) == key(f) and g > f for g in a)))
    hist = len(b - a) - len(gone)
    for f in diff:
        print(f"DIFFERS  {f}")
    for f in sorted(a - b):
        print(f"NEW      {f}")
    for f in gone:
        print(f"GONE     {f}")
    print(f"same_as_tree {kind}: {len(a)} files written, {len(b)} in the tree; differs {len(diff)}, new {len(a - b)}, "
          f"gone {len(gone)} ({hist} older dated results kept as history)")
    return 1 if diff or a - b or gone else 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
