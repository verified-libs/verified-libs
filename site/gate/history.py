#!/usr/bin/env python3
"""What pushing the pushable branches publishes beyond the release tree: their history (the old chain published one
commit of the exported tree and no history, lab/tools/publish.sh; the model pushes the branches, so every commit of
them becomes public). Gate 2's checks 2c and 2f, run at each release over every commit that is not public yet:
  - no commit of the private history before the model (--private, default bbfebf3) and no held branch's tip is in a
    pushable branch's history (2c);
  - every line of a file of such a commit, and every path, with a held name, an embargoed word or a session name, is
    a line (a path) of the public base (--base, default d88de5b: what is public already) at the same path; no embargo
    marker either outside them (2f); the files are read once per blob and path;
  - no commit message has a held name, an embargoed word, a session name or an embargo marker, nor names a commit of
    the private history (2d), but the model's base (--model-base, default bbfebf3: the one named exception, the
    reviewer's ruling, 2026-12-07; LAYOUT.md names it, as the public history names the commit it was exported from).
The patterns are 2f's (lab/site-split/scan_public.py: units/status.tsv's held configurations, held names and
embargoed words, site/embargo.txt) with site/held-names.txt, and site/session-names.txt as whole words; all read from
LAB. A hit names the commit, the path and the pattern's list and number, never the pattern.
Usage: history.py REPO LAB HELD_BRANCHES [--public REV ...] [--private REV ...] [--base REV] [--tip REV ...] [--model-base REV] [--no-branches]
  REPO: the repository; LAB: the lab's checkout (lab/model/pushable.txt names the pushable branches); HELD_BRANCHES:
  the file of held branch names (as the parents step); --public: what is public already (default d88de5b; at a later
  release add the previous release); --tip: more commits to check with the branches (the release commit); --no-branches: the --tip commits only (what a
  publication pushes: site/gate/publish.sh).
exit 1 on a hit, 2 on a missing list
"""
import os, re, subprocess, sys


def git(repo, *args, inp=None):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, input=inp)
    if r.returncode:
        sys.exit(f"history: git {' '.join(args[:3])}: {r.stderr.decode(errors='replace').strip()}")
    return r.stdout


def lines(path):
    if not os.path.isfile(path):
        print(f"history: {path} is missing")
        sys.exit(2)
    return [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")]


WAS_SHOWN = "held, was shown"   # units/status.tsv: held after it was shown in a release (update.sh hold; the reviewer, 2026-12-16)


def patterns(lab):
    pats = []   # (list, number, compiled)
    held = set()
    for l in lines(os.path.join(lab, "units/status.tsv")):
        f = l.split("\t")
        if len(f) < 9 or f[4] in ("shown", "off comparison"):
            continue
        if f[1] == "ring buffers" and f[4] != WAS_SHOWN:   # a unit shown in a release before: its names stay public
            held |= {re.escape(c.strip()) for c in f[3].split(";") if c.strip() not in ("", "-")}
        held |= {w.strip() for w in f[7].split(";") if w.strip() not in ("", "-")}
        held |= {re.escape(w.strip()) for w in f[8].split(";") if w.strip() not in ("", "-")}
    held |= {re.escape(w.strip()) for w in lines(os.path.join(lab, "site/embargo.txt"))}
    pats += [("held/embargo", i, re.compile(p.encode(), re.I)) for i, p in enumerate(sorted(held), 1)]
    pats += [("site/held-names.txt", i, re.compile(p.lower().encode(), re.I))
             for i, p in enumerate(lines(os.path.join(lab, "site/held-names.txt")), 1)]
    pats += [("site/session-names.txt", i, re.compile(rb"(?<![A-Za-z0-9_])" + re.escape(w.strip().encode())
                                                       + rb"(?![A-Za-z0-9_])", re.I))
             for i, w in enumerate(lines(os.path.join(lab, "site/session-names.txt")), 1)]
    if not any(p[0] == "site/session-names.txt" for p in pats) or not any(p[0] == "held/embargo" for p in pats):
        print("history: a list is empty")
        sys.exit(2)
    return pats


MARK = re.compile(rb"<!" + rb"-- (embargo|/embargo|public-only)|embargo-line -" + rb"->")   # split: no marker in this file


def main():
    a = sys.argv[1:]
    if len(a) < 3:
        sys.exit(__doc__)
    repo, lab, heldf = a[:3]
    opts = {"--public": [], "--private": [], "--base": [], "--tip": [], "--model-base": []}
    rest = a[3:]
    no_branches = "--no-branches" in rest
    rest = [x for x in rest if x != "--no-branches"]
    while rest:
        k = rest.pop(0)
        if k not in opts or not rest:
            sys.exit(__doc__)
        opts[k].append(rest.pop(0))
    public = opts["--public"] or ["d88de5b"]
    private = opts["--private"] or ["bbfebf3"]
    base = (opts["--base"] or ["d88de5b"])[-1]
    pushable = [b for b in lines(os.path.join(lab, "lab/model/pushable.txt"))]
    tips = ([] if no_branches else [f"refs/heads/{b}" for b in pushable
            if subprocess.run(["git", "-C", repo, "rev-parse", "-q", "--verify", f"refs/heads/{b}"],
                              capture_output=True).returncode == 0]) + opts["--tip"]
    if not tips:
        sys.exit("history: nothing to check (--no-branches and no --tip)")
    held = [b for b in lines(heldf)]
    pats = patterns(lab)
    bad = []
    # 2c: no private commit, no held tip in any pushable branch's history
    new = git(repo, "rev-list", *tips, "--not", *public).decode().split()
    priv = set(git(repo, "rev-list", *private, "--not", *public).decode().split())
    for c in new:
        if c in priv:
            bad.append(f"{c[:12]}: a commit of the private history before the model, in a pushable branch")
    for h in held:
        if subprocess.run(["git", "-C", repo, "rev-parse", "-q", "--verify", h], capture_output=True).returncode:
            continue
        for t in tips:
            if subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", h, t]).returncode == 0:
                bad.append(f"held branch {h} is in the history of {t}")
    # 2f: the files of the new commits, once per (path, blob)
    # read line by line: with -m the log of the merges runs to gigabytes, too much to hold whole in the gate's memory cap
    args = ("log", "--raw", "--no-abbrev", "--no-renames", "-m", "--root", "--format=%x01%H", *tips, "--not", *public)
    p = subprocess.Popen(["git", "-C", repo, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    pairs, first = {}, {}
    commit = None
    for b in p.stdout:
        l = b[:-1].decode(errors="replace") if b.endswith(b"\n") else b.decode(errors="replace")
        if l.startswith("\x01"):
            commit = l[1:]
        elif l.startswith(":"):
            meta, path = l.split("\t", 1)
            f = meta.split()
            if f[4][0] in "AM" and f[1] != "160000":
                pairs.setdefault((path, f[3]), commit)
    err = p.stderr.read()
    if p.wait():
        sys.exit(f"history: git {' '.join(args[:3])}: {err.decode(errors='replace').strip()}")
    base_paths = set(git(repo, "ls-tree", "-r", "--name-only", "-z", base).decode().split("\0"))
    base_lines = {}

    def known(path):
        if path not in base_lines:
            base_lines[path] = set(git(repo, "show", f"{base}:{path}").split(b"\n")) if path in base_paths else set()
        return base_lines[path]

    blobs = sorted({b for _, b in pairs})
    out = git(repo, "cat-file", "--batch", inp="".join(b + "\n" for b in blobs).encode())
    data, i = {}, 0
    while i < len(out):
        j = out.index(b"\n", i)
        sha, _, size = out[i:j].split()
        data[sha.decode()] = out[j + 1:j + 1 + int(size)]
        i = j + 1 + int(size) + 1
    nfiles = 0
    for (path, blob), c in sorted(pairs.items()):
        nfiles += 1
        pb = path.lower().encode()
        if path not in base_paths:
            for lst, n, r in pats:
                if r.search(pb):
                    bad.append(f"{c[:12]}: {path} (its path): {lst} #{n}")
        body = data[blob]
        if b"\0" in body[:8000]:
            continue
        for ln in body.split(b"\n"):
            hit = [(lst, n) for lst, n, r in pats if r.search(ln)] + ([("marker", 0)] if MARK.search(ln) else [])
            if hit and ln not in known(path):
                bad += [f"{c[:12]}: {path}: a line not in {base}: {lst} #{n}" for lst, n in hit]
    # 2d: the messages
    msgs = git(repo, "log", "--format=%x01%H%x02%B", *tips, "--not", *public).decode(errors="replace")
    model_base = git(repo, "rev-parse", (opts["--model-base"] or ["bbfebf3"])[-1] + "^{commit}").decode().strip()
    privshort = {p[:7] for p in priv}
    for part in msgs.split("\x01")[1:]:
        c, _, body = part.partition("\x02")
        b = body.encode()
        for lst, n, r in pats:
            if r.search(b):
                bad.append(f"{c[:12]}: its message: {lst} #{n}")
        if MARK.search(b):
            bad.append(f"{c[:12]}: its message: an embargo marker")
        for h in set(re.findall(r"\b[0-9a-f]{7,40}\b", body)):
            if h[:7] in privshort and any(p.startswith(h) for p in priv) and not model_base.startswith(h):
                bad.append(f"{c[:12]}: its message names a private commit ({h[:7]})")
    for b in bad:
        print("FAIL " + b)
    print(f"{len(new)} commits not public yet on {len(tips)} branch tips; {nfiles} (path, file) pairs read; "
          f"{len(pats)} patterns; {len(bad)} problem(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
