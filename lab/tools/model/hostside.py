#!/usr/bin/env python3
"""hostside.py LIST REVIEWED (--git REPO PREV REF | --trees OLD NEW): the host-side check of a tools version (LAYOUT.md;
the reviewer, 2026-12-07: a check of the old export that may not vanish with it). LIST (host-side.txt) names the files
that run the images, read their result words and write and check the records. A proof rebuilds images; it does not see
a change of these. So every file of LIST that changed is listed:
  --git REPO PREV REF   between the tools' commits PREV and REF (a whole file PATH or its tools part PATH.tools)
  --trees OLD NEW       between two whole trees (once, from a tree before the model: the joined tree against it)
Each changed file must have a row in REVIEWED (path <TAB> what changed <TAB> why it moves no number <TAB> seen by); a
row of a file that did not change is stale. Prints the changed files and one summary line; exit 1 when a changed file
has no row or a row is stale, 0 otherwise (also when REVIEWED does not exist and nothing changed)."""
import filecmp, os, subprocess, sys


def read_list(p):
    """LIST's paths and the kinds' own rows of it (kinds/<kind>/host-side.txt beside its descriptor; tools-v1.21.28)"""
    here = os.path.dirname(os.path.abspath(__file__))
    lines = list(open(p))
    if os.path.isfile(os.path.join(here, "kinds.py")):   # (a copy of this file alone, a test's: LIST only)
        sys.path.insert(0, here)
        import kinds
        lines += [l for f in kinds.own_files(os.path.basename(p)) for l in open(f)]
    return [l.split('\t')[0].strip() for l in lines if l.strip() and not l.startswith('#')]


def changed_git(repo, prev, ref, paths):
    spec = paths + [p + '.tools' for p in paths]
    out = subprocess.run(['git', '-C', repo, 'diff', '--name-only', prev, ref, '--'] + spec,
                         capture_output=True, text=True, check=True).stdout.split()
    return sorted({p[:-6] if p.endswith('.tools') else p for p in out})


def changed_trees(old, new, paths):
    ch = []
    for p in paths:
        a, b = os.path.join(old, p), os.path.join(new, p)
        if os.path.isfile(a) != os.path.isfile(b) or (os.path.isfile(a) and not filecmp.cmp(a, b, shallow=False)):
            ch.append(p)
    return ch


def main(a):
    if len(a) < 5 or a[2] not in ('--git', '--trees'):
        sys.exit(__doc__)
    paths = read_list(a[0])
    rows = {}
    if os.path.exists(a[1]):
        for l in open(a[1]):
            if l.strip() and not l.startswith('#'):
                f = l.rstrip('\n').split('\t')
                if len(f) < 4 or not all(x.strip() for x in f[:4]):
                    sys.exit(f'hostside: {a[1]}: a row needs path, what changed, why it moves no number, seen by: {l.strip()}')
                rows[f[0]] = f
    if a[2] == '--git':
        ch, since = changed_git(a[3], a[4], a[5], paths), a[4]
    else:
        ch, since = changed_trees(a[3], a[4], paths), a[3]
    bad = 0
    for p in ch:
        if p in rows:
            print(f'host side: {p} changed: {rows[p][1]} (seen by {rows[p][3]})')
        else:
            bad += 1
            print(f'host side: {p} changed and has no reviewed row')
    for p in sorted(set(rows) - set(ch)):
        bad += 1
        print(f'host side: stale row (the file did not change): {p}')
    print(f'hostside: {len(ch)} of {len(paths)} host-side files changed since {since}, '
          f'{len([p for p in ch if p in rows])} reviewed, {bad} findings')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
