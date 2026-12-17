#!/usr/bin/env python3
"""repin_texts.py LIBDIR OLD NEW VERSION [--old-version V] [--check]: after a library's lock moves from commit OLD to
NEW (update.sh's pin stage; the reviewer, 2026-12-17), every hand text of the library's branch that names the old pin
names the new one, so that the page's quotes and version agree with the lock:
  - the commit: every hex token of 7 to 40 characters that is a prefix of OLD becomes NEW's prefix of the same length;
  - the version: the old version text (page/meta.json "version", a pools "pin" row's version before its comma, or
    --old-version) becomes VERSION.
Files, under LIBDIR (libs/<lib>/ of the branch): use-read.tsv, frag/**/claims.tsv, configs/*/use.json (what the writers
make from use-read.tsv), page/meta.json, and the comment lines of files/**/*.{c,cpp,h,hpp,rs} (a comment names the pin;
code is never changed). Records, results, ledgers and sizes copies are never read or written. The read stage's stop (d)
has already found every quote at its place with its words at NEW, so only the commit in a location changes.
Prints each file changed and the count; --check changes nothing and exits 1 if a file would change. Exit 2 when the
pin moved but no old version text is found and none is given (the caller must name it)."""
import glob
import json
import os
import re
import sys

COMMENT = re.compile(r"^\s*(/\*|\*|//)")


def files(libdir):
    pats = ["**/use-read.tsv", "**/frag/**/claims.tsv", "**/configs/*/use.json", "**/page/meta.json"]
    out = set()
    for p in pats:
        out |= set(glob.glob(os.path.join(libdir, p), recursive=True))
    code = set()
    for ext in ("c", "cpp", "h", "hpp", "rs"):
        code |= set(glob.glob(os.path.join(libdir, "**", "files", "**", f"*.{ext}"), recursive=True))
    bad = re.compile(r"/(records|results)/")
    return sorted(f for f in out if not bad.search(f)), sorted(f for f in code if not bad.search(f))


def old_versions(texts, given):
    vs = set([given] if given else [])
    for f in texts:
        if f.endswith("page/meta.json"):
            v = json.load(open(f)).get("version")
            if v:
                vs.add(v)
        if f.endswith("use-read.tsv"):
            for l in open(f):
                w = l.rstrip("\n").split("\t")
                if len(w) >= 3 and w[1] == "pin" and "," in w[2]:
                    vs.add(w[2].split(",")[0].strip())
    return sorted(vs, key=len, reverse=True)


def main():
    a = sys.argv[1:]
    check = "--check" in a
    a = [x for x in a if x != "--check"]
    given = None
    if "--old-version" in a:
        i = a.index("--old-version")
        given = a[i + 1]
        del a[i:i + 2]
    if len(a) != 4:
        sys.exit(__doc__)
    libdir, old, new, version = a
    assert re.fullmatch(r"[0-9a-f]{40}", old) and re.fullmatch(r"[0-9a-f]{40}", new), "OLD and NEW: full commits"
    texts, code = files(libdir)
    vs = [v for v in old_versions(texts, given) if v != version]
    hexrx = re.compile(r"(?<![0-9a-f])" + old[:7] + r"[0-9a-f]{0,33}(?![0-9a-f])")

    def fix(s):
        n = 0

        def h(m):
            nonlocal n
            t = m.group(0)
            if not old.startswith(t):
                return t
            n += 1
            return new[:len(t)]
        s = hexrx.sub(h, s)
        for v in vs:
            c = s.count(v)
            if c:
                s = s.replace(v, version)
                n += c
        return s, n

    total, changed = 0, []
    for f in texts + code:
        t = open(f).read()
        if f in code:
            out, n = [], 0
            for line in t.split("\n"):
                if COMMENT.match(line):
                    line, k = fix(line)
                    n += k
                out.append(line)
            u = "\n".join(out)
        else:
            u, n = fix(t)
        if n:
            changed.append((os.path.relpath(f, libdir), n))
            total += n
            if not check:
                open(f, "w").write(u)
    for f, n in changed:
        print(f"repin: {f}: {n}")
    print(f"repin: {len(changed)} files, {total} changes ({old[:8]} -> {new[:8]}; version {', '.join(vs) or '(none found)'} -> {version})")
    if not vs and any(old[:7] in open(f).read() for f in texts):
        print("repin: no old version text found (page/meta.json, a pin row): give --old-version if one is shown")
    sys.exit(1 if (check and changed) else 0)


if __name__ == "__main__":
    main()
