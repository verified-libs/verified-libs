// The comparison of the cryptographic primitives (compare-crypto.html; first job SHA-256). Data: the JSON in
// #cryptodata, written by site/crypto_data.py from each configuration's own files (use.json and results/). The parts
// no kind owns are in site/compare-core.js (VL), before this script. One view: one job (primitive), one board, one
// cache, a language filter; per configuration its known answers on the board and on the host, its cycles per byte,
// the cycles of a hash at each length, whole and in pieces (ranges over the placements), and its bytes. Every
// configuration whose use file declares the board shows; one without a result there says "supported, not tested". No
// ranking and no weights: the rows are the configurations by name. State lives in the URL fragment, so a view can be
// linked. mcp-server/cryptotools.py is a port of this script, tested against it (tests/test_parity_crypto.py).
(function () {
  "use strict";
  // the source line as short items in the page's fold "Where these numbers come from" (as the other kinds' pages)
  function setSrc(s) {
    var ul = document.getElementById("cmp-src"), p = s.split(/(\. (?=[A-Z])|; (?=small numbers))/), i, t, li;
    ul.textContent = "";
    for (i = 0; i < p.length; i += 2) {
      t = p[i] + (i + 1 < p.length ? p[i + 1].replace(/ $/, "") : "");
      if (t) { li = document.createElement("li"); li.textContent = t; ul.appendChild(li); }
    }
  }
  var D = JSON.parse(document.getElementById("cryptodata").textContent);
  var REPO = "https://github.com/verified-libs/verified-libs/blob/main/";
  var KEYS = ["prim", "board", "cache", "lang"];
  var NOT_TESTED = "supported, not tested";
  var OP_HEAD = { "one:0": "0 B", "one:64": "64 B", "one:1024": "1024 B", "one:4096": "4096 B",
                  "stream:4096/64": "4096 B in 64-byte pieces", "stream:4096/1": "4096 B in 1-byte pieces" };
  var el = VL.el, $ = function (id) { return document.getElementById(id); };
  var LANGS = [];
  D.configs.forEach(function (c) { if (c.lang && LANGS.indexOf(c.lang) < 0) LANGS.push(c.lang); });
  LANGS.sort();
  function opt(sel, value, text) { var o = el("option", text); o.value = value; sel.appendChild(o); }
  function facts(b) { return D.facts[b] || { name: b }; }
  D.primitives.forEach(function (p) { opt($("cr-prim"), p.id, p.name); });
  D.boards.forEach(function (b) { opt($("cr-board"), b, facts(b).name); });
  opt($("cr-cache"), "on", "on");
  opt($("cr-cache"), "off", "off");
  opt($("cr-lang"), "", "any");
  LANGS.forEach(function (l) { opt($("cr-lang"), l, l); });

  function parse() {
    var h = {};
    String(location.hash || "").replace(/^#/, "").split("&").forEach(function (kv) {
      var p = kv.split("=");
      if (p[0]) h[p[0]] = decodeURIComponent(p[1] || "");
    });
    return h;
  }
  function state() {
    var h = parse(), s = {};
    s.prim = D.primitives.some(function (p) { return p.id === h.prim; }) ? h.prim : D.primitives[0].id;
    s.board = D.boards.indexOf(h.board) >= 0 ? h.board : (D.boards.length ? D.boards[0] : "");
    s.cache = h.cache === "off" ? "off" : "on";
    s.lang = LANGS.indexOf(h.lang) >= 0 ? h.lang : "";
    return s;
  }
  function frag(s) { return "#" + KEYS.map(function (k) { return k + "=" + encodeURIComponent(s[k]); }).join("&"); }
  // a range [lo, hi] as the tables write it (site/kindgen.py rtext): one number where both ends show the same
  function rng(v, d) {
    if (!v) return "–";
    var a = v[0].toFixed(d || 0), b = v[1].toFixed(d || 0);
    return a === b ? a : a + "–" + b;
  }
  function kat(k) {
    if (!k) return "–";
    var p = 0, n = 0;
    k.sets.forEach(function (x) { p += x.passed; n += x.vectors; });
    return p + " of " + n;
  }
  // a configuration's options as built: a sentence, a list, or name=value pairs in the use file's order
  function optText(o) {
    if (!o) return "";
    if (typeof o === "string") return o;
    if (Array.isArray(o)) return o.join(", ");
    return Object.keys(o).map(function (k) { return o[k] === true ? k : k + "=" + o[k]; }).join(", ");
  }
  function bytes(row, k) { return (row.not_tested || []).indexOf("size") >= 0 ? "–" : (row[k] == null ? "?" : String(row[k])); }
  function head(stack) {
    return ["Configuration", "Known answers, this board", "Known answers, host", "Cycles per byte"]
      .concat(D.ops.map(function (o) { return "Cycles, " + OP_HEAD[o]; }))
      .concat(["Flash bytes", "RAM bytes", "Context bytes"]).concat(stack ? ["Stack bytes"] : []);
  }
  function draw() {
    var s = state();
    KEYS.forEach(function (k) { $("cr-" + k).value = s[k]; });
    history.replaceState(null, "", frag(s));
    var byId = {};
    D.configs.forEach(function (c) { byId[c.id] = c; });
    var rows = D.rows.filter(function (r) {
      var c = byId[r.config];
      return r.board === s.board && c.primitive === s.prim && (!s.lang || c.lang === s.lang);
    });
    var stack = rows.some(function (r) { return r.stack_bytes !== undefined; });
    var table = $("cmp-table"), thead = el("thead"), tbody = el("tbody"), htr = el("tr");
    head(stack).forEach(function (h) { htr.appendChild(el("th", h)); });
    thead.appendChild(htr);
    var untested = 0;
    rows.forEach(function (r) {
      var c = byId[r.config], tr = el("tr"), name = el("td");
      if (r.record) { var a = el("a", c.name); a.href = REPO + r.record; name.appendChild(a); }
      else name.appendChild(document.createTextNode(c.name));
      if (c.tools) name.appendChild(el("div", VL.toolsText(c.tools), "sub"));
      if (optText(c.options)) name.appendChild(el("div", optText(c.options), "sub"));
      tr.appendChild(name);
      var all = (r.not_tested || []).length === 3;
      if (all) untested++;
      tr.appendChild(el("td", all ? NOT_TESTED : kat(r.kat)));
      tr.appendChild(el("td", c.host_kat ? kat(c.host_kat) : c.host_known_answers || "–"));
      var cy = (r.cycles || {})[s.cache] || {};
      tr.appendChild(el("td", rng((r.cpb || {})[s.cache], 1)));
      D.ops.forEach(function (o) { tr.appendChild(el("td", rng(cy[o]))); });
      ["flash_bytes", "ram_bytes", "ctx_bytes"].forEach(function (k) { tr.appendChild(el("td", bytes(r, k))); });
      if (stack) tr.appendChild(el("td", r.stack_bytes !== undefined ? String(r.stack_bytes) :
        (r.not_tested || []).indexOf("size") >= 0 ? "–" : "not measured"));
      tr.setAttribute("data-lib", c.library || c.name);
      tbody.appendChild(tr);
    });
    table.textContent = "";
    table.appendChild(thead);
    table.appendChild(tbody);
    var f = facts(s.board);
    $("cmp-note").textContent = s.board ? f.name + (f.core ? ", " + f.core + ", at " + Math.round(f.clock_hz / 1e6) + " MHz" : "") +
      "; the cache " + s.cache + "." + (s.cache === "off" && f.note_cache_off ? " " + f.note_cache_off : "") : "";
    $("cmp-count").textContent = s.board ? rows.length + " configuration" + (rows.length === 1 ? "" : "s") +
      (untested ? " (" + untested + " supported, not tested)" : "") + ", by name; this is not a ranking." :
      "The series has no records yet.";
    VL.fold(tbody, { redo: draw, above: null });
    setSrc(s.board ? "Rows from the records under " + D.source.records + " (commit " + D.source.commits.join(", ") +
      ", toolchain image " + D.source.toolchain_image.join(", ") + ")." : "");
  }
  KEYS.forEach(function (k) {
    $("cr-" + k).addEventListener("change", function () {
      var s = state();
      s[k] = $("cr-" + k).value;
      location.hash = frag(s);
      draw();
    });
  });
  window.addEventListener("hashchange", draw);
  draw();
})();
