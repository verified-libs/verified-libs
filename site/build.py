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
import shutil
import sys

import markdown

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from embargo_strip import strip_embargo   # noqa: E402
import kinds_page   # noqa: E402
import kinds_registry   # noqa: E402  (site/kinds.json: each kind's pages, data, texts and module)
import capability_pages   # noqa: E402
import library_pages   # noqa: E402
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
       ("reproduce", "Reproduce"), ("repeats", "Repeated by others"), ("findings", "Findings"), ("reports", "Reports")]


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
KINDS = kinds_page.KINDS   # the list itself is site/kinds.json (site/kinds_registry.py), as site/kinds_page.py reads it
COMPARE_KINDS = [(c, n) for n, _, c, _, _ in KINDS]
METHOD_KINDS = [(m, n) for n, _, _, _, m in KINDS]
OVERVIEW_ALL = ("all", "All kinds")
# page -> {menu entry: that kind's page} for the menu of a kind's own pages
KIND_NAV = {p: {"kinds": "kinds.html#" + k, "compare": c, "method": m} for _, k, c, r, m in KINDS for p in (c, r, m)}
UNIT_RESULTS = {k["unit_kind"]: k["results"] for k in kinds_registry.KINDS}   # a unit's kind -> its results page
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
        tr.querySelectorAll(".v-ok, .v-note, .v-bad, .v-na").forEach(function (b) {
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


SUGGEST = '\n<p class="mute">Is a library missing? <a href="index.html#suggest-a-library">Suggest one</a>.</p>'


def compare_page(own, content):
    """a comparison page's content: the kind tabs, the switch before the table, the line on suggestions after it"""
    content = with_chooser(own, content)
    assert content.count(TABLE_BOX) == 1, f"{own}: the content must hold {TABLE_BOX} once"
    before, table, after = content.partition(TABLE_BOX)
    end = "</table></div>"
    return before + VIEW_SWITCH + table + after.replace(end, end + SUGGEST, 1)


def last_changed():
    """{page: day} of site/lastmod.tsv: the day a page's text last changed (site/gate/lastmod.py, before a release)"""
    p = os.path.join(SITE, "lastmod.tsv")
    return dict(line.rstrip("\n").split("\t") for line in open(p, encoding="utf-8")
                if line.strip() and not line.startswith("#")) if os.path.exists(p) else {}


def dataset_block(name, title, desc, data, measured):
    """a comparison page's data file as schema.org's Dataset, for the searches that look for data"""
    day = last_changed().get(name)
    return json.dumps({"@context": "https://schema.org", "@type": "Dataset", "name": title, "description": desc,
                       "url": f"{SITE_URL}/{name}", "license": "https://creativecommons.org/licenses/by/4.0/",
                       "creator": {"@type": "Organization", "name": "verified-libs", "url": SITE_URL + "/"},
                       "isAccessibleForFree": True, "variableMeasured": measured,
                       "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json",
                                         "contentUrl": f"{SITE_URL}/{data}"}],
                       **({"dateModified": day} if day else {})}, ensure_ascii=False).replace("</", "<\\/")


def page(slug, title, body, nav_on, desc="", listed=True, index=True, dataset=None):
    """One page. listed=False: a page that is not content (404.html): no address of its own, not for search engines.
    index=False: a page that keeps its address and its links, and that search engines are asked to leave out (the dated
    reports). dataset: (its data file, what is measured), for a comparison page."""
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
        if not index:
            seo += '<meta name="robots" content="noindex">\n'
        url = f'{SITE_URL}/{"" if name == "index.html" else name}'
        seo += f'<link rel="canonical" href="{url}">\n'
        # What a link to the page shows where it is shared (Open Graph, read by most sites and chat programs).
        seo += (f'<meta property="og:site_name" content="verified-libs">\n'
                f'<meta property="og:type" content="{"website" if name == "index.html" else "article"}">\n'
                f'<meta property="og:title" content="{html.escape(full)}">\n'
                + (f'<meta property="og:description" content="{html.escape(desc)}">\n' if desc else "")
                + f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{SITE_URL}/preview.png">\n'
                '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
                '<meta name="twitter:card" content="summary_large_image">\n')
        if dataset:
            seo += f'<script type="application/ld+json">{dataset_block(name, title, desc, *dataset)}</script>\n'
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


DESCRIPTIONS = {
    "index.html": "Ring buffer, CRC, memory pool, timer, Protocol Buffers, SHA-256, ChaCha20-Poly1305 and AES libraries measured on six Cortex-M boards: cycles, flash and RAM.",
    "kinds.html": "Every kind of library measured so far on six Cortex-M boards: ring buffers, CRC, memory pools, software timers, Protocol Buffers, SHA-256, ChaCha20-Poly1305 and AES.",
    "method.html": "Cycle counts on six Cortex-M boards, interrupt stress tests in which a broken buffer must be caught, model checks and contract checks.",
    "results.html": "Ring buffer libraries on six Cortex-M boards: cycles per push, pop and 64-byte block, flash, RAM, interrupt stress tests and model checks.",
    "reproduce.html": "How to rebuild the firmware of a record and repeat the measurements: every number comes from a "
                      "record that names the commit, the toolchain, the flags and the pinned library versions.",
    "repeats.html": "Repeats of the tests by people outside the project, and how to send in your own.",
    # its address is given outside this site: it stays
    "mcp-server.html": "MCP server for AI agents: measured cycles, flash, RAM and test results of embedded C, C++ and Rust libraries on six Cortex-M boards.",
}
TITLES = {   # for search engines and the browser's tab; a page not here has its heading
    "index.html": "Embedded library benchmarks on Cortex-M",
    "kinds.html": "All benchmark results on Cortex-M",
    "method.html": "How we benchmark ring buffers on Cortex-M",
    "results.html": "Ring buffer results on Cortex-M",
    "mcp-server.html": "MCP server: embedded C library benchmarks on Cortex-M",
    "changes.html": "Change log of the ring buffer benchmarks",
}
for _k in kinds_registry.KINDS:   # each kind's results and method page (site/kinds.json "descriptions", "titles")
    DESCRIPTIONS.update(_k.get("descriptions") or {})
    TITLES.update(_k.get("titles") or {})

SITE_PAGES = {"reports.html", "findings.html", "capabilities.html", "wrap.html"}   # pages with no markdown source
def page_script(name):
    """a comparison page's own script after site/compare-core.js, the parts no kind owns (VL), in one <script>"""
    return open(os.path.join(SITE, "compare-core.js")).read() + open(os.path.join(SITE, name)).read()


SITE_FILES = {k["data"]: k["data"] for k in kinds_registry.KINDS}   # served as they are: output path -> file under site/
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
#   - boards: the boards of the kinds' data files, by name.
# A card says the kind's name and its item of the front page's list (site/kinds_page.py), and its counts (the same
# counts as the overview, kinds.html).
FRONT = re.compile(r"\A# [^\n]+\n\n(?P<lede>.+?)\n\n(?P<kinds><!-- written by site/kinds_page\.py: kinds -->.*?"
                   r"<!-- end of kinds -->)\n\n(?P<byline>\*[^\n]+\*)\n\n(?P<rest>.*)\Z", re.S)
ICONS = {k["key"]: k["icon"] for k in kinds_registry.KINDS}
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
    for k in kinds_registry.KINDS:
        p = os.path.join(SITE, k["data"])
        if os.path.exists(p):
            d = json.load(open(p))
            bs, facts = d.get("boards") or [], d.get("facts") or {}   # boards by id: their names are in "facts"
            names |= {b["name"] if isinstance(b, dict) else (facts.get(b) or {}).get("name", b)
                      for b in (bs if isinstance(bs, list) else list(bs))}
    return names


def kind_counts():
    """each kind's line on its card, from the overview's counts (site/kinds_page.py)"""
    def lc(n, one, many):
        return f"{n} {one if n == 1 else many}"
    out = {}
    for key, fn in ((k["key"], kinds_page._hook(k["counts"])) for k in kinds_registry.KINDS):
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
        figs.append(f"<div><dt>libraries</dt><dd>{len(libs)}</dd></div>")
    if boards:
        figs.append(f"<div><dt>boards</dt><dd>{len(boards)}</dd></div>")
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
               "site/content/changes.md": "changes.html",
               "site/content/reproduce.md": "reproduce.html", "site/content/repeats.md": "repeats.html",
               "site/content/compare.html": "compare.html", "site/content/kinds.md": "kinds.html",
               "RESULTS.md": "results.html", "mcp-server/README.md": "mcp-server.html"}
    for k in kinds_registry.KINDS:   # each kind's comparison (built below; here as a link target), results and method
        if k.get("compare_page"):
            pagemap[f"site/content/{k['compare']}"] = k["compare"]
            for pg in (k["results"], k["method"]):
                pagemap[f"site/content/{pg[:-len('.html')]}.md"] = pg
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
    # Each kind's data (site/data/<kind>.json) and the tables of its pages are written from each configuration's own
    # files by its module (site/kinds.json "module"); a page or data file not as it writes them is not built.
    for k in kinds_registry.KINDS:
        if k.get("module"):
            for msg in kinds_registry.hook(k["module"] + ".build_refusals")():
                sys.exit(msg)
    pages = {}
    for src, dst in pagemap.items():
        if src.endswith(".html"):   # the comparison page is built below; in pagemap only as a link target
            continue
        text = strip_embargo(open(os.path.join(ROOT, src)).read())
        nav_on = {"index.html": "index", "method.html": "method", "changes.html": "method", "results.html": "kinds", "kinds.html": "kinds",
                  **{pg: nav for k in kinds_registry.KINDS if k.get("compare_page")
                     for pg, nav in ((k["results"], "kinds"), (k["method"], "method"))},
                  "reproduce.html": "reproduce", "repeats.html": "repeats", "mcp-server.html": ""}.get(
            dst, "reports" if dst.startswith("report-") else "findings")
        title = TITLES.get(dst) or title_of(text, dst)
        body = front(text, c, pagemap) if dst == "index.html" else render(text, src, c, pagemap)
        if dst == "kinds.html":   # the overview: a block per kind, the chooser of which shows
            body = overview(body)
        elif dst in dict(METHOD_KINDS):   # a method page: the kind tabs before its heading
            body = kind_tabs(dst, METHOD_KINDS) + body
        pages[dst] = page(dst, title, body, nav_on, DESCRIPTIONS.get(dst) or describe(text), index=not dst.startswith("report-"))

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
    pages["compare.html"] = page("compare", "Ring buffer benchmark on Cortex-M", (
        compare_page("compare.html", open(os.path.join(SITE, "content/compare.html")).read())
        + f'<script type="application/json" id="libdata" data-repo="{conf()["REPO_URL"]}">{data}</script>'
        + f'<script>{page_script("compare.js")}</script>'), "compare",
        "Compare ring buffer (FIFO) libraries in C, C++ and Rust on Cortex-M0+, M4, M7 and M33: cycles per push and pop, flash, RAM and interrupt stress tests.",
        dataset=("data/libs.json", ["cycles per push", "cycles per pop", "cycles per byte of a 64-byte block",
                                    "cycles of a zero-copy write and read", "flash bytes", "RAM bytes",
                                    "errors in the interrupt stress tests"]))
    # Each kind's comparison (site/kinds.json "compare_page"): site/content/<its page> with its data (site/data/<kind>.json,
    # inline) and its script after site/compare-core.js, all inline, as for the ring buffers.
    for k in kinds_registry.KINDS:
        cp = k.get("compare_page")
        if not cp:
            continue
        kdata = open(os.path.join(SITE, k["data"])).read().replace("</", "<\\/")
        pages[k["compare"]] = page(k["compare"][:-len(".html")], cp["title"], (
            compare_page(k["compare"], open(os.path.join(SITE, "content", k["compare"])).read())
            + f'<script type="application/json" id="{cp["data_id"]}">{kdata}</script>'
            + f'<script>{page_script(cp["js"])}</script>'), "compare", cp["description"], dataset=(k["data"], cp["measured"]))

    # The ring-buffer kind's capability matrix and one page per library (site/capability_pages.py), from the same
    # data as the comparison: a held configuration is not in libs.json, so it has neither a row nor a page.
    libdata = json.load(open(os.path.join(SITE, "data/libs.json")))
    shown = {l["library"] for l in libdata["libs"]}
    wrap, _ = wrap_pages.summary(ROOT, shown)
    # The other kinds' libraries have a page each too, and the ring buffers' their numbers (site/library_pages.py);
    # a kind's results page names its libraries' pages.
    cap = capability_pages.pages(libdata, conf()["REPO_URL"], wrap)
    own = library_pages.pages(ROOT, conf()["REPO_URL"], {n: (capability_pages.slug(n), cap[capability_pages.slug(n)][1]) for n in shown}, findings)
    for name, (title, body, desc) in cap.items():
        if name not in own:
            pages[name] = page(name, title, body, "compare", desc)
    for name, (title, body, desc, *_) in own.items():
        pages[name] = page(name, title, body, "compare", desc)
    for unit_kind, results in UNIT_RESULTS.items():
        line = library_pages.links(own, unit_kind)
        if line:   # above the page's link to the comparison
            first = pages[results].index("<p><strong><a href=\"compare")
            pages[results] = pages[results][:first] + line + pages[results][first:]
    # a comparison's rows lead to their library's page (site/compare-core.js, fold): row key -> page, before its script
    for k in kinds_registry.KINDS:
        rows = library_pages.row_pages(own, k["unit_kind"])
        if rows and k["compare"] in pages:
            # its libraries by name in the page's own text, below the table; a reader without scripts is sent there
            p = pages[k["compare"]].replace(SUGGEST, SUGGEST + library_pages.compared(own, k["unit_kind"]), 1)
            p = p.replace("</p></noscript>", ' The libraries are named <a href="#libraries">below</a>.</p></noscript>', 1)
            at = p.rindex('<script type="application/json"')
            pages[k["compare"]] = p[:at] + f'<script type="application/json" id="libpages">{json.dumps(rows, ensure_ascii=False, sort_keys=True)}</script>' + p[at:]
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
        # the dated reports are left out (noindex); a page with a day in site/lastmod.tsv says when it last changed
        day = last_changed()
        urls = [("", day.get("index.html"))] + [(n, day.get(n)) for n in sorted(pages)
                                                if n not in ("index.html", "404.html") and not n.startswith("report-")]
        files["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                + "".join(f"<url><loc>{html.escape(SITE_URL + '/' + n)}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "")
                                          + "</url>\n" for n, d in urls) + "</urlset>\n")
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
    for name, body in {**pages, **files}.items():
        os.makedirs(os.path.dirname(os.path.join(out, name)), exist_ok=True)
        open(os.path.join(out, name), "w").write(body)
    shutil.copyfile(os.path.join(SITE, "preview.png"), os.path.join(out, "preview.png"))   # what a shared link shows
    print(f"{len(pages)} pages and {len(files)} other file{'s' if len(files) != 1 else ''} written to {out}")


if __name__ == "__main__":
    main()
