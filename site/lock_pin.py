#!/usr/bin/env python3
"""The commit a page shows for a library: always its pin at this release, the kind's lock (kinds/<kind>/libs.lock; the
reviewer's ruling, 2026-12-17). A record keeps its own measuring commit; the label does not take it. The library's lock
line is the one with its repository's address (the unit's unit.tsv, or the configuration's use.json "repository");
where a repository has more than one line (a tag and a later head), the line whose commit the configuration's own text
names (its use.json "pin") is the one it uses."""
import glob
import json
import os
import re

HEX = re.compile(r"(?<![0-9A-Za-z_])[0-9a-f]{7,40}(?![0-9A-Za-z_])")


def lock(root, kind):
    """[(name, repository, commit)] of kinds/<kind>/libs.lock"""
    out = []
    for line in open(os.path.join(root, "kinds", kind, "libs.lock"), encoding="utf-8"):
        f = line.split()
        if len(f) >= 3 and not line.startswith("#"):
            out.append((f[0], f[1], f[2]))
    return out


def unit_repo(root, kind_dir, config):
    """the repository of the unit (libs/<lib>/<kind_dir>/<unit>/unit.tsv) whose configurations name config, or None"""
    for u in glob.glob(os.path.join(root, "libs", "*", kind_dir, "*", "unit.tsv")):
        for line in open(u, encoding="utf-8"):
            f = line.rstrip("\n").split("\t")
            if len(f) > 3 and not line.startswith("#") and config in f[3].split(";"):
                return f[2]
    return None


def commit(root, kind, repo, text=None):
    """the full commit of repo's lock line in kinds/<kind>/libs.lock; with several lines of repo, the one whose commit
    text names; None if repo has no line"""
    norm = lambda u: u.rstrip("/").removesuffix(".git").lower()   # noqa: E731
    lines = [c for _, r, c in lock(root, kind) if norm(r) == norm(repo or "")]
    if len(lines) > 1 and text:
        named = [c for c in lines if any(c.startswith(t) for t in HEX.findall(text))]
        lines = named or lines
    if len(set(lines)) > 1:
        raise SystemExit(f"kinds/{kind}/libs.lock: {repo} has {len(lines)} lines and the configuration names none of them")
    return lines[0] if lines else None


def label(text, full):
    """text (a hand-written version label) with its first commit replaced by the pin's, as long as the one it shows"""
    if not text or not full:
        return text
    m = HEX.search(text)
    return text if not m else text[:m.start()] + full[:len(m.group(0))] + text[m.end():]


def names(root):
    """{commit: release name} of site/library-versions.tsv"""
    return dict(line.split("\t")[:2] for line in open(os.path.join(root, "site", "library-versions.tsv"), encoding="utf-8")
                if line.strip() and not line.startswith("#"))


def version(root, kind, use):
    """the version a comparison shows under a configuration's name: the release name of the library's pin, or the pin's
    first 8 digits; of a crate that the lock names with its version, that version (the crate is the one the use file's
    own places name). None for a configuration of no library"""
    pins = lock(root, kind)
    crates = {n for n, _, _ in pins}
    named = {m.groups() for m in re.finditer(r"\(([\w-]+) (\d[\w.]*)\)\"", json.dumps(use)) if "-".join(m.groups()) in crates}
    if len(named) > 1:   # it quotes other crates too: its own is the one in its name
        named = {(n, v) for n, v in named if n in re.findall(r"[\w-]+", use.get("full_name") or "")}
    if len(named) > 1:
        raise SystemExit(f"{use['config']}: its places name more than one crate of its name: {sorted(named)}")
    if named:
        return named.pop()[1]
    c = commit(root, kind, use.get("repository") or unit_repo(root, kind, use["config"]), use.get("pin"))
    return (names(root).get(c) or c[:8]) if c else None
