#!/usr/bin/env python3
"""page_text.py PAGE: an HTML page as its visible text, one block per line (tables as | cells), scripts and styles
left out; for comparing two builds of a page by what a reader sees (site/gate/visible.py)."""
import html.parser, re, sys
class P(html.parser.HTMLParser):
    def __init__(s): super().__init__(); s.out=[]; s.skip=0; s.cur=[]
    def handle_starttag(s,t,a):
        if t in ("script","style"): s.skip+=1
        if t in ("tr","p","li","h1","h2","h3","h4","div","br","summary","td","th","dt","dd"): s.flush()
        if t in ("td","th"): s.cur.append("| ")
    def handle_endtag(s,t):
        if t in ("script","style"): s.skip-=1
        if t in ("tr","p","li","h1","h2","h3","h4","div","summary","dt","dd"): s.flush()
    def handle_data(s,d):
        if not s.skip: s.cur.append(d)
    def flush(s):
        x=re.sub(r"\s+"," ","".join(s.cur)).strip()
        if x and x!="|": s.out.append(x)
        s.cur=[]


def text(path):
    p = P()
    p.feed(open(path, encoding="utf-8").read())
    p.flush()
    return p.out


if __name__ == "__main__":
    print("\n".join(text(sys.argv[1])))
