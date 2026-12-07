#!/usr/bin/env python3
"""rekey.py OLD_PARTS NEW_FILE [OWNER]: a shared file edited as a whole, cut into its parts again (LAYOUT.md, keyed
lines). OLD_PARTS: the parts it was joined from, "OWNER=PATH" each (tools=PATH.tools, lib/x=its frag file). NEW_FILE:
the edited whole file. A line the edit leaves keeps its key and owner; a line it replaces one for one keeps the key and
owner of the line it replaces; a line it adds goes to OWNER (default tools) with the key "<key before>-<owner>-NN"
(NN counting up, the owner's name without "lib/"), which sorts after the line it follows; a line it takes out leaves
its owner's part. Each part is written back in place (an emptied part is removed). Prints what changed."""
import difflib, os, re, sys


def read_parts(specs):
    rows = []   # (key, line, owner, path)
    for spec in specs:
        owner, path = spec.split('=', 1)
        if not os.path.exists(path):
            continue
        for r in open(path, 'rb').read().split(b'\n')[:-1]:
            k, _, l = r.partition(b'\t')
            rows.append((k.decode(), l, owner, path))
    rows.sort(key=lambda r: r[0])
    return rows


def main(old_specs, new_file, owner='tools'):
    old = read_parts(old_specs)
    paths = {o: p for o, p in (s.split('=', 1) for s in old_specs)}
    if owner not in paths:
        sys.exit(f'no part for {owner}')
    new = open(new_file, 'rb').read().split(b'\n')
    if new[-1] != b'':
        sys.exit(f'{new_file}: no newline at the end')
    new = new[:-1]
    out = []   # (key, line, owner)
    sm = difflib.SequenceMatcher(a=[r[1] for r in old], b=new, autojunk=False)
    used = set(r[0] for r in old)
    tag_of = owner[len('lib/'):] if owner.startswith('lib/') else owner
    def newkey(prev):
        base = prev.split('-')[0] if prev else '000000'
        n = 1
        while f'{base}-{tag_of}-{n:02d}' in used:
            n += 1
        k = f'{base}-{tag_of}-{n:02d}'
        used.add(k)
        return k
    changed = {'kept': 0, 'replaced': 0, 'added': 0, 'removed': 0}
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == 'equal':
            out += [(old[i][0], old[i][1], old[i][2]) for i in range(a1, a2)]
            changed['kept'] += a2 - a1
            continue
        n_old, n_new = a2 - a1, b2 - b1
        common = min(n_old, n_new) if op == 'replace' else 0
        for j in range(common):
            o = old[a1 + j]
            out.append((o[0], new[b1 + j], o[2]))
            changed['replaced'] += 1
        for j in range(common, n_new):
            prev = out[-1][0] if out else ''
            out.append((newkey(prev), new[b1 + j], owner))
            changed['added'] += 1
        changed['removed'] += max(0, n_old - common) if op in ('replace', 'delete') else 0
    if [l for _, l, _ in sorted(out, key=lambda r: r[0])] != new:
        sys.exit('the new keys do not give the new file back in order (a line added before the first key?)')
    for o, p in paths.items():
        rows = [(k, l) for k, l, w in out if w == o]
        if rows:
            open(p, 'wb').write(b''.join(k.encode() + b'\t' + l + b'\n' for k, l in rows))
        elif os.path.exists(p):
            os.remove(p)
    print(f"rekey {new_file}: {changed}")


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    args = sys.argv[1:]
    owner = 'tools'
    if not ('=' in args[-1]) and len(args) >= 3 and not os.path.exists(args[-1]) or (len(args) >= 3 and args[-1].startswith(('tools', 'lib/', 'held+')) and '=' not in args[-1]):
        owner = args.pop()
    main(args[:-1], args[-1], owner)
