// The comparison of the cryptographic primitives (compare-crypto.html; first job SHA-256). Data: the JSON in
// #cryptodata, written by site/crypto_data.py from each configuration's own files (use.json and results/). The parts
// no kind owns are in site/compare-core.js (VL), before this script. One view: one job (primitive), one board, one
// cache, the filters; per configuration its licence, its known answers on the board and on the host, its cycles per
// byte, the cycles of a hash at each length, whole and in pieces (ranges over the placements), and its bytes. Every
// configuration whose use file declares the board shows; one without a result there says "supported, not tested". The
// filters and the weights are the data's ("filters", "weights"): a filter with one value on the board is left out. No
// ranking of ours: without weights the rows are the configurations by name; with the reader's weights they are ordered
// by a score that is a range, as the numbers are, and a score that overlaps the one above it is marked; a row without
// results has no score and stands last. State lives in the URL fragment, so a view can be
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
  var KEYS = ["prim", "board", "cache", "lang"];   // always in the address; the other filters and the weights when set
  var FILTERS = D.filters.map(function (f) { return f.key; }), WEIGHTS = D.weights;
  // the words for what a row of a job with a table per direction (site/crypto_data.py "tables"; the choice "dir") says
  // beside its numbers (site/crypto_tables.py and cryptotools.py have the same)
  var IN_CALL = "in each call", NOT_BUILT = "not in this build", NOT_TIMED = "not timed";
  var NOT_TIMED_NOTE = "not timed: one call may take more than 4,294,967,295 cycles, the most our program counts";
  var TIMED_IN = { "in-place": "in place", "separate": "separate buffers" };
  var TAG_BY = { "library": "the library", "library-call": "the library, in a call of its own", "adapter": "our adapter" };
  var NOT_TESTED = "supported, not tested", NOT_MEASURED = "not measured";
  var OP_HEAD = { "one:0": "0 B", "one:64": "64 B", "one:1024": "1024 B", "one:4096": "4096 B",
                  "stream:4096/64": "4096 B in 64-byte pieces", "stream:4096/1": "4096 B in 1-byte pieces" };
  var el = VL.el, $ = function (id) { return document.getElementById(id); };
  var BY = {};
  D.configs.forEach(function (c) { BY[c.id] = c; });
  function opt(sel, value, text) { var o = el("option", text); o.value = value; sel.appendChild(o); }
  function facts(b) { return D.facts[b] || { name: b }; }
  D.primitives.forEach(function (p) { opt($("cr-prim"), p.id, p.name); });
  D.boards.forEach(function (b) { opt($("cr-board"), b, facts(b).name); });
  opt($("cr-cache"), "on", "on");
  opt($("cr-cache"), "off", "off");
  function tables(prim) { return D.primitives.filter(function (p) { return p.id === prim; })[0].tables || null; }
  D.primitives.some(function (p) {
    (p.tables || []).forEach(function (t) { opt($("cr-dir"), t.id, t.name); });
    return p.tables;
  });
  var SHOWN = {};   // per filter, a value's words where they are not the value itself
  D.filters.forEach(function (f) {
    SHOWN[f.key] = f.shown;
    var lab = el("label", f.name + " ", "chip"), sel = $("cr-" + f.key) || el("select");
    sel.id = "cr-" + f.key; lab.id = "cr-" + f.key + "-l"; lab.appendChild(sel); $("cr-filters").appendChild(lab);
  });
  WEIGHTS.forEach(function (m) {
    var lab = el("label", null, "w"), inp = el("input"), out = el("output", "0");
    var nm = el("span", m.name);
    nm.id = "wn-" + m.id; lab.id = "wl-" + m.id; lab.appendChild(nm);
    inp.type = "range"; inp.min = 0; inp.max = 10; inp.step = 1; inp.id = "w-" + m.id; out.id = "wv-" + m.id;
    lab.appendChild(inp); lab.appendChild(out); $("cr-weights").appendChild(lab);
  });

  function parse() {
    var h = {};
    String(location.hash || "").replace(/^#/, "").split("&").forEach(function (kv) {
      var p = kv.split("=");
      if (p[0]) h[p[0]] = decodeURIComponent(p[1] || "");
    });
    return h;
  }
  // the configurations of a job with a row on a board, and the values of a filter among them, by name
  function rowsOf(s) { return D.rows.filter(function (r) { return r.board === s.board && BY[r.config].primitive === s.prim; }); }
  function valuesOf(s, key) {
    var out = [];
    rowsOf(s).forEach(function (r) { (BY[r.config].filters[key] || []).forEach(function (v) { if (out.indexOf(v) < 0) out.push(v); }); });
    return out.sort();
  }
  function state() {
    var h = parse(), s = {};
    s.prim = D.primitives.some(function (p) { return p.id === h.prim; }) ? h.prim : D.primitives[0].id;
    s.board = D.boards.indexOf(h.board) >= 0 ? h.board : (D.boards.length ? D.boards[0] : "");
    s.cache = h.cache === "off" ? "off" : "on";
    FILTERS.forEach(function (k) { var vs = valuesOf(s, k); s[k] = vs.length > 1 && vs.indexOf(h[k]) >= 0 ? h[k] : ""; });
    var ts = tables(s.prim);
    if (ts) s.dir = ts.some(function (t) { return t.id === h.dir; }) ? h.dir : ts[0].id;
    s.w = {};
    WEIGHTS.forEach(function (m) { s.w[m.id] = 0; });
    if (h.w !== undefined) h.w.split(",").forEach(function (x, i) {
      if (WEIGHTS[i]) s.w[WEIGHTS[i].id] = Math.max(0, Math.min(10, parseInt(x, 10) || 0));
    });
    var mine = tableOf(s).weights;   // a weight the table has no value for does nothing there
    WEIGHTS.forEach(function (m) { if (!mine.some(function (x) { return x.id === m.id; })) s.w[m.id] = 0; });
    return s;
  }
  // the table of the view: its operations with their heads, where its cycles per byte stand, and its weights
  function tableOf(s) {
    var ts = tables(s.prim);
    return ts ? ts.filter(function (t) { return t.id === s.dir; })[0]
      : { id: null, cpb: "cpb", ops: D.ops.map(function (o) { return [o, OP_HEAD[o]]; }), weights: WEIGHTS };
  }
  function refused(r, c) {
    var seen = (r.kat || {}).refused_output;
    return seen ? seen + (c.after_refusal === seen ? ", as documented" :
      c.after_refusal === "undefined" ? "; documented as undefined" : "; the library does not say") : "–";
  }
  function untimed(r, op, cache) { return ((r.not_timed || {})[cache] || []).indexOf(op) >= 0; }
  // the cell of a timed operation
  function cyclesText(r, c, op, cache) {
    if (op.indexOf("256") >= 0 && c.key_lens && c.key_lens.indexOf(32) < 0) return c.keys_limited ? NOT_BUILT : "–";
    if (/^setup/.test(op) && c.key_setup === false) return IN_CALL;
    return untimed(r, op, cache) ? NOT_TIMED : rng(((r.cycles || {})[cache] || {})[op]);
  }
  // the note at a library whose code uses C in a way the C standard does not define, every answer right; one sentence for
  // the places that have the same words
  function cNote(c) {
    var at = [];
    ((c.host_kat || {}).not_defined_by_c || []).forEach(function (x) {
      var one = at.filter(function (y) { return y.what === x.what && (y.compiler || "") === (x.compiler || ""); })[0];
      if (!one) at.push(one = {what: x.what, compiler: x.compiler, places: []});
      one.places.push(x.file + ":" + x.lines.join(", "));
    });
    return at.map(function (x) {
      return "Its code " + x.what + " (" + x.places.join("; ") + "), which the C standard does not define. " +
        "Every answer was right in all our builds" + (x.compiler ? ", and " + x.compiler + "." : ".");
    }).join(" ");
  }
  // what else the use file says of the implementation the row is
  var OWN = "A size or a speed in these notes is the library\u2019s own statement.";
  function placed(n) {   // a note with its place, a link where that is a web address
    var web = /^https:\/\//.test(n.where), d = el("div", n.text + " (" + (web ? "" : n.where + ")"), "sub");
    if (web) {
      var a = el("a", n.where.slice(8));
      a.href = n.where; d.appendChild(a); d.appendChild(document.createTextNode(")"));
    }
    return d;
  }
  // the use file's notes, folded; the build's note first, but where the row has no numbers: there it stands open under
  // the name and says why
  function builtNotes(c, open) {
    var d = el("details", null, "libmore");
    d.appendChild(el("summary", "what was built and timed"));
    if (c.build_note && !open) d.appendChild(placed(c.build_note));
    if (c.keys) d.appendChild(el("div", "Keys in this build: " + c.keys + ".", "sub"));
    if (c.notes.length) d.appendChild(el("div", OWN, "sub"));
    c.notes.forEach(function (n) { d.appendChild(placed(n)); });
    return d;
  }
  function weighted(s) { return WEIGHTS.some(function (m) { return s.w[m.id] > 0; }); }
  function frag(s) {
    var more = FILTERS.filter(function (k) { return KEYS.indexOf(k) < 0 && s[k]; });
    return "#" + KEYS.concat(more).map(function (k) { return k + "=" + encodeURIComponent(s[k]); }).join("&") +
      (s.dir ? "&dir=" + s.dir : "") + (weighted(s) ? "&w=" + WEIGHTS.map(function (m) { return s.w[m.id]; }).join(",") : "");
  }
  // a row's value of a weight as a range [lower end, upper end]; bytes are exact; null where it has none
  function valueOf(r, m, cache) {
    var v = m.of[0] === "cycles" ? ((r.cycles || {})[cache] || {})[m.of[1]] : /^cpb/.test(m.of[0]) ? (r[m.of[0]] || {})[cache] : r[m.of[0]];
    return v == null ? null : typeof v === "number" ? [v, v] : v;
  }
  // The score as on the other comparison pages (smallest value / own value, weighted mean x 100), as a range; a value
  // that is missing counts 0; a row without any result has no score.
  function score(xs, s) {
    var WS = tableOf(s).weights, wsum = WS.reduce(function (a, m) { return a + s.w[m.id]; }, 0), best = {};
    xs = xs.filter(function (x) { return (x.r.not_tested || []).length < 3; });
    WS.forEach(function (m) {
      xs.forEach(function (x) {
        var v = valueOf(x.r, m, s.cache);
        if (v && v[0] > 0 && (best[m.id] == null || v[0] < best[m.id])) best[m.id] = v[0];
      });
    });
    xs.forEach(function (x) {
      var lo = 0, hi = 0;
      WS.forEach(function (m) {
        var v = valueOf(x.r, m, s.cache);
        if (!s.w[m.id] || !v || !(v[0] > 0)) return;
        lo += s.w[m.id] * best[m.id] / v[1];
        hi += s.w[m.id] * best[m.id] / v[0];
      });
      x.score = [100 * lo / wsum, 100 * hi / wsum];
    });
  }
  function overlap(a, b) { return !!a && !!b && a[0] <= b[1] && b[0] <= a[1]; }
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
  function head(tab, stream, stack, wd) {
    return ["Configuration"].concat(wd ? ["Score (your weights)"] : []).concat(["Licence", "Known answers, this board", "Known answers, host", "Cycles per byte"])
      .concat(tab.ops.map(function (o) { return "Cycles, " + o[1]; }))
      .concat(tab.id ? ["Timed in"] : []).concat(tab.aes_tables ? ["AES tables"] : []).concat(tab.id === "open" ? ["Tag compared by", "Output after a refused tag"] : [])
      .concat(["Flash bytes", "RAM bytes", "Context bytes"]).concat(stream ? ["Streamed context bytes"] : []).concat(stack ? ["Stack bytes"] : []);
  }
  function draw() {
    var s = state(), wd = weighted(s);
    FILTERS.forEach(function (k) {   // a filter with one value on the board is left out
      var sel = $("cr-" + k), vs = valuesOf(s, k);
      sel.textContent = "";
      opt(sel, "", "any");
      vs.forEach(function (v) { opt(sel, v, (SHOWN[k] || {})[v] || v); });
      $("cr-" + k + "-l").hidden = vs.length < 2;
    });
    KEYS.concat(FILTERS).forEach(function (k) { $("cr-" + k).value = s[k]; });
    var tab = tableOf(s);
    $("cr-dir-row").hidden = !s.dir;
    if (s.dir) $("cr-dir").value = s.dir;
    WEIGHTS.forEach(function (m) {
      var mine = tab.weights.filter(function (x) { return x.id === m.id; })[0];
      $("w-" + m.id).value = s.w[m.id]; $("wv-" + m.id).textContent = s.w[m.id];
      $("wl-" + m.id).hidden = !mine; $("wn-" + m.id).textContent = (mine || m).name;
    });
    history.replaceState(null, "", frag(s));
    var all = rowsOf(s), xs = all.map(function (r, i) { return { r: r, i: i }; }).filter(function (x) {
      return FILTERS.every(function (k) { return !s[k] || (BY[x.r.config].filters[k] || []).indexOf(s[k]) >= 0; });
    });
    if (wd) {
      score(xs, s);
      xs.sort(function (a, b) {
        if (!a.score || !b.score) return (a.score ? 0 : 1) - (b.score ? 0 : 1) || a.i - b.i;
        var c = b.score[1] - a.score[1];
        return (c > 0) - (c < 0) || a.i - b.i;
      });
    }
    var rows = xs.map(function (x) { return x.r; });
    var stream = rows.some(function (r) { return r.stream_bytes !== undefined; });
    var stack = rows.some(function (r) { return r.stack_bytes !== undefined; });
    var table = $("cmp-table"), thead = el("thead"), tbody = el("tbody"), htr = el("tr");
    head(tab, stream, stack, wd).forEach(function (h) { htr.appendChild(el("th", h)); });
    thead.appendChild(htr);
    var untested = 0, unmeasured = 0;
    xs.forEach(function (x, j) {
      var r = x.r, c = BY[r.config], tr = el("tr"), name = el("td");
      if (r.record) { var a = el("a", c.name); a.href = REPO + r.record; name.appendChild(a); }
      else name.appendChild(document.createTextNode(c.name));
      if (c.version) name.appendChild(el("div", c.version, "sub"));
      if (c.tools) name.appendChild(el("div", VL.toolsText(c.tools), "sub"));
      if (optText(c.options)) name.appendChild(el("div", optText(c.options), "sub"));
      var bare = (r.not_tested || []).length === 3;
      if (c.build_note && bare) name.appendChild(placed(c.build_note));
      if (c.notes.length || c.keys || (c.build_note && !bare)) name.appendChild(builtNotes(c, bare));
      if (cNote(c)) name.appendChild(el("div", cNote(c), "sub"));
      if (tab.ops.some(function (o) { return untimed(r, o[0], s.cache); })) name.appendChild(el("div", NOT_TIMED_NOTE, "sub"));
      tr.appendChild(name);
      tr.vlx = x;
      if (wd) {
        var sc = el("td", rng(x.score, 1), "n score");
        if (j > 0 && overlap(xs[j - 1].score, x.score)) sc.appendChild(el("div", "overlaps above", "sub ova"));
        tr.appendChild(sc);
      }
      tr.appendChild(el("td", c.licence_short));
      var all = (r.not_tested || []).length === 3;
      if (all && r.not_measured) unmeasured++; else if (all) untested++;
      tr.appendChild(el("td", all ? (r.not_measured ? NOT_MEASURED : NOT_TESTED) : kat(r.kat)));
      tr.appendChild(el("td", c.host_kat ? kat(c.host_kat) : c.host_known_answers || "–"));
      tr.appendChild(el("td", rng((r[tab.cpb] || {})[s.cache], 1)));
      tab.ops.forEach(function (o) {
        tr.appendChild(el("td", cyclesText(r, c, o[0], s.cache)));
      });
      if (tab.id) tr.appendChild(el("td", TIMED_IN[r.timed_buffers] || "–"));
      if (tab.aes_tables) tr.appendChild(el("td", c.aead.tables.text));
      if (tab.id === "open") {
        tr.appendChild(el("td", TAG_BY[c.tag_check] || "–"));
        tr.appendChild(el("td", refused(r, c)));
      }
      ["flash_bytes", "ram_bytes", "ctx_bytes"].forEach(function (k) { tr.appendChild(el("td", bytes(r, k))); });
      if (stream) tr.appendChild(el("td", r.stream_bytes !== undefined ? String(r.stream_bytes) : "–"));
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
    $("cmp-count").textContent = s.board ? rows.length + " of " + all.length + " configurations shown" +
      (untested ? " (" + untested + " supported, not tested)" : "") + (unmeasured ? " (" + unmeasured + " not measured)" : "") + ", " +
      (wd ? "ordered by the score of your weights, its highest end first; a score marked \u201coverlaps above\u201d is not told apart from the row above by this series."
          : "by name; this is not a ranking.") :
      "The series has no records yet.";
    VL.fold(tbody, { redo: draw, above: wd ? function (a, b) { return overlap(a.vlx.score, b.vlx.score); } : null });
    setSrc(s.board ? "Rows from the records under " + D.source.records + " (commit " + D.source.commits.join(", ") +
      ", toolchain image " + D.source.toolchain_image.join(", ") + ")." : "");
  }
  function go(s) { location.hash = frag(s); draw(); }
  KEYS.concat(FILTERS.filter(function (k) { return KEYS.indexOf(k) < 0; }), ["dir"]).forEach(function (k) {
    $("cr-" + k).addEventListener("change", function () { var s = state(); s[k] = $("cr-" + k).value; go(s); });
  });
  WEIGHTS.forEach(function (m) {
    $("w-" + m.id).addEventListener("input", function () { var s = state(); s.w[m.id] = parseInt($("w-" + m.id).value, 10); go(s); });
  });
  $("cr-reset").addEventListener("click", function () { location.hash = ""; draw(); });
  window.addEventListener("hashchange", draw);
  draw();
})();
