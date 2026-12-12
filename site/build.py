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
import glob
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


# The site's one style sheet, served as style.css and linked from every page (site/style.css: the theme, light and
# dark by the reader's setting, and every part of every page).
CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "style.css")).read()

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


# The icon a browser tab and a search result show next to the site's name: the word mark's tick, in the accent colour.
FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="#0b6e79"/>'
           '<path d="M9 16.5l4.6 4.6L23.5 11" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" '
           'stroke-linejoin="round"/></svg>\n')
# the same mark before the site's name in the top bar, in the theme's colours
MARK = ('<svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" style="fill:var(--acc)"/>'
        '<path d="M9 16.5l4.6 4.6L23.5 11" style="fill:none;stroke:var(--acc-fg);stroke-width:3.4;stroke-linecap:round;'
        'stroke-linejoin:round"/></svg>')
# the menu entries a phone shows in the bar; the others are under "More" there (all of them in the bar on a wider screen)
NAV_PHONE = {"kinds", "compare"}


# The results pages' fold-outs (<details>): an address naming a fold-out, or anything inside one, opens it and
# its parents, so a link to a board's table shows the table; and a small "open all / close all" control. Without
# script the fold-outs work as they are and the reader clicks once. A library's "more" fold in a compare table
# (details.libmore) and the comparison pages' weights (details.weights) are not sections of the page: "open all"
# leaves them as they are.
FOLD_SCRIPT = """<script>(function () {
  function show() {
    var id = decodeURIComponent(location.hash.slice(1)), e = id && document.getElementById(id), t = e;
    for (; e; e = e.parentElement) if (e.tagName === "DETAILS") e.open = true;
    if (t) t.scrollIntoView();
  }
  window.addEventListener("hashchange", show); show();
  var all = document.querySelectorAll("main details:not(.libmore):not(.weights)"), h = document.querySelector("main h1");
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
#   - the kind tabs at the top of every comparison page and every method page: one link per kind to that kind's page
#     of the same set, the page's own kind as text marked as the current page. No script. On a comparison page the
#     marker <!-- kind chooser --> in its content file says where they go; on a method page they go before the
#     page's heading;
#   - the same tabs at the top of the overview of all kinds (kinds.html, "Results" in the menu), where they choose
#     which kind's block the page shows: one kind (the first by default) or "All kinds" (the last tab, every
#     block), in the address (kinds.html#timers, kinds.html#all), so it can be linked and holds over a reload and
#     the back button. The page's opening lines show with any choice. The menu's "Compare" and "Method" go to the
#     chosen kind's pages (with "All kinds", the site's). Without script every block shows, "All kinds" is the
#     current tab and each kind's tab links to its block's heading. Every block's text stays in the page;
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
# The overview's tabs: which kind's block shows; the kind in the address; the menu's "Compare" and "Method".
OVERVIEW_SCRIPT = """<script>(function () {
  var K = __KIND_PAGES__, tabs = document.querySelectorAll("#kind-tabs a[data-kind]");
  var blocks = document.querySelectorAll("section.kindblock"), nav = {}, site = {};
  ["compare", "method"].forEach(function (n) {
    nav[n] = document.querySelectorAll('nav a[data-nav="' + n + '"]'); site[n] = nav[n][0].getAttribute("href");
  });
  // the kind of the address: a kind's key, all (every block), or the first kind when there is none
  function chosen() { var h = location.hash.slice(1); return K.hasOwnProperty(h) || h === __ALL__ ? h : __FIRST__; }
  function show(k) {
    var i, n;
    for (i = 0; i < tabs.length; i++) {
      if (tabs[i].getAttribute("data-kind") === k) tabs[i].setAttribute("aria-current", "page");
      else tabs[i].removeAttribute("aria-current");
    }
    for (i = 0; i < blocks.length; i++) blocks[i].hidden = k !== __ALL__ && blocks[i].getAttribute("data-kind") !== k;
    for (n in nav) for (i = 0; i < nav[n].length; i++) nav[n][i].setAttribute("href", k !== __ALL__ ? K[k][n] : site[n]);
  }
  Array.prototype.forEach.call(tabs, function (a) {
    a.addEventListener("click", function (e) {
      var k = a.getAttribute("data-kind");
      e.preventDefault(); history.pushState(null, "", "#" + k); show(k);
    });
  });
  window.addEventListener("popstate", function () { show(chosen()); });     // the back and forward buttons
  window.addEventListener("hashchange", function () { show(chosen()); });   // an address typed or followed
  window.addEventListener("pageshow", function () { show(chosen()); });
  show(chosen());
})();</script>""".replace("__KIND_PAGES__", json.dumps({k: {"compare": c, "method": m} for _, k, c, _, m in KINDS})) \
    .replace("__ALL__", json.dumps(OVERVIEW_ALL[0])).replace("__FIRST__", json.dumps(KINDS[0][1]))


def kind_tabs(own, kinds=COMPARE_KINDS):
    """the tabs on page own among kinds [(page, kind)] (the comparison or the method pages)"""
    assert own in dict(kinds), f"{own} is not one of the pages of the kind tabs"
    return ('<nav class="kindtabs" aria-label="Kind of library">'
            + "".join(f'<strong aria-current="page">{t}</strong>' if u == own else f'<a href="{u}">{t}</a>' for u, t in kinds)
            + "</nav>")


def with_chooser(own, content):
    assert content.count(KIND_MARK) == 1, f"{own}: the content must hold {KIND_MARK} once"
    return content.replace(KIND_MARK, kind_tabs(own))


def overview(body):
    """the overview of all kinds (kinds.html, rendered): each kind's block (its heading and the list after it, found
    by its link to the kind's comparison page) in a <section> of its own, and the tabs before the page's heading"""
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
    # each address the tabs write (kinds.html#timers, #all) names an anchor at the tabs themselves: a link to it is a
    # link to a place in the page, and the page opens at its top, the tabs in view. Without script every block shows,
    # so "All kinds" is the current tab, and a kind's tab goes to its block's heading
    anchors = "".join(f'<span id="{k}"></span>' for k in [k for _, k, *_ in KINDS] + [OVERVIEW_ALL[0]])
    tabs = ("".join(f'<a href="#{ids[k]}" data-kind="{k}">{n}</a>' for n, k, *_ in KINDS)
            + f'<a href="#{OVERVIEW_ALL[0]}" data-kind="{OVERVIEW_ALL[0]}" aria-current="page">{OVERVIEW_ALL[1]}</a>')
    return (f'<nav class="kindtabs" id="kind-tabs" aria-label="Kind of library">{anchors}{tabs}</nav>'
            + "".join(out) + body[pos:] + OVERVIEW_SCRIPT)


# What every comparison page adds to its own script (site/compare*.js), with no number or text of its own:
#   - the choices as buttons: a select with data-seg is drawn as a row of buttons (the box .seg[data-for] beside
#     it); a button sets the select and tells the page's script, which reads the select as before. Drawn again when
#     the page's script changes the select's options;
#   - on a phone the table compact or with every column (the switch above the table): compact is the page's
#     default (html.cmpt, also without script), its columns those the table's data-compact names: alternatives
#     separated by " ; ", the first whose every name is a column is taken; a name is a column's data-col or a
#     part of its heading; a name with "?" before it is taken when it is there. The choice lasts while the page
#     is open; nothing is stored;
#   - the column names follow the page's scroll: the table scrolls sideways in a box of its own, to which CSS's
#     sticky would bind, so the header row is moved down by the page's scroll, under the top bar;
#   - a name in the first column may break after _ or :: or / (never inside a word, nor inside a closing "(C++)");
#   - a status cell's words beside its badge (the pools' and timers' verdicts) are left out of the compact form: the
#     badge says the status, "All columns" the words.
COMPARE_SCRIPT = """<script>(function () {
  var T = document.getElementById("cmp-table"), H = document.documentElement, bar = document.querySelector("header.top"), raf = 0;
  if (!T) return;
  // the choices as buttons
  function parts(t) {
    var m = t.match(/^([^:(]+?): (.+)$/) || t.match(/^(.+?) \\((.+)\\)$/);
    if (m) return [m[1], m[2]];
    return [/^[a-z]+\\b/.test(t) ? t.charAt(0).toUpperCase() + t.slice(1) : t, ""];   // "any": "Any"; never "nRF5340"
  }
  function segs() {
    document.querySelectorAll(".seg[data-for]").forEach(function (box) {
      var s = document.getElementById(box.getAttribute("data-for")), sig = "";
      if (!s) return;
      Array.prototype.forEach.call(s.options, function (o) { sig += o.value + "\\u0001" + o.textContent + "\\u0002"; });
      if (box.getAttribute("data-sig") !== sig) {
        box.setAttribute("data-sig", sig); box.textContent = "";
        Array.prototype.forEach.call(s.options, function (o) {
          var p = parts(o.textContent), b = document.createElement("button"), x = document.createElement("b");
          b.type = "button"; b.className = "segb"; b.value = o.value; x.textContent = p[0]; b.appendChild(x);
          if (p[1]) { var y = document.createElement("small"); y.textContent = p[1]; b.appendChild(y); }
          b.addEventListener("click", function () {
            if (s.value === o.value) return;
            s.value = o.value; s.dispatchEvent(new Event("change", { bubbles: true })); segs();
          });
          box.appendChild(b);
        });
      }
      box.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(b.value === s.value)); });
    });
  }
  // the columns: data-col from the heading, "ck" on the cells the compact form keeps
  function columns() {
    var hd = T.tHead;
    if (!hd || !hd.rows.length) return;
    var ths = hd.rows[0].cells, key = [], text = [], keep = [], i;
    for (i = 0; i < ths.length; i++) { key.push(ths[i].getAttribute("data-col")); text.push(ths[i].textContent); }
    function hit(i, name) { return key[i] ? key[i] === name : text[i].indexOf(name) >= 0; }
    var alts = (T.getAttribute("data-compact") || "").split(" ; ").map(function (a) { return a.split("|"); });
    var alt = alts.filter(function (a) {
      return a.every(function (n) { if (n.charAt(0) === "?") return true; for (var i = 0; i < key.length; i++) if (hit(i, n)) return true; return false; });
    })[0] || [];
    for (i = 0; i < ths.length; i++) {
      keep.push(i === 0 || alt.some(function (n) { return hit(i, n.replace(/^\\?/, "")); }));
      ths[i].classList.toggle("ck", keep[i]);
    }
    Array.prototype.forEach.call(T.tBodies, function (tb) {
      Array.prototype.forEach.call(tb.rows, function (tr) {
        var c = 0;
        Array.prototype.forEach.call(tr.cells, function (td) {
          var whole = tr.classList.contains("sep") || tr.classList.contains("det");
          if (!whole && key[c] && !td.getAttribute("data-col")) td.setAttribute("data-col", key[c]);
          td.classList.toggle("ck", whole || !!keep[c]);
          c += td.colSpan || 1;
        });
        var a = tr.cells[0] && tr.cells[0].querySelector("a, .sortb");
        if (a && !a.querySelector("wbr") && a.childNodes.length === 1 && a.firstChild.nodeType === 3) {
          var s = a.textContent; a.textContent = "";
          var tail = /^(.*?)( \\([^()]*\\))?$/.exec(s);   // a closing "(C++)" stays whole
          tail[1].split(/([_:]+|\\/)/).forEach(function (p, j) {
            a.appendChild(document.createTextNode(p)); if (j % 2) a.appendChild(document.createElement("wbr"));
          });
          if (tail[2]) { a.appendChild(document.createTextNode(" ")); var nb = document.createElement("span"); nb.className = "nb"; nb.textContent = tail[2].slice(1); a.appendChild(nb); }
        }
        // a status cell's words beside its badge: shown with every column, left out of the compact form
        tr.querySelectorAll(".v-ok, .v-note, .v-bad").forEach(function (b) {
          var p = b.parentNode;
          if (p.getAttribute("data-vx")) return;
          p.setAttribute("data-vx", "1");
          Array.prototype.slice.call(p.childNodes).forEach(function (n) {
            if (n.nodeType !== 3 || !n.nodeValue.trim()) return;
            var w = document.createElement("span"); w.className = "vx"; p.insertBefore(w, n); w.appendChild(n);
          });
        });
      });
    });
  }
  // the column names follow the page's scroll
  function stick() {
    raf = 0;
    var hd = T.tHead;
    if (!hd) return;
    var top = bar ? bar.getBoundingClientRect().bottom : 0, r = T.getBoundingClientRect();
    var y = Math.max(0, Math.min(top - r.top, r.height - hd.offsetHeight - 40));
    hd.style.transform = y > 0 ? "translateY(" + y + "px)" : "";
    hd.classList.toggle("stuck", y > 0);
  }
  function later() { if (!raf) raf = requestAnimationFrame(stick); }
  // the phone's table form
  var vs = document.querySelector(".viewsw");
  if (vs) vs.querySelectorAll("button").forEach(function (b) {
    b.addEventListener("click", function () {
      H.classList.toggle("cmpt", b.value !== "all");
      vs.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      stick();
    });
  });
  document.addEventListener("change", function (e) { if (e.target && e.target.tagName === "SELECT") segs(); });
  window.addEventListener("scroll", later, { passive: true });
  window.addEventListener("resize", later);
  new MutationObserver(function () { segs(); columns(); stick(); }).observe(T, { childList: true });
  segs(); columns(); stick();
})();</script>"""
# The switch above a comparison table (a phone shows it): compact or every column.
VIEW_SWITCH = ('<div class="viewsw" role="group" aria-label="Table form"><button type="button" value="cmpt" '
               'aria-pressed="true">Compact</button><button type="button" value="all" aria-pressed="false">All columns'
               '</button></div>\n')
TABLE_BOX = '<div class="tw wide">'


def compare_page(own, content):
    """a comparison page's content: the kind tabs, the switch before the table"""
    content = with_chooser(own, content)
    assert content.count(TABLE_BOX) == 1, f"{own}: the content must hold {TABLE_BOX} once"
    return content.replace(TABLE_BOX, VIEW_SWITCH + TABLE_BOX)


def page(slug, title, body, nav_on, desc="", listed=True):
    """One page. listed=False: a page that is not content (404.html): no address of its own, not for search engines."""
    name = slug if slug.endswith(".html") else slug + ".html"
    href = KIND_NAV.get(name, {})   # on a kind's own pages the menu goes to that kind's pages

    def entry(s, t, phone):
        cls = " ".join(c for c in ("" if phone or s in NAV_PHONE else "x", "on" if s == nav_on else "") if c)
        return (f'<a href="{href.get(s, s + ".html")}" data-nav="{s}"' + (f' class="{cls}"' if cls else "")
                + (' aria-current="page"' if s == nav_on else "") + f">{t}</a>")
    links = "".join(entry(s, t, False) for s, t in NAV[1:])
    more = "".join(entry(s, t, True) for s, t in NAV[1:] if s not in NAV_PHONE)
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
    seo += '<link rel="icon" href="favicon.svg" type="image/svg+xml">\n<link rel="stylesheet" href="style.css">\n'
    count_text, count_tag = counter() if listed else ("", "")   # not on 404.html
    cmp = 'id="cmp-table"' in body   # a comparison page: its table compact on a phone until the reader asks for all
    return f"""<!doctype html>
<html lang="en"{' class="cmpt"' if cmp else ""}><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{seo}<title>{html.escape(full)}</title></head>
<body><header class="top"><nav class="bar" aria-label="Site"><a class="brand" href="index.html">{MARK}verified-libs</a><div class="links">{links}</div><details class="menu"><summary><span>More</span></summary><div>{more}</div></details></nav></header>
<main>{body}</main>{FOLD_SCRIPT if "<details" in body else ""}{COMPARE_SCRIPT if cmp else ""}
<footer><div>verified-libs &middot; contact@verified-libs.org &middot; built from the repository; every number links back to its source. Code MIT, texts and results CC&nbsp;BY&nbsp;4.0.{count_text}</div></footer>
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
def page_script(name):
    """a comparison page's own script after site/compare-core.js, the parts no kind owns (VL), in one <script>"""
    return open(os.path.join(SITE, "compare-core.js")).read() + open(os.path.join(SITE, name)).read()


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


# The front page: its opening (the heading, the first paragraph, the kinds and the byline of site/content/index.md) as a
# hero with two figures and a card per kind; the rest of the page as written. The figures, each computed here:
#   - libraries: one per library directory of the release (libs/<lib>/, a library's own branch) with a unit shown on
#     the comparison (unit.tsv's last column "shown"), so a library in two kinds counts once;
#   - boards: the boards of the five kinds' data files, by name.
# A card says the kind's name and its item of the front page's list (site/kinds_page.py), and its counts (the same
# counts as the overview, kinds.html).
FRONT = re.compile(r"\A# [^\n]+\n\n(?P<lede>.+?)\n\n(?P<kinds><!-- written by site/kinds_page\.py: kinds -->.*?"
                   r"<!-- end of kinds -->)\n\n(?P<byline>\*[^\n]+\*)\n\n(?P<rest>.*)\Z", re.S)
ICONS = {
    "ring-buffers": '<path d="M12 4a8 8 0 1 1-7.4 5"/><path d="M4 4v5h5"/>',
    "crc": '<path d="M5 12l4 4 10-10"/><path d="M4 20h16"/>',
    "pools": '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/>'
             '<rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5" opacity=".4"/>',
    "timers": '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2M9 2h6"/>',
    "protobuf": '<path d="M8 4c-2 0-3 1-3 3v2c0 1.5-1 3-2 3 1 0 2 1.5 2 3v2c0 2 1 3 3 3M16 4c2 0 3 1 3 3v2c0 1.5 1 3 2 3-1 0-2 1.5-2 3v2c0 2-1 3-3 3"/>',
}
ICON_NONE = '<circle cx="12" cy="12" r="7"/>'


def shown_libraries():
    """the library directories with a unit shown on the comparison"""
    libs = set()
    for f in glob.glob(os.path.join(ROOT, "libs", "*", "*", "*", "unit.tsv")):
        for line in open(f):
            w = line.rstrip("\n").split("\t")
            if not line.startswith("#") and len(w) >= 5 and w[4] == "shown":
                libs.add(os.path.relpath(f, os.path.join(ROOT, "libs")).split(os.sep)[0])
    return libs


def boards_of_data():
    names = set()
    for f in ("libs.json", "crc.json", "pools.json", "timers.json", "protobuf.json"):
        p = os.path.join(SITE, "data", f)
        if os.path.exists(p):
            bs = json.load(open(p)).get("boards") or []
            names |= {b["name"] if isinstance(b, dict) else b for b in (bs if isinstance(bs, list) else list(bs))}
    return names


def kind_counts():
    """each kind's line on its card, from the overview's counts (site/kinds_page.py)"""
    def lc(n, one, many):
        return f"{n} {one if n == 1 else many}"
    out = {}
    for key, fn in (("ring-buffers", kinds_page.ring_counts), ("crc", kinds_page.crc_counts), ("pools", kinds_page.pools_counts),
                    ("timers", kinds_page.timers_counts), ("protobuf", kinds_page.protobuf_counts)):
        try:
            n = fn()
        except (OSError, ValueError, KeyError):
            continue
        if not n.get("libraries"):
            continue
        out[key] = lc(n["libraries"], "library", "libraries") + (
            " · " + lc(n["configurations"], "configuration", "configurations")
            if n.get("configurations") and n["configurations"] != n["libraries"] else "")
    return out


def front(text, c, pagemap):
    m = FRONT.match(text)
    assert m, "site/content/index.md: not a heading, a paragraph, the kinds' block and the byline at its top"
    lede = render(m["lede"], "site/content/index.md", c, pagemap).strip()
    lede = re.sub(r"^<p>", '<p class="lede">', lede)
    counts = kind_counts()
    cards = []
    for name, key, cmp, _, _ in KINDS:
        f = re.match(r"\*\*(.+?)\*\*: (.+)\Z", kinds_page.TEXT[key]["front"], re.S)
        assert f, f"site/kinds_page.py: the front item of {key} is not **name**: text"
        desc = html.escape(f[2][0].upper() + f[2][1:])
        cards.append(f'<a class="kind" href="{cmp}"><span class="k-ico"><svg viewBox="0 0 24 24" fill="none" '
                     'stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" '
                     f'aria-hidden="true">{ICONS.get(key, ICON_NONE)}</svg></span><span class="k-name">{html.escape(f[1])}</span>'
                     f'<span class="k-desc">{desc}</span>'
                     + (f'<span class="k-meta">{counts[key]}</span>' if key in counts else "")
                     + '<span class="k-go">Compare →</span></a>')
    figs = []
    libs, boards = shown_libraries(), boards_of_data()
    if libs:
        figs.append(f"<div><dt>Libraries</dt><dd>{len(libs)}</dd><small>libraries, each counted once</small></div>")
    if boards:
        figs.append(f"<div><dt>Boards</dt><dd>{len(boards)}</dd><small>boards with results, in any kind</small></div>")
    byline = render(m["byline"], "site/content/index.md", c, pagemap).strip()
    byline = re.sub(r"^<p>", '<p class="byline">', byline)
    return (f'<div class="heroband"><section class="hero">\n<p class="eyebrow">Open registry · real hardware</p>\n'
            f'<h1 id="verified-libs">Libraries tested on real hardware.</h1>\n{lede}\n'
            f'<div class="cta"><a class="btn primary" href="#kinds">Compare libraries</a>'
            f'<a class="btn" href="{KINDS[0][4]}">How each number is made</a></div>\n'
            + (f'<dl class="figures">{"".join(figs)}</dl>\n' if figs else "")
            + f'{byline}\n</section></div>\n'
            f'<h2 id="kinds">{kinds_page.count_word().capitalize()} kinds of library so far</h2>\n'
            f'<div class="kinds">{"".join(cards)}</div>\n'
            + render(m["rest"], "site/content/index.md", c, pagemap))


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
        body = front(text, c, pagemap) if dst == "index.html" else render(text, src, c, pagemap)
        if dst == "kinds.html":   # the overview: a block per kind, the chooser of which shows
            body = overview(body)
        elif dst in dict(METHOD_KINDS):   # a method page: the kind tabs before its heading
            body = kind_tabs(dst, METHOD_KINDS) + body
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
    # (site/gen_libdata.py) and site/compare.js after site/compare-core.js (the
    # parts no kind owns), all inline. The embargo check below covers the data
    # like any other page text.
    data = open(os.path.join(SITE, "data/libs.json")).read().replace("</", "<\\/")
    pages["compare.html"] = page("compare", "Compare embedded ring buffers", (
        compare_page("compare.html", open(os.path.join(SITE, "content/compare.html")).read())
        + f'<script type="application/json" id="libdata" data-repo="{conf()["REPO_URL"]}">{data}</script>'
        + f'<script>{page_script("compare.js")}</script>'), "compare",
        "Compare embedded ring buffer libraries by board: speed, code size, stress test and model check results, "
        "with filters and your own weights.")
    # The CRC kind's comparison: static controls, the data of site/data/crc.json (site/crc_data.py) and
    # site/compare-crc.js, all inline, as for the ring buffers.
    cdata = open(os.path.join(SITE, "data/crc.json")).read().replace("</", "<\\/")
    pages["compare-crc.html"] = page("compare-crc", "Compare CRC calculation", (
        compare_page("compare-crc.html", open(os.path.join(SITE, "content/compare-crc.html")).read())
        + f'<script type="application/json" id="crcdata">{cdata}</script>'
        + f'<script>{open(os.path.join(SITE, "compare-crc.js")).read()}</script>'), "compare",
        "Compare CRC calculation by CRC, board and message: libraries that compute a CRC in software and, on the "
        "boards that have one, the board's CRC unit beside them; cycles per call and per byte as ranges over "
        "eight code placements, flash and RAM bytes, the reference as a row; no ranking.")

    # The pools kind's comparison: static controls, the data of site/data/pools.json (site/pools_data.py) and
    # site/compare-pools.js, all inline, as for the other kinds.
    pdata = open(os.path.join(SITE, "data/pools.json")).read().replace("</", "<\\/")
    pages["compare-pools.html"] = page("compare-pools", "Compare fixed-block memory pools", (
        compare_page("compare-pools.html", open(os.path.join(SITE, "content/compare-pools.html")).read())
        + f'<script type="application/json" id="poolsdata">{pdata}</script>'
        + f'<script>{open(os.path.join(SITE, "compare-pools.js")).read()}</script>'), "compare",
        "Compare fixed-block memory pool libraries for microcontrollers by board, scenario and cache: cycles per alloc "
        "and free as ranges over eight code placements, flash and RAM bytes, what each library documents about "
        "interrupts and what the concurrency series observed; no ranking.")

    # The timers kind's comparison: site/content/compare-timers.html with its data (site/data/timers.json) and
    # site/compare-timers.js, all inline, as for the other kinds.
    tdata = open(os.path.join(SITE, "data/timers.json")).read().replace("</", "<\\/")
    pages["compare-timers.html"] = page("compare-timers", "Compare software timers", (
        compare_page("compare-timers.html", open(os.path.join(SITE, "content/compare-timers.html")).read())
        + f'<script type="application/json" id="timersdata">{tdata}</script>'
        + f'<script>{open(os.path.join(SITE, "compare-timers.js")).read()}</script>'), "compare",
        "Compare software timer libraries for microcontrollers by board: what the interrupt sweep found where each "
        "library documents the use and observed where it does not, the longest wait of an interrupt, the coverage; "
        "no ranking.")

    # The Protocol Buffers kind's comparison: site/content/compare-protobuf.html with its data
    # (site/data/protobuf.json) and site/compare-protobuf.js, all inline, as for the other kinds.
    pbdata = open(os.path.join(SITE, "data/protobuf.json")).read().replace("</", "<\\/")
    pages["compare-protobuf.html"] = page("compare-protobuf", "Compare Protocol Buffers encoders and decoders", (
        compare_page("compare-protobuf.html", open(os.path.join(SITE, "content/compare-protobuf.html")).read())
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
    files["style.css"] = CSS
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
