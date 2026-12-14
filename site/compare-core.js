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
  function toolsText(t) { return /^tools-/.test(t) ? "tools " + t.slice(6) : t; }
  // a dated placed record's own date and tools, beside its link: "2026-12-13, tools v1.18.1" (tools_version.dated_text)
  function datedText(d) { return d.date + ", " + toolsText(d.tools); }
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
  return { el: el, num: num, toolsText: toolsText, datedText: datedText, result: result, moreIn: moreIn, sourceLine: sourceLine, na: na, nt: nt,
           cellLine: cellLine, said: said, versionLine: versionLine, commitLines: commitLines, sepRow: sepRow,
           foldRow: foldRow, foldOn: foldOn, srcItems: srcItems };
})();
