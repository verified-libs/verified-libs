"""The owners of a joined tree's parts (LAYOUT.md), for the ownership checks (linescan.py, readinv.py). Nothing here
names a library: the owners are the branch names the parts are given with.

Parts are given as BRANCH=DIR (a branch's checkout or its libs/ part): tools' DIR holds whole files and PATH.tools;
a library's DIR holds libs/<lib>/<unit>/files/PATH and frag/PATH. The table lab/tools/model/ownership.tsv names, per
script that builds records, its base directory and lock file, and the generated directories with the rule that makes
each (whose line's owner owns them)."""
import collections, os, re


def walk(d):
    for root, dirs, fs in os.walk(d):
        dirs[:] = [x for x in dirs if x != '.git']
        for f in fs:
            yield os.path.relpath(os.path.join(root, f), d)


def table_lines(table):
    """the table's lines, then the kinds' own rows of it (kinds/<kind>/<its name>, in the registry's order;
    tools-v1.21.28: the rows of a kind live beside its descriptor)"""
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    out = list(open(table))
    if not os.path.isfile(os.path.join(here, "kinds.py")):   # a copy of these files alone (a test's tree): the table only
        return out
    if here not in sys.path:
        sys.path.insert(0, here)
    import kinds
    for f in kinds.own_files(os.path.basename(table)):
        out += list(open(f))
    return out


class Owners:
    def __init__(self, parts, table):
        self.whole, self.lines = {}, collections.defaultdict(list)   # path -> owner; path -> [(key, text, owner)]
        for spec in parts:
            owner, d = spec.split('=', 1)
            for rel in walk(d):
                m = re.match(r'^libs/[^/]+/(?:common|[^/]+/[^/]+)/(files|frag)/(.+)$', rel)
                if m and m.group(1) == 'files':
                    self.whole[m.group(2)] = owner
                elif m:
                    self.lines[m.group(2)] += self._rows(os.path.join(d, rel), owner)
                elif rel.startswith('libs/'):
                    continue
                elif rel.endswith('.tools'):
                    self.lines[rel[:-6]] += self._rows(os.path.join(d, rel), owner)
                else:
                    self.whole.setdefault(rel, owner)
        for p in self.lines:
            self.lines[p].sort()
        self.scripts, self.gen = {}, []
        for l in table_lines(table):
            f = l.rstrip('\n').split('\t')
            if not f[0] or f[0].startswith('#'):
                continue
            if f[0] == 'script':
                self.scripts[f[1]] = (f[2], f[3])
            elif f[0] == 'gen':
                self.gen.append((f[1], f[2], f[3]))      # generated directory, the file of its rule, the rule's line
        self.pins = {}
        for lock in {lk for _, lk in self.scripts.values()} | {p for p in self.lines if p.endswith('libs.lock')}:
            for k, t, o in self.lines.get(lock, []):
                if t.split() and not t.startswith('#'):
                    self.pins[(lock, t.split()[0])] = o
        self.gen_owner = {}
        for d, f, rx in self.gen:
            hit = [o for k, t, o in self.lines.get(f, []) if re.search(rx, t)]
            if not hit and self.whole.get(f):
                hit = [self.whole[f]]
            self.gen_owner[d] = hit[0] if hit else '?'

    @staticmethod
    def _rows(path, owner):
        out = []
        for r in open(path, 'rb').read().decode('utf-8', 'replace').split('\n'):
            if '\t' in r:
                k, t = r.split('\t', 1)
                out.append((k, t, owner))
        return out

    def of_path(self, rel):
        """the owner of a tree path: a whole file's, 'keyed' for a shared file, a generated directory's, or None"""
        for d, o in self.gen_owner.items():
            if rel.startswith(d.rstrip('/') + '/'):
                return o
        if rel in self.whole:
            return self.whole[rel]
        if rel in self.lines:
            return 'keyed'
        return None

    def of_pin(self, lock, pin):
        return self.pins.get((lock, pin))
