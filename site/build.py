#!/usr/bin/env python3
"""Build the static verified-libs site from the repository's markdown.

Usage: python3 site/build.py [--preview] [OUT_DIR]      (default: site/_build)

--preview: build even with embargoed material, for local viewing only; every
affected page gets a red banner. Without it the build refuses.

Pages: site/content/*.md, RESULTS.md, the reports in reports/, the
published findings (site/published.py), and the interactive
comparison (content/compare.html + compare.js + data/libs.json, which
site/gen_libdata.py writes from the records on the lab host). Links to repository files
become links to REPO_URL; the build fails if such a file is not in the tree.
The build also fails if any page contains a word from
site/embargo.txt, so nothing under embargo can be published by accident.
(The public tree has no such list: lab/tools/public-export.py made the same
check when it wrote the tree, and left the file EXPORTED_FROM. Only then is
a missing list accepted.)
Needs the python3-markdown package.
"""
import html
import json
import os
import re
import sys

import markdown

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from embargo_strip import strip_embargo   # noqa: E402
import kinds_page   # noqa: E402
import crc_data   # noqa: E402
import pools_data   # noqa: E402
import timers_data   # noqa: E402
import protobuf_data   # noqa: E402
import capability_pages   # noqa: E402
import wrap_pages   # noqa: E402
import findings_overview   # noqa: E402
import published   # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")


def conf():
    c = {}
    for line in open(os.path.join(SITE, "site.conf")):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            c[k.strip()] = v.strip()
    return c


def embargo_words():
    path = os.path.join(SITE, "embargo.txt")
    if not os.path.exists(path) and any(os.path.exists(os.path.join(ROOT, m)) for m in ("EXPORTED_FROM", "RELEASE")):
        return []   # an exported tree, or a release tree (the branch model): the export, or the release gate's output
                    # lock (site/gate/release-gate.sh), makes this check
    return [w.strip().lower() for w in open(path)
            if w.strip() and not w.startswith("#")]


CSS = """
:root{--bg:#fdfdfc;--fg:#1d1d1b;--mute:#62625e;--line:#e2e1dc;--acc:#1f5f8b;--code:#f3f2ee;--bad:#a3261e;--ok:#1d7a3a;--ok-bg:#1d7a3a;--ok-fg:#fff;--note-bg:#f0b020;--note-fg:#1d1d1b;--bad-bg:#b3261e;--bad-fg:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--fg:#e8e7e3;--mute:#a3a29c;--line:#33332f;--acc:#7fb6dd;--code:#22221f;--bad:#f0877f;--ok:#45b86a;--ok-bg:#45b86a;--ok-fg:#0e0e0d;--note-bg:#f2b84b;--note-fg:#0e0e0d;--bad-bg:#f06b60;--bad-fg:#0e0e0d}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);
font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
header{border-bottom:1px solid var(--line)}nav,main{max-width:1060px;margin:0 auto;padding:0 16px}
nav{display:flex;gap:20px;align-items:baseline;padding:14px 16px;flex-wrap:wrap}
nav .brand{font-weight:650;margin-right:auto;color:var(--fg)}nav a{color:var(--mute);text-decoration:none}
nav a.on,nav a:hover{color:var(--acc)}main{padding:24px 16px 64px}
h1{font-size:1.9rem;line-height:1.25}h2{margin-top:2.2rem;border-bottom:1px solid var(--line);padding-bottom:4px}
a{color:var(--acc)}code{background:var(--code);padding:1px 4px;border-radius:4px;font-size:.92em}
pre{background:var(--code);padding:12px;overflow-x:auto;border-radius:6px}pre code{padding:0}
.tw{overflow-x:auto;margin:1rem 0}table{border-collapse:collapse;font-size:.92rem}
th,td{border-bottom:1px solid var(--line);padding:6px 10px;text-align:left;vertical-align:top}
th{font-weight:600;white-space:nowrap}footer{max-width:1060px;margin:0 auto;padding:24px 16px;color:var(--mute);
font-size:.85rem;border-top:1px solid var(--line)}
form.cmp{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));margin:1rem 0}
form.cmp fieldset{border:1px solid var(--line);border-radius:6px;padding:8px 12px;margin:0;min-width:0}
form.cmp legend{font-weight:600;padding:0 4px}form.cmp label{display:block;margin:4px 0}
form.cmp label.w{display:grid;grid-template-columns:minmax(0,11rem) minmax(60px,1fr) 2ch;gap:8px;align-items:center}
form.cmp select,form.cmp button{font:inherit;color:inherit;background:var(--code);border:1px solid var(--line);
border-radius:4px;padding:2px 6px}form.cmp input[type=range]{width:100%;accent-color:var(--acc)}
form.cmp select{max-width:100%;display:block;margin-top:4px}form.cmp fieldset{align-self:start}
form.cmp fieldset.wide{grid-column:1/-1}form.cmp p:empty{display:none}form.cmp .wgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));column-gap:20px}
table.cmp{min-width:900px}table.cmp td.r{white-space:nowrap}table.cmp td.r details.libmore[open]{white-space:normal;min-width:16rem;max-width:26rem}table.cmp td.tc{min-width:9rem;max-width:18rem}
table.cmp td.nw,table.cmp div.op{white-space:nowrap}table.cmp td.short{font-size:.85em;min-width:8rem}
form.cmp [hidden]{display:none}
.tw.wide{position:relative;left:50%;width:calc(100vw - 32px);max-width:1600px;transform:translateX(-50%)}.tw.wide th,.tw.wide td{padding:6px 6px}.tw.wide td:first-child{max-width:11rem}.tw.wide table.cmp th{min-width:3rem}table.cmp td.cap{max-width:7rem}table.cmp td.doc{max-width:10rem}
table.cmp td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
table.cmp th{white-space:normal;vertical-align:bottom;min-width:5rem}table.cmp td.score{font-weight:650}
.sortb{font:inherit;font-weight:600;color:inherit;background:none;border:0;padding:0;cursor:pointer;text-align:left}
.sortb:hover,.sortb:focus-visible{color:var(--acc)}.sub{color:var(--mute);font-size:.82rem;font-weight:400}
.tag{color:var(--mute);font-size:.82rem}.tag a{color:inherit}.warn{color:var(--bad)}.mute{color:var(--mute)}.bad{color:var(--bad);font-weight:600}
.v-ok,.v-note,.v-bad{display:inline-block;padding:0 6px;border-radius:9px;font-weight:650;font-size:.88em;line-height:1.5;white-space:nowrap}
.v-ok{background:var(--ok-bg);color:var(--ok-fg)}.v-note{background:var(--note-bg);color:var(--note-fg)}.v-bad{background:var(--bad-bg);color:var(--bad-fg)}
tr.sep td{background:var(--code);color:var(--mute);font-size:.85rem;font-weight:600}
main details{border:1px solid var(--line);border-radius:6px;margin:10px 0;padding:0 14px}
main details details{border-style:dashed}main summary{cursor:pointer;padding:9px 0;line-height:1.45}
main details[open]>summary{border-bottom:1px solid var(--line);margin-bottom:8px}
details.libmore{border:0;margin:2px 0 0;padding:0}details.libmore>summary{color:var(--mute);font-size:.82rem;cursor:pointer}details.libmore[open]>summary{border:0;margin:0}
p.foldall{margin:.4rem 0;font-size:.85rem}p.foldall button{font:inherit;color:var(--acc);background:none;border:0;padding:0;cursor:pointer;text-decoration:underline}
div.kindch{display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;margin:0 0 1rem}
div.kindch>span[id]{position:absolute}
div.kindch label{font-size:1.25rem;font-weight:650}
div.kindch select{font:inherit;font-size:1.35rem;font-weight:600;color:inherit;background:var(--code);
border:2px solid var(--acc);border-radius:6px;padding:4px 10px;cursor:pointer}
div.kindch ul{display:flex;flex-wrap:wrap;gap:4px 18px;list-style:none;margin:0;padding:0;font-size:1.25rem}
div.kindch ul strong{color:var(--fg)}div.kindch [hidden]{display:none}
table.capm td.capc{text-align:center;font-size:1.15rem;min-width:5rem}.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
ul.caplegend{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:2px 16px}.capsym{display:inline-block;min-width:1.4em;text-align:center;font-size:1.1rem}ul.caplegend .capsym{min-width:2.2em}.capsym.s-ok{color:var(--ok)}.capsym.s-no{color:var(--mute)}
.onectx{border:1px solid var(--acc);border-left-width:4px;background:var(--code);border-radius:6px;padding:8px 12px;margin:12px 0}
"""

NAV = [("index", "Home"), ("kinds", "Results"), ("compare", "Compare"), ("method", "Method"),
       ("reproduce", "Reproduce"), ("repeats", "Repeats"), ("findings", "Findings"), ("reports", "Reports")]


SITE_URL = ""   # from site.conf (main): the address the pages are served at, for search engines
GOATCOUNTER = ""   # from site.conf (main): the site code of the visit counter; empty: no counter, no script


def counter_code(v):
    """GOATCOUNTER_CODE as the build takes it: empty, or a site code of letters, digits and hyphens; anything
    else stops the build, so that nothing but such a code from the setting reaches a page."""
    if v and not re.fullmatch(r"[A-Za-z0-9-]{1,63}", v):
        sys.exit("build refused: GOATCOUNTER_CODE (site.conf) is not a site code (letters, digits, hyphens)")
    return v


def counter():
    """The visit counter (GoatCounter, cookieless) for a page, as (footer sentence, tag), or ("", "") when
    GOATCOUNTER_CODE is empty: then a page holds no third-party script at all. Only the code, checked to be
    letters, digits and hyphens, comes from the setting."""
    if not GOATCOUNTER:
        return "", ""
    sentence = (' Visits are counted with <a href="https://www.goatcounter.com/help/privacy">GoatCounter</a>, '
                'without cookies and without a personal profile; fetches of the data files and of the MCP server '
                'are not counted.')
    tag = (f'<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async '
           'src="//gc.zgo.at/count.js"></script>\n')
    return sentence, tag


def describe(md_text):
    """A page's description for search engines: its first paragraph of plain text."""
    for para in re.split(r"\n\s*\n", md_text):
        para = " ".join(para.split())
        if not para or para[0] in "#|-*`<>!" or para[:2].isdigit():
            continue
        para = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", para)
        para = re.sub(r"[`*]", "", para)   # not "_": it is part of the names (lwrb_write_byte)
        if len(para) > 160:
            para = para[:158].rsplit(" ", 1)[0].rstrip(",;:(") + " ..."
        return para
    return ""


# The icon a browser tab and a search result show next to the site's name.
FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#1f5f8b"/>'
           '<path d="M8 17l5 5 11-12" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round" '
           'stroke-linejoin="round"/></svg>\n')


# The results pages' fold-outs (<details>): an address naming a fold-out, or anything inside one, opens it and
# its parents, so a link to a board's table shows the table; and a small "open all / close all" control. Without
# script the fold-outs work as they are and the reader clicks once. A library's "more" fold in a compare table
# (details.libmore) is not a section of the page: "open all" leaves it as it is.
FOLD_SCRIPT = """<script>(function () {
  function show() {
    var id = decodeURIComponent(location.hash.slice(1)), e = id && document.getElementById(id), t = e;
    for (; e; e = e.parentElement) if (e.tagName === "DETAILS") e.open = true;
    if (t) t.scrollIntoView();
  }
  window.addEventListener("hashchange", show); show();
  var all = document.querySelectorAll("main details:not(.libmore)"), h = document.querySelector("main h1");
  if (all.length < 2 || !h) return;
  var p = document.createElement("p"); p.className = "foldall";
  [["open all", true], ["close all", false]].forEach(function (x, i) {
    var b = document.createElement("button"); b.type = "button"; b.textContent = x[0];
    b.addEventListener("click", function () { all.forEach(function (d) { d.open = x[1]; }); });
    if (i) p.appendChild(document.createTextNode(" · ")); p.appendChild(b);
  });
  h.parentNode.insertBefore(p, h.nextSibling);
})();</script>
"""


# The kinds of library and their pages: the one list a new kind is added to (name, its key in the overview's
# address, comparison, results and method page; in site/kinds_page.py, with what the pages say of each kind). It gives:
#   - the kind chooser at the top of every comparison page and every method page: one labelled select in larger
#     type, the page's own kind chosen; choosing another goes to that kind's page of the same set. Without script
#     the select stays hidden and the same pages are a plain list of links, the page's own kind not a link. On a
#     comparison page the marker <!-- kind chooser --> in its content file says where it goes; on a method page it
#     goes before the page's heading;
#   - the same chooser at the top of the overview of all kinds (kinds.html, "Results" in the menu), where it
#     chooses which kind's block the page shows: one kind (the first by default) or "All kinds" (the last entry,
#     every block), in the address (kinds.html#timers, kinds.html#all), so it can be linked and holds over a reload
#     and the back button. The page's opening lines show with any choice. The menu's "Compare" and "Method" go to
#     the chosen kind's pages (with "All kinds", the site's). Without script every block shows and the list links
#     to each block's heading. Every block's text stays in the page;
#   - the menu of a kind's own pages (comparison, results, method): "Results" goes to the overview with that kind
#     chosen, "Compare" and "Method" to that kind's pages; on the other pages the menu is NAV as it is.
# Nothing is stored in the browser.
KINDS = kinds_page.KINDS   # the list itself is in site/kinds_page.py, beside what the pages say of each kind
COMPARE_KINDS = [(c, n) for n, _, c, _, _ in KINDS]
METHOD_KINDS = [(m, n) for n, _, _, _, m in KINDS]
OVERVIEW_ALL = ("all", "All kinds")
# page -> {menu entry: that kind's page} for the menu of a kind's own pages
KIND_NAV = {p: {"kinds": "kinds.html#" + k, "compare": c, "method": m} for _, k, c, r, m in KINDS for p in (c, r, m)}
KIND_MARK = "<!-- kind chooser -->"
KIND_SCRIPT = """<script>(function () {
  var s = document.getElementById("kind-select"), l = document.getElementById("kind-links"), own = s.value;
  s.hidden = false; l.hidden = true;
  s.addEventListener("change", function () { if (s.value !== own) location.href = s.value; });
  window.addEventListener("pageshow", function () { s.value = own; });   // back to this page: its own kind again
})();</script>"""
# The overview's chooser: which kind's block shows; the kind in the address; the menu's "Compare" and "Method".
OVERVIEW_SCRIPT = """<script>(function () {
  var K = __KIND_PAGES__, s = document.getElementById("kind-select"), l = document.getElementById("kind-links");
  var blocks = document.querySelectorAll("section.kindblock"), nav = {}, site = {};
  ["compare", "method"].forEach(function (n) {
    nav[n] = document.querySelector('nav a[data-nav="' + n + '"]'); site[n] = nav[n].getAttribute("href");
  });
  // the kind of the address: a kind's key, all (every block), or the first kind when there is none
  function chosen() { var h = location.hash.slice(1); return K.hasOwnProperty(h) || h === __ALL__ ? h : __FIRST__; }
  function show(k) {
    s.value = k;
    for (var i = 0; i < blocks.length; i++) blocks[i].hidden = k !== __ALL__ && blocks[i].getAttribute("data-kind") !== k;
    for (var n in nav) nav[n].setAttribute("href", k !== __ALL__ ? K[k][n] : site[n]);
  }
  s.hidden = false; l.hidden = true;
  s.addEventListener("change", function () { history.pushState(null, "", "#" + s.value); show(s.value); });
  window.addEventListener("popstate", function () { show(chosen()); });     // the back and forward buttons
  window.addEventListener("hashchange", function () { show(chosen()); });   // an address typed or followed
  window.addEventListener("pageshow", function () { show(chosen()); });
  show(chosen());
})();</script>""".replace("__KIND_PAGES__", json.dumps({k: {"compare": c, "method": m} for _, k, c, _, m in KINDS})) \
    .replace("__ALL__", json.dumps(OVERVIEW_ALL[0])).replace("__FIRST__", json.dumps(KINDS[0][1]))


def chooser_box(opts, links, anchors=""):
    return (f'<div class="kindch">{anchors}<label for="kind-select">Kind of library:</label>'
            f'<select id="kind-select" hidden>{opts}</select>'
            f'<ul id="kind-links" aria-label="Kind of library">{links}</ul></div>')


def kind_chooser(own, kinds=COMPARE_KINDS):
    """the chooser on page own among kinds [(page, kind)] (the comparison or the method pages)"""
    assert own in dict(kinds), f"{own} is not one of the pages of the kind chooser"
    opts = "".join(f'<option value="{u}"{" selected" if u == own else ""}>{t}</option>' for u, t in kinds)
    links = "".join(f'<li><strong aria-current="page">{t}</strong></li>' if u == own else f'<li><a href="{u}">{t}</a></li>'
                    for u, t in kinds)
    return chooser_box(opts, links) + KIND_SCRIPT


def with_chooser(own, content):
    assert content.count(KIND_MARK) == 1, f"{own}: the content must hold {KIND_MARK} once"
    return content.replace(KIND_MARK, kind_chooser(own))


def overview(body):
    """the overview of all kinds (kinds.html, rendered): each kind's block (its heading and the list after it, found
    by its link to the kind's comparison page) in a <section> of its own, and the chooser before the page's heading"""
    heads = [m.start() for m in re.finditer(r"<h2[ >]", body)]
    assert len(heads) == len(KINDS), f"kinds.html: {len(heads)} headings of kinds, KINDS has {len(KINDS)}"
    ids, out, pos = {}, [], 0
    for h in heads:
        m = re.compile(r'<h2 id="([^"]+)">.*?</h2>\s*<ul>.*?</ul>', re.S).match(body, h)
        assert m, "kinds.html: a kind's heading not followed by its list"
        kind = [k for k in KINDS if f'href="{k[2]}"' in m.group(0)]
        assert len(kind) == 1, f"kinds.html: the block under {m.group(1)} links to {len(kind)} comparison pages"
        ids[kind[0][1]] = m.group(1)
        out += [body[pos:h], f'<section class="kindblock" data-kind="{kind[0][1]}">{m.group(0)}</section>']
        pos = m.end()
    assert len(ids) == len(KINDS), "kinds.html: a kind has no block or two"
    # the first kind selected (the script's default); without script every block shows, so the list's current
    # entry is "All kinds"
    opts = ("".join(f'<option value="{k}"{" selected" if i == 0 else ""}>{n}</option>' for i, (n, k, *_) in enumerate(KINDS))
            + f'<option value="{OVERVIEW_ALL[0]}">{OVERVIEW_ALL[1]}</option>')
    links = ("".join(f'<li><a href="#{ids[k]}">{n}</a></li>' for n, k, *_ in KINDS)
             + f'<li><strong aria-current="page">{OVERVIEW_ALL[1]}</strong></li>')
    # each address the chooser writes (kinds.html#timers, #all) names an anchor at the chooser itself: a link to it
    # is a link to a place in the page, and the page opens at its top, the chooser in view
    anchors = "".join(f'<span id="{k}"></span>' for k in [k for _, k, *_ in KINDS] + [OVERVIEW_ALL[0]])
    return chooser_box(opts, links, anchors) + "".join(out) + body[pos:] + OVERVIEW_SCRIPT


def page(slug, title, body, nav_on, desc="", listed=True):
    """One page. listed=False: a page that is not content (404.html): no address of its own, not for search engines."""
    name = slug if slug.endswith(".html") else slug + ".html"
    href = KIND_NAV.get(name, {})   # on a kind's own pages the menu goes to that kind's pages
    links = "".join(f'<a href="{href.get(s, s + ".html")}" data-nav="{s}"{" class=on" if s == nav_on else ""}>{t}</a>'
                    for s, t in NAV[1:])
    full = title if title.startswith("verified-libs") else title + " - verified-libs"
    seo = (f'<meta name="description" content="{html.escape(desc)}">\n' if desc else "")
    if not listed:
        seo += '<meta name="robots" content="noindex">\n'
        if SITE_URL:   # served for any address that does not exist: the links must not depend on it
            seo += f'<base href="{SITE_URL}/">\n'
    elif SITE_URL:   # one address per page: the front page is the site's root
        url = f'{SITE_URL}/{"" if name == "index.html" else name}'
        seo += f'<link rel="canonical" href="{url}">\n'
        # What a link to the page shows where it is shared (Open Graph, read by most sites and chat programs).
        seo += (f'<meta property="og:site_name" content="verified-libs">\n'
                f'<meta property="og:type" content="{"website" if name == "index.html" else "article"}">\n'
                f'<meta property="og:title" content="{html.escape(full)}">\n'
                + (f'<meta property="og:description" content="{html.escape(desc)}">\n' if desc else "")
                + f'<meta property="og:url" content="{url}">\n<meta name="twitter:card" content="summary">\n')
        if name == "index.html":   # the site's name for search engines
            seo += ('<script type="application/ld+json">'
                    + json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": "verified-libs", "url": SITE_URL + "/"})
                    + '</script>\n')
    seo += '<link rel="icon" href="favicon.svg" type="image/svg+xml">\n'
    count_text, count_tag = counter() if listed else ("", "")   # not on 404.html
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{seo}<title>{html.escape(full)}</title><style>{CSS}</style></head>
<body><header><nav><a class="brand" href="index.html">verified-libs</a>{links}</nav></header>
<main>{body}</main>{FOLD_SCRIPT if "<details" in body else ""}
<footer>verified-libs &middot; contact@verified-libs.org &middot; built from the repository; every number links back to its source. Code MIT, texts and results CC&nbsp;BY&nbsp;4.0.{count_text}</footer>
{count_tag}</body></html>
"""


# The front page's heading is the project's name; its browser title says more.
# The project is a registry of more than one kind of library; the kinds come from site/kinds_page.py. Name the
# project first.
_T = kinds_page.TEXT
INDEX_TITLE = ("verified-libs: libraries tested on real hardware: "
               + kinds_page.listed([_T[k]["title"] for _, k, _, _, _ in KINDS]))
INDEX_DESC = ("An open registry of specialist libraries, measured, stress-tested and model-checked on real hardware. "
              f"{kinds_page.count_word().capitalize()} kinds so far: "
              + kinds_page.listed([_T[k]["search"] for _, k, _, _, _ in KINDS])
              + ", for microcontrollers on six boards, every number with its record and source.")
# What a search engine shows under the page's title. Pages not named here
# (reports, findings) get their first paragraph (describe).
DESCRIPTIONS = {
    "index.html": INDEX_DESC,
    "kinds.html": ("The kinds of library tested so far, " + kinds_page.listed([_T[k]["phrase"] for _, k, _, _, _ in KINDS])
                   + ": what is measured, how many libraries and boards, and where the results, method and records are."),
    "method.html": "How the ring buffer libraries are tested: cycle-counted benchmarks on six microcontroller boards, "
                   "interrupt stress tests with a known-bad control, model checks and contract checks.",
    "results.html": "Results for embedded ring buffer libraries on six microcontroller boards: cycles per push and pop, "
                    "code size, interrupt stress tests and model checks, each with its record.",
    "results-crc.html": "Results for CRC calculation on six microcontroller boards, by libraries that compute a CRC in "
                        "software and, on four boards, the board's CRC unit beside them: cycles for a short message "
                        "and per byte, cache on and off, flash and RAM bytes, each with its record.",
    "method-crc.html": "How the CRC libraries are measured and checked: one image per configuration and placement, "
                       "every call compared with a reference, host tests and CBMC proofs.",
    "results-pools.html": "Results for fixed-block memory pool libraries on six microcontroller boards: cycles per "
                          "alloc and free in six scenarios, cache on and off, flash and RAM bytes, measured in one "
                          "context, and what the concurrency series observed with an interrupt at every cycle of a "
                          "call, each with its record.",
    "method-pools.html": "How the fixed-block memory pools are measured and checked: one image per configuration and "
                         "placement, every call checked on the board, host tests with broken controls, a CBMC proof of "
                         "the reference; use from interrupts tested in a series of its own, with an interrupt at every cycle "
                         "of a call.",
    "results-timers.html": "Results for software timer libraries on six microcontroller boards: whether each keeps its "
                           "documented promises with an interrupt at every cycle of a start or a stop, and what was "
                           "observed where it promises nothing, each with its record.",
    "method-timers.html": "How the software timers are checked: one-shot alarms on virtual time, every point of the "
                          "contract classed from the library's own documentation, host tests with an interrupt at every "
                          "instruction, and an interrupt at every cycle of a call on the boards.",
    "results-protobuf.html": "Results for Protocol Buffers encoders and decoders without a heap on five "
                             "microcontroller boards: flash, RAM and stack, the cycles of encode and of decode per "
                             "message, cache on and off, and the checks on the board, each with its record.",
    "method-protobuf.html": "How the Protocol Buffers encoders and decoders are measured: five messages, one image per "
                            "configuration and placement, soft float in every language, stack painting, guard words "
                            "and a read check on the boards, and two controls that must be caught.",
    "reproduce.html": "How to rebuild the firmware bit for bit and repeat the measurements: every number comes from a "
                      "record that names the commit, the toolchain, the flags and the pinned library versions.",
    "repeats.html": "Repeats of the tests by people outside the project, and how to send in your own.",
}

SITE_PAGES = {"reports.html", "findings.html", "capabilities.html", "wrap.html"}   # pages with no markdown source
SITE_FILES = {"data/libs.json": "data/libs.json", "data/crc.json": "data/crc.json", "data/pools.json": "data/pools.json",
              "data/timers.json": "data/timers.json", "data/protobuf.json": "data/protobuf.json"}   # served as they are: output path -> file under site/
MISSING = []   # (page source, link target): links to files that are not in the tree


ITEM = re.compile(r"^( *)([-*+]|\d+[.)])( +|$)")
FENCE = re.compile(r"^ *(```|~~~)")
BLOCK_END = re.compile(r"^(#|\||<|```|~~~)")   # at column 0 these end a list even without a blank line


def nest_lists(md_text):
    """Re-indent nested lists for python-markdown, which takes a nested item or
    a continuation only at 4 spaces per level. The sources are CommonMark, as
    GitHub renders them: a line belongs to a list item when it is indented to
    the item's text (2 spaces under "- ", 3 under "1. "). Each such level
    becomes 4 spaces here, so that a nested list is not rendered as one
    paragraph with literal "- " marks. A list that follows a paragraph with
    no blank line between them (CommonMark lets a list interrupt a paragraph,
    python-markdown does not) gets the blank line. Lines outside a list are
    left as they are, as is everything inside a fenced block (only moved with
    its item)."""
    out = []
    cols = []        # the text column of each open list item, outermost first
    fence = None     # (marker, shift) while inside a fenced block
    prev_blank = True
    block_item = False   # whether the lines since the last blank one begin with a list item
    for line in md_text.split("\n"):
        ind = len(line) - len(line.lstrip(" "))
        if fence:
            out.append(" " * max(0, ind + fence[1]) + line[ind:] if line.strip() else line)
            if line.strip().startswith(fence[0]):
                fence = None
            continue
        if not line.strip():
            out.append(line)
            prev_blank = True
            continue
        if prev_blank:
            block_item = False
        m = ITEM.match(line)
        f = FENCE.match(line)
        d = len(cols)
        while d and ind < cols[d - 1]:
            d -= 1
        if m and (cols or ind == 0):
            del cols[d:]
            if not prev_blank and not block_item:
                out.append("")                    # a list after a paragraph: python-markdown needs the blank line
            block_item = True
            out.append(" " * (4 * d) + line[ind:])
            cols.append(ind + len(m.group(2)) + max(1, len(m.group(3))))
        elif d:                                   # the text of item d (a continuation, a paragraph, a fence)
            del cols[d:]
            shift = 4 * d - cols[d - 1]
            out.append(" " * (ind + shift) + line[ind:])
            if f:
                fence = (f.group(1), shift)
        elif cols and not prev_blank and not BLOCK_END.match(line):
            out.append(line)                      # a lazy continuation of the item's paragraph
        else:
            cols = []
            out.append(line)
            if f:
                fence = (f.group(1), 0)
        prev_blank = False
    return "\n".join(out)


# the value markers of the prose counts (<!-- v:NAME -->...<!-- /v -->, 2026-12-04): taken out before parsing, so the
# page is built as if they were not there
VALUE_MARK = re.compile(r"<!-- /?v(?::[a-z0-9-]+)? -->")


def render(md_text, src_rel, c, pagemap):
    """Markdown to HTML; rewrite links: known pages -> .html, repo files -> REPO_URL."""
    md_text = kinds_page.BLOCK.sub(lambda b: b.group(3), VALUE_MARK.sub("", md_text))
    base = os.path.dirname(src_rel)

    def fix(m):
        text, target = m.group(1), m.group(2)
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            return m.group(0)
        path, _, frag = target.partition("#")
        full = os.path.normpath(os.path.join(base, path)) if path else src_rel
        if full in pagemap:
            return f"[{text}]({pagemap[full]}{'#' + frag if frag else ''})"
        if base == "site/content" and path in SITE_PAGES | set(pagemap.values()) | set(SITE_FILES):
            return m.group(0)   # a site page or file named as the site names it (results.html)
        if not os.path.exists(os.path.join(ROOT, full)):
            MISSING.append((src_rel, target))
        return f"[{text}]({c['REPO_URL']}/{full}{'#' + frag if frag else ''})"
    md_text = re.sub(r"\[([^\]]*)\]\(([^)\s]+)\)", fix, md_text)
    # md_in_html: the Markdown inside <details markdown="1"> (the results pages' fold-outs) is rendered too
    out = markdown.markdown(nest_lists(md_text), extensions=["tables", "fenced_code", "toc", "md_in_html"])
    return out.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")


def title_of(md_text, default):
    m = re.search(r"^# (.+)$", md_text, re.M)
    return m.group(1).strip() if m else default


def main():
    args = sys.argv[1:]
    preview = "--preview" in args
    args = [a for a in args if a != "--preview"]
    out = args[0] if args else os.path.join(SITE, "_build")
    os.makedirs(out, exist_ok=True)
    c = conf()
    global SITE_URL, GOATCOUNTER
    SITE_URL = c.get("SITE_URL", "").rstrip("/")
    GOATCOUNTER = counter_code(c.get("GOATCOUNTER_CODE", ""))
    findings = published.finding_ids(ROOT)   # the register's lines with a finding folder (site/published.py)
    reports = sorted(f for f in os.listdir(os.path.join(ROOT, "reports")) if f.endswith(".md"))

    # source (repo-relative) -> output file
    pagemap = {"site/content/index.md": "index.html", "site/content/method.md": "method.html",
               "site/content/reproduce.md": "reproduce.html", "site/content/repeats.md": "repeats.html",
               "site/content/compare.html": "compare.html", "site/content/kinds.md": "kinds.html",
               "site/content/compare-crc.html": "compare-crc.html",
               "RESULTS.md": "results.html",
               # the CRC kind
               "site/content/results-crc.md": "results-crc.html", "site/content/method-crc.md": "method-crc.html",
               # the pools kind
               "site/content/compare-pools.html": "compare-pools.html",
               "site/content/results-pools.md": "results-pools.html", "site/content/method-pools.md": "method-pools.html",
               # the software-timers kind
               "site/content/compare-timers.html": "compare-timers.html",
               "site/content/results-timers.md": "results-timers.html", "site/content/method-timers.md": "method-timers.html",
               # the Protocol Buffers kind
               "site/content/compare-protobuf.html": "compare-protobuf.html",
               "site/content/results-protobuf.md": "results-protobuf.html",
               "site/content/method-protobuf.md": "method-protobuf.html"}
    for r in reports:
        pagemap[f"reports/{r}"] = "report-" + r[:-3] + ".html"
    for f in findings:
        pagemap[f"verify/findings/{f}/README.md"] = "finding-" + f + ".html"

    # The overview of the kinds ("Results" in the menu) is written from the data
    # by site/kinds_page.py; a page whose counts differ from the data is not built.
    if open(os.path.join(SITE, "content/kinds.md")).read() != kinds_page.markdown():
        sys.exit("build refused: site/content/kinds.md is not up to date (python3 -I site/kinds_page.py --write)")
    # What the hand-written pages say about the kinds (the front page, README.md, the method pages' opening lines)
    # is written from the same list; no page counts the kinds by hand (site/kinds_page.py, problems()).
    for p in kinds_page.problems():
        sys.exit("build refused: " + p)
    # The CRC kind's data (site/data/crc.json) is written from records/crc by site/crc_data.py.
    if open(os.path.join(SITE, "data/crc.json")).read() != crc_data.text():
        sys.exit("build refused: site/data/crc.json is not up to date (python3 -I site/crc_data.py --write)")
    # The pools kind's data (site/data/pools.json) is written from records/pools by site/pools_data.py, and the
    # tables of its results page by site/pools_tables.py; a synthetic record under records/pools stops both.
    # A preview of the concurrency series' pages before its records exist (--preview and VL_POOLS_ISR_SYNTHETIC,
    # a directory of site/pools_isr_synthetic.py outside the tree): the data and the results page must be those of
    # the synthetic records, and every page says SYNTHETIC. Never without --preview.
    isr_syn = os.environ.get("VL_POOLS_ISR_SYNTHETIC") if preview else None
    if open(os.path.join(SITE, "data/pools.json")).read() != pools_data.text(isr_dir=isr_syn):
        sys.exit("build refused: site/data/pools.json is not up to date (python3 -I site/pools_data.py --write)")
    for pg in pools_data.t.PAGES.values():
        if len(set(pools_data.t.page_text(os.path.join(ROOT, pg), isr_dir=isr_syn))) != 1:
            sys.exit(f"build refused: {pg} is not up to date (python3 -I site/pools_tables.py --write {pg})")
    # The timers kind's data (site/data/timers.json, site/timers_data.py) and the tables of its results page
    # (site/timers_tables.py), from records/timers-isr. A preview from records outside the tree (the smoke runs'):
    # --preview and VL_TIMERS_RECORDS; every page made from them says preview. Never without --preview. The same
    # for the bytes of the one-context series (records/timers/sizes): a preview from sizes files outside the tree
    # (the host build's), --preview and VL_TIMERS_SIZES; and for its cycles (records/timers/<board>), --preview
    # and VL_TIMERS_CYCLES.
    tm_dir = os.environ.get("VL_TIMERS_RECORDS") if preview else None
    tz_dir = os.environ.get("VL_TIMERS_SIZES") if preview else None
    tc_dir = os.environ.get("VL_TIMERS_CYCLES") if preview else None
    if open(os.path.join(SITE, "data/timers.json")).read() != timers_data.text(tm_dir, tz_dir, tc_dir):
        sys.exit("build refused: site/data/timers.json is not up to date (python3 -I site/timers_data.py --write)")
    if len(set(timers_data.t.page_text(os.path.join(ROOT, timers_data.t.PAGE), tm_dir, tz_dir, tc_dir))) != 1:
        sys.exit(f"build refused: {timers_data.t.PAGE} is not up to date (python3 -I site/timers_tables.py --write {timers_data.t.PAGE})")
    # The Protocol Buffers kind's data (site/data/protobuf.json) and the tables of its results and method pages
    # (site/protobuf_data.py), from records/protobuf, without the configurations held in site/data/protobuf-held.txt.
    # VL_PROTOBUF_SHOW_HELD=1 keeps them, for an internal preview only: never without --preview.
    if os.environ.get("VL_PROTOBUF_SHOW_HELD") == "1" and not preview:
        sys.exit("build refused: VL_PROTOBUF_SHOW_HELD=1 is for an internal preview only (--preview)")
    if open(os.path.join(SITE, "data/protobuf.json")).read() != protobuf_data.text():
        sys.exit("build refused: site/data/protobuf.json is not up to date (python3 -I site/protobuf_data.py --write)")
    if (len(set(protobuf_data.page_text())) != 1 or len(set(protobuf_data.method_text())) != 1):
        sys.exit("build refused: the Protocol Buffers pages are not up to date (python3 -I site/protobuf_data.py --page --write)")
    pages = {}
    for src, dst in pagemap.items():
        if src.endswith(".html"):   # the comparison page is built below; in pagemap only as a link target
            continue
        text = strip_embargo(open(os.path.join(ROOT, src)).read())
        nav_on = {"index.html": "index", "method.html": "method", "results.html": "kinds", "kinds.html": "kinds",
                  "results-crc.html": "kinds", "method-crc.html": "method",
                  "results-pools.html": "kinds", "method-pools.html": "method",
                  "results-timers.html": "kinds", "method-timers.html": "method",
                  "results-protobuf.html": "kinds", "method-protobuf.html": "method",
                  "reproduce.html": "reproduce", "repeats.html": "repeats"}.get(
            dst, "reports" if dst.startswith("report-") else "findings")
        title = INDEX_TITLE if dst == "index.html" else title_of(text, dst)
        body = render(text, src, c, pagemap)
        if dst == "kinds.html":   # the overview: a block per kind, the chooser of which shows
            body = overview(body)
        elif dst in dict(METHOD_KINDS):   # a method page: the chooser before its heading
            body = kind_chooser(dst, METHOD_KINDS) + body
        pages[dst] = page(dst, title, body, nav_on, DESCRIPTIONS.get(dst) or describe(text))

    rep = "".join(f'<li><a href="{pagemap["reports/" + r]}">{html.escape(title_of(open(os.path.join(ROOT, "reports", r)).read(), r))}</a> '
                  f'<span style="color:var(--mute)">({r[:10]})</span></li>' for r in reversed(reports))
    pages["reports.html"] = page("reports", "Reports", f"<h1>Reports</h1><ul>{rep}</ul>", "reports",
                                 "The reports behind the results: what was run, on which boards, at which commit, and what came out.")
    fin = "".join(f'<li><a href="{pagemap[f"verify/findings/{f}/README.md"]}">'
                  f'{html.escape(title_of(open(os.path.join(ROOT, "verify/findings", f, "README.md")).read(), f))}</a></li>'
                  for f in findings)
    pages["findings.html"] = page("findings", "Findings", (
        "<h1>Findings</h1><p>Defects found by the tests. Each was reported to the maintainer first; "
        "details are published after 90 days or when the maintainer agrees. Findings still under that "
        "notice period are not listed.</p>"
        # the overview from the findings register's public file alone (site/findings_overview.py)
        + findings_overview.table(ROOT, set(findings), conf()["REPO_URL"])
        + (f"<h2>The finding pages</h2><ul>{fin}</ul>" if fin else "<p>None published yet.</p>")),
        "findings", "Defects found by the tests, published after the maintainer was told and the notice period is over.")

    # Interactive comparison: static controls, the data of site/data/libs.json
    # (site/gen_libdata.py) and site/compare.js, all inline. The embargo check
    # below covers the data like any other page text.
    data = open(os.path.join(SITE, "data/libs.json")).read().replace("</", "<\\/")
    pages["compare.html"] = page("compare", "Compare embedded ring buffers", (
        with_chooser("compare.html", open(os.path.join(SITE, "content/compare.html")).read())
        + f'<script type="application/json" id="libdata" data-repo="{conf()["REPO_URL"]}">{data}</script>'
        + f'<script>{open(os.path.join(SITE, "compare.js")).read()}</script>'), "compare",
        "Compare embedded ring buffer libraries by board: speed, code size, stress test and model check results, "
        "with filters and your own weights.")
    # The CRC kind's comparison: static controls, the data of site/data/crc.json (site/crc_data.py) and
    # site/compare-crc.js, all inline, as for the ring buffers.
    cdata = open(os.path.join(SITE, "data/crc.json")).read().replace("</", "<\\/")
    pages["compare-crc.html"] = page("compare-crc", "Compare CRC calculation", (
        with_chooser("compare-crc.html", open(os.path.join(SITE, "content/compare-crc.html")).read())
        + f'<script type="application/json" id="crcdata">{cdata}</script>'
        + f'<script>{open(os.path.join(SITE, "compare-crc.js")).read()}</script>'), "compare",
        "Compare CRC calculation by CRC, board and message: libraries that compute a CRC in software and, on the "
        "boards that have one, the board's CRC unit beside them; cycles per call and per byte as ranges over "
        "eight code placements, flash and RAM bytes, the reference as a row; no ranking.")

    # The pools kind's comparison: static controls, the data of site/data/pools.json (site/pools_data.py) and
    # site/compare-pools.js, all inline, as for the other kinds.
    pdata = open(os.path.join(SITE, "data/pools.json")).read().replace("</", "<\\/")
    pages["compare-pools.html"] = page("compare-pools", "Compare fixed-block memory pools", (
        with_chooser("compare-pools.html", open(os.path.join(SITE, "content/compare-pools.html")).read())
        + f'<script type="application/json" id="poolsdata">{pdata}</script>'
        + f'<script>{open(os.path.join(SITE, "compare-pools.js")).read()}</script>'), "compare",
        "Compare fixed-block memory pool libraries for microcontrollers by board, scenario and cache: cycles per alloc "
        "and free as ranges over eight code placements, flash and RAM bytes, what each library documents about "
        "interrupts and what the concurrency series observed; no ranking.")

    # The timers kind's comparison: site/content/compare-timers.html with its data (site/data/timers.json) and
    # site/compare-timers.js, all inline, as for the other kinds.
    tdata = open(os.path.join(SITE, "data/timers.json")).read().replace("</", "<\\/")
    pages["compare-timers.html"] = page("compare-timers", "Compare software timers", (
        with_chooser("compare-timers.html", open(os.path.join(SITE, "content/compare-timers.html")).read())
        + f'<script type="application/json" id="timersdata">{tdata}</script>'
        + f'<script>{open(os.path.join(SITE, "compare-timers.js")).read()}</script>'), "compare",
        "Compare software timer libraries for microcontrollers by board: what the interrupt sweep found where each "
        "library documents the use and observed where it does not, the longest wait of an interrupt, the coverage; "
        "no ranking.")

    # The Protocol Buffers kind's comparison: site/content/compare-protobuf.html with its data
    # (site/data/protobuf.json) and site/compare-protobuf.js, all inline, as for the other kinds.
    pbdata = open(os.path.join(SITE, "data/protobuf.json")).read().replace("</", "<\\/")
    pages["compare-protobuf.html"] = page("compare-protobuf", "Compare Protocol Buffers encoders and decoders", (
        with_chooser("compare-protobuf.html", open(os.path.join(SITE, "content/compare-protobuf.html")).read())
        + f'<script type="application/json" id="protobufdata">{pbdata}</script>'
        + f'<script>{open(os.path.join(SITE, "compare-protobuf.js")).read()}</script>'), "compare",
        "Compare Protocol Buffers encoders and decoders for microcontrollers by board and message: flash, RAM, stack, "
        "the cycles of encode and of decode, the licence and the checks on the board; no ranking.")

    # The ring-buffer kind's capability matrix and one page per library (site/capability_pages.py), from the same
    # data as the comparison: a held configuration is not in libs.json, so it has neither a row nor a page.
    libdata = json.load(open(os.path.join(SITE, "data/libs.json")))
    shown = {l["library"] for l in libdata["libs"]}
    wrap, _ = wrap_pages.summary(ROOT, shown)
    for name, (title, body, desc) in capability_pages.pages(libdata, conf()["REPO_URL"], findings, wrap).items():
        pages[name] = page(name, title, body, "compare", desc)
    # The wrap check's page (site/wrap_pages.py), from verify/wrap/results: shown libraries only.
    title, body, desc = wrap_pages.page(ROOT, shown, conf()["REPO_URL"])
    pages["wrap.html"] = page("wrap.html", title, body, "kinds", desc)   # "Results" in the menu (NAV's "kinds")

    # What the server shows for an address that does not exist (GitHub Pages serves 404.html).
    pages["404.html"] = page("404", "Page not found", (
        '<h1>Page not found</h1><p>There is no page at this address. The <a href="index.html">front page</a>, '
        'the <a href="compare.html">comparison</a>, the <a href="results.html">results</a> and the '
        '<a href="reports.html">reports</a> are where they were.</p>'), "", listed=False)

    if MISSING:
        for src, target in MISSING:
            print(f"BROKEN LINK: {src} links to {target}, which is not in the tree", file=sys.stderr)
        sys.exit("build refused: a page links to a file that does not exist")

    # Files served as they are (the data of the comparison, for scripts and AI
    # agents): through the same embargo check as the pages.
    files = {name: open(os.path.join(SITE, src)).read() for name, src in SITE_FILES.items()}
    files["favicon.svg"] = FAVICON
    # For search engines: every page by its address, and where the list is.
    if SITE_URL:
        urls = [SITE_URL + "/"] + [f"{SITE_URL}/{n}" for n in sorted(pages) if n not in ("index.html", "404.html")]
        files["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                + "".join(f"<url><loc>{html.escape(u)}</loc></url>\n" for u in urls) + "</urlset>\n")
        files["robots.txt"] = f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n"
    words = embargo_words()
    held = [(name, w) for name, body in files.items() for w in words if w in body.lower()]
    for name, w in held:
        print(f"EMBARGO: '{w}' appears in {name}", file=sys.stderr)
    if held:   # also in a preview: a data file cannot carry a banner
        sys.exit("build refused: embargoed material in a served file (see site/embargo.txt)")
    bad = [(name, w) for name, body in pages.items() for w in words if w in body.lower()]
    if bad:
        for name, w in bad:
            print(f"EMBARGO: '{w}' appears in {name}", file=sys.stderr)
        if not preview:
            sys.exit("build refused: embargoed material on a page (see site/embargo.txt)")
        banner = ('<div style="background:#b3261e;color:#fff;padding:10px 16px;font-weight:600">'
                  'PREVIEW - contains embargoed material, not for publication</div>')
        for name in {n for n, _ in bad}:
            pages[name] = pages[name].replace("<header>", banner + "<header>", 1)
    if isr_syn:
        banner = ('<div style="background:#b3261e;color:#fff;padding:10px 16px;font-weight:600">'
                  'PREVIEW - SYNTHETIC results of the pools concurrency series (made up), not for publication</div>')
        pages = {n: b.replace("<header>", banner + "<header>", 1) for n, b in pages.items()}
    if os.environ.get("VL_PROTOBUF_SHOW_HELD") == "1":   # only with --preview (refused above otherwise)
        banner = ('<div style="background:#b3261e;color:#fff;padding:10px 16px;font-weight:600">'
                  'INTERNAL PREVIEW — held libraries shown (Protocol Buffers), not for publication</div>')
        pages = {n: b.replace("<header>", banner + "<header>", 1) for n, b in pages.items()}
    for name, body in {**pages, **files}.items():
        os.makedirs(os.path.dirname(os.path.join(out, name)), exist_ok=True)
        open(os.path.join(out, name), "w").write(body)
    print(f"{len(pages)} pages and {len(files)} other file{'s' if len(files) != 1 else ''} written to {out}")


if __name__ == "__main__":
    main()
