#!/usr/bin/env python3
"""refscan.py TOOLS_DIR RELEASED UNRELEASED ALLOW: ownership by names, every tools script (LAYOUT.md): no line of a
script on tools (a build, check, measure, run, queue or page script: .py .sh .mk Makefile .c .h .cpp .toml .conf, whole
or PATH.tools) names a file that no released branch holds (UNRELEASED: the lab's files and the private branches' whole
files; RELEASED: the public join's paths), unless the pair (script, file) is on the reviewed list ALLOW (script <TAB>
file <TAB> reason). linescan.py covers the scripts that build records against other owners; this one covers all
scripts against what a release would not have (a measure tool reading a lab file passes every rebuild).

A line names a file when, outside a comment, it holds the file's last two path parts ("dir/name"), or its name alone
when that name is unique among all paths and has an extension; a name a released path also ends in ("dir/name") is the released one and is
not counted; nor are comments and Python docstrings (prose). Prints each finding and a summary line; exit 1 when there
is one not allowed, or an allow line unused."""
import collections, os, re, sys

CODE = re.compile(r'(\.(py|sh|mk|c|h|cpp|toml|conf)|(^|/)Makefile[^/]*)(\.tools)?$')
COMMENT = ('#', '//', '*', '/*', '"""', "'''")


def read_list(p):
    return {l.rstrip('\n') for l in open(p) if l.strip()}


def main(tools, relf, unrelf, allowf):
    rel = read_list(relf)
    unrel = sorted(read_list(unrelf) - rel)
    allow = {}
    for l in open(allowf):
        if l.strip() and not l.startswith('#'):
            s, f, why = l.rstrip('\n').split('\t', 2)
            allow[(s, f)] = why
    every = collections.Counter(os.path.basename(p) for p in rel | set(unrel))
    rel_d2 = {'/'.join(p.split('/')[-2:]) for p in rel}
    pats = []
    for m in unrel:
        b = os.path.basename(m)
        d2 = '/'.join(m.split('/')[-2:])
        if len(b) < 5 or d2 in rel_d2:
            continue
        alone = every[b] == 1 and '.' in b     # a bare name without an extension (README) only with its directory
        rx = re.compile(r'(?<![\w.-])' + re.escape(b if alone else d2) + r'(?![\w-]|\.\w)')
        pats.append((m, b if alone else d2, rx))
    found, used = collections.defaultdict(list), set()
    for root, ds, fs in os.walk(tools):
        ds[:] = [d for d in ds if d != '.git']
        for f in fs:
            full = os.path.join(root, f)
            p = os.path.relpath(full, tools)
            if not CODE.search(p) or p.startswith(('records/', 'reports/', 'lab/tools/model/proofs/')):
                continue
            path = p[:-6] if p.endswith('.tools') else p
            doc = False     # inside a Python string of triple quotes (a docstring: prose, not a read)
            for i, line in enumerate(open(full, 'rb').read().decode('utf-8', 'replace').split('\n'), 1):
                if p.endswith('.tools'):
                    line = line.split('\t', 1)[-1]
                s = line.strip()
                if path.endswith('.py'):
                    q = s.count('"""') + s.count("'''")
                    was = doc
                    if q % 2:
                        doc = not doc
                    if was or q:
                        continue
                if not s or s.startswith(COMMENT):
                    continue
                for m, key, rx in pats:
                    if key in s and rx.search(s):
                        found[(path, m)].append(i)
    bad = 0
    for (s, m), ls in sorted(found.items()):
        if (s, m) in allow:
            used.add((s, m))
            continue
        bad += 1
        print(f'refscan: {s}:{",".join(map(str, ls[:5]))} names {m}, which no released branch holds')
    for k in sorted(set(allow) - used):
        bad += 1
        print(f'refscan: allow line not used: {k[0]} {k[1]}')
    print(f'refscan: {len(found)} names of unreleased files, {len(used)} allowed, {bad} findings')
    return 1 if bad else 0


if __name__ == '__main__':
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
