#!/usr/bin/env python3
"""A test of the kind chooser and the menu that follows the kind (site/build.py KINDS, kind_chooser, overview,
KIND_SCRIPT, OVERVIEW_SCRIPT, page):
  - KINDS, the one list, names every kind once with its key in the overview's address and its own comparison,
    results and method page;
  - the whole site is built; on each of the four comparison pages and each of the four method pages, once and
    before the page's heading: a label "Kind of library" for one select; the select is hidden in the page as
    served (the script shows it) and has one option per kind, in the order of KINDS, each naming that kind's page
    of the same set, only the page's own kind selected; the plain list for a reader without script has the same
    kinds in the same order, the other kinds as links to their pages and the page's own kind as text marked as
    the current page; no page has the old row of kind links, and no content file but the comparison pages' has
    the marker;
  - the results pages of the kinds have no chooser; on each the paragraph after the heading links to the overview
    of all kinds (kinds.html) and to no other results page;
  - the overview (kinds.html): the same chooser before its heading, each kind by its key in the order of KINDS,
    the first selected, and "All kinds" last; without script a list of the same entries, each kind a link to its
    block's heading and "All kinds" as the current one (every block shows); each kind's block (its heading and its
    list) in a section of its own, in the order of KINDS, with the links to that kind's results, method and
    comparison pages; the page's opening and closing paragraphs outside every block, so they always show;
  - the menu follows the kind: on a kind's comparison, results and method pages "Results" goes to the overview
    with that kind chosen (kinds.html#key), "Compare" and "Method" to that kind's pages; on every other page the
    menu is the site's (NAV); the entry marked as the current one is the same as before; no page or file stores
    anything in the browser (localStorage, sessionStorage, cookies, IndexedDB);
  - the select and its label are in larger type than the page's text (the style sheet);
  - the two scripts, run under gjs with a stand-in for the page (skipped if gjs is not installed):
      the comparison and method pages' script shows the select and hides the list; choosing the page's own kind
      goes nowhere, choosing another goes to that kind's page; coming back to the page (pageshow) chooses its own
      kind again;
      the overview's script shows the select and hides the list; with no kind in the address (or one it does not
      know) only the first kind's block shows; with a kind in the address only that kind's block, with "all" every
      block; the menu's "Compare" and "Method" go to the shown kind's pages, with every block to the site's;
      choosing an entry puts it in the address (a new entry in the history) and shows what it names; the back
      button (popstate), an address followed (hashchange) and coming back to the page (pageshow) show what the
      address names.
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
    """the chooser's parts on one page, the menu, the kinds' blocks, and the paragraphs"""

    def __init__(self):
        super().__init__()
        self.n_box = self.n_select = 0
        self.label_for = self.select_id = self.select_hidden = None
        self.label_text = ""
        self.options = []        # [value, text, selected]
        self.items = []          # the list without script: [text, href or None, current]
        self.menu = []           # [text, href, marked as current]
        self.blocks = []         # [key, [hrefs inside], [ids inside]]
        self.ids = set()
        self.first_p = None      # the hrefs of the first paragraph after the h1, None until it starts
        self.outside = []        # the text of each paragraph outside every block
        self.seen_h1 = self.h1_before_box = False
        self.in_box = self.in_label = self.in_opt = self.in_list = self.in_nav = self.in_first_p = False
        self.in_block = self.in_p = False
        self.depth = 0
        self.cur = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
            if self.in_block:
                self.blocks[-1][2].append(a["id"])
        if tag == "h1":
            self.seen_h1 = True
        if tag == "nav":
            self.in_nav = True
        elif tag == "a" and self.in_nav and a.get("class") != "brand":
            self.menu.append(["", a.get("href"), a.get("class") == "on"])
            self.cur = self.menu[-1]
        if tag == "section" and a.get("class") == "kindblock":
            self.blocks.append([a.get("data-kind"), [], []])
            self.in_block = True
        elif tag == "a" and self.in_block:
            self.blocks[-1][1].append(a.get("href"))
        if tag == "p":
            self.in_p = True
            if not self.in_block and not self.in_box:
                self.outside.append("")
            if self.seen_h1 and self.first_p is None:
                self.first_p, self.in_first_p = [], True
        if tag == "a" and self.in_first_p:
            self.first_p.append(a.get("href"))
        if tag == "div" and a.get("class") == "kindch":
            self.n_box += 1
            self.in_box, self.depth = True, 0
            self.h1_before_box = self.seen_h1
        if not self.in_box:
            return
        if tag == "div":
            self.depth += 1
        if tag == "label":
            self.label_for, self.in_label = a.get("for"), True
        elif tag == "select":
            self.n_select += 1
            self.select_hidden, self.select_id = "hidden" in a, a.get("id")
        elif tag == "option":
            self.options.append([a.get("value"), "", "selected" in a])
            self.in_opt = True
        elif tag == "ul":
            self.in_list = a.get("id") == "kind-links"
        elif tag == "a" and self.in_list:
            self.items.append(["", a.get("href"), False])
            self.cur = self.items[-1]
        elif tag == "strong" and self.in_list:
            self.items.append(["", None, a.get("aria-current") == "page"])
            self.cur = self.items[-1]

    def handle_endtag(self, tag):
        if tag == "p":
            self.in_first_p = self.in_p = False
        if tag == "nav":
            self.in_nav = False
        if tag == "section":
            self.in_block = False
        if tag in ("a", "strong"):
            self.cur = None
        if not self.in_box:
            return
        if tag == "div":
            self.depth -= 1
            if self.depth == 0:
                self.in_box = False
        elif tag == "label":
            self.in_label = False
        elif tag == "option":
            self.in_opt = False
        elif tag == "ul":
            self.in_list = False

    def handle_data(self, data):
        if self.in_label:
            self.label_text += data
        if self.in_opt:
            self.options[-1][1] += data
        if self.cur is not None:
            self.cur[0] += data
        if self.in_p and not self.in_block and not self.in_box and self.outside:
            self.outside[-1] += data


def parse(t, f):
    x = Page()
    x.feed(open(os.path.join(t, f)).read())
    x.close()
    return x


def box_check(f, x):
    check(x.n_box == 1 and x.n_select == 1, f"{f}: one chooser, one select")
    check(not x.h1_before_box, f"{f}: the chooser comes before the page's heading")
    check(x.label_for == "kind-select" and x.select_id == "kind-select" and x.label_text.strip() == "Kind of library:",
          f"{f}: the label names the select")
    check(x.select_hidden is True, f"{f}: the select is hidden until the script shows it")


def set_check(t, built, kinds):
    for own, _ in kinds:
        x = parse(t, own)
        box_check(own, x)
        check([(v, s) for v, s, _ in x.options] == kinds, f"{own}: one option per kind, in order, naming its page")
        check([v for v, _, sel in x.options if sel] == [own], f"{own}: only its own kind selected")
        want = [[s, None if u == own else u, u == own] for u, s in kinds]
        check(x.items == want, f"{own}: the list without script: the other kinds as links, its own as the current page")
        check(all(u in built for u, _ in kinds), f"{own}: every page named exists")
        check(open(os.path.join(t, own)).read().count(build.KIND_SCRIPT) == 1, f"{own}: the script is on the page once")


def overview_check(t):
    f = "kinds.html"
    x = parse(t, f)
    text = open(os.path.join(t, f)).read()
    box_check(f, x)
    keys = [k for _, k, *_ in build.KINDS]
    check([(v, s) for v, s, _ in x.options] == [(k, n) for n, k, *_ in build.KINDS] + [("all", "All kinds")],
          f"{f}: the options are each kind by its key, in order, and All kinds last")
    check([v for v, _, sel in x.options if sel] == [keys[0]], f"{f}: the first kind selected")
    check([i[0] for i in x.items] == [n for n, *_ in build.KINDS] + ["All kinds"] and x.items[-1][1:] == [None, True]
          and all(h and h.startswith("#") and not cur for _, h, cur in x.items[:-1]),
          f"{f}: the list without script: each kind a link into the page, All kinds as the current one")
    check([k for k, _, _ in x.blocks] == keys, f"{f}: one block per kind, in order ({[k for k, _, _ in x.blocks]})")
    for (n, k, c, r, m), (_, hrefs, ids), (_, h, _) in zip(build.KINDS, x.blocks, x.items):
        check({c, r, m} <= set(hrefs), f"{f}: the block of {n} links to its comparison, results and method pages")
        check(h[1:] in ids, f"{f}: the list's link for {n} goes to the heading in its block ({h})")
    check(bool(x.outside) and "kinds of library" in x.outside[0] and "not compared" in x.outside[0],
          f"{f}: the opening lines are outside every block")
    check(any("site is not built" in p for p in x.outside), f"{f}: the closing paragraph is outside every block")
    check(text.count(build.OVERVIEW_SCRIPT) == 1 and build.KIND_SCRIPT not in text, f"{f}: its own script, once")
    box = text[text.index('<div class="kindch">'):text.index("</div>", text.index('<div class="kindch">'))]
    check(all(f'<span id="{k}"></span>' in box for k in keys + ["all"]) and not any(k in i for _, _, i in x.blocks for k in keys),
          f"{f}: every address the chooser writes names an anchor at the chooser, none inside a block")


def results_check(t):
    for _, _, _, r, _ in build.KINDS:
        x = parse(t, r)
        check(x.n_box == 0 and x.n_select == 0, f"{r}: no chooser")
        others = [o for _, _, _, o, _ in build.KINDS if o != r]
        check(x.first_p is not None and "kinds.html" in x.first_p and not set(x.first_p) & set(others),
              f"{r}: the paragraph after the heading links to all kinds and to no other results page ({x.first_p})")


# the entry marked as current on a page, as before the menu followed the kind; the ring buffers' capability matrix
# and its library pages (site/capability_pages.py) are part of the comparison, the wrap check's page of the results
ON = {"Results": lambda f: f == "kinds.html" or f.startswith("results") or f == "wrap.html",
      "Compare": lambda f: f.startswith("compare") or f == "capabilities.html" or f.startswith("lib-"),
      "Method": lambda f: f.startswith("method"), "Reproduce": lambda f: f == "reproduce.html",
      "Repeats": lambda f: f == "repeats.html", "Findings": lambda f: f.startswith("finding"),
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
        got = {text: href for text, href, _ in x.menu}
        check([text for text, _, _ in x.menu] == [text for text, _ in site] and got == want,
              f"{f}: the menu {'follows ' + k[0] if k else 'is the site menu'}" + ("" if got == want else f" ({got})"))
        on = [text for text, _, o in x.menu if o]
        exp = [n for n, is_on in ON.items() if is_on(f)]
        check(on == exp, f"{f}: the menu marks {exp} as the current entry ({on})")
    files = sorted(os.path.relpath(os.path.join(d, n), t) for d, _, ns in os.walk(t) for n in ns)
    stored = [f for f in files if re.search(r"localStorage|sessionStorage|document\.cookie|indexedDB",
                                            open(os.path.join(t, f), errors="replace").read())]
    check(not stored, "no page or file stores anything in the browser" + (": " + ", ".join(stored) if stored else ""))


def pages_check(t):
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
    check(not left, "the marker only in the four comparison pages' content files")
    menu_check(t, built)


def size(rule, prop="font-size"):
    m = re.search(re.escape(rule) + r"\{[^}]*" + prop + r":([\d.]+)rem", build.CSS)
    return float(m.group(1)) if m else 0.0


check(size("div.kindch select") >= 1.25, f"the select in larger type ({size('div.kindch select')}rem)")
check(size("div.kindch label") >= 1.2, f"its label in larger type ({size('div.kindch label')}rem)")
check(size("div.kindch ul") >= 1.2, f"the list without script in larger type ({size('div.kindch ul')}rem)")
check("div.kindch [hidden]{display:none}" in build.CSS, "hidden parts stay hidden under the chooser's own display")
check("div.kindch>span[id]{position:absolute}" in build.CSS, "the overview's anchors take no room in the chooser's row")

PAGES_HARNESS = r"""
var own = OWN, fired = {}, nav = [];
function el(hidden, value) { return {hidden: hidden, value: value, h: {}, addEventListener: function (k, f) { this.h[k] = f; }}; }
var S = el(true, own), L = el(false);
var document = {getElementById: function (id) { return id === "kind-select" ? S : id === "kind-links" ? L : null; }};
var window = {addEventListener: function (k, f) { fired[k] = f; }};
var location = {set href(v) { nav.push(v); }};
SCRIPT
var out = {shown: S.hidden === false, list_hidden: L.hidden === true};
S.value = own; S.h.change(); out.own_goes = nav.slice();
S.value = OTHER; S.h.change(); out.other_goes = nav.slice();
fired.pageshow(); out.after_pageshow = S.value;
print(JSON.stringify(out));
"""

OVERVIEW_HARNESS = r"""
var KEYS = KEYLIST, fired = {}, pushed = [];
function el(attrs) {
  return {hidden: false, value: "", attrs: attrs || {}, h: {}, getAttribute: function (k) { return this.attrs[k]; },
          setAttribute: function (k, v) { this.attrs[k] = v; }, addEventListener: function (k, f) { this.h[k] = f; }};
}
var S = el(), L = el(); S.hidden = true; S.value = KEYS[0];
var blocks = KEYS.map(function (k) { return el({"data-kind": k}); });
var A = {compare: el({href: "compare.html"}), method: el({href: "method.html"})};
var document = {
  getElementById: function (id) { return id === "kind-select" ? S : id === "kind-links" ? L : null; },
  querySelectorAll: function (q) { return q === "section.kindblock" ? blocks : []; },
  querySelector: function (q) { var m = /^nav a\[data-nav="(\w+)"\]$/.exec(q); return m ? A[m[1]] : null; }
};
var window = {addEventListener: function (k, f) { fired[k] = f; }};
var location = {hash: START, pathname: "/kinds.html", search: ""};
var history = {pushState: function (a, b, u) { pushed.push(u); location.hash = u; }};
SCRIPT
function snap() {
  return {value: S.value, shown: blocks.filter(function (b) { return !b.hidden; }).map(function (b) { return b.attrs["data-kind"]; }),
          compare: A.compare.attrs.href, method: A.method.attrs.href};
}
var out = {select_shown: S.hidden === false, list_hidden: L.hidden === true, load: snap()};
S.value = PICK; S.h.change(); out.pick = snap();
S.value = "all"; S.h.change(); out.all = snap(); out.pushed = pushed.slice();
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
        print("skip the scripts under gjs: gjs is not installed")
        return
    for kinds in (build.COMPARE_KINDS, build.METHOD_KINDS):
        pages = [u for u, _ in kinds]
        for own in pages:
            other = next(u for u in pages if u != own)
            r, err = gjs(PAGES_HARNESS.replace("OWN", json.dumps(own)).replace("OTHER", json.dumps(other))
                         .replace("SCRIPT", body_of(build.KIND_SCRIPT)))
            if r is None:
                check(False, f"the script on {own} runs under gjs: " + err)
                continue
            check(r["shown"] and r["list_hidden"], f"{own}: the script shows the select and hides the list")
            check(r["own_goes"] == [], f"{own}: choosing its own kind goes nowhere")
            check(r["other_goes"] == [other], f"{own}: choosing {other} goes there")
            check(r["after_pageshow"] == own, f"{own}: back on the page, its own kind is chosen again")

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
        check(r["select_shown"] and r["list_hidden"], f"{at}: the script shows the select and hides the list")
        check(r["load"] == view(k0), f"{at}: on load " + ("every block shows, the menu is the site's" if k0 == "all"
                                                           else f"only the block of {k0} shows, the menu goes to its pages"))
        check(r["pick"] == view(pick), f"{at}: choosing {pick} shows only its block, the menu goes to its pages")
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
