#!/usr/bin/env python3
"""site/lastmod.tsv, the day each page's text last changed (the sitemap's lastmod and the comparison pages' Dataset): run
by hand before a release, on the previous release's built site and a trial build of the new one. A page whose text or
data differs, or that is new, gets the day; the others keep theirs; a page that is gone loses its line. What a page says
is compared, not how: its tags, styles and scripts are left out, but a comparison's data is taken in.
Usage: python3 -B site/gate/lastmod.py PREVIOUS_SITE NEW_SITE YYYY-MM-DD [--write]"""
import html
import os
import re
import sys

TABLE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lastmod.tsv")
HEAD = ("# The day each page's text last changed, for the sitemap and the comparison pages' Dataset block. Written by\n"
        "# site/gate/lastmod.py before a release.\n")


def says(path):
    """a page's title, description, text and data, without markup, menu and scripts"""
    s = open(path, encoding="utf-8").read()
    head = re.findall(r"<title>.*?</title>|<meta name=\"description\"[^>]*>", s, re.S)
    data = re.findall(r'<script type="application/json"[^>]*>(.*?)</script>', s, re.S)
    body = re.sub(r"<(script|style|header|footer)\b.*?</\1>", " ", s[s.find("<body"):], flags=re.S)
    return head, " ".join(html.unescape(re.sub(r"<[^>]+>", " ", body)).split()), data


def table():
    if not os.path.exists(TABLE):
        return {}
    return dict(x.rstrip("\n").split("\t") for x in open(TABLE, encoding="utf-8") if x.strip() and not x.startswith("#"))


def new_table(old, prev, new, day):
    out = {}
    for n in sorted(os.listdir(new)):
        if not n.endswith(".html") or n == "404.html" or n.startswith("report-"):
            continue
        p = os.path.join(prev, n)
        same = os.path.exists(p) and says(p) == says(os.path.join(new, n))
        d = old.get(n) if same else day
        if d:
            out[n] = d
    return out


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--write"]
    if len(a) != 3 or not re.fullmatch(r"\d{4}-\d\d-\d\d", a[2]):
        sys.exit(__doc__)
    was = table()
    t = new_table(was, *a)
    for n in sorted(set(was) | set(t)):
        if was.get(n) != t.get(n):
            print(f"{n}: {was.get(n, '–')} -> {t.get(n, '–')}")
    if "--write" in sys.argv:
        open(TABLE, "w", encoding="utf-8").write(HEAD + "".join(f"{n}\t{d}\n" for n, d in t.items()))
