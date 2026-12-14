#!/usr/bin/env python3
"""join.py OUT DIR...: put branches' contents together into the tree OUT (which must not exist).

Each DIR is one branch's checkout (or split.py's output for it). From each DIR:
  - libs/<lib>/<unit>/files/PATH  is copied to PATH;
  - libs/<lib>/<unit>/frag/PATH   gives its keyed lines to PATH;
  - PATH.tools                    gives its keyed lines to PATH;
  - any other file                is copied to PATH as it is;
  - a file ARCHIVE-OWNS at the top of DIR (an archive branch: a whole frozen tree) limits what is taken from DIR to
    the paths it lists, one per line (it is not copied itself);
  - lab/tools/model/from-archive.txt (the tools'): path prefixes the tools have taken over from an archive (an owner
    move, LAYOUT.md); an archive's path under one of them is not taken (the archive branch keeps it, frozen), and the
    count is printed.
The keyed lines of a PATH are sorted by key as text (a key is six digits, or six digits, "-", a library, "-", two digits
for a line added later: it sorts after the line it follows) and written without the keys. Two sources of one PATH, or
one key twice, stop the join, with two exceptions:
  - a line given with the same key and the same bytes by several libraries (a pin that more than one library's crate
    needs, e.g. a Rust dependency: each library carries it, so that taking one out leaves the others' line; the
    reviewer's ruling of 2026-12-14, option (i)) is taken once and counted ("shared"); the same key with different
    bytes from two libraries stays an error (the library that needs another version takes a name of its own);
  - an owner move under way (LAYOUT.md): a line (same key, same bytes) or a whole file (same bytes) given once by the
    tools and once by ONE library that has not rolled yet is taken once and printed ("duplicate, identical").
A different line stays an error. Nothing in this tool names a library."""
import os, shutil, sys


def walk(d):
    for root, dirs, fs in os.walk(d):
        dirs[:] = [x for x in dirs if x != '.git']
        for f in fs:
            yield os.path.relpath(os.path.join(root, f), d)


def main(out, dirs):
    if os.path.exists(out):
        sys.exit(f'{out} exists')
    whole, keyed = {}, {}
    taken = []     # prefixes the tools took over from an archive
    for d in dirs:
        f = os.path.join(d, 'lab/tools/model/from-archive.txt')
        if not os.path.isfile(os.path.join(d, 'ARCHIVE-OWNS')) and os.path.isfile(f):
            taken += [l.strip() for l in open(f) if l.strip() and not l.startswith('#')]
    over = 0
    for d in dirs:
        own = None
        if os.path.isfile(os.path.join(d, 'ARCHIVE-OWNS')):
            own = {l.strip() for l in open(os.path.join(d, 'ARCHIVE-OWNS')) if l.strip() and not l.startswith('#')}
        for rel in walk(d):
            if rel == 'ARCHIVE-OWNS':
                continue
            parts = rel.split('/')
            if own is not None:
                if rel in own and any(rel == t or rel.startswith(t.rstrip('/') + '/') for t in taken):
                    over += 1
                elif rel in own:
                    whole.setdefault(rel, []).append(os.path.join(d, rel))
                continue
            i = None
            if parts[0] == 'libs':
                if len(parts) > 4 and parts[3] in ('files', 'frag'): i = 3          # libs/<lib>/common/...
                elif len(parts) > 5 and parts[4] in ('files', 'frag'): i = 4        # libs/<lib>/<kind>/<unit>/...
            if i is not None:
                path = '/'.join(parts[i + 1:])
                if path.split('/')[0] == 'libs':
                    sys.exit(f'{rel}: a tree path under libs/ (the libraries\' own directory) is never a tree file')
                (whole if parts[i] == 'files' else keyed).setdefault(path, []).append(os.path.join(d, rel))
            elif rel.endswith('.tools'):
                keyed.setdefault(rel[:-len('.tools')], []).append(os.path.join(d, rel))
            elif parts[0] == 'libs':
                continue    # a library's own files that are not tree files (units.tsv, ledger.tsv, page/, ...)
            else:
                whole.setdefault(rel, []).append(os.path.join(d, rel))
    lib = lambda src: '/libs/' in src.replace(os.sep, '/')
    dups, shared = [], 0
    for p, s in list(whole.items()):
        if len(s) == 2 and sum(map(lib, s)) == 1 and open(s[0], 'rb').read() == open(s[1], 'rb').read():
            dups.append(p); whole[p] = [x for x in s if not lib(x)]
    clash = [p for p, s in whole.items() if len(s) > 1] + [p for p in keyed if p in whole]
    if clash:
        sys.exit(f'more than one source: {sorted(clash)[:5]}')
    for path, (src,) in whole.items():
        dst = os.path.join(out, path)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.islink(src):
            os.symlink(os.readlink(src), dst)
        else:
            shutil.copy2(src, dst)
    for path, srcs in keyed.items():
        rows = {}
        mode = None
        src_of = {}
        for s in srcs:
            mode = mode or os.stat(s).st_mode & 0o777
            for r in open(s, 'rb').read().split(b'\n')[:-1]:
                k, _, line = r.partition(b'\t')
                if k in rows:
                    if rows[k] == line and lib(s) and all(map(lib, src_of[k])):
                        shared += 1; src_of[k].append(s); continue          # the same line from several libraries
                    if rows[k] == line and lib(s) != lib(src_of[k][0]) and len(src_of[k]) == 1:
                        dups.append(f'{path}:{k.decode()}'); src_of[k].append(s); continue
                    sys.exit(f'{path}: key {k.decode()} twice')
                rows[k] = line; src_of[k] = [s]
        dst = os.path.join(out, path)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(b''.join(rows[k] + b'\n' for k in sorted(rows)))
        os.chmod(dst, mode)
    for d in dups:
        print(f'join: duplicate, identical (an owner move under way): {d}')
    if over:
        print(f'join: {over} archive files not taken: the tools have taken their paths over (lab/tools/model/from-archive.txt)')
    print(f'join: {len(dirs)} sources, {len(whole)} files copied, {len(keyed)} files joined, {len(dups)} identical duplicates, {shared} shared lines')


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
