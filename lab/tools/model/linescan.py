#!/usr/bin/env python3
"""linescan.py BRANCH=DIR...: every line of the scripts that build records (ownership.tsv "script") that names a file,
a pin or a generated directory of an owner other than the line's own (a library's, as seen by its owner; tools' are
everyone's), from the parts of a joined tree alone (no build). Exit 1 when one is found that ownership.tsv does not
"allow"; the allowed ones are printed. Ownership by names, the quick half of the check (readinv.py: by reads)."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ownership import Owners, table_lines

PIN = re.compile(r'(?:\{LIBS\}|\{L\}|\{op\.LIBS\}|\$\(L\)|\$\(LIBS\)|build/libs|/libs|\$L|\$LIBS)/([A-Za-z0-9_.+-]+)')
FILE = re.compile(r'(?:\{KIND\}/|\{HERE\}/|\$\(W2\)/|\$\(SC\)/|\$\(SHIM\)/|\$\(BENCH\)/|\$\(K\)/|\$K/|(?<![\w/{$.-]))'
                  r'((?:\.\./)?[A-Za-z0-9_][A-Za-z0-9_./-]*\.(?:c|cpp|h|hpp|mk|py|sh|options|toml|models|lock|json))\b')
PREFIX = {'{KIND}/': '', '{HERE}/': 'bench/', '$(W2)/': 'adapters_wave2/', '$(SC)/': 'adapters_sc/',
          '$(SHIM)/': 'shims/', '$(BENCH)/': '', '$(K)/': '', '$K/': ''}


def main(parts):
    table = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ownership.tsv')
    o = Owners(parts, table)
    var, allow = {}, []
    for l in table_lines(table):
        f = l.rstrip('\n').split('\t')
        if f[0] == 'var':
            var.setdefault(f[1], []).append((f[2], f[3]))
        elif f[0] == 'allow':
            allow.append((f[1], re.compile(f[2]), f[3]))
    bad = allowed = 0
    for s, (base, lock) in sorted(o.scripts.items()):
        rows = o.lines.get(s) or ([(f'{i:06d}', t, o.whole[s]) for i, t in enumerate(open_whole(parts, s), 1)] if s in o.whole else [])
        in_doc = False
        for n, (k, t, ow) in enumerate(rows, 1):
            tt = t.strip()
            if s.endswith('.py') and (t.count('"""') % 2 == 1 or in_doc):   # a Python docstring's text: prose
                if t.count('"""') % 2 == 1:
                    in_doc = not in_doc
                continue
            if not tt or tt.startswith(('#', '//', '/*', '*')):
                continue
            hits = []
            for m in PIN.finditer(t):
                w = o.of_pin(lock, m.group(1))
                if w: hits.append((w, f'pin {m.group(1)}'))
            for spelling, d in var.get(s, []):
                for m in re.finditer(re.escape(spelling) + r'/?([A-Za-z0-9_]*)', t):
                    w = o.of_path(os.path.join(d, m.group(1), 'x'))
                    if w and w not in ('keyed',): hits.append((w, f'generated {d}/{m.group(1)}'))
            for m in FILE.finditer(t):
                pre = t[max(0, m.start(1) - 12):m.start(1)]
                sub = next((v for p, v in PREFIX.items() if pre.endswith(p)), '')
                path = os.path.normpath(os.path.join(base, sub, m.group(1)))
                w = o.whole.get(path)
                if w: hits.append((w, f'file {path}'))
            for w, what in hits:
                if w in ('tools', '?', ow) or w.split('+')[0] == ow.split('+')[0]:
                    continue
                why = next((r for sc, rx, r in allow if sc == s and rx.search(tt)), None)
                tag = f'allowed ({why})' if why else 'FINDING'
                print(f'{tag}: {s}:{n} (key {k}), a line of {ow} names {what} of {w}: {tt[:90]}')
                if why: allowed += 1
                else: bad += 1
    print(f'linescan: {bad} findings, {allowed} allowed')
    return 1 if bad else 0


def open_whole(parts, s):
    for spec in parts:
        _, d = spec.split('=', 1)
        if os.path.isfile(os.path.join(d, s)):
            return open(os.path.join(d, s), errors='replace').read().split('\n')
    return []


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
