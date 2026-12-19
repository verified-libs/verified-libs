// The comparison of the Protocol Buffers kind (compare-protobuf.html). Data: the JSON in #protobufdata, written by
// site/protobuf_data.py from each configuration's own files (use.json and results/). The parts no kind owns are in
// site/compare-core.js (VL), before this script. One view: one board, one message, one cache; per
// configuration that claims the message, its licence, bytes, stack, the cycles of encode and of decode-then-read, and
// the checks on the board. State lives in the URL fragment, so a view can be linked. No ranking of ours: without
// weights the rows are the libraries by name; with the reader's weights they are ordered by a score
// that is a range, as the numbers are, and a score that overlaps the one above it is marked, as on the other pages.
// The checks are a column, never part of a score. Our reference has no score and stays last.
// mcp-server/protobufquery.py is a port of this script, tested against it.
(function () {
  "use strict";
  // the source line as short items in the page's fold "Where these numbers come from": at each sentence and before
  // "small numbers" (site/compare.js srcItems, mcp-server/vlquery.py split_source)
  function setSrc(s) {
    var ul = document.getElementById("cmp-src"), p = s.split(/(\. (?=[A-Z])|; (?=small numbers))/), i, t, li;
    ul.textContent = "";
    for (i = 0; i < p.length; i += 2) {
      t = p[i] + (i + 1 < p.length ? p[i + 1].replace(/ $/, "") : "");
      if (t) { li = document.createElement("li"); li.textContent = t; ul.appendChild(li); }
    }
  }
  var D = JSON.parse(document.getElementById("protobufdata").textContent);
  var REPO = "https://github.com/verified-libs/verified-libs/blob/main/";
  var KEYS = ["board", "msg", "cache", "lang"];
  var WEIGHTS = [{ id: "flash", label: "Flash bytes", parts: ["flash"] },
                 { id: "ram", label: "Static RAM bytes", parts: ["ram"] },
                 { id: "stack", label: "Stack bytes (encode and decode)", parts: ["stack_encode", "stack_decode"] },
                 { id: "encode", label: "Cycles, encode", parts: ["encode"] },
                 { id: "decode", label: "Cycles, decode then read", parts: ["decode"] }];
  var TONE = { ok: "v-ok", note: "v-note", bad: "v-bad" };
  var $ = function (id) { return document.getElementById(id); };
  // the tools tag as the page shows it: "tools v1.0" for tools-v1.0 (site/tools_version.py shown())
  var toolsText = VL.toolsText;
  function el(tag, text) { var n = document.createElement(tag); if (text !== undefined) n.textContent = text; return n; }
  function opt(sel, value, text) { var o = el("option", text); o.value = value; sel.appendChild(o); }
  // a check's cell: its text, the verdict's words in a badge of its colour (site/verdicts.py), never the colour alone
  function verdictDiv(v) {
    var d = el("div");
    if (!v.tone || !TONE[v.tone] || !v.badge) { d.textContent = v.text; return d; }
    var i = v.badge[0], j = v.badge[1], b = el("span", v.text.slice(i, j));
    b.className = TONE[v.tone];
    if (i > 0) d.appendChild(document.createTextNode(v.text.slice(0, i)));
    d.appendChild(b);
    if (j < v.text.length) d.appendChild(document.createTextNode(v.text.slice(j)));
    return d;
  }
  D.boards.forEach(function (b) { opt($("pb-board"), b.name, b.name); });
  D.msgs.forEach(function (m) { opt($("pb-msg"), m.id, m.name); });
  opt($("pb-cache"), "on", "on");
  opt($("pb-cache"), "off", "off");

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
    s.board = D.boards.some(function (b) { return b.name === h.board; }) ? h.board : (D.boards.length ? D.boards[0].name : "");
    s.msg = D.msgs.some(function (m) { return m.id === h.msg; }) ? h.msg : D.msgs[0].id;
    s.cache = h.cache === "off" ? "off" : "on";
    s.lang = h.lang === "C" || h.lang === "C++" || h.lang === "Rust" ? h.lang : "";
    s.w = {};
    WEIGHTS.forEach(function (m) { s.w[m.id] = 0; });
    // an address with more values than there are weights is of another set of weights: no weights, not a guess
    if (h.w !== undefined && h.w.split(",").length <= WEIGHTS.length) h.w.split(",").forEach(function (x, i) {
      s.w[WEIGHTS[i].id] = Math.max(0, Math.min(10, parseInt(x, 10) || 0));
    });
    return s;
  }
  function weighted(s) { return WEIGHTS.some(function (m) { return s.w[m.id] > 0; }); }
  function frag(s) {
    return "#" + KEYS.map(function (k) { return k + "=" + encodeURIComponent(s[k]); }).join("&") +
      (weighted(s) ? "&w=" + WEIGHTS.map(function (m) { return s.w[m.id]; }).join(",") : "");
  }
  function board(s) { return D.boards.filter(function (b) { return b.name === s.board; })[0] || null; }
  function msgName(id) { return D.msgs.filter(function (m) { return m.id === id; })[0].name; }
  // A row's value of each part of a weight as a range [lower end, upper end], null where it has none.
  function valuesOf(row, s) {
    var c = ((row.cycles || {})[s.cache] || {})[s.msg] || {}, st = (row.stack || {})[s.msg] || {}, z = row.sizes;
    return { flash: z ? [z.flash, z.flash] : null, ram: z ? [z.ram_static, z.ram_static] : null,
             stack_encode: st.encode !== undefined ? [st.encode, st.encode] : null,
             stack_decode: st.decode !== undefined ? [st.decode, st.decode] : null,
             encode: c.encode ? c.encode.range : null, decode: c.decode ? c.decode.range : null };
  }
  // The score (smallest value / own value, weighted mean x 100) as a range, as compare-timers.js; a part a row has
  // no value for is left out of its group's mean, and a group with none counts 0.
  function score(xs, s) {
    var wsum = WEIGHTS.reduce(function (a, m) { return a + s.w[m.id]; }, 0), best = {};
    xs.forEach(function (x) { x.v = valuesOf(x.row, s); });
    WEIGHTS.forEach(function (m) {
      m.parts.forEach(function (p) {
        xs.forEach(function (x) {
          var v = x.v[p];
          if (v && v[0] > 0 && (best[p] === undefined || v[0] < best[p])) best[p] = v[0];
        });
      });
    });
    xs.forEach(function (x) {
      var lo = 0, hi = 0;
      WEIGHTS.forEach(function (m) {
        if (!s.w[m.id]) return;
        var glo = 0, ghi = 0, n = 0;
        m.parts.forEach(function (p) {
          var v = x.v[p];
          if (!v || !(v[0] > 0)) return;
          glo += best[p] / v[1];
          ghi += best[p] / v[0];
          n++;
        });
        if (!n) return;
        lo += s.w[m.id] * glo / n;
        hi += s.w[m.id] * ghi / n;
      });
      x.score = [100 * lo / wsum, 100 * hi / wsum];
    });
  }
  function overlap(a, b) { return !!a && !!b && a[0] <= b[1] && b[0] <= a[1]; }
  function dec1(n) { return n.toFixed(1); }
  function scoreText(r) { var a = dec1(r[0]), b = dec1(r[1]); return a === b ? a : a + "–" + b; }
  var HEAD = ["Licence", "Flash (bytes)", "Static RAM (bytes)", "Stack, encode / decode (bytes)", "Encode (cycles)",
              "Decode, then read (cycles)", "Checks", ""];
  function cyc(row, s, op) {
    var c = ((row.cycles || {})[s.cache] || {})[s.msg];
    return c && c[op] ? c[op].text : "–";
  }
  // a check with a label before its text, the badge moved with it
  function labelled(label, v) {
    return { text: label + v.text, tone: v.tone, badge: v.badge ? [v.badge[0] + label.length, v.badge[1] + label.length] : null };
  }
  function stackText(st) { return st ? st.encode + " / " + st.decode : "–"; }
  function recordCell(rec, dated) {
    var td = el("td");
    if (rec) { var a = el("a", "record"); a.href = REPO + rec; td.appendChild(a); }
    if (rec && dated) td.appendChild(document.createTextNode(" (" + VL.datedText(dated) + ")"));
    return td;
  }
  function libRow(c, row, s, sc) {
    var tr = el("tr"), name = el("td"), a = el("a", c.name);
    a.href = c.url;
    name.appendChild(a);
    if (c.note) { var nd = el("div", c.note); nd.className = "sub"; name.appendChild(nd); }
    if (c.tools) { var tv = el("div", toolsText(c.tools)); tv.className = "sub"; name.appendChild(tv); }
    // its "more": what it documents of each point, the library's own words in quotation marks and ours as they are,
    // each with where; then the method notes on its own documented rules
    var seen = {};
    VL.moreIn(name, (c.claims || []).map(function (p) {
      var lb = p.name + " (" + p["class"] + ")", d;
      if (p.quote) d = el("div", VL.said([[lb, p.where, p.quote.replace(/`/g, "")]], seen) + (p.note ? "; ours: " + p.note.text : ""));
      else d = el("div", lb + (p.note ? ": " + p.note.text + (p.note.where && p.note.text.indexOf(p.note.where) < 0 ? " (" + p.note.where + ")" : "") : ""));
      d.className = "tag"; return d;
    }).concat((c.method_notes || []).map(function (n) {
      var d = el("div", n.text + (n.text.indexOf(n.where) >= 0 ? "" : " (" + n.where + ")")); d.className = "sub"; return d; })));
    tr.appendChild(name);
    if (sc) tr.appendChild(sc);
    var lic = el("td", c.licence);
    if (c.licence_note) { var ln = el("div", c.licence_note); ln.className = "sub"; lic.appendChild(ln); }
    tr.appendChild(lic);
    tr.appendChild(el("td", String(row.sizes.flash)));
    tr.appendChild(el("td", String(row.sizes.ram_static)));
    tr.appendChild(el("td", stackText(row.stack[s.msg])));
    tr.appendChild(el("td", cyc(row, s, "encode")));
    tr.appendChild(el("td", cyc(row, s, "decode")));
    var ck = el("td");
    ck.appendChild(verdictDiv(labelled("guard words: ", row.checks.guards)));
    ck.appendChild(verdictDiv(labelled("read check: ", row.checks.read)));
    if (c.host) ck.appendChild(verdictDiv(labelled("host tests: ", c.host.summary)));
    tr.appendChild(ck);
    tr.appendChild(recordCell(row.record, row.dated));
    return tr;
  }
  function refRow(b, s, scored) {
    var tr = el("tr"), r = ((b.reference || {})[s.cache] || {})[s.msg] || {};
    tr.appendChild(el("td", D.ref_name + ", timed in the same images"));
    if (scored) tr.appendChild(el("td", "–"));
    tr.appendChild(el("td", "MIT"));
    tr.appendChild(el("td", "–"));
    tr.appendChild(el("td", "–"));
    tr.appendChild(el("td", stackText((b.reference_stack || {})[s.msg])));
    tr.appendChild(el("td", r.encode ? r.encode.text : "–"));
    tr.appendChild(el("td", r.decode ? r.decode.text : "–"));
    tr.appendChild(el("td", "–"));
    tr.appendChild(el("td"));
    return tr;
  }
  function draw() {
    var s = state();
    KEYS.forEach(function (k) { $("pb-" + k).value = s[k]; });
    history.replaceState(null, "", frag(s));
    var b = board(s), table = $("cmp-table"), thead = el("thead"), tbody = el("tbody"), htr = el("tr"), xs = [], not = [];
    var scored = weighted(s);
    htr.appendChild(el("th", "Configuration"));
    if (scored) htr.appendChild(el("th", "Score (your weights)"));
    HEAD.forEach(function (h) { htr.appendChild(el("th", h)); });
    thead.appendChild(htr);
    if (b) D.configs.forEach(function (c, i) {
      var row = b.rows[c.adapter];
      if (!row || (s.lang && c.lang !== s.lang)) return;
      if (row.supported.indexOf(s.msg) < 0) { not.push(c.name); return; }
      xs.push({ c: c, i: i, row: row });
    });
    if (scored) {
      score(xs, s);
      xs.sort(function (a, b2) { var d = b2.score[1] - a.score[1]; return (d > 0) - (d < 0) || a.i - b2.i; });
    }
    xs.forEach(function (x, j) {
      var sc = null;
      if (scored) {
        sc = el("td", scoreText(x.score));
        sc.className = "n score";
        if (j > 0 && overlap(xs[j - 1].score, x.score)) { var ov = el("div", "overlaps above"); ov.className = "sub ova"; sc.appendChild(ov); }
      }
      var tr = libRow(x.c, x.row, s, sc);
      tr.vlx = x;
      tr.setAttribute("data-lib", x.c.library || x.c.name);   // each configuration is a library of its own today
      tbody.appendChild(tr);
    });
    if (b) tbody.appendChild(refRow(b, s, scored));
    table.textContent = "";
    table.appendChild(thead);
    table.appendChild(tbody);
    $("cmp-note").textContent = b ? b.name + ", " + b.core + ", at " + b.mhz + " MHz; " + msgName(s.msg) + ", the cache " +
      s.cache + "." : "";
    var more = not.length ? "Not claimed by " + not.join(", ") + ": not compared on this message." : "";
    $("cmp-note-more").textContent = more;
    $("cmp-note-more-p").hidden = !more;
    $("cmp-count").textContent = b ? xs.length + " row" + (xs.length === 1 ? "" : "s") + " and our reference, " +
      (scored ? "ordered by the score of your weights, its highest end first; a score marked “overlaps above” is not " +
                "told apart from the row above by this series" :
                "the libraries by name; this is not a ranking") + "." : "The series has no records yet.";
    VL.fold(tbody, { redo: draw, above: scored ? function (a, b) { return overlap(a.vlx.score, b.vlx.score); } : null });
    WEIGHTS.forEach(function (m) { $("w-" + m.id).value = s.w[m.id]; $("wv-" + m.id).textContent = s.w[m.id]; });
    setSrc(b ? "Rows from the records under records/protobuf (commit " + b.commits.join(", ") +
      (b.measure ? ", measure " + b.measure : "") +
      ", toolchain image " + b.toolchain_image + ")." : "");
  }
  KEYS.forEach(function (k) {
    $("pb-" + k).addEventListener("change", function () {
      var s = state();
      s[k] = $("pb-" + k).value;
      location.hash = frag(s);
      draw();
    });
  });
  WEIGHTS.forEach(function (m) {
    var lab = el("label"), inp = el("input"), out = el("output", "0");
    lab.className = "w";
    lab.appendChild(el("span", m.label));
    inp.type = "range"; inp.min = 0; inp.max = 10; inp.step = 1; inp.id = "w-" + m.id; out.id = "wv-" + m.id;
    inp.addEventListener("input", function () {
      var s = state();
      s.w[m.id] = parseInt(inp.value, 10);
      location.hash = frag(s);
      draw();
    });
    lab.appendChild(inp); lab.appendChild(out); $("pb-weights").appendChild(lab);
  });
  $("pb-reset").addEventListener("click", function () { location.hash = ""; draw(); });
  window.addEventListener("hashchange", draw);
  draw();
})();
