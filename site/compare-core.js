// The parts of a comparison page's script that no kind owns (site/build.py puts this file before the page's own
// script, in the same <script>): making elements, numbers in words, a configuration's result by its key, the cell
// rule's two words, a cell's "more", where a result comes from, the library's own sentences, the row's version line
// and its commit and owner lines, a group's heading row, the phone's fold-out row under a row, and the source line in
// short items. A row is a configuration of site/gen_libdata.py's form: its use, its results keyed
// "test|board|mode|cores", its version, commit, tools and owner's mark. Nothing here names a library or a test.
var VL = (function () {
  "use strict";
  function el(tag, text, cls) {
    var e = document.createElement(tag);
    if (text != null) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  }
  function num(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, " "); }
  function toolsText(t) { return /^tools-/.test(t) ? "our tools " + t.slice(6) : t; }
  // the configuration's result of (test, board, mode, cores), or null
  function result(l, test, board, mode, cores) {
    return l.results[[test, board || "", mode || "", String(cores || 1)].join("|")] || null;
  }
  // a cell's "more": a fold under the cell's own lines
  function moreIn(td, items) {
    if (!items.length) return td;
    var det = el("details", null, "libmore"); det.appendChild(el("summary", "more"));
    items.forEach(function (d) { det.appendChild(typeof d === "string" ? el("div", d, "sub") : d); });
    td.appendChild(det); return td;
  }
  // where a result comes from: its file (a link into REPO), its date and tools, and that the runs' records are not in
  // the release where so
  function sourceLine(r, repo) {
    var d = el("div", null, "sub"), a = el("a", r.file);
    a.href = repo + "/" + r.file;
    d.appendChild(document.createTextNode(r.date + (r.tools ? ", " + toolsText(r.tools) : "") + ": "));
    d.appendChild(a);
    if (r.records_in_release === false) d.appendChild(document.createTextNode(" (the runs' records are not in this release)"));
    return d;
  }
  // the cell rule's words for a cell without a value: a test the use file does not declare, and one it declares
  // without a result file
  function na() { var td = el("td"); td.appendChild(el("span", "not applicable", "st st-na")); return td; }
  function nt() { var td = el("td"); td.appendChild(el("span", "not tested", "st st-nt")); return td; }
  // a line of a cell: its label, then its status
  function cellLine(label) {
    var line = el("div", null, "cl");
    if (label) line.appendChild(el("span", label + ": ", "lb"));
    return line;
  }
  // readings [label, where, quote] as "label (where)"; with the library's own sentence: label: “quote” (where), the
  // labels of one sentence at one place together, "; " between them; a sentence once per row (seen), then where only
  function said(items, seen) {
    items = items.map(function (i) { var k = i[2] + "\u0000" + i[1], q = i[2] && !seen[k] ? i[2] : null; return [i[0], i[1], q, k]; });
    items.forEach(function (i) { if (i[2]) seen[i[3]] = true; });
    if (!items.some(function (i) { return i[2]; })) return items.map(function (i) { return i[0] + " (" + i[1] + ")"; }).join(", ");
    var g = [];
    items.forEach(function (i) {
      var h = i[2] && g.filter(function (x) { return x.q === i[2] && x.w === i[1]; })[0];
      if (h) h.n.push(i[0]); else g.push({ n: [i[0]], w: i[1], q: i[2] });
    });
    return g.map(function (x) { return x.n.join(", ") + (x.q ? ": “" + x.q + "”" : "") + " (" + x.w + ")"; }).join("; ");
  }
  // the line under the row's name: its version (else its commit), its tools, the owner's mark
  function versionLine(l) {
    var v = l.version ? l.version.split(", ")[0] : l.commit;
    var d = el("div", v + (l.tools ? " · " + toolsText(l.tools) : "") + (l.own ? " · " : ""), "sub");
    if (l.own) { var oa = el("a", "⚠ owner's library"); oa.href = "method.html#conflict-of-interest"; d.appendChild(oa); }
    return d;
  }
  // in the row's "more": the commit and the version's notes, the owner's mark in full
  function commitLines(l) {
    var out = [], vn = l.version ? l.version.split(", ").slice(1) : [];
    if (l.version) out.push(el("div", "commit " + l.commit + (vn.length ? "; " + vn.join(", ") : ""), "sub"));
    if (l.own) {
      var own = el("div", null, "tag warn"), oa = el("a", "⚠ written by the project owner");
      oa.href = "method.html#conflict-of-interest"; own.appendChild(oa); out.push(own);
    }
    return out;
  }
  // a group's heading row: its text in a block that keeps to the visible width while the table scrolls sideways
  function sepRow(text, span) {
    var tr = el("tr", null, "sep"), td = el("td"), d = el("div", text);
    d.setAttribute("style", "position:sticky;left:6px;max-width:calc(100vw - 48px);white-space:normal");
    td.colSpan = span; td.appendChild(d); tr.appendChild(td);
    return tr;
  }
  // a phone's compact table: the row's other cells in a row under it, each under its column's full name (cols[i][1]),
  // but the name cell and the columns whose key (cols[i][0]) is in stay; then the lines of extra. foldOn: it opens
  // with the "more" at the end of the name's line (vl).
  function foldRow(tr, cols, stay, extra, span) {
    var det = el("tr", null, "det"), dtd = el("td"), dl = el("div", null, "dl");
    Array.prototype.forEach.call(tr.children, function (c, i) {
      if (i === 0 || stay.indexOf(cols[i][0]) >= 0) return;
      var row = el("div", null, "dr"), v = el("div", null, "dv");
      row.appendChild(el("span", cols[i][1], "dk"));
      Array.prototype.forEach.call(c.childNodes, function (n) { v.appendChild(n.cloneNode(true)); });
      row.appendChild(v); dl.appendChild(row);
    });
    extra.forEach(function (d) { dl.appendChild(d); });
    dtd.colSpan = span; dtd.appendChild(dl); det.appendChild(dtd);
    return det;
  }
  function foldOn(vl, det) {
    var lm = vl.children[vl.children.length - 1];
    if (lm && lm.className === "libmore") lm.addEventListener("toggle", function () { det.classList.toggle("on", lm.open); });
  }
  // the source line as short items: at each sentence and before "small numbers" (mcp-server/vlquery.py source_items)
  function srcItems(s) {
    var p = s.split(/(\. (?=[A-Z])|; (?=small numbers))/), out = [];
    for (var i = 0; i < p.length; i += 2) out.push(p[i] + (i + 1 < p.length ? p[i + 1].replace(/ $/, "") : ""));
    return out;
  }
  // A library's rows folded into one (the owner's go, 2026-12-19). The page builds its table as before, in the
  // reader's order, marks each row of a library with data-lib (the library's key; a row of ours has none), then calls
  // fold(tbody, opts) after it has set its count line. A row's fold-out on a phone (tr.det) goes with it. Between two
  // heading rows (tr.sep), a library's first row stands where it stood and its other rows come directly under it, in
  // their order, hidden until the library is unfolded; each carries "k of n", the first the control. The switch above
  // the table gives the table as built (every row, the page's own order) and back: opts.redo draws the page again.
  // Nothing is stored: a reload opens folded. A row with data-keep (a chosen configuration) keeps its library
  // unfolded. opts.above(a, b), where the page marks a score "overlaps above" (a div .ova): whether row b's score
  // overlaps row a's; the mark is set again against the row shown above it.
  var FOLD = { flat: false, open: {} }, PAGES = null;
  // the link to the row's library page, where it makes no row taller: after the link "record" in a row that has that line
  // under its name, else first in the row's "more" (and in its fold-out on a phone), else at the end of the first small
  // line under the name. The pages are the element "libpages", {data-lib: page}, written by site/build.py; without it
  // there is no link.
  function pageLink(u) {
    if (!PAGES) { var p = document.getElementById("libpages"); PAGES = p ? JSON.parse(p.textContent) : {}; }
    if (u.sep || !u.lib || !PAGES.hasOwnProperty(u.lib)) return;
    var nc = u.tr.children[0], lm = nc.querySelector("details.libmore"), dl = u.more.length && u.more[0].querySelector(".dl");
    var rec = Array.prototype.filter.call(nc.children, function (d) { return d.className === "sub" && d.textContent === "record"; })[0];
    var small = rec || nc.querySelector(".sub"), name = nc.firstChild.textContent;
    function link() {
      var a = el("a", "library page");
      a.href = PAGES[u.lib]; a.setAttribute("aria-label", "library page of " + name);
      return a;
    }
    function line() { var d = el("div", null, "sub"); d.appendChild(link()); return d; }
    if (lm && !rec) lm.insertBefore(line(), lm.children[1] || null);
    else if (small) { small.appendChild(document.createTextNode(" · ")); small.appendChild(link()); }
    else nc.appendChild(line());
    if (dl) dl.insertBefore(line(), dl.firstChild);
  }
  function foldSwitch(tb, redo) {
    var box = tb.parentNode.parentNode, sw = document.getElementById("foldsw");
    if (!sw) {
      sw = el("div", null, "foldsw"); sw.id = "foldsw";
      sw.setAttribute("role", "group"); sw.setAttribute("aria-label", "Rows of a library");
      [["fold", "One row per library"], ["flat", "Every row"]].forEach(function (b) {
        var x = el("button", b[1]); x.type = "button"; x.value = b[0];
        x.addEventListener("click", function () { FOLD.flat = b[0] === "flat"; if (sw.redo) sw.redo(); });
        sw.appendChild(x);
      });
      box.parentNode.insertBefore(sw, box);
    }
    sw.redo = redo;
    sw.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", String((x.value === "flat") === FOLD.flat)); });
    return sw;
  }
  function fold(tb, opts) {
    opts = opts || {};
    var units = [], cur = null, seg = "";
    Array.prototype.forEach.call(tb.children, function (tr) {
      if (tr.classList.contains("sep")) { seg = tr.textContent; units.push({ tr: tr, more: [], sep: true }); cur = null; }
      else if (cur && tr.classList.contains("det")) cur.more.push(tr);
      else { cur = { tr: tr, more: [], seg: seg, lib: tr.getAttribute("data-lib") }; units.push(cur); }
    });
    units.forEach(pageLink);
    var groups = {}, keys = [], libs = {};
    units.forEach(function (u) {
      if (u.sep || !u.lib) return;
      var k = u.seg + "\u0000" + u.lib;
      libs[u.lib] = true;
      if (!groups[k]) { groups[k] = []; keys.push(k); }
      groups[k].push(u);
    });
    var many = keys.some(function (k) { return groups[k].length > 1; });
    foldSwitch(tb, opts.redo).hidden = !many;
    // the line counts a library's rows only (our rows, the boards' units and the references are counted by the page)
    var nlib = Object.keys(libs).length, rows = units.filter(function (u) { return !u.sep && u.lib; }).length;
    var cnt = document.getElementById("cmp-count"), base = cnt ? cnt.textContent.replace(/([^.])$/, "$1.") : "";
    function line(shown) {
      if (!cnt || !many) return;
      var ls = nlib + " librar" + (nlib === 1 ? "y" : "ies");
      cnt.textContent = base + (FOLD.flat ? " Every row: " + rows + " rows of " + ls + "."
        : " One row per library: " + ls + ", " + shown + " of their " + rows + " rows shown; “show the other” under a row shows the library’s other rows.");
    }
    if (FOLD.flat || !many) { line(rows); return { libraries: nlib, rows: rows, shown: rows }; }
    keys.forEach(function (k) {
      if (groups[k].slice(1).some(function (u) { return u.tr.hasAttribute("data-keep"); })) FOLD.open[k] = true;
    });
    // the order: each library's rows together, where its first row stands
    var order = [];
    units.forEach(function (u) {
      if (u.sep || !u.lib) order.push(u);
      else if (groups[u.seg + "\u0000" + u.lib][0] === u) groups[u.seg + "\u0000" + u.lib].forEach(function (x) { order.push(x); });
    });
    order.forEach(function (u) { tb.appendChild(u.tr); u.more.forEach(function (d) { tb.appendChild(d); }); });
    function marks() {
      keys.forEach(function (k) {
        var g = groups[k], n = g.length, open = !!FOLD.open[k];
        g.forEach(function (u, j) {
          var old = u.tr.querySelector(".fmark");
          if (old) old.parentNode.removeChild(old);
          // an open group reads as one block: a bar on its rows' name cells, its other rows tinted and indented
          [u.tr].concat(u.more).forEach(function (r) {
            r.classList.toggle("fh", j > 0 && !open);
            r.classList.toggle("fopen", n > 1 && open);
            r.classList.toggle("fmem", n > 1 && open && j > 0);
          });
          if (n < 2) return;
          var m = el("div", (j + 1) + " of " + n, "sub fmark");
          if (j === 0) {
            // the control: a button with its sign (not read out), under the name line
            var b = el("button", null, "fbtn"), sign = el("span", open ? "\u25be" : "\u25b8", "fsign");
            sign.setAttribute("aria-hidden", "true");
            b.appendChild(sign);
            b.appendChild(document.createTextNode((open ? "hide the other " : "show the other ") + (n === 2 ? "row" : (n - 1) + " rows")));
            b.type = "button";
            b.setAttribute("aria-expanded", String(open));
            b.addEventListener("click", function () {
              FOLD.open[k] = !FOLD.open[k]; marks();
              var nb = g[0].tr.querySelector(".fbtn"); if (nb) nb.focus();
            });
            m.appendChild(document.createTextNode(" · ")); m.appendChild(b);
          }
          var nc = u.tr.children[0];
          nc.insertBefore(m, nc.childNodes[1] || null);
        });
      });
      if (opts.above) {
        var prev = null;
        Array.prototype.forEach.call(tb.children, function (tr) {
          if (tr.classList.contains("sep")) { prev = null; return; }
          var sc = tr.querySelector(".score");
          if (tr.classList.contains("det") || tr.classList.contains("fh") || !sc) return;
          var ov = sc.querySelector(".ova");
          if (ov) sc.removeChild(ov);
          if (prev && opts.above(prev, tr)) sc.appendChild(el("div", "overlaps above", "sub ova"));
          prev = tr;
        });
      }
      var shown = units.filter(function (u) { return !u.sep && u.lib && !u.tr.classList.contains("fh"); }).length;
      line(shown);
      return shown;
    }
    var shown = marks();
    return { libraries: nlib, rows: rows, shown: shown };
  }
  return { el: el, num: num, toolsText: toolsText, result: result, moreIn: moreIn, sourceLine: sourceLine, na: na, nt: nt,
           cellLine: cellLine, said: said, versionLine: versionLine, commitLines: commitLines, sepRow: sepRow,
           foldRow: foldRow, foldOn: foldOn, srcItems: srcItems, fold: fold };
})();
