#!/usr/bin/env python3
"""join.py OUT DIR...: put branches' contents together into the tree OUT (which must not exist).

Each DIR is one branch's checkout (or split.py's output for it). From each DIR:
  - libs/<lib>/<unit>/files/PATH  is copied to PATH;
  - libs/<lib>/<unit>/frag/PATH   gives its keyed lines to PATH;
  - PATH.tools                    gives its keyed lines to PATH;
  - any other file                is copied to PATH as it is;
  - a file ARCHIVE-OWNS at the top of DIR (an archive branch: a whole frozen tree) limits what is taken from DIR to
    the paths it lists, one per line (it is not copied itself).
The keyed lines of a PATH are sorted by key as text (a key is six digits, or six digits, "-", a library, "-", two digits
for a line added later: it sorts after the line it follows) and written without the keys. Two sources of one PATH, or
one key twice, stop the join. Nothing in this tool names a library."""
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
    for d in dirs:
        own = None
        if os.path.isfile(os.path.join(d, 'ARCHIVE-OWNS')):
            own = {l.strip() for l in open(os.path.join(d, 'ARCHIVE-OWNS')) if l.strip() and not l.startswith('#')}
        for rel in walk(d):
            if rel == 'ARCHIVE-OWNS':
                continue
            parts = rel.split('/')
            if own is not None:
                if rel in own:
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
        for s in srcs:
            mode = mode or os.stat(s).st_mode & 0o777
            for r in open(s, 'rb').read().split(b'\n')[:-1]:
                k, _, line = r.partition(b'\t')
                if k in rows:
                    sys.exit(f'{path}: key {k.decode()} twice')
                rows[k] = line
        dst = os.path.join(out, path)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(b''.join(rows[k] + b'\n' for k in sorted(rows)))
        os.chmod(dst, mode)
    print(f'join: {len(dirs)} sources, {len(whole)} files copied, {len(keyed)} files joined')


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
