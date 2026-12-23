#!/usr/bin/env python3
"""ground.py: the ground on which a verify script may build THIS tree for a record (LAYOUT.md, repeat by the ledger),
where a tree without the record's commit has no other (the export's files EXPORTED_FROM and SAME_SOURCES_* are gone).

  ground.py form TREE          release | library | joined | refuse:<why>
      release: a release tree (RELEASE); library: a library branch's checkout (libs/<lib>/... and the tools' PATH.tools
      parts, to be joined); joined: a tree with neither (a working tree or a joined one); refuse: anything else.
  ground.py join TREE OUT       a library checkout joined into OUT (join.py), its ledgers at OUT/records/ledger/libs/
      <lib>/<kind>/<unit>.tsv as in a release, and OUT/TOOLS naming the tools tag the library stands on.
  ground.py check TREE REC...   one line per record, tab-separated:
      ground  REC  ledger: MATCH at <lib commit> (<tag>)            the record's last ledger line is MATCH on the tree's tools
      ground  REC  ledger: MATCH at <lib commit> (<tag>); ...        a library on an older tag, the tree's tools have no
                                                                    proof file: the ledger line, and the command that
                                                                    checks the record at the library's commit
      ground  REC  proof of <tag>: MATCH for this record[; ...]     else the tree's tools' proof has a MATCH line for it
                                                                    (a proof speaks only for the series it rebuilt:
                                                                    records/<series>/ of its lines; for another series
                                                                    a record is judged as for tools without a proof)
                                                                    (and, when the library stands on another tag, the
                                                                    library's commit in RELEASE that rebuilds it exactly)
      none    REC  <why>                                            neither: the script stops for that record
What decides a MATCH is not here: the verify script compares flash bytes, address and pins as before."""
import glob, os, re, subprocess, sys


def form(tree):
    has_release = os.path.isfile(os.path.join(tree, 'RELEASE'))
    libs = glob.glob(os.path.join(tree, 'libs', '*', '*', '*', 'unit.tsv')) + \
        glob.glob(os.path.join(tree, 'libs', '*', '*', '*', 'files')) + glob.glob(os.path.join(tree, 'libs', '*', '*', '*', 'frag'))
    parts = [p for p in subprocess.run(['find', tree, '-name', '*.tools', '-not', '-path', '*/.git/*', '-print', '-quit'],
                                       capture_output=True, text=True).stdout.split('\n') if p]
    if has_release and not parts:
        return 'release'
    if has_release:
        return 'refuse:a RELEASE file beside tools parts (PATH.tools): not a release tree as release.sh makes it'
    if parts and glob.glob(os.path.join(tree, 'libs', '*', '*', '*', 'files')) + glob.glob(os.path.join(tree, 'libs', '*', '*', '*', 'frag')):
        return 'library'
    if parts:
        return 'refuse:tools parts (PATH.tools) without a library: a tools checkout; check a record from its library\'s branch or a release'
    if libs:
        return 'refuse:libs/<lib>/ parts without the tools: not a library branch checkout'
    return 'joined'


def tools_tag(tree):
    """the tools tag this tree stands on: RELEASE's tools line, or TOOLS (a joined library checkout)"""
    for f in ('RELEASE', 'TOOLS'):
        p = os.path.join(tree, f)
        if os.path.isfile(p):
            for l in open(p):
                w = l.split()
                if len(w) >= 2 and w[0] == 'tools':
                    return w[1]
    return None


def join(tree, out):
    here = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run([sys.executable, '-I', '-B', os.path.join(here, 'model', 'join.py'), out, tree], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'ground.py: the join of {tree} failed: {r.stdout[-300:]}{r.stderr[-300:]}')
    tags = set()
    for led in glob.glob(os.path.join(tree, 'libs', '*', '*', '*', 'ledger.tsv')):
        lib, kind, unit = led.split(os.sep)[-4:-1]
        dst = os.path.join(out, 'records', 'ledger', 'libs', lib, kind, unit + '.tsv')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        data = open(led, 'rb').read()
        open(dst, 'wb').write(data)
        for l in data.decode().split('\n'):
            f = l.split('\t')
            if len(f) > 5 and not l.startswith('#'):
                tags.add(f[4])
    # the tools tag of the checkout: git's nearest tools tag, else the one its ledgers name (each roll writes them)
    tag = subprocess.run(['git', '-C', tree, 'describe', '--tags', '--abbrev=0', '--match', 'tools-v*'],
                         capture_output=True, text=True).stdout.strip()
    if not tag:
        tag = max(tags, key=lambda t: [int(x) for x in re.findall(r'\d+', t)]) if tags else ''
    open(os.path.join(out, 'TOOLS'), 'w').write(f'tools {tag or "unknown"}\n')


def check(tree, recs):
    tag = tools_tag(tree)
    led = {}   # record path -> its last ledger line's fields, and the ledger's library
    for f in sorted(glob.glob(os.path.join(tree, 'records', 'ledger', 'libs', '*', '*', '*.tsv'))):
        lib = f.split(os.sep)[-3]
        for l in open(f):
            w = l.rstrip('\n').split('\t')
            if len(w) >= 6 and not l.startswith('#'):
                led[w[0]] = (w, lib)
    # a proof speaks only for the series it rebuilt (records/<series>/...; tools-v1.4's proof: the stress records alone):
    # a record of another series is judged as for tools without a proof file (2026-12-09). A version that changes no
    # build input of a proved series carries that proof forward by a line of proofs/<tag>-carried.tsv (series, the
    # tag whose proof it carries, why no build input changed; tools-v1.4.2, the reviewer, 2026-12-09); never by default,
    # so a series whose build changed since its proof is never grounded on it
    proof, covered = {}, {}   # record -> (result, the proof's tag); series -> the proof's tag
    pdir = os.path.join(tree, 'lab', 'tools', 'model', 'proofs')

    def load(t, want=None, seen=()):
        if t in seen:
            sys.exit(f'ground.py: proofs/{t}-carried.tsv carries in a circle')
        p = os.path.join(pdir, f'{t}.tsv')
        if os.path.isfile(p):
            for l in open(p):
                w = l.rstrip('\n').split('\t')
                if len(w) >= 2 and not l.startswith('#') and w[0].startswith('records/') and w[0].count('/') >= 2:
                    x = w[0].split('/')[1]
                    if (want is None or x in want) and covered.get(x, t) == t:
                        proof[w[0]] = (w[1], t)
                        covered[x] = t
        c = os.path.join(pdir, f'{t}-carried.tsv')
        if os.path.isfile(c):
            for l in open(c):
                w = l.rstrip('\n').split('\t')
                if len(w) >= 3 and not l.startswith('#') and w[0] not in covered and (want is None or w[0] in want):
                    load(w[1], {w[0]}, seen + (t,))
    if tag:
        load(tag)
    rel_lib = {}
    rp = os.path.join(tree, 'RELEASE')
    if os.path.isfile(rp):
        for l in open(rp):
            w = l.split()
            if len(w) >= 4 and w[0] == 'lib':
                rel_lib[w[1]] = (w[2], w[3])
    rtree = os.path.realpath(tree)
    for r in recs:
        rr = os.path.realpath(r)
        key = os.path.relpath(rr, rtree) if rr.startswith(rtree + os.sep) else None
        if key is None:
            print(f'none\t{r}\tnot a record of this tree ({tree})')
            continue
        line, lib = led.get(key, (None, None))
        has_proof = key.startswith('records/') and key.count('/') >= 2 and key.split('/')[1] in covered
        if line and line[5] == 'MATCH' and tag and line[4] == tag:
            print(f'ground\t{r}\tledger: MATCH at {line[3]} ({line[4]})')
        elif line and line[5] == 'MATCH' and tag and not has_proof:
            # tools without a proof file (from tools-v1.3 a version is tagged on its static checks and tests; a library
            # tests them when it takes them): the ledger's line stands for the library's own commit, and this tree is
            # tried; the command that checks the record exactly is the library's own check at that commit
            c = rel_lib.get(lib, (line[3],))[0]
            if rel_lib.get(lib, ('', line[4]))[1] != line[4]:   # its library has moved on: that check would leave it at its tag
                print(f'ground\t{r}\tledger: MATCH at {line[3]} ({line[4]}), an older version of the tools than the library now '
                      f'stands on: this tree may build other bytes; how to rebuild it with that version: '
                      f'site/content/reproduce.md, "Records that do not rebuild from a release tree"')
                continue
            top = subprocess.run(['git', '-C', tree, 'rev-parse', '--show-toplevel'], capture_output=True, text=True).stdout.strip()
            repo = top or '<a clone of the repository>'
            wt = os.path.join(os.path.dirname(top) if top else '..', f'vl-lib-{lib}')
            print(f'ground\t{r}\tledger: MATCH at {line[3]} ({line[4]}); this tree\'s tools are {tag}, which the library has '
                  f'not taken: the record\'s own check, at the library\'s commit: git -C {repo} worktree add -b vl-lib-{lib} '
                  f'{wt} {c} && bash {wt}/lab/tools/model/check-lib.sh {repo} vl-lib-{lib}')
        elif proof.get(key, ('',))[0] == 'MATCH':
            ptag = proof[key][1]
            more = '' if ptag == tag else f'; carried to {tag} (proofs/{tag}-carried.tsv: no build input of the series changed)'
            if line and line[4] != tag:
                c = rel_lib.get(lib)
                more += (f'; the library stands on {line[4]}: lib {lib} at {c[0]} rebuilds it exactly' if c
                         else f'; the library stands on {line[4]}: its branch at {line[3]} rebuilds it exactly')
            print(f'ground\t{r}\tproof of {ptag}: MATCH for this record{more}')
        else:
            why = ('no ledger line' if not line else f'its ledger line is {line[5]} on {line[4]}') + \
                  f', and the proof of {tag or "this tree s tools (none named)"} (or one it carries) has no MATCH for it'
            print(f'none\t{r}\t{why}: this tree is not known to rebuild it' +
                  (f'; check it at its library\'s commit (ledger: {line[3]})' if line else ''))


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'form':
        print(form(a[1]))
    elif len(a) == 3 and a[0] == 'join':
        join(a[1], a[2])
    elif len(a) >= 2 and a[0] == 'check':
        check(a[1], a[2:])
    else:
        sys.exit(__doc__)
