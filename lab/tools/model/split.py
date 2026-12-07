#!/usr/bin/env python3
"""split.py SRC OWNERS OUT: cut the tree SRC (a checkout) into the branches' contents, by the explicit owner list
OWNERS (lab/model/owners.tsv: every file, and every line of a shared file, has one owner; LAYOUT.md).

OUT/<branch>/ for each branch of the list:
  tools                      every file it owns at its path; a shared file's tools lines as PATH.tools (keyed lines)
  lib/<lib>, lib/<lib>+<k>,  libs/<lib>/<unit dir>/files/PATH (whole files) and libs/<lib>/<unit dir>/frag/PATH (its
  held+<kind>                keyed lines of the shared file PATH)
  any other (site, lab,      every file it owns at its path
  archive/...)
A keyed line is "<key>\\t<line>"; the key is the line's number in SRC times 10, six digits. Every line of a shared
file must have exactly one owner and every file one; anything else stops the split. Nothing in this tool names a
library: the list does."""
import os, shutil, sys


def parse_ranges(s):
    out = []
    for part in s.split(','):
        a, _, b = part.partition('-')
        out += range(int(a), int(b or a) + 1)
    return out


def libdir(branch):
    """libs/<name> for a branch that contributes under libs/; None for one that holds paths as they are"""
    if branch.startswith('lib/'):
        return 'libs/' + branch[len('lib/'):].split('+')[0]
    if branch.startswith('held+'):
        return 'libs/' + branch
    return None


def main(src, owners, out):
    files, lines = {}, {}
    for row in open(owners):
        if row.startswith('#') or not row.strip():
            continue
        t, branch, unit, path, rng = row.rstrip('\n').split('\t')
        if t == 'F':
            if path in files:
                sys.exit(f'{path}: two owners')
            files[path] = (branch, unit)
        else:
            lines.setdefault(path, []).append((branch, unit, parse_ranges(rng)))
    both = set(files) & set(lines)
    if both:
        sys.exit(f'whole and shared at once: {sorted(both)[:3]}')
    count = {}
    def put(branch, rel, data=None, link=None, mode=None):
        dst = os.path.join(out, branch, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if link is not None:
            os.symlink(link, dst)
        else:
            open(dst, 'wb').write(data)
            if mode is not None:
                os.chmod(dst, mode)
        count[branch] = count.get(branch, 0) + 1
    for path, (branch, unit) in sorted(files.items()):
        s = os.path.join(src, path)
        d = libdir(branch)
        rel = f'{d}/{unit}/files/{path}' if d else path
        if os.path.islink(s):
            put(branch, rel, link=os.readlink(s))
        else:
            put(branch, rel, open(s, 'rb').read(), mode=os.stat(s).st_mode & 0o777)
    for path, owners_of in sorted(lines.items()):
        s = os.path.join(src, path)
        data = open(s, 'rb').read().split(b'\n')
        if data[-1] != b'':
            sys.exit(f'{path}: no newline at the end; a shared file must end in one')
        data = data[:-1]
        seen = {}
        for branch, unit, nums in owners_of:
            for n in nums:
                if n in seen or not 1 <= n <= len(data):
                    sys.exit(f'{path}:{n}: owned twice or outside the file')
                seen[n] = branch
        if len(seen) != len(data):
            sys.exit(f'{path}: {len(data) - len(seen)} lines without an owner')
        for branch, unit, nums in owners_of:
            rows = b''.join(b'%06d\t' % (n * 10) + data[n - 1] + b'\n' for n in nums)
            d = libdir(branch)
            rel = f'{d}/{unit}/frag/{path}' if d else path + '.tools'
            if not d and branch != 'tools':
                sys.exit(f'{path}: lines owned by {branch}, which takes whole files only')
            put(branch, rel, rows, mode=os.stat(s).st_mode & 0o777)
    for b in sorted(count):
        print(f'{b}\t{count[b]} files')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
