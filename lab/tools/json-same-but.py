#!/usr/bin/env python3
"""Two JSON documents are equal apart from the keys named: the check behind a host fix that changes one entry of a
judge file (records/host-fixes.json, its "control").

Usage: python3 -I json-same-but.py A B KEY [KEY...]
  A, B   two JSON files, or git blobs as REV:PATH (read with git show from the current directory's repository);
  KEY    a path of keys, separated by "/", e.g. configs/<name>/valid_enc; each is removed from both before they are
         compared (it must be there in both).
Prints the keys whose values differ and "equal apart from N keys" (exit 0), or what else differs (exit 1)."""
import json
import os
import subprocess
import sys


def load(spec):
    if os.path.exists(spec):
        return json.load(open(spec))
    return json.loads(subprocess.run(["git", "show", spec], capture_output=True, check=True, text=True).stdout)


def pop(doc, path):
    *head, last = path.split("/")
    for k in head:
        doc = doc[k]
    return doc.pop(last)


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    a, b = load(sys.argv[1]), load(sys.argv[2])
    for key in sys.argv[3:]:
        try:
            va, vb = pop(a, key), pop(b, key)
        except (KeyError, TypeError):
            sys.exit(f"{key}: not in both")
        print(f"{key}: {json.dumps(va)} -> {json.dumps(vb)}" if va != vb else f"{key}: the same in both")
    if a != b:
        print("they differ apart from the keys named")
        sys.exit(1)
    print(f"equal apart from {len(sys.argv) - 3} key{'s' if len(sys.argv) > 4 else ''}")


if __name__ == "__main__":
    main()
