#!/usr/bin/env python3
"""A test of the kind tabs and the menu that follows the kind (site/build.py KINDS, kind_tabs, overview,
OVERVIEW_SCRIPT, page):
  - KINDS, the one list, names every kind once with its key in the overview's address and its own comparison,
    results and method page;
  - the whole site is built; on each of the comparison pages and each of the method pages, once and before the
    page's heading: the tabs "Kind of library", the kinds in the order of KINDS, the other kinds as links to their
    pages of the same set and the page's own kind as text marked as the current page; no script; no page has the
    old row of kind links or the old select, and no content file but the comparison pages' has the marker;
  - the results pages of the kinds have no tabs; on each the paragraph after the heading links to the overview
    of all kinds (kinds.html) and to no other results page;
  - the overview (kinds.html): the same tabs before its heading, each kind by its key in the order of KINDS and
    "All kinds" last, the current one as served (every block shows without script); each kind's tab a link to its
    block's heading; each kind's block (its heading and its list) in a section of its own, in the order of KINDS,
    with the links to that kind's results, method and comparison pages; the page's opening and closing paragraphs
    outside every block, so they always show; every address the script writes names an anchor at the tabs;
  - the menu follows the kind: on a kind's comparison, results and method pages "Results" goes to the overview
    with that kind chosen (kinds.html#key), "Compare" and "Method" to that kind's pages; on every other page the
    menu is the site's (NAV); the entry marked as the current one is the same as before; the phone's "More" holds
    the same pages as the bar's entries it hides; no page or file stores anything in the browser (localStorage,
    sessionStorage, cookies, IndexedDB);
  - the overview's script, run under gjs with a stand-in for the page (skipped if gjs is not installed): with no
    kind in the address (or one it does not know) only the first kind's block shows; with a kind in the address
    only that kind's block, with "all" every block; the current tab is the shown kind's; the menu's "Compare" and
    "Method" go to the shown kind's pages, with every block to the site's; choosing a tab puts it in the address (a
    new entry in the history, the link itself not followed) and shows what it names; the back button (popstate),
    an address followed (hashchange) and coming back to the page (pageshow) show what the address names.
Usage: python3 -I site/test_kind_chooser.py [DIR]      exit 0: as expected
  DIR: check the pages of a site built there, instead of building one
"""
import html.parser
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build   # noqa: E402

fails = []


def check(cond, what):
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        fails.append(what)


class Page(html.parser.HTMLParser):
    """the tabs on one page, the menu, the kinds' blocks, and the paragraphs"""

    def __init__(self):
        super().__init__()
        self.n_tabs = self.n_select = 0
        self.tabs_label = None
        self.items = []          # the tabs: [text, href or None, current, data-kind]
        self.menu = []           # the bar's entries: [text, href, marked as current, hidden on a phone]
        self.more = []           # the phone's "More": [text, href]
        self.blocks = []         # [key, [hrefs inside], [ids inside]]
        self.anchors = []        # the ids of spans inside the tabs
        self.ids = set()
        self.first_p = None      # the hrefs of the first paragraph after the h1, None until it starts
        self.outside = []        # the text of each paragraph outside every block
        self.seen_h1 = self.h1_before_tabs = False
        self.in_tabs = self.in_links = self.in_more = self.in_first_p = self.in_block = self.in_p = False
        self.cur = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        if a.get("id"):
            self.ids.add(a["id"])
            if self.in_block:
                self.blocks[-1][2].append(a["id"])
            if self.in_tabs and tag == "span":
                self.anchors.append(a["id"])
        if tag == "h1":
            self.seen_h1 = True
        if tag == "select":
            self.n_select += 1
        if tag == "div" and "links" in cls:
            self.in_links = True
        elif tag == "details" and "menu" in cls:
            self.in_more = True
        elif tag == "a" and self.in_links:
            self.menu.append(["", a.get("href"), "on" in cls and a.get("aria-current") == "page", "x" in cls])
            self.cur = self.menu[-1]
        elif tag == "a" and self.in_more:
            self.more.append(["", a.get("href")])
            self.cur = self.more[-1]
        if tag == "section" and a.get("class") == "kindblock":
            self.blocks.append([a.get("data-kind"), [], []])
            self.in_block = True
        elif tag == "a" and self.in_block:
            self.blocks[-1][1].append(a.get("href"))
        if tag == "p":
            self.in_p = True
            if not self.in_block and not self.in_tabs:
                self.outside.append("")
            if self.seen_h1 and self.first_p is None:
                self.first_p, self.in_first_p = [], True
        if tag == "a" and self.in_first_p:
            self.first_p.append(a.get("href"))
        if tag == "nav" and "kindtabs" in cls:
            self.n_tabs += 1
            self.in_tabs, self.tabs_label = True, a.get("aria-label")
            self.h1_before_tabs = self.seen_h1
        elif tag == "a" and self.in_tabs:
            self.items.append(["", a.get("href"), a.get("aria-current") == "page", a.get("data-kind")])
            self.cur = self.items[-1]
        elif tag == "strong" and self.in_tabs:
            self.items.append(["", None, a.get("aria-current") == "page", None])
            self.cur = self.items[-1]

    def handle_endtag(self, tag):
        if tag == "p":
            self.in_first_p = self.in_p = False
        if tag == "nav":
            self.in_tabs = False
        if tag == "div":
            self.in_links = False
        if tag == "details":
            self.in_more = False
        if tag == "section":
            self.in_block = False
        if tag in ("a", "strong"):
            self.cur = None

    def handle_data(self, data):
        if self.cur is not None:
            self.cur[0] += data
        if self.in_p and not self.in_block and not self.in_tabs and self.outside:
            self.outside[-1] += data


T = None   # the built site's directory


def parse(t, f):
    x = Page()
    x.feed(open(os.path.join(t, f)).read())
    x.close()
    return x


def tabs_check(f, x):
    check(x.n_tabs == 1 and 'id="kind-select"' not in open(os.path.join(T, f)).read(),
          f"{f}: one row of kind tabs, no kind select")
    check(not x.h1_before_tabs, f"{f}: the tabs come before the page's heading")
    check(x.tabs_label == "Kind of library", f"{f}: the tabs are named Kind of library")


def set_check(t, built, kinds):
    for own, _ in kinds:
        x = parse(t, own)
        tabs_check(own, x)
        want = [[s, None if u == own else u, u == own, None] for u, s in kinds]
        check(x.items == want, f"{own}: the other kinds as links to their pages, its own as the current page")
        check(all(u in built for u, _ in kinds), f"{own}: every page named exists")
        text = open(os.path.join(t, own)).read()
        check("kind-select" not in text and "kindch" not in text, f"{own}: no kind select")


def overview_check(t):
    f = "kinds.html"
    x = parse(t, f)
    text = open(os.path.join(t, f)).read()
    tabs_check(f, x)
    keys = [k for _, k, *_ in build.KINDS]
    check([(i[3], i[0]) for i in x.items] == [(k, n) for n, k, *_ in build.KINDS] + [("all", "All kinds")],
          f"{f}: the tabs are each kind by its key, in order, and All kinds last")
    check([i[3] for i in x.items if i[2]] == ["all"], f"{f}: as served (every block shows) All kinds is the current tab")
    check(all(h and h.startswith("#") for _, h, _, _ in x.items), f"{f}: every tab a link into the page")
    check([k for k, _, _ in x.blocks] == keys, f"{f}: one block per kind, in order ({[k for k, _, _ in x.blocks]})")
    for (n, k, c, r, m), (_, hrefs, ids), (_, h, _, _) in zip(build.KINDS, x.blocks, x.items):
        check({c, r, m} <= set(hrefs), f"{f}: the block of {n} links to its comparison, results and method pages")
        check(h[1:] in ids, f"{f}: the tab of {n} goes to the heading in its block ({h})")
    check(bool(x.outside) and "kinds of library" in x.outside[0] and "not compared" in x.outside[0],
          f"{f}: the opening lines are outside every block")
    check(any("site is not built" in p for p in x.outside), f"{f}: the closing paragraph is outside every block")
    check(text.count(build.OVERVIEW_SCRIPT) == 1, f"{f}: its script, once")
    check(x.anchors == keys + ["all"] and not any(k in i for _, _, i in x.blocks for k in keys),
          f"{f}: every address the script writes names an anchor at the tabs, none inside a block")


def results_check(t):
    for _, _, _, r, _ in build.KINDS:
        x = parse(t, r)
        check(x.n_tabs == 0 and x.n_select == 0, f"{r}: no kind tabs")
        others = [o for _, _, _, o, _ in build.KINDS if o != r]
        check(x.first_p is not None and "kinds.html" in x.first_p and not set(x.first_p) & set(others),
              f"{r}: the paragraph after the heading links to all kinds and to no other results page ({x.first_p})")


# the entry marked as current on a page, as before the menu followed the kind; the ring buffers' capability matrix
# and its library pages (site/capability_pages.py) are part of the comparison, the wrap check's page of the results
ON = {"Results": lambda f: f == "kinds.html" or f.startswith("results") or f == "wrap.html",
      "Compare": lambda f: f.startswith("compare") or f == "capabilities.html" or f.startswith("lib-"),
      "Method": lambda f: f.startswith("method"), "Reproduce": lambda f: f == "reproduce.html",
      "Repeated by others": lambda f: f == "repeats.html", "Findings": lambda f: f.startswith("finding"),
      "Reports": lambda f: f.startswith("report")}


def menu_check(t, built):
    site = [(text, s + ".html") for s, text in build.NAV[1:]]
    kind_of = {p: k for k in build.KINDS for p in k[2:]}
    for f in sorted(f for f in built if f.endswith(".html") and f != "404.html"):
        x = parse(t, f)
        k = kind_of.get(f)
        want = dict(site)
        if k:
            want.update({"Results": "kinds.html#" + k[1], "Compare": k[2], "Method": k[4]})
        got = {text: href for text, href, _, _ in x.menu}
        check([text for text, _, _, _ in x.menu] == [text for text, _ in site] and got == want,
              f"{f}: the menu {'follows ' + k[0] if k else 'is the site menu'}" + ("" if got == want else f" ({got})"))
        on = [text for text, _, o, _ in x.menu if o]
        exp = [n for n, is_on in ON.items() if is_on(f)]
        check(on == exp, f"{f}: the menu marks {exp} as the current entry ({on})")
        check([[text, href] for text, href, _, hid in x.menu if hid] == x.more and x.more,
              f"{f}: the phone's More holds the entries the bar hides on a phone, with the same addresses")
    files = sorted(os.path.relpath(os.path.join(d, n), t) for d, _, ns in os.walk(t) for n in ns)
    stored = [f for f in files if re.search(r"localStorage|sessionStorage|document\.cookie|indexedDB",
                                            open(os.path.join(t, f), errors="replace").read())]
    check(not stored, "no page or file stores anything in the browser" + (": " + ", ".join(stored) if stored else ""))


def pages_check(t):
    global T
    T = t
    built = set(os.listdir(t))
    K = build.KINDS
    check(all(len(k) == 5 and all(k) for k in K) and len({k[0] for k in K}) == len(K) == len({k[1] for k in K})
          and "all" not in {k[1] for k in K}
          and len({p for k in K for p in k[2:]}) == 3 * len(K) and all(p in built for k in K for p in k[2:]),
          "KINDS: every kind once, with its own key, comparison, results and method page, each a page of the site")
    check(build.COMPARE_KINDS == [(c, n) for n, _, c, _, _ in K] and build.METHOD_KINDS == [(m, n) for n, _, _, _, m in K],
          "the comparison and the method pages' sets are taken from KINDS")
    set_check(t, built, build.COMPARE_KINDS)
    set_check(t, built, build.METHOD_KINDS)
    overview_check(t)
    results_check(t)
    old = [f for f in sorted(built) if f.endswith(".html") and 'class="kindsw"' in open(os.path.join(t, f)).read()]
    check(not old, "no page has the old row of kind links" + (": " + ", ".join(old) if old else ""))
    content = os.path.join(HERE, "content")
    left = [f for f in os.listdir(content) if build.KIND_MARK in open(os.path.join(content, f)).read()
            and f not in dict(build.COMPARE_KINDS)]
    check(not left, "the marker only in the comparison pages' content files")
    menu_check(t, built)


check("nav.kindtabs>span[id]{position:absolute}" in build.CSS, "the overview's anchors take no room in the tabs' row")
check("[hidden]{display:none!important}" in build.CSS, "a hidden block stays hidden under any display of its own")

OVERVIEW_HARNESS = r"""
var KEYS = KEYLIST, fired = {}, pushed = [];
function el(attrs) {
  return {hidden: false, attrs: attrs || {}, h: {}, getAttribute: function (k) { return this.attrs.hasOwnProperty(k) ? this.attrs[k] : null; },
          setAttribute: function (k, v) { this.attrs[k] = v; }, removeAttribute: function (k) { delete this.attrs[k]; },
          addEventListener: function (k, f) { this.h[k] = f; }};
}
var tabs = KEYS.concat(["all"]).map(function (k) { return el({"data-kind": k}); });
tabs[tabs.length - 1].attrs["aria-current"] = "page";
var blocks = KEYS.map(function (k) { return el({"data-kind": k}); });
var A = {compare: [el({href: "compare.html"})], method: [el({href: "method.html"}), el({href: "method.html"})]};
var document = {
  querySelectorAll: function (q) {
    if (q === "section.kindblock") return blocks;
    if (q === "#kind-tabs a[data-kind]") return tabs;
    var m = /^nav a\[data-nav="(\w+)"\]$/.exec(q); return m ? A[m[1]] : [];
  }
};
var window = {addEventListener: function (k, f) { fired[k] = f; }};
var location = {hash: START, pathname: "/kinds.html", search: ""};
var history = {pushState: function (a, b, u) { pushed.push(u); location.hash = u; }};
SCRIPT
function snap() {
  return {value: tabs.filter(function (b) { return b.attrs["aria-current"] === "page"; }).map(function (b) { return b.attrs["data-kind"]; }).join(","),
          shown: blocks.filter(function (b) { return !b.hidden; }).map(function (b) { return b.attrs["data-kind"]; }),
          compare: A.compare[0].attrs.href, method: A.method[0].attrs.href + (A.method[1].attrs.href === A.method[0].attrs.href ? "" : " (not all)")};
}
function click(k) {
  var prevented = false;
  tabs.filter(function (b) { return b.attrs["data-kind"] === k; })[0].h.click({preventDefault: function () { prevented = true; }});
  return prevented;
}
var out = {load: snap()};
out.prevented = click(PICK); out.pick = snap();
click("all"); out.all = snap(); out.pushed = pushed.slice();
location.hash = "#" + POP; fired.popstate(); out.pop = snap();
location.hash = ""; fired.hashchange(); out.hashchange = snap();
location.hash = "#all"; fired.pageshow(); out.pageshow = snap();
print(JSON.stringify(out));
"""


def gjs(js):
    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, "k.js")
        open(f, "w").write(js)
        p = subprocess.run(["gjs", f], capture_output=True, text=True)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1]), ""
    except (ValueError, IndexError):
        return None, p.stderr[-300:]


def body_of(script):
    return re.sub(r"^<script>|</script>$", "", script.strip())


def script_check():
    if not shutil.which("gjs"):
        print("skip the script under gjs: gjs is not installed")
        return
    keys = [k for _, k, *_ in build.KINDS]
    page = {k: {"compare": c, "method": m} for _, k, c, _, m in build.KINDS}
    site = {"compare": "compare.html", "method": "method.html"}

    def view(k):
        return {"value": k, "shown": keys if k == "all" else [k], **(site if k == "all" else page[k])}

    for start in ["", "#all"] + ["#" + k for k in keys] + ["#nothing-of-that-name"]:
        k0 = start[1:] if start[1:] in keys + ["all"] else keys[0]
        pick = next(k for k in keys if k != k0)
        pop = keys[-1]
        r, err = gjs(OVERVIEW_HARNESS.replace("KEYLIST", json.dumps(keys)).replace("START", json.dumps(start))
                     .replace("PICK", json.dumps(pick)).replace("POP", json.dumps(pop))
                     .replace("SCRIPT", body_of(build.OVERVIEW_SCRIPT)))
        at = "kinds.html" + (start or " (nothing in the address)")
        if r is None:
            check(False, f"the overview's script runs under gjs, at {at}: " + err)
            continue
        check(r["prevented"], f"{at}: choosing a tab does not follow its link")
        check(r["load"] == view(k0), f"{at}: on load " + ("every block shows, the menu is the site's" if k0 == "all"
                                                           else f"only the block of {k0} shows, the menu goes to its pages"))
        check(r["pick"] == view(pick), f"{at}: choosing {pick} shows only its block, marks its tab, the menu goes to its pages")
        check(r["all"] == view("all") and r["pushed"] == ["#" + pick, "#all"],
              f"{at}: each choice goes in the address; All kinds shows every block ({r['pushed']})")
        check(r["pop"] == view(pop), f"{at}: the back button shows the kind of the address")
        check(r["hashchange"] == view(keys[0]), f"{at}: an address followed without a kind shows the first kind")
        check(r["pageshow"] == view("all"), f"{at}: coming back to the page shows what the address names")


script_check()
if len(sys.argv) > 1:
    pages_check(sys.argv[1])
else:
    with tempfile.TemporaryDirectory() as t:
        p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "build.py"), t], capture_output=True, text=True)
        check(p.returncode == 0, "the site builds" + ("" if p.returncode == 0 else ": " + p.stderr[-300:]))
        pages_check(t)

if fails:
    print(f"{len(fails)} failed")
    sys.exit(1)
print("all as expected")
