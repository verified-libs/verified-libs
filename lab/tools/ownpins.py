#!/usr/bin/env python3
"""ownpins.py: a configuration's own pins (the reviewer's ruling of 2026-12-14, item 5): the lines of a kind's
libs.lock whose repository is the repository of the unit that declares the configuration (its unit.tsv: unit, kind,
repository, configurations, comparison). A verify script compares these with the record's pins; every other pin of
the tree (another library's, or a dependency of the tools') is reported, not deciding, as protoverify.sh does with the
pins a record names.

own(roots, kind, config, locks): the set of lock names, or None when no unit declares the configuration (a row of the
tools' own: the controls, the reference). roots: directories holding libs/<lib>/<kind>/<unit>/unit.tsv (a release
tree) or <part>/libs/... (check-lib.sh's parts); locks: the lock files (name url commit [paths])."""
import glob, os


def _url(u):
    u = u.strip().rstrip("/")
    return u[:-4] if u.endswith(".git") else u


def own(roots, kind, config, locks):
    repos = set()
    for r in roots:
        for f in glob.glob(os.path.join(r, "libs", "*", "*", "*", "unit.tsv")) + \
                 glob.glob(os.path.join(r, "*", "libs", "*", "*", "*", "unit.tsv")):
            for ln in open(f):
                if ln.startswith("#") or not ln.strip():
                    continue
                w = ln.rstrip("\n").split("\t")
                if len(w) >= 4 and w[1] == kind and config in [c.strip() for c in w[3].replace(";", ",").split(",")]:
                    repos.add(_url(w[2]))
    if not repos:
        return None
    names = set()
    for lk in locks:
        if not os.path.isfile(lk):
            continue
        for ln in open(lk):
            w = ln.split()
            if len(w) >= 3 and not w[0].startswith("#") and _url(w[1]) in repos:
                names.add(w[0])
    return names
