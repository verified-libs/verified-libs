// The comparison of the software-timers kind (compare-timers.html). Data: the JSON in #timersdata, written by
// site/timers_data.py from records/timers-isr. No external code. State lives in the URL fragment, so a view can be
// linked. No score and no ranking: the rows are in the order of the configuration list; a cell keeps the class its
// library's documentation gives it (within: passed or a finding; outside: only what was observed; ours; our
// controls). mcp-server/timersquery.py is a port of this script, tested against it.
(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("timersdata").textContent);
  var REPO = "https://github.com/verified-libs/verified-libs/blob/main/";
  var ALL = "*";
  var KEYS = ["board", "config", "lang", "class"];
  var $ = function (id) { return document.getElementById(id); };

  function el(tag, text) { var n = document.createElement(tag); if (text !== undefined) n.textContent = text; return n; }
  function opt(sel, value, text) { var o = el("option", text); o.value = value; sel.appendChild(o); }
  D.boards.forEach(function (b) { opt($("tm-board"), b.name, b.name + (b.preview ? " (preview)" : "")); });
  opt($("tm-board"), ALL, "every board (one configuration)");
  D.configs.forEach(function (c) { opt($("tm-config"), c.adapter, c.name); });

  function lang(c) { return /\(Rust\)$/.test(c.name) ? "Rust" : "C"; }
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
    s.board = h.board !== undefined ? h.board : (D.boards.length ? D.boards[0].name : "");
    s.config = h.config !== undefined ? h.config : (D.configs.length ? D.configs[0].adapter : "");
    s.lang = h.lang || "";
    s["class"] = h["class"] || "";
    return s;
  }
  function frag(s) { return "#" + KEYS.map(function (k) { return k + "=" + encodeURIComponent(s[k]); }).join("&"); }
  function keep(s, c, cell) {
    if (s.lang && lang(c) !== s.lang) return false;
    if (!s["class"]) return true;
    if (!cell) return false;
    var ks = [cell.S1["class"], cell.S2["class"]];
    return s["class"] === "ours" ? (ks.indexOf("ours") >= 0 || ks.indexOf("control") >= 0) : ks.indexOf(s["class"]) >= 0;
  }
  function row(first, cell) {
    var tr = el("tr");
    tr.appendChild(el("td", first));
    tr.appendChild(el("td", cell ? cell.S1.text : "–"));
    tr.appendChild(el("td", cell ? cell.S2.text : "–"));
    tr.appendChild(el("td", cell ? cell.wait : "–"));
    tr.appendChild(el("td", cell ? cell.coverage : "–"));
    var td = el("td");
    if (cell && cell.record) {
      var a = el("a", "record");
      a.href = REPO + cell.record;
      td.appendChild(a);
    }
    tr.appendChild(td);
    return tr;
  }
  var HEAD = ["S1: the timer interrupt runs the expiry", "S2: the interrupt starts or stops",
              "Longest wait of an interrupt, cache off / on (cycles)", "Instructions reached by an interrupt", ""];
  function sweep(bd) {
    return bd.n_max === 100 ? "1, 10 and 100 pending alarms" : bd.n_max === 1 ? "1 pending alarm only" : "up to " + bd.n_max + " pending alarms";
  }
  function draw() {
    var s = state();
    KEYS.forEach(function (k) { $("tm-" + k).value = s[k]; });
    history.replaceState(null, "", frag(s));
    var table = $("cmp-table"), thead = el("thead"), tbody = el("tbody"), htr = el("tr"), n = 0, note = "";
    htr.appendChild(el("th", s.board === ALL ? "Board" : "Configuration"));
    HEAD.forEach(function (h) { htr.appendChild(el("th", h)); });
    thead.appendChild(htr);
    if (s.board === ALL) {
      var c = D.configs.filter(function (x) { return x.adapter === s.config; })[0];
      if (c) {
        D.boards.forEach(function (bd) {
          var cell = (D.cells[bd.name] || {})[c.adapter];
          if (!keep(s, c, cell)) return;
          n++;
          tbody.appendChild(row(bd.name + (bd.n_max === 1 ? " (1 pending alarm)" : ""), cell));
        });
        note = c.name + " on every board.";
      }
    } else {
      var bd = D.boards.filter(function (x) { return x.name === s.board; })[0];
      D.configs.forEach(function (c) {
        var cell = (D.cells[s.board] || {})[c.adapter];
        if (!keep(s, c, cell)) return;
        n++;
        tbody.appendChild(row(c.name, cell));
      });
      if (bd) note = bd.desc + " at " + bd.mhz + " MHz; the sweep at " + sweep(bd) + ", the cache off and on." +
        (bd.preview ? " Preview: these rows are from the smoke runs, not the series." : "");
    }
    table.textContent = "";
    table.appendChild(thead);
    table.appendChild(tbody);
    $("cmp-note").textContent = note;
    $("cmp-count").textContent = D.boards.length ? n + " row" + (n === 1 ? "" : "s") : "The series has no records yet.";
    $("cmp-src").textContent = "Rows from the records under records/timers-isr (" + D.series + ").";
  }
  KEYS.forEach(function (k) {
    $("tm-" + k).addEventListener("change", function () {
      var s = state();
      s[k] = $("tm-" + k).value;
      location.hash = frag(s);
      draw();
    });
  });
  $("tm-reset").addEventListener("click", function () { location.hash = ""; draw(); });
  window.addEventListener("hashchange", draw);
  draw();
})();
