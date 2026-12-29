// The comparison of the software-timers kind (compare-timers.html). Data: the JSON in #timersdata, written by
// site/timers_data.py from each configuration's own files (use.json and results/). The parts no kind owns are in
// site/compare-core.js (VL), before this script. Three views: the interrupt sweep (with the bytes); bytes and cycles in one context at the
// chosen pending alarms and cache, in the columns of the weights (flash, RAM at N, and the operations of start, stop,
// and expiry and poll); and one operation in one context at 1, 10 and 100 pending alarms. State lives in the URL fragment, so a view can be
// linked. No ranking of ours: without weights the rows are the libraries by name, then ours; with the reader's
// weights the one-context view of one board orders them by a score that is a range, as the numbers are, and a score
// that overlaps the one above it is marked, as on the pools page (compare-pools.js). The weights are on the measured
// bytes and cycles only (the kernel stubs counted apart are in no score); a cell of the sweep keeps the class its
// library's documentation gives it (within: passed or a finding; ours; our controls; "not applicable" with its use
// file's reason where the library's documentation does not cover the scenario), a column and a filter, never part of
// a score. Under each configuration's name a "more": what it documents, point by point, with where. Our reference with interrupts off is scored like any row;
// the reference without a lock, the baseline, has no score and stays last. mcp-server/timersquery.py is a port of
// this script, tested against it.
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
  var D = JSON.parse(document.getElementById("timersdata").textContent);
  var REPO = "https://github.com/verified-libs/verified-libs/blob/main/";
  var ALL = "*";
  var KEYS = ["board", "config", "lang", "class"], COST_KEYS = ["view", "op", "cache", "n"];
  // The weights: flash; RAM at the form's N (static + N x per alarm); and three groups of operations, their cycles at
  // the form's N and cache. parts: the values a weight is made of (a group: its operations).
  var WEIGHTS = [{ id: "flash", label: "Flash bytes", parts: ["flash"] },
                 { id: "ram", label: "RAM bytes at the pending alarms chosen", parts: ["ram"] },
                 { id: "start", label: "Cycles, start", parts: ["start_first", "start_middle", "start_last"] },
                 { id: "stop", label: "Cycles, stop", parts: ["stop_first", "stop_middle", "stop_last"] },
                 { id: "expiry", label: "Cycles, expiry and poll",
                   parts: ["expire_nothing_due", "expire_one_due", "poll_nothing_due", "poll_one_due"] }];
  var BASE = "adapter_ref";
  var TONE = { ok: "v-ok", note: "v-note", bad: "v-bad", na: "v-na" };   // na: "not applicable", neutral
  // a verdict cell: its text, the verdict's words in a badge of its colour (site/verdicts.py, the data's badge),
  // never the colour alone; "–" where there is none
  function verdict(v) {
    var td = el("td");
    if (!v || !TONE[v.tone] || !v.badge) { td.textContent = v ? v.text : "–"; return td; }
    var i = v.badge[0], j = v.badge[1], b = el("span", v.text.slice(i, j));
    b.className = TONE[v.tone];
    if (i > 0) td.appendChild(document.createTextNode(v.text.slice(0, i)));
    td.appendChild(b);
    if (j < v.text.length) td.appendChild(document.createTextNode(v.text.slice(j)));
    return td;
  }
  var $ = function (id) { return document.getElementById(id); };

  var toolsText = VL.toolsText;
  function el(tag, text) { var n = document.createElement(tag); if (text !== undefined) n.textContent = text; return n; }
  // a configuration's "more": what its documentation says of use from interrupts, of each point of the contract and
  // of each scenario (the library's own words in quotation marks, with where; ours as they are), its notes
  var POINT = { stop: "stop's answer" };
  function moreLines(c) {
    var u = c.use || {}, out = [], seen = {};
    function line(t) { var d = el("div", t); d.className = "tag"; out.push(d); }
    function reading(label, v) {
      if (!v) return;
      var lb = label + (v["class"] ? " (" + v["class"] + ")" : "");
      if (v.note) line(lb + ": " + v.note.text + (v.note.where && v.note.where !== "-" ? " (" + v.note.where + ")" : ""));
      else if (v.quote) line(VL.said([[lb, v.where, v.quote]], seen));
      else line(lb);
    }
    if (!c.ours) line(u.interrupts ? VL.said([["use from interrupts", u.interrupts.where, u.interrupts.quote]], seen) : "no use from interrupts documented");
    if (u.concurrent_contexts) line(VL.said([["concurrent use", u.concurrent_contexts.where, u.concurrent_contexts.quote]], seen));
    Object.keys(u.contract || {}).forEach(function (k) { reading(POINT[k] || k, u.contract[k]); });
    Object.keys(u.scenarios || {}).forEach(function (k) { reading(k, u.scenarios[k]); });
    (c.notes || []).forEach(function (n) { var d = el("div", n.text + (n.text.indexOf(n.where) >= 0 ? "" : " (" + n.where + ")")); d.className = "sub"; out.push(d); });
    return out;
  }
  // the first cell of a configuration's row: its name and its "more"
  function nameCell(text, c) {
    var td = el("td", text);
    if (c && c.version) td.appendChild(VL.el("div", c.version, "sub"));
    return VL.moreIn(td, c ? moreLines(c) : []);
  }
  // our own rows under headings of their own: the reference, and the controls, whose breaks the sweep must catch. The
  // reference without a lock is a control of the sweep, and the plain baseline of the one-context view
  var OURS = ["Our reference, not a library", "Our controls, which must be caught"];
  function groupOf(c, cost) { return !c.ours ? 0 : /\(our control\)$/.test(c.name) && !(cost && c.adapter === BASE) ? 2 : 1; }
  function opt(sel, value, text) { var o = el("option", text); o.value = value; sel.appendChild(o); }
  D.boards.forEach(function (b) { opt($("tm-board"), b.name, b.name + (b.preview ? " (preview)" : "")); });
  opt($("tm-board"), ALL, "every board (one configuration)");
  D.configs.forEach(function (c) { opt($("tm-config"), c.adapter, c.name); });
  opt($("tm-view"), "", "the interrupt sweep");
  opt($("tm-view"), "cost", "bytes and cycles per call");
  opt($("tm-view"), "op", "one operation, cycles per call at 1, 10 and 100 pending alarms");
  D.ops.forEach(function (o) { opt($("tm-op"), o.op, o.name); });
  opt($("tm-cache"), "on", "on");
  opt($("tm-cache"), "off", "off");
  D.ns.forEach(function (n) { opt($("tm-n"), String(n), String(n)); });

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
    s.view = h.view === "cost" || h.view === "op" ? h.view : "";
    s.op = D.ops.some(function (o) { return o.op === h.op; }) ? h.op : (D.ops.length ? D.ops[0].op : "");
    s.cache = h.cache === "off" ? "off" : "on";
    s.n = D.ns.some(function (n) { return String(n) === h.n; }) ? h.n : (D.ns.length ? String(D.ns[0]) : "");
    s.w = {};
    WEIGHTS.forEach(function (m) { s.w[m.id] = 0; });
    // an address with more values than there are weights is of another set of weights: no weights, not a guess
    if (h.w !== undefined && h.w.split(",").length <= WEIGHTS.length) h.w.split(",").forEach(function (x, i) {
      s.w[WEIGHTS[i].id] = Math.max(0, Math.min(10, parseInt(x, 10) || 0));
    });
    return s;
  }
  function weighted(s) { return WEIGHTS.some(function (m) { return s.w[m.id] > 0; }); }
  // the one-context keys are in the address only in that view, the weights only when one is above 0
  function frag(s) {
    return "#" + KEYS.concat(s.view ? COST_KEYS : []).map(function (k) { return k + "=" + encodeURIComponent(s[k]); }).join("&") +
      (weighted(s) ? "&w=" + WEIGHTS.map(function (m) { return s.w[m.id]; }).join(",") : "");
  }
  // the score is in the one-context view of one board
  function scored(s) { return s.view === "cost" && s.board !== ALL && weighted(s); }   // the view of the weights
  function keep(s, c, cell) {
    if (s.lang && lang(c) !== s.lang) return false;
    if (!s["class"]) return true;
    if (!cell) return false;
    var ks = [cell.S1["class"], cell.S2["class"]];
    return s["class"] === "ours" ? (ks.indexOf("ours") >= 0 || ks.indexOf("control") >= 0) : ks.indexOf(s["class"]) >= 0;
  }
  function bytes(board, adapter) {
    var z = (D.sizes || {})[board];
    return z ? z.rows[adapter] || null : null;
  }
  var NO_SCORE = "Your weights score the view of bytes and cycles per call on one board; this view has no score.";
  var RANGE_NOTE = "Cycles per call: the range of the means over the eight placements, first pass; two rows differ " +
    "only where their ranges do not overlap.";
  function opName(op) { var o = D.ops.filter(function (x) { return x.op === op; })[0]; return o ? o.name : op; }
  // the cycles of a configuration on a board for the view's operation and cache: [N = 1, 10, 100], or the reason
  // it is not timed, or null where there are none
  function cyc(board, adapter, s) {
    var cb = (D.cycles || {})[board];
    if (!cb) return null;
    var six = adapter === "adapter_ref" ? cb.reference[s.op] : cb.rows[adapter] ? cb.rows[adapter].ops[s.op] : null;
    if (!six) return cb.not_timed[adapter] !== undefined ? "not timed" : cb.rows[adapter] ? "not its operation" : null;
    return s.cache === "on" ? six.slice(0, 3) : six.slice(3, 6);
  }
  function costRow(first, board, c, s, sc, named) {
    var tr = el("tr"), z = bytes(board, c.adapter), y = cyc(board, c.adapter, s);
    tr.appendChild(named ? nameCell(first, c) : el("td", first));
    if (sc) tr.appendChild(sc);
    tr.appendChild(el("td", z ? z.flash : "–"));
    tr.appendChild(el("td", z ? z.ram_static : "–"));
    tr.appendChild(el("td", z ? z.ram_per_alarm : "–"));
    for (var i = 0; i < 3; i++) tr.appendChild(el("td", y === null ? "–" : typeof y === "string" ? y : y[i]));
    shortCells(tr, board, c.adapter);
    var td = el("td"), cb = (D.cycles || {})[board], rec = cb && cb.rows[c.adapter] ? cb.rows[c.adapter].record : null;
    if (rec) {
      var a = el("a", "record");
      a.href = REPO + rec;
      td.appendChild(a);
    }
    toolsSub(td, c);
    tr.appendChild(td);
    return tr;
  }
  // The view of the weights: flash, RAM at N, and the cycles of each group of operations at N and the cache, each
  // operation the configuration has on a line of its own with a short label.
  var LABEL = { start_first: "first", start_middle: "middle", start_last: "last", stop_first: "first",
                stop_middle: "middle", stop_last: "last", expire_nothing_due: "tick", expire_one_due: "one due",
                poll_nothing_due: "poll nothing", poll_one_due: "poll one" };
  function ramText(z, n) {
    var v = z && z.values;
    if (!v) return "–";
    var ad = v.adapter_per_alarm || 0;
    return v.ram_static + " + " + n + " × " + (ad ? "(" + (v.ram_per_alarm - ad) + " + " + ad + ")" : v.ram_per_alarm) +
      " = " + (v.ram_static + Number(n) * v.ram_per_alarm);
  }
  function groupCell(board, adapter, s, parts) {
    var td = el("td"), cb = (D.cycles || {})[board], k = (s.cache === "on" ? 0 : D.ns.length) + D.ns.map(String).indexOf(s.n);
    if (!cb) { td.textContent = "–"; return td; }
    var ops = adapter === BASE ? cb.reference : cb.rows[adapter] ? cb.rows[adapter].ops : null, any = false;
    parts.forEach(function (p) {
      if (ops && ops[p]) { var d = el("div", LABEL[p] + ": " + ops[p][k]); d.className = "op"; td.appendChild(d); any = true; }
    });
    if (!any) td.textContent = cb.not_timed[adapter] !== undefined ? "not timed" : "–";
    return td;
  }
  function groupRow(first, board, c, s, sc, named) {
    var tr = el("tr");
    tr.appendChild(named ? nameCell(first, c) : el("td", first));
    if (sc) tr.appendChild(sc);
    var z = bytes(board, c.adapter);
    tr.appendChild(el("td", z ? z.flash : "–"));
    var rt = el("td", ramText(z, s.n));
    rt.className = "nw";
    tr.appendChild(rt);
    WEIGHTS.slice(2).forEach(function (m) { tr.appendChild(groupCell(board, c.adapter, s, m.parts)); });
    shortCells(tr, board, c.adapter);
    var td = el("td"), cb = (D.cycles || {})[board], rec = cb && cb.rows[c.adapter] ? cb.rows[c.adapter].record : null;
    if (rec) {
      var a = el("a", "record");
      a.href = REPO + rec;
      td.appendChild(a);
    }
    toolsSub(td, c);
    tr.appendChild(td);
    return tr;
  }
  // N and the cache are said once, in the line above the table (the note)
  var GROUP_HEAD = ["Start (cycles)", "Stop (cycles)", "Expiry and poll (cycles)"];
  function groupHead(s) {
    return ["Flash (bytes)", "RAM at N = " + s.n + " (bytes)"].concat(GROUP_HEAD, S_HEAD, [""]);
  }
  function costHead(s) {
    return ["Flash (bytes)", "RAM, static (bytes)", "RAM per alarm (bytes)"].concat(D.ns.map(function (n) {
      return opName(s.op) + ": N = " + n + ", cache " + s.cache + " (cycles)";
    })).concat(S_HEAD, [""]);
  }
  // A row's value of each part of a weight as a range [lower end, upper end], null where it has none: flash and RAM
  // exact (RAM at the form's N: static + N x per alarm, with our adapter's own storage per alarm, as the cells show
  // them; the kernel stubs counted apart are not in it), the cycles of an operation at the form's N and cache.
  function valuesOf(board, adapter, s) {
    var z = bytes(board, adapter), cb = (D.cycles || {})[board], r = cb ? cb.rows[adapter] : null, v = {};
    var k = (s.cache === "on" ? 0 : D.ns.length) + D.ns.map(String).indexOf(s.n);
    var zv = z && z.values ? z.values : null, ram = zv ? zv.ram_static + Number(s.n) * zv.ram_per_alarm : null;
    WEIGHTS.forEach(function (m) {
      m.parts.forEach(function (p) {
        if (p === "flash") v[p] = zv ? [zv.flash, zv.flash] : null;
        else if (p === "ram") v[p] = zv ? [ram, ram] : null;
        else v[p] = r && r.values[p] ? r.values[p][k] : null;
      });
    });
    return v;
  }
  // The score as on the other comparison pages (smallest value / own value, weighted mean x 100), as a range, as
  // compare-pools.js: for each part, the smallest lower end among the rows scored over the row's own upper end (its
  // lowest) and lower end (its highest). A group's value is the plain mean of its parts over the operations the row
  // has; one it does not have by design is left out of the mean; a row with none of a group's operations (and a value
  // missing for flash or RAM) counts 0 for it.
  function score(xs, board, s) {
    var wsum = WEIGHTS.reduce(function (a, m) { return a + s.w[m.id]; }, 0), best = {};
    xs.forEach(function (x) { x.v = valuesOf(board, x.c.adapter, s); });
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
  // a configuration with nothing of the one-context series on a board is not a row of that view
  function inCost(board, adapter) {
    var cb = (D.cycles || {})[board];
    return !!(bytes(board, adapter) || (cb && (cb.rows[adapter] || cb.not_timed[adapter] !== undefined)));
  }
  // what a row's sweep has less than the whole one (the data's words): with every board always, on one board where the
  // line above the table says another sweep
  function swept(cell, always) { return cell && cell.sweep && (always || cell.marked) ? " (" + cell.sweep + ")" : ""; }
  function row(first, cell, z, c, named) {
    var tr = el("tr");
    tr.appendChild(named ? nameCell(first, c) : el("td", first));
    tr.appendChild(el("td", z ? z.flash : "–"));
    tr.appendChild(el("td", z ? z.ram_static : "–"));
    tr.appendChild(el("td", z ? z.ram_per_alarm : "–"));
    tr.appendChild(el("td", cell ? cell.wait : "–"));
    tr.appendChild(el("td", cell ? cell.coverage : "–"));
    ["S1", "S2"].forEach(function (k) { tr.appendChild(verdict(cell ? cell[k] : null)); });   // last, as on compare-pools
    var td = el("td");
    if (cell && cell.record) {
      var a = el("a", "record");
      a.href = REPO + cell.record;
      td.appendChild(a);
    }
    toolsSub(td, c);
    tr.appendChild(td);
    return tr;
  }
  // the configuration's tools version, under its record (site/tools_version.py)
  function toolsSub(td, c) { if (c && c.tools) td.appendChild(el("div", toolsText(c.tools))); }
  var S_HEAD = ["Timer interrupt runs the expiry", "Interrupt starts or stops an alarm"];   // the data's S1 and S2
  var HEAD = ["Flash (bytes)", "RAM, static (bytes)", "RAM per alarm (bytes)",
              "Longest wait of an interrupt, cache off / on (cycles)", "Instructions reached by an interrupt"].concat(S_HEAD, [""]);
  // the titles of the sweep's two record-level columns: over the whole run, a scenario not shown included
  var RUN = ": over all trials of the series' run on that board, the trials of a scenario not shown included";
  var TITLE = { "Longest wait of an interrupt, cache off / on (cycles)": RUN, "Instructions reached by an interrupt": RUN };
  // the sweep's verdicts in short (the data's short form: the verdict and the few words it needs), for the
  // one-context views; never part of a score
  function shortCells(tr, board, adapter) {
    var cell = (D.cells[board] || {})[adapter];
    ["S1", "S2"].forEach(function (k) {
      var td = verdict(cell ? { text: cell[k].short, tone: cell[k].tone, badge: cell[k].short_badge } : null);
      td.className = "short";
      tr.appendChild(td);
    });
  }
  // where the bytes of the boards shown come from: the sizes records, or a preview from the host build
  // the measure ids of the boards shown (site/measure.py), one per board
  function measures(z) {
    var m = z.map(function (x) { return x.measure; }).filter(function (x) { return x; });
    return m.length ? "; measure " + m.join(", ") : "";
  }
  function cyclesSrc(shown) {
    var z = shown.map(function (b) { return (D.cycles || {})[b]; }).filter(function (x) { return x; });
    if (!z.length) return " Cycles: not measured yet.";
    return z.some(function (x) { return x.preview; }) ?
      " Cycles: preview, from records made before the series' records are committed." :
      " Cycles from the records under records/timers (the series of cycles per call): the range over the eight placements, first pass" +
      measures(z) + ".";
  }
  function bytesSrc(shown) {
    var z = shown.map(function (b) { return (D.sizes || {})[b]; }).filter(function (x) { return x; });
    if (!z.length) return " Bytes: not measured yet.";
    return z.some(function (x) { return x.preview; }) ?
      " Bytes: preview, from the host build of the per-call images, before their records exist." :
      " Bytes from each configuration's size record (the series of cycles per call).";
  }
  function draw() {
    var s = state();
    KEYS.concat(COST_KEYS).forEach(function (k) { $("tm-" + k).value = s[k]; });
    var cost = !!s.view, groups = s.view === "cost";   // cost: either view of the one-context series
    // a choice is shown only where it does something: the configuration with every board, the operation in its view
    $("tm-config-l").hidden = s.board !== ALL;
    $("tm-op-l").hidden = s.view !== "op";
    history.replaceState(null, "", frag(s));
    var table = $("cmp-table"), thead = el("thead"), tbody = el("tbody"), htr = el("tr"), n = 0, note = "", more = "", shown = [];
    htr.appendChild(el("th", s.board === ALL ? "Board" : "Configuration"));
    if (scored(s)) htr.appendChild(el("th", "Score (your weights)"));
    (groups ? groupHead(s) : cost ? costHead(s) : HEAD).forEach(function (h) {
      var th = el("th", h);
      if (!cost && TITLE[h]) th.title = h + TITLE[h];
      htr.appendChild(th);
    });
    thead.appendChild(htr);
    if (s.board === ALL) {
      var c = D.configs.filter(function (x) { return x.adapter === s.config; })[0];
      if (c) {
        D.boards.forEach(function (bd) {
          var cell = (D.cells[bd.name] || {})[c.adapter];
          if (!keep(s, c, cell) || (cost && !inCost(bd.name, c.adapter))) return;
          n++;
          tbody.appendChild(groups ? groupRow(bd.name, bd.name, c, s) : cost ? costRow(bd.name, bd.name, c, s) :
                            row(bd.name + swept(cell, true), cell, bytes(bd.name, c.adapter), c));
          shown.push(bd.name);
        });
        note = c.name + " on every board.";
        more = cost ? RANGE_NOTE + D.boards.map(function (bd) {
          return ((D.cycles || {})[bd.name] || {not_timed: {}}).not_timed[c.adapter];
        }).filter(function (w, i, a) { return w !== undefined && a.indexOf(w) === i; }).map(function (w) {
          return " Not timed: " + w + ".";
        }).join("") : "";
      }
    } else {
      var bd = D.boards.filter(function (x) { return x.name === s.board; })[0], xs = [];
      D.configs.forEach(function (c, i) {
        var cell = (D.cells[s.board] || {})[c.adapter];
        if (!keep(s, c, cell) || (cost && !inCost(s.board, c.adapter))) return;
        xs.push({ c: c, i: i, cell: cell });
      });
      if (scored(s)) {   // the baseline apart: no score, never the smallest value, last
        var base = xs.filter(function (x) { return x.c.adapter === BASE; });
        xs = xs.filter(function (x) { return x.c.adapter !== BASE; });
        score(xs, s.board, s);
        xs.sort(function (a, b) { var d = b.score[1] - a.score[1]; return (d > 0) - (d < 0) || a.i - b.i; });
        xs = xs.concat(base);
      }
      xs = [0, 1, 2].reduce(function (a, g) { return a.concat(xs.filter(function (x) { return groupOf(x.c, cost) === g; })); }, []);
      xs.forEach(function (x, j) {
        var c = x.c, sc = null, g = groupOf(c, cost), first = !j || groupOf(xs[j - 1].c, cost) !== g;
        n++;
        if (g && first) tbody.appendChild(VL.sepRow(OURS[g - 1], htr.children.length));
        if (scored(s)) {
          sc = el("td", x.score ? scoreText(x.score) : "–");
          sc.className = "n score";
          if (x.score && !first && overlap(xs[j - 1].score, x.score)) {
            var ov = el("div", "overlaps above");
            ov.className = "sub ova";
            sc.appendChild(ov);
          }
        }
        var tr = groups ? groupRow(c.adapter === BASE ? D.ref_name : c.name, s.board, c, s, sc, true) :
                 cost ? costRow(c.adapter === BASE ? D.ref_name : c.name, s.board, c, s, null, true) :
                 row(c.name + swept(x.cell), x.cell, bytes(s.board, c.adapter), c, true);
        tr.vlx = x;
        if (c.library) tr.setAttribute("data-lib", c.library);   // a row of ours has none
        tbody.appendChild(tr);
      });
      shown.push(s.board);
      if (bd && !cost) note = bd.desc + " at " + bd.mhz + " MHz; the sweep at " + bd.sweep + "." + (bd.sweep_more ? " " + bd.sweep_more : "") +
        (bd.preview ? " Preview: these rows are from the smoke runs, not the series." : "");
      var cb = (D.cycles || {})[s.board];
      if (cost) {
        note = cb ? cb.desc + " at " + cb.mhz + " MHz." : bd ? bd.desc + "." : "";
        more = RANGE_NOTE + (cb ? Object.keys(cb.not_timed).map(function (a) {
          return " Not timed: " + cb.not_timed[a] + ".";
        }).join("") : "");
      }
    }
    // above the table only N, the cache, the board and its clock; the range rule and what is not timed are in the
    // fold "How to read this page" (#cmp-note-more)
    if (groups) note = "N = " + s.n + " pending alarm" + (s.n === "1" ? "" : "s") + ", the cache " + s.cache + "." + (note ? " " + note : "");
    if (weighted(s) && !scored(s)) note += (note ? " " : "") + NO_SCORE;
    table.textContent = "";
    table.appendChild(thead);
    table.appendChild(tbody);
    $("cmp-note").textContent = note;
    $("cmp-note-more").textContent = more;
    $("cmp-note-more-p").hidden = !more;
    $("cmp-count").textContent = D.boards.length ? n + " row" + (n === 1 ? "" : "s") + (cost && s.board !== ALL ?
      ", " + (scored(s) ? "ordered by the score of your weights, its highest end first; a score marked “overlaps above” " +
              "is not told apart from the row above by this series" :
              "the libraries by name, then ours; this is not a ranking") + "." : "") :
      "The series has no records yet.";
    // a library's rows fold into one where the rows are configurations (with every board, they are boards: no fold)
    if (s.board !== ALL) VL.fold(tbody, { redo: draw, above: scored(s) ? function (a, b) { return !!(a.vlx.score && b.vlx.score) && overlap(a.vlx.score, b.vlx.score); } : null });
    else VL.fold(tbody, { redo: draw });
    WEIGHTS.forEach(function (m) { $("w-" + m.id).value = s.w[m.id]; $("wv-" + m.id).textContent = s.w[m.id]; });
    $("tm-wnote").textContent = groups && s.board !== ALL ? "" :
      "The score needs the view “bytes and cycles per call” and one board.";
    setSrc(cost ? bytesSrc(shown).slice(1) + cyclesSrc(shown) :
      "Rows from the records under records/timers-isr (" + D.series + ")." + bytesSrc(shown));
  }
  KEYS.concat(COST_KEYS).forEach(function (k) {
    $("tm-" + k).addEventListener("change", function () {
      var s = state();
      s[k] = $("tm-" + k).value;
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
    lab.appendChild(inp); lab.appendChild(out); $("tm-weights").appendChild(lab);
  });
  $("tm-reset").addEventListener("click", function () { location.hash = ""; draw(); });
  window.addEventListener("hashchange", draw);
  draw();
})();
