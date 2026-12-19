#!/usr/bin/env python3
"""carry.py REPO TAG BRANCH OUT [--onto DIR]: an owner move's carry for one library, made from the tools themselves (tools-v1.20.0;
before it, the carry was a directory made by hand for each roll).

moves/TAG.carry.tsv (in the tools at TAG; and the lab branch's lab/model/moves/TAG.carry.tsv for the rows that name
a held unit) says what leaves the tools for which library:
    # from <commit>            the tools commit the lines and files are taken from (the last one that still held them)
    BRANCH  UNIT  line  PATH  KEYS     the keyed lines of PATH.tools whose keys are in KEYS (a comma list; a..b is every
                                       key from a to b in the file's order, both included)
    BRANCH  UNIT  file  PATH           the file PATH
UNIT is the unit directory under libs/<lib>/ (e.g. rb/lwrb, common). OUT gets libs/<lib>/UNIT/frag/PATH (the lines,
keys unchanged, in the file's order) and libs/<lib>/UNIT/files/PATH: laid over the library's worktree (roll.sh) or
over its part (release.sh TREE_ONLY), they give the joined tree exactly the lines and files the tools gave up.
--onto DIR (the library's worktree or part): a frag it already has at the same PATH is merged with the carried
lines (sorted by key as text, as join.py orders them), so laying OUT over DIR keeps the library's own lines.
Environment: VL_CARRY_REF, the tools commit to read the spec from before TAG exists (release.sh TREE_ONLY).
Exit 0 written (or nothing to carry for BRANCH: nothing written, said so), 1 a key or file missing, 2 usage."""
import os
import subprocess
import sys


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout


def keyed_lines(text):
    out = []
    for line in text.split("\n"):
        if not line:
            continue
        k, _, _ = line.partition("\t")
        out.append((k, line))
    return out


def select(lines, spec, where):
    keys = [k for k, _ in lines]
    want = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        a, sep, b = part.partition("..")
        if sep:
            if a not in keys or b not in keys:
                sys.exit(f"carry: {where}: range {part}: key not in the file")
            i, j = keys.index(a), keys.index(b)
            want.update(keys[i:j + 1])
        else:
            if part not in keys:
                sys.exit(f"carry: {where}: key {part} not in the file")
            want.add(part)
    return [line for k, line in lines if k in want]


def main():
    args = sys.argv[1:]
    onto = None
    if len(args) == 6 and args[4] == "--onto":
        onto = args[5]; args = args[:4]
    if len(args) != 4:
        sys.stderr.write(__doc__); sys.exit(2)
    repo, tag, branch, out = args
    ref = os.environ.get("VL_CARRY_REF") or tag   # before TAG exists (a trial tree): the tools commit to read
    spec = git(repo, "show", f"{ref}:lab/tools/model/moves/{tag}.carry.tsv")
    # the rows that name a unit the held register lists live on lab (lab/model/moves/TAG.carry.tsv, rows only; the
    # reviewer, 2026-12-16: a tools file never names such a unit); the tools spec gives "# from"
    held = subprocess.run(["git", "-C", repo, "show", f"refs/heads/lab:lab/model/moves/{tag}.carry.tsv"],
                          capture_output=True, text=True)
    if held.returncode == 0:
        spec += "\n" + "\n".join(l for l in held.stdout.split("\n") if not l.startswith("# from "))
    src, rows = None, []
    for line in spec.split("\n"):
        if line.startswith("# from "):
            src = line.split()[2]
        elif line and not line.startswith("#"):
            rows.append(line.split("\t"))
    if not src:
        sys.exit("carry: the spec names no '# from <commit>'")
    mine = [r for i, r in enumerate(rows) if r[0] == branch and r not in rows[:i]]   # a row on both (a tag before the move) once
    if not mine:
        print(f"carry: {tag} moves nothing to {branch}"); return
    lib = branch.split("/", 1)[1]
    n = 0
    lines_by = {}                      # (unit, path) -> keys, all rows of one file selected at once (the file's order)
    for r in mine:
        unit, kind, path = r[1], r[2], r[3]
        if kind == "line":
            lines_by.setdefault((unit, path), []).append(r[4])
        elif kind == "file":
            data = subprocess.run(["git", "-C", repo, "show", f"{src}:{path}"], capture_output=True, check=True).stdout
            mode = git(repo, "ls-tree", src, "--", path).split()[0]
            dst = os.path.join(out, "libs", lib, unit, "files", path)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as fh:
                fh.write(data)
            if mode == "100755":
                os.chmod(dst, 0o755)
            n += 1
        else:
            sys.exit(f"carry: unknown kind {kind}")
    for (unit, path), specs in lines_by.items():
        lines = keyed_lines(git(repo, "show", f"{src}:{path}.tools"))
        sel = select(lines, ",".join(specs), f"{path}.tools at {src[:12]}")
        dst = os.path.join(out, "libs", lib, unit, "frag", path)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst):
            sys.exit(f"carry: {dst} exists (OUT must be new)")
        if onto:
            have = os.path.join(onto, "libs", lib, unit, "frag", path)
            if os.path.exists(have):
                old = [line for _, line in keyed_lines(open(have).read())]
                dup = set(old) & set(sel)
                ks = [line.partition("\t")[0] for line in old + [x for x in sel if x not in dup]]
                if len(ks) != len(set(ks)):
                    sys.exit(f"carry: {have}: a carried key is there already with other bytes")
                sel = sorted(old + [x for x in sel if x not in dup], key=lambda x: x.partition("\t")[0].encode())
        with open(dst, "w") as fh:
            fh.write("".join(x + "\n" for x in sel))
        n += len(sel)
    print(f"carry: {tag} -> {branch}: {n} lines and files, from {src[:12]}")


main()
