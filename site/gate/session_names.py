#!/usr/bin/env python3
"""No name of an AI session that works on the project in what a release publishes (the old export's check, owner
2026-11-26: public texts name no session; lab/tools/public-export.py at bbfebf3 refused one; the output lock does not
look for them). Each name of LIST (lab's site/session-names.txt, one per line) is searched as a whole word,
case-insensitively, in every file's bytes and in every path under each DIR (the release tree and the built site);
unlike the export, which read text files only, binary files are searched too. A hit names the file, the line and the
list's line number, never the name.
Usage: session_names.py LIST DIR [DIR ...]   exit 1 on a hit, 2 if the list is missing or empty
"""
import os, re, sys


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    lst, dirs = sys.argv[1], sys.argv[2:]
    if not os.path.isfile(lst):
        print(f"session names: {lst} is missing")
        sys.exit(2)
    words = [l.strip() for l in open(lst, encoding="utf-8") if l.strip() and not l.startswith("#")]
    if not words:
        print(f"session names: {lst} is empty")
        sys.exit(2)
    rx = [re.compile(rb"(?<![A-Za-z0-9_])" + re.escape(w.encode()) + rb"(?![A-Za-z0-9_])", re.I) for w in words]
    hits, n = [], 0
    for top in dirs:
        if not os.path.isdir(top) or not os.listdir(top):
            print(f"session names: {top} is missing or empty")
            sys.exit(2)
        for d, ds, fs in os.walk(top):
            ds[:] = [x for x in ds if x not in (".git", "__pycache__")]
            for f in fs:
                p = os.path.join(d, f)
                rel = os.path.join(os.path.basename(top.rstrip("/")), os.path.relpath(p, top))
                n += 1
                for i, r in enumerate(rx, 1):
                    if r.search(rel.encode()):
                        hits.append(f"{rel} (its path): name #{i}")
                data = open(p, "rb").read()
                for i, r in enumerate(rx, 1):
                    for m in r.finditer(data):
                        hits.append(f"{rel}:{data.count(b'\\n', 0, m.start()) + 1}: name #{i}")
    for h in hits:
        print("HIT " + h)
    print(f"{n} files, {len(words)} names, {len(hits)} hit(s)")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
