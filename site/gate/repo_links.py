#!/usr/bin/env python3
"""Every link to a repository path in a release tree, checked against the tree (the reviewer's ruling, 2026-12-07: the
full list, not the first refusal). site/build.py refuses a page's markdown link to a missing file; this also covers
what it does not see, as the old export did:
  md     a relative markdown link in any .md of the tree (READMEs, reports, RESULTS.md, the site's pages)
  html   a relative href/src in an .md or .html file
  blob   https://github.com/verified-libs/verified-libs/blob|tree|raw/main/PATH in any text file (a page's direct link
         to the public main, which is the release tree after the switch)
  data   a path in site/data/*.json under a key a page's script joins to the repository URL (record, records, rec)
A link to a pinned commit (…/tree/<sha>/…) does not depend on the release and is not checked. In site/content, a link
to a site page or a file the site serves (site/build.py SITE_PAGES, SITE_FILES, a page by its name) is the build's.
libs/ is not read (its notes are joined into RESULTS.md, which is).
Usage: repo_links.py TREE   prints the dead links, exit 1 if any
"""
import json, os, re, sys

T = os.path.abspath(sys.argv[1]) if len(sys.argv) == 2 else sys.exit(__doc__)
URL = re.compile(r"https://github\.com/verified-libs/verified-libs/(?:blob|tree|raw)/main/([^\s\"'<>)\]#?]+)")
MD = re.compile(r"\[(?:[^\]]*)\]\(([^)\s]+)\)")
HREF = re.compile(r"""(?:href|src)=["']([^"']+)["']""")
TEXT = (".md", ".html", ".py", ".js", ".json", ".txt", ".conf", ".sh", ".tsv", ".c", ".h", ".cpp", ".rs", ".toml", ".mk")
DATA_KEYS = ("record", "records", "rec")
content = os.path.join(T, "site/content")
PAGES = {os.path.splitext(f)[0] for f in os.listdir(content)} if os.path.isdir(content) else set()
SERVED = {"reports", "findings", "capabilities", "wrap", "index", "404", "compare", "results", "method", "kinds", "mcp-server"}


def exists(p):
    return os.path.exists(os.path.join(T, p))


def site_own(path):
    """A site page or served file named as the site names it (site/build.py and site/check_links.py check those)."""
    if path.startswith("data/") or path.startswith("lib-"):
        return True
    return "/" not in path and os.path.splitext(path)[0] in PAGES | SERVED


links = []
for d, ds, fs in os.walk(T):
    rd = os.path.relpath(d, T)
    if rd.split(os.sep)[0] in ("libs", ".git") or "__pycache__" in rd:
        ds[:] = []
        continue
    for f in fs:
        rel = os.path.normpath(os.path.join(rd, f))
        ext = os.path.splitext(f)[1]
        if ext not in TEXT:
            continue
        try:
            text = open(os.path.join(d, f), encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        for m in URL.finditer(text):
            links.append(("blob", rel, m.group(1).rstrip(".,;:")))
        if ext in (".md", ".html"):
            for kind, rx in (("md", MD), ("html", HREF)):
                for m in rx.finditer(text):
                    t = m.group(1)
                    if re.match(r"^[a-z]+:", t) or t.startswith(("#", "/", "{", "$")) or "${" in t:
                        continue
                    path = t.split("#")[0].split("?")[0]
                    if not path or (rd.startswith("site") and site_own(path)):
                        continue
                    links.append((kind, rel, os.path.normpath(os.path.join(rd, path))))
data = os.path.join(T, "site/data")
for f in sorted(os.listdir(data)) if os.path.isdir(data) else []:
    if f.endswith(".json"):
        def walk(o, k=None):
            if isinstance(o, dict):
                for kk, v in o.items():
                    walk(v, kk)
            elif isinstance(o, list):
                for v in o:
                    walk(v, k)
            elif isinstance(o, str) and k in DATA_KEYS and "/" in o and " " not in o:
                links.append(("data", "site/data/" + f, o.split("#")[0]))
        walk(json.load(open(os.path.join(data, f), encoding="utf-8")))
links = sorted(set(links))
dead = [l for l in links if not exists(l[2])]
for kind, src, p in dead:
    print(f"DEAD {kind}\t{src}\t{p}")
print(f"{len(links)} links to repository paths, {len(dead)} dead")
sys.exit(1 if dead else 0)
