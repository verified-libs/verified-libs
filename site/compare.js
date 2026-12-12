// Interactive comparison (compare.html). Data: the JSON in #libdata, written by site/gen_libdata.py from each
// configuration's own files (use.json and results/). One row = one configuration. A cell is decided by one rule:
// the configuration's result file of (test, board, mode, cores) gives its value; a test its use file declares
// without a result file is "not tested"; a test its use file does not declare is "not applicable". The selectors
// only filter rows by what each configuration declares. Nothing here names a library. State lives in the URL
// fragment, so a view can be linked.
(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("libdata").textContent);
  var REPO = (document.getElementById("libdata").dataset || {}).repo || "";   // site.conf's REPO_URL (site/build.py)
  var METRICS = [
    { id: "push", label: "1-byte push", get: function (s) { return s.push; } },
    { id: "pop", label: "1-byte pop", get: function (s) { return s.pop; } },
    { id: "block", label: "64-byte block", get: function (s) { return s.block; } },
    { id: "dma", label: "Zero-copy (DMA) transfer", get: function (s) { return s.dma_w && s.dma_r ? (s.dma_w + s.dma_r) / 2 : null; } }
  ];
  var PERMISSIVE = /^(MIT|BSD-2-Clause|BSD-3-Clause|Apache-2\.0|CC0-1\.0)$/;
  var FLAGS = ["clean", "permissive", "block", "zc", "genmc", "contract", "nosingle"];
  var TOPOS = ["SPSC", "MPSC", "SPMC", "MPMC"];
  var st = { board: D.boards[0].id, w: { push: 0, pop: 0, block: 0, dma: 0 }, f: { nosingle: true }, lang: "", topo: "", cores: "", sort: "name", dir: 1 };

  function $(id) { return document.getElementById(id); }
  function el(tag, text, cls) {
    var e = document.createElement(tag);
    if (text != null) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  }
  function num(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, " "); }
  function dec1(n) { return n.toFixed(1); }
  function errorsText(n) { return num(n) + (n === 1 ? " error" : " errors"); }
  function runsText(x) { return errorsText(x.errors) + " in " + (x.errors ? x.runs_with_errors + " of " : "") + x.runs + " runs"; }
  function toolsText(t) { return /^tools-/.test(t) ? "tools " + t.slice(6) : t; }

  // --- what a configuration declares and what it has --------------------------------------------------------------
  function declaresMode(l, m) { return !!(l.use.modes || {})[m]; }
  function declaresCores(l, c) { return !!(l.use.cores || {})[String(c)]; }
  function interrupts(l) { return !!l.use.interrupts; }
  function result(l, test, board, mode, cores) {
    return l.results[[test, board || "", mode || "", String(cores || 1)].join("|")] || null;
  }
  // whether the use file declares a test: the speed and size always; the ISR test where it declares interrupt use
  // with one producer and one consumer; the two-interrupt test where it declares interrupt use in that mode; a
  // two-core test where it declares two cores; GenMC where it declares the mode; the contract where it declares
  // interrupt use in the mode
  function declared(l, test, mode, cores) {
    if (test === "speed" || test === "size") return true;
    if (cores && !declaresCores(l, cores)) return false;
    if (test === "genmc") return !!l.use.concurrent && declaresMode(l, mode);   // threads: concurrent use declared
    if (test === "contract") return interrupts(l);   // one check of the configuration's calls, whatever its modes
    if (test === "isr" && mode !== "SPSC") return false;       // the ISR test: one producer, one consumer
    if (test === "two-irq" && mode === "SPSC") return false;   // two interrupts: two producers or two consumers
    return interrupts(l) && declaresMode(l, mode);
  }
  function stressResults(l) {
    return Object.keys(l.results).map(function (k) { return l.results[k]; })
      .filter(function (r) { return r.test === "isr" || r.test === "two-irq"; });
  }
  function anyDeclaredStress(l) {
    return [1, 2].some(function (c) { return stressItems(l, ["isr", "two-irq"], c, true).length > 0; });
  }
  // the row's group: by its stress results on every board (errors, clean), else whether a stress test is
  // declared at all; a configuration with no result of any kind is supported, not tested
  // with cores and/or a mode chosen, the group speaks of that choice: only the stress results on this board with the
  // same cores (and the same mode, when one is chosen) count; with nothing chosen, every stress result on every board
  function chosen() { return !!(st.cores || st.topo); }
  function matches(r) {
    return !chosen() || (r.board === st.board && (!st.cores || String(r.cores || 1) === st.cores) && (!st.topo || r.mode === st.topo));
  }
  function stateOf(l) {
    if (!Object.keys(l.results).length) return "supported";
    var rs = stressResults(l).filter(matches);
    if (rs.some(function (r) { return r.errors; })) return "errors";
    if (rs.length) return "clean";
    return anyDeclaredStress(l) ? "untested" : "na";
  }

  // --- cells -------------------------------------------------------------------------------------------------------
  function moreIn(td, items) {
    if (!items.length) return td;
    var det = el("details", null, "libmore"); det.appendChild(el("summary", "more"));
    items.forEach(function (d) { det.appendChild(typeof d === "string" ? el("div", d, "sub") : d); });
    td.appendChild(det); return td;
  }
  // where a result comes from: its file, its sources, and that the runs' records are not in the release where so
  function sourceLine(r) {
    var d = el("div", null, "sub"), a = el("a", r.file);
    a.href = REPO + "/" + r.file;
    d.appendChild(document.createTextNode(r.date + (r.tools ? ", " + toolsText(r.tools) : "") + ": "));
    d.appendChild(a);
    if (r.records_in_release === false) d.appendChild(document.createTextNode(" (the runs' records are not in this release)"));
    return d;
  }
  function na() { var td = el("td"); td.appendChild(el("span", "not applicable", "st st-na")); return td; }
  function nt() { var td = el("td"); td.appendChild(el("span", "not tested", "st st-nt")); return td; }
  // a line of a cell: its label (a mode), then its status
  function cellLine(label) {
    var line = el("div", null, "cl");
    if (label) line.appendChild(el("span", label + ": ", "lb"));
    return line;
  }
  // a stress count: the errors as a status (green for 0, red for errors), then the runs; the order check that ran
  // in the cell's "more"
  function countText(td, l, r, label, more) {
    var line = cellLine(label);
    line.appendChild(el("span", errorsText(r.errors), r.errors ? "st st-bad" : "st st-ok"));
    line.appendChild(el("span", " in " + (r.errors ? r.runs_with_errors + " of " : "") + r.runs + " runs", "sub"));
    td.appendChild(line);
    if (r.starved) td.appendChild(el("div", r.starved + (r.starved > 1 ? " runs " : " run ") + r.starved_how + ": starved", "sub"));
    if (r.order_check) more.push(el("div", (label ? label + " " : "") + "order check: " + r.order_check, "sub"));   // as the result file says
  }
  // one or more stress tests in one cell, each a line: the count, "not tested", or left out where not declared
  function stressCell(l, items) {
    var shown = items.filter(function (x) { return declared(l, x.test, x.mode, x.cores); });
    if (!shown.length) return na();
    var td = el("td"), more = [], label = shown.length > 1;
    shown.forEach(function (x) {
      var r = result(l, x.test, x.board, x.mode, x.cores);
      if (r) { countText(td, l, r, label ? x.label : null, more); more.push(sourceLine(r)); }
      else { var line = cellLine(label ? x.label : null); line.appendChild(el("span", "not tested", "st st-nt")); td.appendChild(line); }
    });
    return moreIn(td, more);
  }
  // the phone's marks: one dot per stress test shown, its words in its title and for a screen reader (a phone's
  // compact table shows these cells in place of the stress columns; site/style.css)
  function mark(l, x, withLabel) {
    var r = result(l, x.test, x.board, x.mode, x.cores), s = el("span", null, "mk " + (r ? (r.errors ? "mk-bad" : "mk-ok") : "mk-nt"));
    var words = x.mode + (x.cores === 2 ? ", two cores" : "") + ": " + (r ? runsText(r) : "not tested");
    s.title = words; s.appendChild(el("i"));
    if (withLabel) s.appendChild(el("span", x.mode, "ml"));
    s.appendChild(el("span", words, "vh"));
    return s;
  }
  function markCell(l, items, col, withLabel) {
    var on = items.filter(function (x) { return declared(l, x.test, x.mode, x.cores); }), td = el("td", null, "mkc");
    td.setAttribute("data-col", col);
    if (!on.length) { td.appendChild(el("span", "–", "mk-na")); td.title = "not applicable"; return td; }
    on.forEach(function (x) { td.appendChild(mark(l, x, withLabel)); });
    return td;
  }
  // GenMC and the contract: one line per declared mode (and cores) checked; GenMC's scenarios in "more"
  function verdictCell(l, test) {
    var keys = test === "contract" ? (declared(l, test, null, 1) ? [[null, 1]] : []) : [];
    if (test === "genmc") TOPOS.forEach(function (m) { [1, 2].forEach(function (c) { if (declared(l, test, m, c)) keys.push([m, c]); }); });
    if (!keys.length) return na();
    var td = el("td"), more = [], any = false;
    keys.forEach(function (k) {
      var r = result(l, test, null, k[0], k[1]);
      if (!r) return;
      any = true;
      var line = cellLine(keys.length > 1 ? k[0] + (k[1] === 2 ? ", two cores" : "") : null);
      line.appendChild(el("span", r.verdict, r.verdict === "pass" ? "v-ok" : "v-bad"));
      td.appendChild(line);
      if (test === "genmc") {
        line.appendChild(el("span", (r.scenarios.length > 1 ? r.scenarios.length + " scenarios, " : "") + num(r.executions) + " executions", "sub"));
        r.scenarios.forEach(function (s) { more.push(s.scenario + ": " + s.verdict + ", " + num(s.executions) + " executions"); });
      } else line.appendChild(el("span", num(r.trials) + " trials", "sub"));
      more.push(sourceLine(r));
    });
    if (!any) return nt();
    return moreIn(td, more);
  }
  function speedCell(v, rng, fmt) {
    var td = el("td", v ? fmt(v) : "–", "n");
    if (v && rng && fmt(rng[0]) !== fmt(rng[1])) td.appendChild(el("div", fmt(rng[0]) + "–" + fmt(rng[1]), "sub"));
    return td;
  }

  // --- the row's name cell ----------------------------------------------------------------------------------------
  function versionLine(l) {
    var v = l.version ? l.version.split(", ")[0] : l.commit;
    var d = el("div", v + (l.tools ? " · " + toolsText(l.tools) : "") + (l.own ? " · " : ""), "sub");
    if (l.own) { var oa = el("a", "⚠ owner's library"); oa.href = "method.html#conflict-of-interest"; d.appendChild(oa); }
    return d;
  }
  // a cell in words, for the list under the name: the count, "not tested" or "not applicable"
  function word(l, test, board, mode, cores) {
    var r = result(l, test, board, mode, cores);
    if (!declared(l, test, mode, cores)) return "not applicable";
    if (!r) return "not tested";
    if (test === "genmc" || test === "contract") return r.verdict;
    return runsText(r);
  }
  // the row's results in words, one line per result column (a phone shows the name, not the columns beside it)
  function resultWords(l) {
    var b = st.board;
    function list(items) {   // [test, board, mode, cores] declared, each "MODE word"; else "not applicable"
      var on = items.filter(function (x) { return declared(l, x[0], x[2], x[3]); });
      return on.length ? on.map(function (x) { return (on.length > 1 || x[0] !== "isr" ? x[2] + " " : "") + word(l, x[0], x[1], x[2], x[3]); }).join(", ")
        : "not applicable";
    }
    return ["ISR stress: " + list([["isr", b, "SPSC", 1]]),
            "two interrupts: " + list(stressItems(l, ["two-irq"], 1, true).map(function (x) { return [x.test, b, x.mode, 1]; })),
            "two cores: " + (boardCores() < 2 ? "not applicable" :
              list(stressItems(l, ["isr", "two-irq"], 2, true).map(function (x) { return [x.test, b, x.mode, 2]; }))),
            "GenMC: " + list([].concat.apply([], TOPOS.map(function (m) { return [["genmc", null, m, 1], ["genmc", null, m, 2]]; }))),
            "one-core contract: " + word(l, "contract", null, null, 1)];
  }
  // the row's "more": its results in words, the commit and the version's notes, the owner's mark in full, what its
  // documentation declares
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
    return g.map(function (x) { return x.n.join(", ") + (x.q ? ": \u201c" + x.q + "\u201d" : "") + " (" + x.w + ")"; }).join("; ");
  }
  function moreLines(l) {
    var out = resultWords(l).map(function (t) { return el("div", t, "sub"); }), vn = l.version ? l.version.split(", ").slice(1) : [], u = l.use;
    if (l.version) out.push(el("div", "commit " + l.commit + (vn.length ? "; " + vn.join(", ") : ""), "sub"));
    if (l.own) {
      var own = el("div", null, "tag warn"), oa = el("a", "⚠ written by the project owner");
      oa.href = "method.html#conflict-of-interest"; own.appendChild(oa); out.push(own);
    }
    var Q = u.quotes || {}, seen = {}, modes = TOPOS.filter(function (m) { return declaresMode(l, m); });
    if (modes.length) out.push(el("div", "its documentation: " + said(modes.map(function (m) { return [m, u.modes[m], (Q.modes || {})[m]]; }), seen), "tag"));
    var cores = ["1", "2"].filter(function (c) { return (u.cores || {})[c]; });
    if (cores.length) out.push(el("div", said(cores.map(function (c) { return [c === "1" ? "one core" : "two cores", u.cores[c], (Q.cores || {})[c]]; }), seen), "tag"));
    if (u.concurrent) out.push(el("div", said([["concurrent use", u.concurrent, Q.concurrent]], seen), "tag"));
    out.push(el("div", u.interrupts ? said([["interrupt use", u.interrupts, Q.interrupts]], seen) : "no interrupt use documented" +
      (u.interrupts_not ? " (" + u.interrupts_not + ")" : ""), "tag"));
    return out;
  }

  // --- rows -------------------------------------------------------------------------------------------------------
  // a board with a "why" is one the configuration does not apply to (the why says why not)
  function onBoard(l) { return (l.use.boards || []).some(function (b) { return b.id === st.board && !b.why; }); }
  function boardCores() { return (D.boards.filter(function (b) { return b.id === st.board; })[0] || {}).cores || 1; }
  // with a mode chosen, the stress cells show that mode only
  function modeShown(m) { return !st.topo || st.topo === m; }
  // a stress cell's items on this board: each mode the configuration declares for the tests with these cores (only
  // the chosen mode, when one is chosen, unless all)
  function stressItems(l, tests, cores, all) {
    var out = [];
    TOPOS.forEach(function (m) {
      if (!all && !modeShown(m)) return;
      tests.forEach(function (t) { if (declared(l, t, m, cores)) out.push({ test: t, board: st.board, mode: m, cores: cores, label: m }); });
    });
    return out;
  }
  function speedOf(l) { return result(l, "speed", st.board, null, 1); }
  function sizeOf(l) { return result(l, "size", st.board, null, 1); }
  function keep(l) {
    if (!onBoard(l)) return false;
    if (st.topo && !declaresMode(l, st.topo)) return false;
    if (st.cores && !declaresCores(l, st.cores)) return false;
    if (st.cores && boardCores() < Number(st.cores)) return false;   // a two-core use only on a board with two cores
    if (st.f.permissive && !l.license.split(" OR ").some(function (x) { return PERMISSIVE.test(x); })) return false;   // a dual licence counts if one choice is permissive
    if (st.f.nosingle && !interrupts(l)) return false;
    if (st.lang && l.lang !== st.lang) return false;
    var s = speedOf(l) || {};
    if (st.f.clean && stateOf(l) !== "clean") return false;
    if (st.f.block && !s.block) return false;
    if (st.f.zc && !l.use.zero_copy) return false;
    if (st.f.genmc && !passes(l, "genmc")) return false;
    if (st.f.contract && !passes(l, "contract")) return false;
    return true;
  }
  function passes(l, test) {
    return TOPOS.concat([null]).some(function (m) {
      return [1, 2].some(function (c) { var r = result(l, test, null, m, c); return r && r.verdict === "pass"; }); });
  }
  function weighted() { return METRICS.some(function (m) { return st.w[m.id] > 0; }); }
  function rows() {
    var best = {}, shown = D.libs.filter(keep);
    METRICS.forEach(function (m) {
      shown.forEach(function (l) {
        var s = speedOf(l), v = s ? m.get(s) : null;
        if (v && (!best[m.id] || v < best[m.id])) best[m.id] = v;
      });
    });
    var wsum = METRICS.reduce(function (a, m) { return a + st.w[m.id]; }, 0);
    return shown.map(function (l) {
      var s = speedOf(l) || {}, r = { lib: l, s: s, state: stateOf(l), score: null, missing: [] };
      METRICS.forEach(function (m) { r[m.id] = m.get(s); });
      r.z = sizeOf(l); r.size = r.z ? r.z.flash : null;
      var sr = result(l, "isr", st.board, "SPSC", 1);
      r.stress = sr ? sr.errors : null;
      if (wsum) {
        var acc = 0;
        METRICS.forEach(function (m) {
          if (!st.w[m.id]) return;
          if (r[m.id]) acc += st.w[m.id] * best[m.id] / r[m.id]; else r.missing.push(m.label);
        });
        r.score = 100 * acc / wsum;
      }
      return r;
    });
  }
  var GROUP = { clean: 0, untested: 1, na: 2, errors: 3, supported: 4 };
  var GROUP_TEXT = { clean: "0 errors in the stress tests, on every board tested", untested: "Not stress-tested yet",
                     na: "No interrupt use documented: no stress test applies",
                     errors: "Errors in a stress test, on this or another board", supported: "Supported, not tested: no numbers" };
  var GROUP_TEXT_CHOSEN = { clean: "0 errors in the stress tests for this choice on this board",
                            untested: "Supported, no stress result for this choice on this board",
                            errors: "Errors in a stress test for this choice on this board" };
  function groupText(state) { return (chosen() && GROUP_TEXT_CHOSEN[state]) || GROUP_TEXT[state]; }
  function sortRows(rs) {
    var k = st.sort, d = st.dir;
    rs.sort(function (a, b) {
      var x, y;
      if (GROUP[a.state] !== GROUP[b.state]) return GROUP[a.state] - GROUP[b.state];
      if (k === "score" && weighted()) return d * (b.score - a.score) || a.lib.name.localeCompare(b.lib.name);
      if (k === "name" || k === "license" || k === "lang") { x = a.lib[k].toLowerCase(); y = b.lib[k].toLowerCase(); return d * x.localeCompare(y) || a.lib.name.localeCompare(b.lib.name); }
      x = a[k]; y = b[k];
      if (x == null && y == null) return a.lib.name.localeCompare(b.lib.name);
      if (x == null) return 1;            // no value: always last
      if (y == null) return -1;
      return d * (x - y) || a.lib.name.localeCompare(b.lib.name);
    });
    return rs;
  }

  // [sort key, the column's name in full (its title, and the label in a row's fold-out on a phone), its short name in
  // the header, the column's key (data-col: site/style.css and the phone's compact form)]
  var COLS = [["name", "Library", null, "name"], ["license", "License", null, "license"], ["lang", "Lang.", null, "lang"],
              ["push", "1-byte push, cycles", "Push", "push"], ["pop", "1-byte pop, cycles", "Pop", "pop"],
              ["block", "64-byte block, cycles/byte", "Block", "block"], ["dma", "Zero-copy write / read, cycles", "DMA w / r", "dma"],
              ["size", "Code / RAM, bytes", "Code / RAM", "size"], ["stress", "ISR stress, this board", "ISR", "isr"],
              [null, "Two interrupts, this board", "2 IRQ", "two"], [null, "Two cores, this board", "2 cores", "xcore"],
              [null, "GenMC (C11)", "GenMC", "genmc"], [null, "One-core contract, every instruction", "Contract", "contract"]];
  var SCORE = ["score", "Score (your weights)", "Score", "score"];
  // the phone's mark columns, after the others (hidden on a wider screen)
  var MARKS = [["mk-isr", "ISR", "ISR stress, this board"], ["mk-two", "2 IRQ", "Two interrupts, this board"],
               ["mk-xc", "2 cores", "Two cores, this board"]];

  function render() {
    var rs = sortRows(rows()), w = weighted(), t = $("cmp-table");
    t.textContent = "";
    var hr = el("tr"), cols = w ? [COLS[0], SCORE].concat(COLS.slice(1)) : COLS;
    cols.forEach(function (c) {
      var th = el("th");
      th.setAttribute("data-col", c[3]);
      if (c[2]) th.title = c[1];
      if (c[0]) {
        var b = el("button", (c[2] || c[1]) + (st.sort === c[0] ? (st.dir > 0 ? " ▲" : " ▼") : ""), "sortb");
        b.type = "button";
        b.addEventListener("click", function () {
          if (st.sort === c[0]) st.dir = -st.dir; else { st.sort = c[0]; st.dir = 1; }
          update();
        });
        th.setAttribute("aria-sort", st.sort === c[0] ? (st.dir > 0 ? "ascending" : "descending") : "none");
        th.appendChild(b);
      } else th.textContent = c[2] || c[1];
      hr.appendChild(th);
    });
    MARKS.forEach(function (x) { var th = el("th", x[1], "mkc"); th.setAttribute("data-col", x[0]); th.title = x[2]; hr.appendChild(th); });
    t.appendChild(el("thead")).appendChild(hr);
    var tb = t.appendChild(el("tbody")), prev = null;
    rs.forEach(function (r) {
      var l = r.lib, tr = el("tr");
      if (prev !== r.state) tb.appendChild(sepRow(groupText(r.state)));
      prev = r.state;
      var name = el("td"), a = el("a", l.name);
      a.href = l.url; name.appendChild(a);
      var vl = el("div", null, "vl");   // the version and the row's "more" on one line
      vl.appendChild(versionLine(l)); moreIn(vl, moreLines(l)); name.appendChild(vl);
      tr.appendChild(name);
      if (w) {
        var s = el("td", r.score.toFixed(0), "n score");
        if (r.missing.length) s.appendChild(el("div", "no " + r.missing.join(", no "), "sub"));
        tr.appendChild(s);
      }
      var lc = el("td", l.license);
      if (l.license_note) lc.appendChild(el("div", l.license_note, "sub"));
      tr.appendChild(lc);
      tr.appendChild(el("td", l.lang));
      var rg = r.s.range || {};
      tr.appendChild(speedCell(r.push, rg.push, num));
      tr.appendChild(speedCell(r.pop, rg.pop, num));
      tr.appendChild(speedCell(r.block, rg.block, dec1));
      var dm = el("td", r.dma ? num(r.s.dma_w) + " / " + num(r.s.dma_r) : "–", "n");
      if (r.dma && rg.dma_w && rg.dma_r && (num(rg.dma_w[0]) !== num(rg.dma_w[1]) || num(rg.dma_r[0]) !== num(rg.dma_r[1])))
        dm.appendChild(el("div", num(rg.dma_w[0]) + "–" + num(rg.dma_w[1]) + " / " + num(rg.dma_r[0]) + "–" + num(rg.dma_r[1]), "sub"));
      tr.appendChild(dm);
      var zc = el("td", r.z ? num(r.z.flash) + " / " + num(r.z.ram) : "–", "n");
      if (r.z && r.z.heap) zc.appendChild(el("div", "+ heap", "sub"));
      tr.appendChild(zc);
      var c1 = stressCell(l, [{ test: "isr", board: st.board, mode: "SPSC", cores: 1 }]);
      c1.classList.add("r"); tr.appendChild(c1);
      var c2 = stressCell(l, stressItems(l, ["two-irq"], 1));
      c2.classList.add("r"); tr.appendChild(c2);
      var c3 = boardCores() < 2 ? na() : stressCell(l, stressItems(l, ["isr", "two-irq"], 2));
      c3.classList.add("tc"); tr.appendChild(c3);
      tr.appendChild(verdictCell(l, "genmc"));
      tr.appendChild(verdictCell(l, "contract"));
      Array.prototype.forEach.call(tr.children, function (td, i) { td.setAttribute("data-col", cols[i][3]); });
      // a phone's compact table: the marks, and the row's other cells in a row under it, opened with the name's "more"
      var det = el("tr", null, "det"), dtd = el("td"), dl = el("div", null, "dl");
      Array.prototype.forEach.call(tr.children, function (c, i) {
        if (i === 0 || ["push", "pop", "score"].indexOf(cols[i][0]) >= 0) return;   // those stay in the row
        var row = el("div", null, "dr"), v = el("div", null, "dv");
        row.appendChild(el("span", cols[i][1], "dk"));
        Array.prototype.forEach.call(c.childNodes, function (n) { v.appendChild(n.cloneNode(true)); });
        row.appendChild(v); dl.appendChild(row);
      });
      moreLines(l).slice(5).forEach(function (d) { dl.appendChild(d); });
      dtd.colSpan = cols.length + MARKS.length; dtd.appendChild(dl); det.appendChild(dtd);
      tr.appendChild(markCell(l, [{ test: "isr", board: st.board, mode: "SPSC", cores: 1 }], "mk-isr", false));
      tr.appendChild(markCell(l, stressItems(l, ["two-irq"], 1), "mk-two", true));
      tr.appendChild(markCell(l, boardCores() > 1 ? stressItems(l, ["isr", "two-irq"], 2) : [], "mk-xc", true));
      var lm = vl.children[vl.children.length - 1];
      if (lm && lm.className === "libmore") lm.addEventListener("toggle", function () { det.classList.toggle("on", lm.open); });
      tb.appendChild(tr); tb.appendChild(det);
    });
    $("cmp-count").textContent = countLine(rs.length);
    var b = D.boards.filter(function (x) { return x.id === st.board; })[0], b2 = b.bench2;
    var src = b.name + " (" + b.core + ", " + b2.clock_mhz + " MHz). " + (b2.method_text ? b2.method_text + " " : "") +
      "Speed: benchmark version 2, each configuration in an image of its own (" + b2.records + ", commit " + b2.commit +
      ", " + b2.passes + " passes" + (b2.measure ? ", measure " + b2.measure : "") + "), " + b2.compiler + " " + b2.opt +
      " (Rust: " + b2.rustc + ", same opt-level), code in flash" + (b2.far_bytes ? ", library code that is not inlined at least " +
      b2.far_bytes + " bytes from its caller" : "") + "; small numbers: lowest and highest mean with the image at " +
      b2.placements.length + " placements. No other library's code is in the image, so with a cache this is the best case. " +
      "Every other cell: the configuration's own result file, in its \"more\"." +
      (D.contract ? " One-core contract check (same for every board): " + contractRuns() + ", up to " +
        D.contract.interrupts_per_call + " interrupts per call." : "");
    var ul = $("cmp-src");
    ul.textContent = "";
    srcItems(src).forEach(function (x) { ul.appendChild(el("li", x)); });
  }
  // the line under the table: how many are shown, and how many the default filter hides and why
  function countLine(n) {
    var hidden = 0;
    if (st.f.nosingle) {
      st.f.nosingle = false;
      hidden = D.libs.filter(keep).length - n;
      st.f.nosingle = true;
    }
    if (st.cores && boardCores() < Number(st.cores)) return "This board has one core.";
    return n + " of " + D.libs.length + " configurations shown" +
      (hidden ? "; " + hidden + " hidden: no interrupt use documented (clear the box to show them)" : "");
  }
  // a group's heading row: its text in a block that keeps to the visible width while the table scrolls sideways
  function sepRow(text) {
    var tr = el("tr", null, "sep"), td = el("td"), d = el("div", text);
    d.setAttribute("style", "position:sticky;left:6px;max-width:calc(100vw - 48px);white-space:normal");
    td.colSpan = COLS.length + 1 + MARKS.length; td.appendChild(d); tr.appendChild(td);
    return tr;
  }
  function contractRuns() {
    var rr = D.contract.runs || [D.contract];
    return (rr.length > 1 ? "runs of " : "run of ") + rr.map(function (x) {
      return x.date + " at commit " + x.commit + " (" + num(x.trials) + " trials)"; }).join(" and ");
  }
  // the source line as short items: at each sentence and before "small numbers" (mcp-server/vlquery.py source_items)
  function srcItems(s) {
    var p = s.split(/(\. (?=[A-Z])|; (?=small numbers))/), out = [];
    for (var i = 0; i < p.length; i += 2) out.push(p[i] + (i + 1 < p.length ? p[i + 1].replace(/ $/, "") : ""));
    return out;
  }

  // --- state in the address ---------------------------------------------------------------------------------------
  function readHash() {
    location.hash.replace(/^#/, "").split("&").forEach(function (kv) {
      var p = kv.split("="), k = p[0], v = decodeURIComponent(p[1] || "");
      if (k === "board" && D.boards.some(function (b) { return b.id === v; })) st.board = v;
      else if (k === "w") v.split(",").forEach(function (x, i) { if (METRICS[i]) st.w[METRICS[i].id] = Math.max(0, Math.min(10, parseInt(x, 10) || 0)); });
      else if (k === "f") v.split(",").forEach(function (x) { if (FLAGS.indexOf(x) >= 0) st.f[x] = true; else if (x === "two") st.cores = "2"; else if (x === "single") st.f.nosingle = false; });
      else if (k === "topo" && TOPOS.indexOf(v) >= 0) st.topo = v;
      else if (k === "cores" && (v === "1" || v === "2")) st.cores = v;
      else if (k === "lang" && (v === "C" || v === "C++" || v === "Rust")) st.lang = v;
      else if (k === "sort") { st.sort = v.replace(/^-/, ""); st.dir = v.charAt(0) === "-" ? -1 : 1; }
    });
  }
  function writeHash() {
    var parts = ["board=" + st.board];
    var w = METRICS.map(function (m) { return st.w[m.id]; });
    if (w.some(Boolean)) parts.push("w=" + w.join(","));
    // "hide configurations without documented interrupt use" is on by default: only its being off is written ("single")
    var f = FLAGS.filter(function (x) { return x !== "nosingle" && st.f[x]; });
    if (!st.f.nosingle) f.push("single");
    if (f.length) parts.push("f=" + f.join(","));
    if (st.topo) parts.push("topo=" + st.topo);
    if (st.cores) parts.push("cores=" + st.cores);
    if (st.lang) parts.push("lang=" + encodeURIComponent(st.lang));
    if (weighted() || st.sort !== "name" || st.dir !== 1) parts.push("sort=" + (st.dir < 0 ? "-" : "") + st.sort);
    history.replaceState(null, "", "#" + parts.join("&"));
  }
  function syncControls() {
    $("cmp-board").value = st.board;
    METRICS.forEach(function (m) { $("w-" + m.id).value = st.w[m.id]; $("wv-" + m.id).textContent = st.w[m.id]; });
    FLAGS.forEach(function (f) { $("f-" + f).checked = !!st.f[f]; });
    $("cmp-lang").value = st.lang;
    $("cmp-topo").value = st.topo; $("cmp-cores").value = st.cores;
  }
  function update() { syncControls(); writeHash(); render(); }

  function build() {
    var sel = $("cmp-board");
    D.boards.forEach(function (b) { var o = el("option", b.name + " (" + b.core + ")"); o.value = b.id; sel.appendChild(o); });
    sel.addEventListener("change", function () { st.board = sel.value; update(); });
    var wbox = $("cmp-weights");
    METRICS.forEach(function (m) {
      var lab = el("label", null, "w"), inp = el("input"), out = el("output", "0");
      lab.appendChild(el("span", m.label));
      inp.type = "range"; inp.min = 0; inp.max = 10; inp.step = 1; inp.id = "w-" + m.id; out.id = "wv-" + m.id;
      inp.addEventListener("input", function () {
        var was = weighted();
        st.w[m.id] = parseInt(inp.value, 10);
        if (!was && weighted()) { st.sort = "score"; st.dir = 1; }       // first weight set: rank by it
        if (!weighted() && st.sort === "score") { st.sort = "name"; st.dir = 1; }
        update();
      });
      lab.appendChild(inp); lab.appendChild(out); wbox.appendChild(lab);
    });
    FLAGS.forEach(function (f) { $("f-" + f).addEventListener("change", function (e) { st.f[f] = e.target.checked; update(); }); });
    $("cmp-lang").addEventListener("change", function (e) { st.lang = e.target.value; update(); });
    $("cmp-topo").addEventListener("change", function (e) { st.topo = e.target.value; update(); });
    $("cmp-cores").addEventListener("change", function (e) { st.cores = e.target.value; update(); });
    function reset() { st.w = { push: 0, pop: 0, block: 0, dma: 0 }; st.f = { nosingle: true }; st.lang = ""; st.topo = ""; st.cores = ""; st.sort = "name"; st.dir = 1; }
    function load() {
      reset(); st.sort = null; readHash();
      if (st.sort === null) { st.sort = weighted() ? "score" : "name"; st.dir = 1; }
      if (st.sort === "score" && !weighted()) st.sort = "name";
    }
    $("cmp-reset").addEventListener("click", function () { reset(); update(); });
    load();
    update();
    window.addEventListener("hashchange", function () { load(); syncControls(); render(); });
  }
  build();
})();
