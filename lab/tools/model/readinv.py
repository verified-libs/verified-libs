#!/usr/bin/env python3
"""readinv.py BUILT_TREE... -- BRANCH=DIR...: the read inventory (LAYOUT.md, ownership by reads): in each BUILT_TREE (a
verify script's kept tree, built with every compile writing its dependency file, -MD), every image's link map gives the
objects and archive members it links, their dependency files every file they read; each read is mapped to its owner
(ownership.py: whole files, keyed files, pins, generated directories). An image reads only the tools' files, keyed
files and its own library's (the owner of its configuration's row); anything else is a cross read, listed. Exit 1 when
there is one. Prints: images, reads, cross reads; reads it cannot place are counted apart and also fail the check."""
import collections, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ownership import Owners

BOARDS = ('nrf5340', 'stm32g0b1', 'stm32g474', 'stm32h723', 'samd20', 'rp2350')
# per series: the glob of its maps under a built tree, the directory its compiles ran in (relative names), what /work
# stands for in its container, its lock file, and its configuration tables (the row's owner owns the image)
SERIES = [
    ('firmware/nrf5340-rb-bench/build/one/*/fw.map', 'firmware/nrf5340-rb-bench', 'firmware', 'firmware/nrf5340-rb-bench/libs.lock',
     ['firmware/nrf5340-rb-bench/configs.txt']),
    ('kinds/crc/build/one/*/one/*/fw.map', '', '', 'kinds/crc/libs.lock', ['kinds/crc/configs.txt']),
    ('kinds/pools/build/one/*/one/*/fw.map', '', '', 'kinds/pools/libs.lock', ['kinds/pools/configs.txt']),
    ('kinds/pools-isr/build/*/*/img/*/fw.map', '', '', 'kinds/pools/libs.lock', ['kinds/pools-isr/slots.txt']),
    ('kinds/timers/build/b40[0-9]/*/img/*/fw.map', 'kinds/timers', '', 'kinds/timers/libs.lock', ['kinds/timers/isr-slots.txt']),
    ('kinds/timers/build/c1work/*/one/*/fw.map', 'kinds/timers', '', 'kinds/timers/libs.lock', ['kinds/timers/configs.txt']),
    ('kinds/protobuf/build/p1work/*/one/*/fw.map', '', '', 'kinds/protobuf/libs.lock',
     ['kinds/protobuf/configs.txt', 'kinds/protobuf/held/configs.txt']),
]


# kept builds of series that have no read inventory (built without -MD; LAYOUT.md, lab note): reported as such, never
# a silent pass and never a failure of their own (the reviewer, 2026-12-09); a series with an inventory is checked as
# before. The stress tests until they come apart per library.
NO_INVENTORY = [('firmware/nrf5340-rb-stress/build/bundle.json', 'the ISR stress test (and the two-interrupt test\'s combined bundle)'),
                ('firmware/rb-mp-stress/build/bundle.json', 'the two-interrupt stress test')]


def parse_d(path):
    txt = open(path, errors='replace').read().replace('\\\n', ' ')
    tgt, _, deps = txt.partition(':')
    return tgt.strip(), deps.split()


def main(trees, parts):
    o = Owners(parts, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ownership.tsv'))
    row_owner = {}   # configuration -> owner, from the tables' rows
    for _, _, _, _, tables in SERIES:
        for t in tables:
            for k, line, ow in o.lines.get(t, []):
                f = line.split()
                if f and not line.startswith('#'):
                    row_owner.setdefault(f[0], ow)
    rec_owner = {}   # (records dir of the series, board, configuration) -> the owner of its record file
    for path, ow in o.whole.items():
        m = re.match(r'^(records/[^/]+)/(?:.*/)?([^/]+)/([^/]+)\.json$', path)
        if m and m.group(2) in BOARDS:
            rec_owner.setdefault((m.group(1), m.group(2), m.group(3)), ow)
    RECDIR = {'firmware/': 'records/bench-v2', 'kinds/crc/': 'records/crc', 'kinds/pools/': 'records/pools',
              'kinds/pools-isr/': 'records/pools-isr', 'kinds/timers/build/b40': 'records/timers-isr',
              'kinds/timers/build/c1work': 'records/timers', 'kinds/protobuf/': 'records/protobuf'}
    images = reads = noinv = 0
    cross, unplaced = collections.defaultdict(set), collections.Counter()
    for tree in trees:
        if not any(glob.glob(os.path.join(tree, s[0])) for s in SERIES):
            what = [w for f, w in NO_INVENTORY if os.path.exists(os.path.join(tree, f))]
            if what:
                noinv += 1
                print(f'no read inventory for this series (not built with -MD): {"; ".join(what)}: {os.path.basename(tree)}')
            continue
        for mglob, cbase, workas, lock, _tables in SERIES:
            maps = glob.glob(os.path.join(tree, mglob))
            if not maps:
                continue
            dindex = collections.defaultdict(list)
            for d in glob.glob(os.path.join(tree, os.path.dirname(mglob.split('*')[0].rstrip('/')), '**', '*.d'), recursive=True):
                tgt, deps = parse_d(d)
                board = next((b for b in BOARDS if f'/{b}/' in d), None)
                dindex[(board, os.path.basename(tgt))].append(deps)
            for mp in maps:
                board = next((b for b in BOARDS if f'/{b}/' in mp), None)
                adapter = re.sub(r'-p\d+-0x[0-9a-f]+$', '', os.path.basename(os.path.dirname(mp)))
                rdir = next(v for k, v in RECDIR.items() if mglob.startswith(k))
                mine = rec_owner.get((rdir, board, adapter)) or row_owner.get(adapter, 'tools')
                txt = open(mp, errors='replace').read()
                objs = set(re.findall(r'\(([^()\s]+\.o)\)', txt)) | {os.path.basename(x) for x in re.findall(r'^LOAD (\S+\.o)$', txt, re.M)}
                images += 1
                for ob in objs:
                    for deps in dindex.get((board, ob), []) + dindex.get((None, ob), []):
                        for dep in deps:
                            reads += 1
                            w = place(o, dep, cbase, workas, lock)
                            if w is None:
                                unplaced[dep] += 1
                            elif w not in ('tools', 'toolchain', 'keyed', mine) and w.split('+')[0] != mine.split('+')[0]:
                                cross[(mine, w, dep)].add(f'{board}/{adapter}')
    for (mine, w, dep), imgs in sorted(cross.items()):
        print(f'cross read: an image of {mine} reads {dep} ({w}): {len(imgs)} images, e.g. {sorted(imgs)[0]}')
    for dep, n in unplaced.most_common(10):
        print(f'unplaced read: {dep} ({n})')
    print(f'readinv: {images} images, {reads} reads, {len(cross)} cross reads, {len(unplaced)} unplaced'
          + (f'; {noinv} builds of a series without a read inventory (the stress tests, not built with -MD)' if noinv else ''))
    return 1 if (cross or unplaced or not (images or noinv)) else 0


def place(o, dep, cbase, workas, lock):
    if dep.startswith('/usr/'):
        return 'toolchain'
    m = re.match(r'^(?:/libs|.*/build/libs|build/libs)/([^/]+)/', dep)
    if m:
        return o.of_pin(lock, m.group(1)) or 'tools'
    if dep.startswith('/work/'):
        rel = os.path.normpath(os.path.join(workas, dep[len('/work/'):]))
    elif dep.startswith('/'):
        return None
    else:
        rel = os.path.normpath(os.path.join(cbase, dep))
    w = o.of_path(rel)
    if w is None and ('/build/' in '/' + rel):
        return 'tools'     # a build product of tools' own rules
    return w


if __name__ == '__main__':
    if '--' not in sys.argv:
        sys.exit(__doc__)
    i = sys.argv.index('--')
    sys.exit(main(sys.argv[1:i], sys.argv[i + 1:]))
