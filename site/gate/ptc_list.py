#!/usr/bin/env python3
"""ptc_list.py REPO PREV_TREE REL_TREE LAB N OUT_SITE OUT_LAB: the public-tree list of release-N against release-(N-1)
(site/gate/public_tree.py reads it), with every reason made from the trees' RELEASE files and the commits, no hand text:
  - RELEASE: what went in, from the two RELEASE files;
  - this list itself (site/gate/public-tree-changes.tsv): "this list, for release-N against release-(N-1)";
  - a ledger (a unit's ledger.tsv, records/ledger/libs/...): "the roll's lines added", only when every earlier line is
    kept (else the script stops);
  - any other path: the part of the release it comes from (tools, site, a library, an archive: the part whose commit
    holds the path with these bytes, at the path or under files/), and the newest subject of that part's commits that
    touch it between the two releases' commits (with how many more there are); a path that no part holds with these
    bytes but the site does at the path is "written again by the generators from the records (site/gate/regenerate.sh)";
  - a dropped path: the part that held it and the newest subject of its commits that touch it.
  - a path whose lines, or whose ledger, a library gave in the previous release and gives no more, the library still in
    the release (a unit taken out of its branch): the library and the newest subject of its commits that touch them.
A path no rule explains stops the script (exit 1), naming it. The rows about the paths of a unit that the held findings
register names (LAB/lab/held/findings-register.tsv, its unit column) go to OUT_LAB (lab/held/public-tree-changes.tsv),
the rest to OUT_SITE. Both files are written whole, with their heads."""
import os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import public_tree as pt   # noqa: E402

SELF = "site/gate/public-tree-changes.tsv"


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout


def release(tree):
    r = {"tools": None, "site": None, "libs": {}, "archives": {}}
    for line in open(os.path.join(tree, "RELEASE"), encoding="utf-8"):
        f = line.split()
        if f and f[0] == "tools":
            r["tools"] = (f[1], f[2])
        elif f and f[0] == "site":
            r["site"] = f[1]
        elif f and f[0] == "lib":
            r["libs"][f[1]] = (f[2], f[3])
        elif f and f[0] == "archive":
            r["archives"][f[1]] = f[2]
    return r


def blob(repo, commit, path):
    out = git(repo, "rev-parse", "-q", "--verify", f"{commit}:{path}").strip()
    return out or None


def hashobj(path):
    return subprocess.run(["git", "hash-object", path], capture_output=True, text=True).stdout.strip()


def subject(repo, old, new, path):
    rng = f"{old}..{new}" if old and old != new else new
    subs = [s for s in git(repo, "log", "--format=%s", rng, "--", path).splitlines() if s.strip()]
    if not subs:
        return None
    s = re.sub(r"\s+", " ", subs[0]).strip()
    if len(s) > 300:
        s = s[:300].rsplit(" ", 1)[0] + " ..."
    return s + (f" (and {len(subs) - 1} more commit{'s' if len(subs) > 2 else ''})" if len(subs) > 1 else "")


def parts(rel):
    """(label, commit): the parts of a release, the libraries first"""
    out = [(f"lib {l}", c) for l, (c, _) in sorted(rel["libs"].items())]
    out += [("tools " + rel["tools"][0], rel["tools"][1]), ("site", rel["site"])]
    out += [(f"archive {a}", c) for a, c in sorted(rel["archives"].items())]
    return out


SRC = re.compile(r"libs/[^/]+/(?:[^/]+/[^/]+|common)/(files|frag)/(.+)$")
_maps = {}


def sources(repo, lbl, commit):
    """tree path -> [(the part's own path, how)], what each part puts into the tree (release.sh, join.py): a library
    its libs/<lib>/ paths, its files/<p> (whole) and frag/<p> (its keyed lines, joined into p) and nothing of the
    tools merged into its branch; the tools every path and <p>.tools (the tools' lines of a joined p); the site every
    path; an archive the paths its ARCHIVE-OWNS names"""
    if (lbl, commit) not in _maps:
        m = {}
        names = git(repo, "ls-tree", "-r", "--name-only", commit).splitlines()
        if lbl.startswith("lib "):
            own = "libs/" + lbl[4:] + "/"
            for f in names:
                if not f.startswith(own):
                    continue
                m.setdefault(f, []).append((f, "whole"))
                x = SRC.match(f)
                if x:
                    m.setdefault(x.group(2), []).append((f, "its own file" if x.group(1) == "files" else "its lines in the joined file"))
        elif lbl.startswith("archive "):
            owns = [l.strip() for l in git(repo, "show", f"{commit}:ARCHIVE-OWNS").splitlines() if l.strip() and not l.startswith("#")]
            for f in names:
                if any(f == o or f.startswith(o.rstrip("/") + "/") for o in owns):
                    m.setdefault(f, []).append((f, "whole"))
        else:
            for f in names:
                m.setdefault(f, []).append((f, "whole"))
                if f.endswith(".tools"):
                    m.setdefault(f[:-6], []).append((f, "the tools' lines in the joined file"))
        _maps[(lbl, commit)] = m
    return _maps[(lbl, commit)]


def why_from(repo, rel_parts, old_of, p, old_side=False):
    """the newest subject of the commits of the parts that hold p (a library first), between the two releases"""
    for lbl, c in rel_parts:
        for src, how in sources(repo, lbl, c).get(p, []):
            o, n = (c, old_of.get(key(lbl))) if old_side else (old_of.get(key(lbl)), c)
            s = subject(repo, o, n, src) if n and o and o != n else None
            if s:
                return f"{lbl}{'' if how == 'whole' else ' (' + how + ')'}: {s}"
    return None


def key(lbl):
    """a part's name without its version: tools, site, lib <name>, archive <name>"""
    return lbl.split(" ")[0] if lbl.startswith(("tools", "site")) else lbl


def main(repo, prev, rel, lab, n, out_site, out_lab):
    n = int(n)
    ra, rb = release(prev), release(rel)
    old_of = {key(lbl): c for lbl, c in parts(ra)}
    reg = [l.rstrip("\n").split("\t") for l in open(os.path.join(lab, "lab/held/findings-register.tsv"), encoding="utf-8")
           if l.strip() and not l.startswith("#")]
    units = sorted({r[2] for r in reg[1:] if len(r) > 2 and r[2] not in ("", "-")})

    def held_path(p):
        return any(f"/{u}/" in "/" + p or p.endswith((f"/{u}.tsv", f"/{u}.json")) for u in units)

    a, b = pt.files(prev), pt.files(rel)
    rows, bad = [], []
    for p in sorted(a):
        kind = "dropped" if p not in b else ("changed" if pt.digest(a[p]) != pt.digest(b[p]) else None)
        if not kind or p == SELF:
            continue
        why = None
        if p == "RELEASE":
            moved = [f"{l} at {t}" for l, (c, t) in sorted(rb["libs"].items()) if ra["libs"].get(l, (None,))[0] != c]
            gone = [l for l in sorted(ra["libs"]) if l not in rb["libs"]]
            why = (f"what went in: tools {rb['tools'][0]}, the site {rb['site'][:12]}, "
                   + (f"libraries at a new commit: {', '.join(moved)}" if moved else "no library at a new commit")
                   + (f"; libraries gone: {', '.join(gone)}" if gone else "") + "; the others as in release-" + str(n - 1))
        elif re.match(r"(libs/[^/]+/[^/]+/[^/]+/ledger\.tsv|records/ledger/libs/.+\.tsv)$", p) and kind == "changed":
            old = set(open(a[p], encoding="utf-8").read().splitlines())
            new = set(open(b[p], encoding="utf-8").read().splitlines())
            if old <= new:
                lib = p.split("/")[1] if p.startswith("libs/") else p.split("/")[3]
                why = f"lib {lib}: the roll's lines added (every earlier line kept)"
            else:
                bad.append(f"{kind}\t{p}\ta ledger line lost")
                continue
        elif kind == "changed":
            why = why_from(repo, parts(rb), old_of, p)
            sb = blob(repo, rb["site"], p)
            if sb and sb != hashobj(b[p]):
                why = (why + "; " if why else "") + "written again by the generators from the records (site/gate/regenerate.sh)"
        else:   # dropped: the part that held it, its commits up to the new release's commit of that part
            new_of = {key(lbl): c for lbl, c in parts(rb)}
            why = why_from(repo, parts(ra), new_of, p, old_side=True)
            if not why and any(p in sources(repo, l2, c) for l2, c in parts(ra)):
                lbl = next(l2 for l2, c in parts(ra) if p in sources(repo, l2, c))
                if key(lbl) not in new_of:
                    why = f"{lbl}: the part is no longer in the release"
        if not why:   # a unit that left a library which stays: its lines in a shared file, and its ledger, went by that commit
            m = re.match(r"records/ledger/libs/([^/]+/[^/]+/[^/]+)\.tsv$", p)
            why = why_from(repo, [x for x in parts(ra) if x[0].startswith("lib ")], {key(l2): c for l2, c in parts(rb)},
                           f"libs/{m.group(1)}/ledger.tsv" if m else p, old_side=True)
        if not why:   # a library not in this release: its files, and its lines in a shared file, left with it
            gone = [(l2, c) for l2, c in parts(ra) if l2.startswith("lib ") and key(l2) not in {key(x) for x, _ in parts(rb)}]
            for l2, c in gone:
                if p in sources(repo, l2, c) or p.startswith(f"records/ledger/libs/{l2[4:]}/"):
                    why = f"{l2}: not in this release: the library's files and its lines in shared files"
                    break
        if not why and kind == "changed":   # a library in this release that was not in the previous one: its lines
            came = [(l2, c) for l2, c in parts(rb) if l2.startswith("lib ") and key(l2) not in old_of]
            for l2, c in came:
                if p in sources(repo, l2, c):
                    why = f"{l2}: in this release: the library's files and its lines in shared files"
                    break
        if not why:
            bad.append(f"{kind}\t{p}")
            continue
        rows.append((p, kind, why.replace("\t", " ")))
    if bad:
        print("ptc_list: no reason for:\n" + "\n".join(bad))
        return 1
    site = [r for r in rows if not held_path(r[0])] + [(SELF, "changed", f"this list, for release-{n} against release-{n - 1}")]
    held = [r for r in rows if held_path(r[0])]
    with open(out_site, "w", encoding="utf-8") as f:
        f.write("# The release tree against the previous public tree (site/gate/public_tree.py): every path of it that the release\n"
                f"# drops or changes, and why. Previous tree: release-{n - 1}. Made by site/gate/ptc_list.py from the trees'\n"
                "# RELEASE files and the commits; the rows about held libraries' paths are on lab. New paths are not listed.\n"
                "# path\tdropped|changed\treason\n")
        f.write("".join(f"{p}\t{k}\t{w}\n" for p, k, w in sorted(site)))
    with open(out_lab, "w", encoding="utf-8") as f:
        f.write("# The rows of the public-tree list about held libraries' paths (lab only; the rest: site/gate/public-tree-changes.tsv)\n"
                f"# Made against release-{n - 1} by site/gate/ptc_list.py: the paths of a unit a held finding names\n"
                "# (lab/held/findings-register.tsv); earlier rows are in this file's history. path<TAB>dropped|changed<TAB>reason\n")
        f.write("".join(f"{p}\t{k}\t{w}\n" for p, k, w in sorted(held)))
    print(f"ptc_list: {len(site)} rows on the site list, {len(held)} on lab's")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 8:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
