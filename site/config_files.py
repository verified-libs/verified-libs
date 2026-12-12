#!/usr/bin/env python3
"""The configurations' own files, for every kind's comparison data (the reviewer's design, 2026-12-09; for all kinds,
2026-12-12): one row = one configuration = one directory on its library's branch,
libs/<lib>/<kind dir>/<unit>/configs/<slug>/, with use.json (vl-use/1: its declared use, each reading with its quote
and where; the boards it is shown on) and results/*.json (vl-result/1: one file per result). Of one key
"test|board|mode|cores" the newest date counts, and of one date the exact order check before the earlier one. What a
result file's values mean is the kind's (its generator's normal function); nothing here names a library or a test.
"""
import glob
import json
import os
import re
import sys


def key(r):
    return "|".join([r["test"], r.get("board") or "", r.get("mode") or "", str(r.get("cores", 1))])


def newer(a, b):
    """a counts over b for one key: the newer date; of one date, the exact order check over the earlier one"""
    return (a.get("date", ""), a.get("order_check") == "exact") > (b.get("date", ""), b.get("order_check") == "exact")


def as_written(raw, root, path):
    """a result file as a kind's data reads it when its values need no reading of their own: its keys, its values as
    they are, its file and its records"""
    out = {k: raw.get(k) for k in ("test", "board", "mode", "cores", "date", "tools", "records_in_release", "run")}
    out.update(file=os.path.relpath(path, root), source=list(raw.get("source") or []), values=raw.get("values"))
    return out


def configs(root, kind_dir, normal, merge=None):
    """[(directory, use, {key: result})] of every configuration under libs/*/<kind_dir>/*/configs/, its result files
    read by normal(raw, root, path); merge(res, key, result) may join a result into one already kept (True: joined)"""
    return _read(root, os.path.join(root, "libs", "*", kind_dir, "*", "configs", "*", "use.json"), normal, merge)


def ours(root, kind_dir, normal, merge=None):
    """the same of our own rows (references, controls; not a library), kinds/<kind_dir>/ours/configs/<id>/ on the
    tools branch: each is labelled "ours, not a library" wherever it is shown"""
    return _read(root, os.path.join(root, "kinds", kind_dir, "ours", "configs", "*", "use.json"), normal, merge)


def _read(root, pattern, normal, merge):
    out = []
    for u in sorted(glob.glob(pattern)):
        d = os.path.dirname(u)
        use = json.load(open(u, encoding="utf-8"))
        if use.get("schema") != "vl-use/1":
            sys.exit(f"{u}: not a vl-use/1 file")
        if not use.get("boards"):
            sys.exit(f"{u}: no boards: the configuration would show on none")
        res = {}
        for f in sorted(glob.glob(os.path.join(d, "results", "*.json"))):
            raw = json.load(open(f, encoding="utf-8"))
            if raw.get("schema") != "vl-result/1" or raw.get("config") not in (use["config"], os.path.basename(d)):
                sys.exit(f"{f}: not a vl-result/1 file of {use['config']!r}")
            r = normal(raw, root, f)
            k = key(r)
            if merge and k in res and merge(res, k, r):
                continue
            if k not in res or newer(r, res[k]):
                res[k] = r
        out.append((os.path.relpath(d, root), use, res))
    return out


_LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")


def plain(md, base, root):
    """A piece of markdown as one line of text, and its links: a link into the repository as its path there (which
    must exist; base: the directory the markdown's relative links start from), any other as its address."""
    links = []

    def fix(m):
        text, target = " ".join(m.group(1).replace("`", "").split()), m.group(2)
        if re.match(r"^[a-z]+:", target):
            links.append({"text": text, "url": target})
        else:
            path = os.path.normpath(os.path.join(base, target.split("#")[0]))
            if not os.path.exists(os.path.join(root, path)):
                sys.exit(f"link to {target}: {path} is not in the tree")
            links.append({"text": text, "path": path})
        return text
    return " ".join(_LINK.sub(fix, md).split()), links


def note_text(md, root):
    """a note of a use file as one line of text for a comparison page's "more": its links as their text, its code
    marks (backquotes) left out"""
    return plain(md, "site/content", root)[0].replace("`", "")
