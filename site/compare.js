// Interactive comparison (compare.html). Data: the JSON in #libdata, written
// by site/gen_libdata.py. No external code. State lives in the URL fragment,
// so a view can be linked.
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
  var FLAGS = ["clean", "permissive", "block", "zc", "genmc", "contract", "nounsafe", "nosingle"];
  var TOPOS = ["SPSC", "MPSC", "SPMC", "MPMC"];
  // Benchmark version 2 (one image per configuration) is shown for every board the data has it for;
  // version 1 (all libraries in one image) is archived and only shown for a board without version 2.
  var HAS2 = D.boards.some(function (b) { return !!b.bench2; });
  var st = { board: D.boards[0].id, w: { push: 0, pop: 0, block: 0, dma: 0 }, f: { nosingle: true }, lang: "", topo: "", cores: "", sort: "name", dir: 1 };

  function $(id) { return document.getElementById(id); }
  function el(tag, text, cls) {
    var e = document.createElement(tag);
    if (text != null) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  }
  // The readings of what a configuration's documentation offers (site/data/capabilities.json, method.html#capabilities):
  // a form in another configuration is named as such, never as a plain "no".
  function otherConf(r) {
    return "another configuration (" + r.config + ")" + (r.row ? ", a row of its own" : r.modes ? ", in the producer/consumer modes" :
      r.form ? ", timed as a configuration of its own: choose two cores above" : "");
  }
  // The two-cores cell reads like a count (the owner, 2026-12-08): the value first, one short line on what it is of,
  // the rest (records, quotes, long readings) in the cell's own closed "more"; those also stand on the library page.
  function runsText(x) { return x.errors ? num(x.errors) + " in " + x.runs_with_errors + " of " + x.runs + " runs" : "0 in " + x.runs + " runs"; }

  // a configuration's short name: no template arguments, no namespace (Topology::CrossCore<Topology::SPSC<>> -> CrossCore)
  function shortConf(c) { return c.replace(/<.*$/, "").replace(/^.*::/, ""); }
  // the records of a documented configuration's two-core result (capabilities two_cores "result"), in its "more"
  function recordsLine(res) {
    var rl = el("div", null, "sub"), ra = el("a", res.records);
    ra.href = REPO + "/" + res.records; rl.appendChild(document.createTextNode("the stress test's records: "));
    rl.appendChild(ra); if (res.note) rl.appendChild(document.createTextNode(" [" + res.note + "]"));
    return rl;
  }
  function moreIn(td, items) {
    if (!items.length) return td;
    var det = el("details", null, "libmore"); det.appendChild(el("summary", "more"));
    items.forEach(function (d) { det.appendChild(typeof d === "string" ? el("div", d, "sub") : d); });
    td.appendChild(det); return td;
  }
  // a count from a stress test's unit summary (site/stress_summaries.py): the summary in the cell's "more", with its
  // line that the runs' records are not in this release
  function summaryLine(paths) {
    var d = el("div", null, "sub");
    d.appendChild(document.createTextNode("the test's summary: "));
    paths.forEach(function (p, i) {
      if (i) d.appendChild(document.createTextNode(", "));
      var a = el("a", p); a.href = REPO + "/" + p; d.appendChild(a);
    });
    d.appendChild(document.createTextNode(" (the runs' records are not in this release)"));
    return d;
  }
  function countCell(x) {
    if (x.errors) return el("td", runsText(x), "bad");
    var td = el("td"); td.appendChild(el("strong", "0")); td.appendChild(document.createTextNode(" in " + x.runs + " runs"));
    return td;
  }
  function notCounted(td, x, why) {
    if (x.not_counted) td.appendChild(el("div", x.not_counted + (x.not_counted > 1 ? " runs" : " run") + " not counted: " + why, "sub"));
    return td;
  }
  // a mode's count in the two-interrupt test, on this board: the form whose speeds the view shows; the row's other
  // forms in that mode's runs (pxq: Topology::MPMC, the reserve/commit form) in the cell's "more"
  // the earlier SPMC order check's errors where the exact check's run of that setting has none (the reviewer,
  // 2026-12-09): the summary's note, not counted, not hidden
  function earlierLine(x) {
    var n = (x.note || "").replace(/^order errors under the earlier check: /, "").replace(/;.*$/, "");
    return "the earlier order check, " + x.measured + ": " + runsText(x) + ", " + n +
      ": that check's limit (method page, change log), not counted";
  }
  function starvedLine(x) {
    return x.not_valid_starved + (x.not_valid_starved > 1 ? " runs" : " run") +
      " not valid: starved (the library did not finish at this interrupt rate)";
  }
  function modeStressCell(l, cnt, also) {
    var td = countCell(cnt), more = [];
    if (l.mp.other_code || cores2(cnt)) td.appendChild(el("div", cnt.form, "sub"));
    if (cnt.exact_order_check) td.appendChild(el("div", "exact order check", "sub"));
    (also || []).forEach(function (x) { more.push("also in these runs: " + x.form + ", " + runsText(x)); });
    if (cnt.not_valid_starved) more.push(starvedLine(cnt));
    more.push(summaryLine([cnt.summary]));
    if (cnt.earlier) { more.push(earlierLine(cnt.earlier)); more.push(summaryLine([cnt.earlier.summary])); }
    if (cnt.exact_rerun) {
      more.push((mpMode() === "SPMC" ? "run again under the exact order check: " : "run again, " +
        cnt.exact_rerun.measured + ": ") + runsText(cnt.exact_rerun) +
        (cnt.exact_rerun.not_valid_starved ? "; " + starvedLine(cnt.exact_rerun) : ""));
      more.push(summaryLine([cnt.exact_rerun.summary]));
    }
    return moreIn(td, more);
  }
  function cores2(cnt) { return / OneCoreLock$/.test(cnt.form); }
  function twoCoresCell(l, sm) {
    var r = (l.capabilities || {}).two_cores || {}, tc, more = [];
    var observed = sm && l.two_cores_docs ? "observed: " + runsText(sm) : null;
    if (r.value === "another configuration") {   // a count stands on the row it was measured on, never here
      if (r.row) {   // a row of its own: a pointer, no number
        tc = el("td", "see " + shortConf(r.config), "mute");
        if (observed) tc.appendChild(el("div", "this one, " + observed, "sub"));
      } else {   // another configuration, not measured: this configuration's own observation first
        tc = el("td", observed || r.config + ": not measured", "mute");
        if (observed) tc.appendChild(el("div", r.config + ": not measured", "sub"));
      }
      if (r.quote) more.push("its documentation: " + r.quote);
      return moreIn(tc, more);
    }
    if (!sm) return el("td", "–", "mute");
    if (l.two_cores_docs) {   // built on atomics, two cores not stated or restricted: observed, no verdict
      tc = el("td", observed, "mute");
      var txt = l.two_cores_docs === "restricted" ? "its documentation: one core" : r.text || "not in its documentation";
      if (txt.length > 40 && txt.indexOf(": ") > 0) { more.push(txt); txt = txt.slice(0, txt.indexOf(": ")); }
      tc.appendChild(el("div", txt, "sub"));
      return moreIn(tc, more);
    }
    return el("td", r.value === "no" ? "its documentation: one core" : "not in its documentation", "mute");
  }
  // The two-cores cell in a producer/consumer view (the reviewer, 2026-12-09): no two-core count of ours is of that
  // mode, so the first line says so; the sub line says where the row was tested, SPSC, with no count (a result stands
  // only on the configuration it was measured on, the owner, 2026-12-09), or what its SPSC reading is. One rule for
  // every row with modes.
  function twoCoresSpsc(l, sm) {
    var r = (l.capabilities || {}).two_cores || {};
    if (l.two_cores_documented) return sm ? "tested on SPSC" : null;
    if (r.value === "another configuration") return r.row ? "SPSC: see " + shortConf(r.config) :
      sm && l.two_cores_docs ? "tested on SPSC" : "SPSC: " + r.config + ": not measured";
    if (!sm) return null;
    if (l.two_cores_docs) return "tested on SPSC";
    return "SPSC: " + (r.value === "no" ? "its documentation: one core" : "not in its documentation");
  }
  function twoCoresModeCell(l, sm) {
    var m2 = ((l.mp.stress_two_cores || {}).pico2 || {})[mpMode()];   // the column is the Pico 2's in every view
    if (m2) return modeStressCell(l, m2);   // measured in this mode on two cores (pxq CrossCore with OneCoreLock)
    var tc = el("td", mpMode() + ": not measured on two cores", "mute"), t = twoCoresSpsc(l, sm);
    if (t) tc.appendChild(el("div", t, "sub"));
    var tres = ((l.capabilities || {}).two_cores || {}).result;
    if (sm && l.two_cores_documented && tres && tres.records) moreIn(tc, [recordsLine(tres)]);
    return tc;
  }

  // Not a form of the library: its documentation gives it only with the application's own lock around the calls.
  function appLock(r) { return "no; its documentation: only with the application's own lock (" + r.config + ", " + r.where + ")"; }
  // What else a configuration's library offers, not measured (also_offers): the line under its name.
  function alsoOffers(l) {
    var a = l.also_offers || [];
    return a.length ? "also offers, not measured: " + a.map(function (x) { return x.what; }).join("; ") : null;
  }

  // The row's version line (the owner, 2026-12-09): "<version> · tools vX.Y", the owner's mark on it in words; the
  // commit and the version's notes are in "more" (moreLines)
  function versionLine(l, tools) {
    var v = l.version ? l.version.split(", ")[0] : l.commit;
    var d = el("div", v + (tools ? " · " + tools.slice(2) : "") + (l.own ? " · " : ""), "sub");
    if (l.own) { var oa = el("a", "⚠ owner's library"); oa.href = "method.html#conflict-of-interest"; d.appendChild(oa); }
    return d;
  }
  // At most one short visible line under the name, only to tell the row from another of its library: what the speeds
  // of a mode's view are of, a two-core form, a single-context variant the name does not call so, no numbers here.
  function rowLine(l, r) {
    if (mpMode()) return r.nomode ? mpMode() + ": not on this board's core" :
      mpMode() + " mode" + (l.mp.other_code ? "" : ", the same code as SPSC");
    if (formOf(l)) return "speeds: its two-core form " + shortConf(l.two_cores_form.config);
    if (l.single_context && !/single-context/.test(l.name)) return "single-context variant (no ISR safety claimed)";
    if (l.not_available && l.not_available[st.board]) return "not measured on this board";
    return null;
  }
  // What goes in the row's "more" before its documentation's readings: the commit and the version's notes, the owner's
  // mark in full, the version notes of a column, the boards it is tested on, the readings of its documentation
  function moreLines(l) {
    var out = [], vn = l.version ? l.version.split(", ").slice(1) : [];
    if (l.version) out.push(el("div", "commit " + l.commit + (vn.length ? "; " + vn.join(", ") : ""), "sub"));
    if (l.own) {
      var own = el("div", null, "tag warn"), oa = el("a", "⚠ written by the project owner");
      oa.href = "method.html#conflict-of-interest"; own.appendChild(oa); out.push(own);
    }
    if (l.contract_tested_version) out.push(el("div", "One-core contract column: checked on v" +
      l.contract_tested_version + ", not on " + l.version, "tag warn"));
    if (l.size_tested_version) out.push(el("div", "Code / RAM column: measured on v" +
      l.size_tested_version + ", not on " + l.version, "tag warn"));
    if (l.boards_only) out.push(el("div", "tested on " + l.boards_only.map(function (id) {
      return D.boards.filter(function (x) { return x.id === id; }).map(function (x) { return x.name; })[0] || id; }).join(", ") +
      " only: " + l.boards_only_why, "tag"));
    if (l.unsafe_by_own_docs) out.push(el("div", "not ISR-safe in this configuration by its own documentation", "tag"));
    if (l.no_concurrency_claim) out.push(el("div", "its documentation makes no statement on concurrency: results observed", "tag"));
    if (formOf(l)) out.push(el("div", "its form for two cores, " + l.two_cores_form.config + ", is a configuration of its own", "tag"));
    if (l.not_available && l.not_available[st.board]) out.push(el("div", l.not_available[st.board], "tag"));
    return out;
  }

  // The stress cell's line under its count when the campaign tested another commit of the library than the row shows
  // (gen_libdata.py stress_tested_commits, from the campaign's own pins): the version is part of what was measured.
  function stressTested(l) {
    return "measured on " + (l.stress_tested_version ? "v" + l.stress_tested_version : "commit " + l.stress_tested_commits.join(", "));
  }

  // Every result stands on the configuration it was measured on (the owner, 2026-12-09): in a view of another
  // configuration of the row (another producer/consumer mode) its cell names the configurations tested, with no number;
  // "not tested" only where no configuration of the row has the test.
  var CONFS = ["SPSC", "MPSC", "SPMC", "MPMC"];
  function viewConf() { return mpMode() || "SPSC"; }
  function testedOn(on) { return "tested on " + on.join(", "); }
  // GenMC: the row's result is of the configurations libs-meta genmc_of names (SPSC where it names none); a mode's
  // own result is in mp.genmc. {text} for the shown configuration's result, {on} for the others tested, or null.
  function genmcRes(l) {
    var c = viewConf(), own = (l.mp && l.mp.genmc) || {}, of = l.genmc_of || ["SPSC"];
    if (own[c]) return { text: own[c] };
    if (l.genmc && of.indexOf(c) >= 0) return { text: l.genmc };
    var on = CONFS.filter(function (x) { return (l.genmc && of.indexOf(x) >= 0) || !!own[x]; });
    return on.length ? { on: on } : null;
  }
  // the configurations of the row the one-core contract check ran on, other than the one shown
  function contractOn(l) {
    var c = viewConf();
    return CONFS.filter(function (x) { return x !== c && !!(l.contract && l.contract[x]); });
  }
  // a mode of the row in the two-interrupt stress test (libs-meta mp.two_interrupt_test), on a board whose core runs it
  function inTwoIrq(l, mode, nomode) { return !nomode && !!(l.mp && (l.mp.two_interrupt_test || []).indexOf(mode) >= 0); }
  // in a producer/consumer view: the row's stress group, by the result of the mode shown (the owner, 2026-12-09)
  function modeState(l, nomode) {
    if (l.no_interrupt_checks) return "untested";
    return inTwoIrq(l, mpMode(), nomode) || (!nomode && (((l.mp || {}).stress_two_cores || {}).pico2 || {})[mpMode()]) ?
      "twoirq" : "elsewhere";
  }
  // in a producer/consumer view: the configurations of the row the ISR stress tests ran on, on this board
  function stressOn(l, nomode) {
    return (l.stress[st.board] ? ["SPSC"] : []).concat(CONFS.filter(function (x) {
      return x !== mpMode() && inTwoIrq(l, x, nomode); }));
  }
  function num(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, " "); }
  function dec1(n) { return n.toFixed(1); }
  // A speed cell: the value and, where the placement experiment moved it at the
  // precision shown, the lowest and highest mean over the placements below it.
  function speedCell(v, rng, fmt) {
    var td = el("td", v ? fmt(v) : "–", "n");
    if (v && rng && fmt(rng[0]) !== fmt(rng[1])) td.appendChild(el("div", fmt(rng[0]) + "–" + fmt(rng[1]), "sub"));
    return td;
  }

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
    // "hide single-context variants" is on by default: only its being off is written ("single")
    var f = FLAGS.filter(function (x) { return x !== "nosingle" && st.f[x]; });
    if (!st.f.nosingle) f.push("single");
    if (f.length) parts.push("f=" + f.join(","));
    if (st.topo) parts.push("topo=" + st.topo);
    if (st.cores) parts.push("cores=" + st.cores);
    if (st.lang) parts.push("lang=" + encodeURIComponent(st.lang));
    if (weighted() || st.sort !== "name" || st.dir !== 1) parts.push("sort=" + (st.dir < 0 ? "-" : "") + st.sort);
    history.replaceState(null, "", "#" + parts.join("&"));
  }

  // Stress result over all boards: "clean", "errors" or "untested"; "observed" where the library's
  // documentation makes no statement on concurrency (no verdict).
  function stressState(lib) {
    if (lib.no_concurrency_claim) return "observed";
    var runs = 0, errs = 0, tc = twoCoresOnly(lib);
    Object.keys(lib.stress).forEach(function (b) { runs += lib.stress[b].runs; errs += lib.stress[b].errors; });
    if (tc) { runs = tc.runs; errs = tc.errors; }
    return errs ? "errors" : runs ? "clean" : "untested";
  }
  // A row whose form is two cores and that has no one-core ISR count (pxq's Topology::CrossCore; the reviewer,
  // 2026-12-09): its stress cell points to its two-core count, the Pico 2's, on every board; the groups and the
  // "0 errors" filter go by it
  function twoCoresOnly(l) {
    return !Object.keys(l.stress).length && l.two_cores_documented && l.smp.pico2 ? l.smp.pico2 : null;
  }
  function twoCoresPointer(x, sub, more) {
    var td = x.errors ? el("td", "two cores: " + runsText(x), "bad") : el("td", "two cores: ");
    if (!x.errors) { td.appendChild(el("strong", "0")); td.appendChild(document.createTextNode(" in " + x.runs + " runs")); }
    td.appendChild(el("div", sub, "sub"));
    return moreIn(td, more);
  }
  function weighted() { return METRICS.some(function (m) { return st.w[m.id] > 0; }); }

  // The speeds that apply to the chosen use: with MPSC, SPMC or MPMC those of that mode
  // (null where the mode does not exist on the board's core), otherwise the SPSC ones.
  function mpMode() { return st.topo && st.topo !== "SPSC" ? st.topo : ""; }
  // The one-core contract check of the chosen producer/consumer mode (verify/contract).
  function contractOf(l) {
    if (formOf(l)) return l.two_cores_form.contract || null;
    return l.contract ? l.contract[mpMode() || "SPSC"] : null;
  }
  // A library whose form for two cores is a configuration of its own, timed (libs.json two_cores_form): in the view
  // of two cores its row shows that form's numbers.
  function formOf(l) { return st.cores === "2" && !mpMode() && !l.two_cores_documented && l.two_cores_form ? l.two_cores_form : null; }
  // the tools tag as the page shows it: "tools v1.0" for tools-v1.0 (site/tools_version.py shown())
  function toolsText(t) { return /^tools-/.test(t) ? "tools " + t.slice(6) : t; }

  function two() {
    return D.boards.some(function (b) { return b.id === st.board && !!b.bench2; });
  }
  function speedOf(l) {
    var mode = mpMode(), key = two() ? "speed2" : "speed";
    if (formOf(l)) return (formOf(l)[key] || {})[st.board] || null;
    if (!mode) return (l[key] || {})[st.board] || null;
    if (!l.mp || l.mp.modes.indexOf(mode) < 0) return null;
    return ((l.mp[key] || {})[st.board] || {})[mode] || null;
  }

  // Flash and RAM the configuration adds on the chosen board (of the chosen mode), or null.
  function sizeOf(l) {
    var mode = mpMode();
    if (formOf(l)) return (formOf(l).size || {})[st.board] || null;
    if (!mode) return (l.size || {})[st.board] || null;
    if (!l.mp || !l.mp.size || l.mp.modes.indexOf(mode) < 0) return null;
    return (l.mp.size[st.board] || {})[mode] || null;
  }

  function rows() {
    var best = {};
    METRICS.forEach(function (m) {
      D.libs.forEach(function (l) {
        var s = speedOf(l), v = s ? m.get(s) : null;
        if (v && (!best[m.id] || v < best[m.id])) best[m.id] = v;
      });
    });
    var wsum = METRICS.reduce(function (a, m) { return a + st.w[m.id]; }, 0);
    return D.libs.filter(function (l) {
      var s = speedOf(l) || {};
      if (!plainKeep(l) || !inView(l)) return false;
      if (st.f.clean && (mpMode() || stressState(l) !== "clean")) return false;   // no mode has a stress count on this page
      if (st.f.block && !s.block) return false;
      if (st.f.zc && (mpMode() ? !s.dma_w : !l.zero_copy)) return false;   // zero-copy is not timed in the MP modes
      if (st.f.genmc && !(genmcRes(l) || {}).text) return false;
      if (st.f.contract && !(contractOf(l) && contractOf(l).verdict === "pass")) return false;
      return true;
    }).map(function (l) {
      var nomode = !!(mpMode() && !speedOf(l));
      var s = speedOf(l) || {}, r = { lib: l, s: s, state: mpMode() ? modeState(l, nomode) : stressState(l), score: null, missing: [], nomode: nomode };
      METRICS.forEach(function (m) { r[m.id] = m.get(s); });
      r.z = sizeOf(l); r.size = r.z ? r.z.flash : null;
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

  // The choice of the view (producers and consumers, cores): does the configuration have numbers for it?
  function inView(l) {
    if (st.topo === "SPSC" || !st.topo) {
      if (st.topo && l.single_context) return false;
      if (st.cores === "2" && !l.two_cores_documented && !l.two_cores_form) return false;
    } else {
      if (!l.mp || l.mp.modes.indexOf(st.topo) < 0) return false;
      if (st.cores === "2" && l.mp.cores < 2) return false;
    }
    return true;
  }
  // the filters that are not on a result: board, licence, documentation, variant, language
  function plainKeep(l) {
    if (l.boards_only && l.boards_only.indexOf(st.board) < 0) return false;   // tested on these boards only (its licence)
    if (st.f.permissive && !l.license.split(" OR ").some(function (x) { return PERMISSIVE.test(x); })) return false;   // a dual licence counts if one choice is permissive
    if (st.f.nounsafe && l.unsafe_by_own_docs) return false;
    if (st.f.nosingle && l.single_context) return false;
    if (st.lang && l.lang !== st.lang) return false;
    return true;
  }

  // Supported, not tested (the owner, 2026-12-09; the proposal of the same day): in a view of a producer/consumer mode
  // or of two cores, a configuration whose documentation offers that choice but has no numbers for it stays on the page
  // as a row without numbers, from its capability readings alone (site/data/capabilities.json): the "several" reading
  // for a mode on any cores, the "two cores" reading for SPSC on two cores, an also-offers entry that names its modes
  // and cores. {line, where} or null.
  function supportOf(l) {
    var mode = mpMode(), two2 = st.cores === "2", c = l.capabilities || {}, r;
    if (!mode && !two2) return null;
    if (mode && !two2) {
      r = c.several || {};
      if (r.value === "with the application's lock") return { line: "only with the application's own lock: " + r.config + " (" + r.where + ")", where: r.where, lock: true };
      if (r.value === "this configuration") return { line: "this configuration (" + r.where + ")", where: r.where };
      if (r.value === "another configuration" && !r.row && !r.modes) return { line: r.config + " (" + r.where + ")", where: r.where };
    }
    if (!mode && two2) {
      r = c.two_cores || {};
      if (r.value === "another configuration" && !r.row && !r.form) return { line: r.config + " (" + r.where + ")", where: r.where };
    }
    var ao = mode ? (l.also_offers || []).filter(function (x) {
      return x.modes && x.modes.indexOf(mode) >= 0 && (!two2 || x.cores >= 2); })[0] : null;
    return ao ? { line: ao.what + " (" + ao.where + ")", where: ao.where } : null;
  }
  // The supported rows of the view: none while a filter on results is set; none for a library with a row in the view;
  // one per library and form (the same reading on several of its configurations): a configuration that is not
  // single-context, in a view of two cores the one whose documentation names two cores. By name.
  function supportedRows(shown) {
    if (st.f.clean || st.f.block || st.f.zc || st.f.genmc || st.f.contract) return [];
    var has = {}, at = {}, out = [];
    shown.forEach(function (r) { has[r.lib.library || r.lib.name] = 1; });
    D.libs.forEach(function (l) {
      if (l.single_context || inView(l) || !plainKeep(l)) return;
      var s = supportOf(l), lib = l.library || l.name, k;
      if (!s || has[lib]) return;
      k = lib + "\n" + s.where;
      if (k in at) {
        if (st.cores === "2" && l.two_cores_documented && !out[at[k]].lib.two_cores_documented) out[at[k]] = { lib: l, line: s.line, lock: !!s.lock };
        return;
      }
      at[k] = out.length; out.push({ lib: l, line: s.line, lock: !!s.lock });
    });
    return out.sort(function (a, b) { return a.lib.name.localeCompare(b.lib.name); });
  }

  // the stress groups: in a producer/consumer view by the mode's own result (twoirq, elsewhere), else by the SPSC test's
  var GROUP = { clean: 0, twoirq: 1, elsewhere: 2, untested: 3, observed: 4, errors: 5 };
  function sortRows(rs) {
    var k = st.sort, d = st.dir;
    rs.sort(function (a, b) {
      var x, y;
      // Whatever the order, the table is in three groups: error-free, not tested, with errors.
      if (GROUP[a.state] !== GROUP[b.state]) return GROUP[a.state] - GROUP[b.state];
      if (k === "score" && weighted()) return d * (b.score - a.score) || a.lib.name.localeCompare(b.lib.name);
      if (k === "name" || k === "license" || k === "lang") { x = a.lib[k].toLowerCase(); y = b.lib[k].toLowerCase(); return d * x.localeCompare(y) || a.lib.name.localeCompare(b.lib.name); }
      if (k === "stress") { x = mpMode() ? null : (a.lib.stress[st.board] || {}).errors; y = mpMode() ? null : (b.lib.stress[st.board] || {}).errors; }
      else { x = a[k]; y = b[k]; }
      if (x == null && y == null) return a.lib.name.localeCompare(b.lib.name);
      if (x == null) return 1;            // no value: always last
      if (y == null) return -1;
      return d * (x - y) || a.lib.name.localeCompare(b.lib.name);
    });
    return rs;
  }

  var COLS = [["name", "Library"], ["license", "License"], ["lang", "Lang."], ["push", "1 byte push"], ["pop", "1 byte pop"],
              ["block", "64-byte block, cycles/byte"], ["dma", "Zero-copy write / read, cycles"], ["size", "Code / RAM, bytes"],
              ["stress", "ISR stress errors, this board"], [null, "Two cores (Pico 2)"], [null, "GenMC (C11)"],
              [null, "One-core contract, every instruction"]];

  function render() {
    var rs = sortRows(rows()), w = weighted(), t = $("cmp-table");
    t.textContent = "";
    var hr = el("tr");
    (w ? [COLS[0], ["score", "Score (your weights)"]].concat(COLS.slice(1)) : COLS).forEach(function (c) {
      var th = el("th");
      if (c[0]) {
        var b = el("button", c[1] + (st.sort === c[0] ? (st.dir > 0 ? " ▲" : " ▼") : ""), "sortb");
        b.type = "button";
        b.addEventListener("click", function () {
          if (st.sort === c[0]) st.dir = -st.dir; else { st.sort = c[0]; st.dir = 1; }
          update();
        });
        th.setAttribute("aria-sort", st.sort === c[0] ? (st.dir > 0 ? "ascending" : "descending") : "none");
        th.appendChild(b);
      } else th.textContent = c[1];
      hr.appendChild(th);
    });
    t.appendChild(el("thead")).appendChild(hr);
    var tb = t.appendChild(el("tbody")), prev = null;
    // which tools made the numbers shown: version 2's are the library's own (its tools version), version 1's are the
    // archive's (its commit is in the line under the table)
    var B = D.boards.filter(function (x) { return x.id === st.board; })[0];
    function toolsOf(l) {
      if (two()) return l.tools ? ", " + toolsText(l.tools) : "";
      return B && B.bench && B.bench.tools ? ", archive v1" : "";
    }
    rs.forEach(function (r) {
      var l = r.lib, tr = el("tr");
      if (prev !== r.state) {
        // a group's heading is short and stays in the visible width when the table scrolls (the owner, 2026-12-09);
        // what the groups mean is in the fold "How to read this page"
        tb.appendChild(sepRow(r.state === "errors" ? "Errors in the ISR stress test, on this or another board"
          : r.state === "clean" ? "0 errors in the ISR stress test, on every board tested"
          : r.state === "twoirq" ? mpMode() + ": in the two-interrupt stress test"
          : r.state === "elsewhere" ? mpMode() + ": no stress result of its own"
          : r.state === "observed" ? "No statement on concurrency: results observed, no verdict" : "Not in the ISR stress campaign shown here"));
      }
      prev = r.state;
      var name = el("td"), a = el("a", l.name);
      a.href = l.url; name.appendChild(a);
      // Under the name (the owner, 2026-12-09, a phone's width): the short version line, the owner's mark on it, and
      // at most one short line that tells this row from another of its library (rowLine); the rest in "more"
      name.appendChild(versionLine(l, toolsOf(l)));
      var one = rowLine(l, r);
      if (one) name.appendChild(el("div", one, "sub"));
      var fold = moreLines(l), sr = (l.capabilities || {}).several || {};
      if (!l.mp && sr.value === "another configuration") fold.push(el("div", "more than one producer or consumer: " +
        otherConf(sr) + (sr.row ? "" : ", not measured"), "tag"));
      else if (!l.mp && sr.value === "with the application's lock") fold.push(el("div", "more than one producer or consumer: " +
        appLock(sr), "tag"));
      var ao = alsoOffers(l);
      if (ao) fold.push(el("div", ao, "sub"));
      if (l.mp) {
        // the modes once: no "MPSC, SPMC, MPMC:" label when the line's text names them itself; in a mode's view what
        // the speeds are of is the visible line (rowLine), not repeated here
        fold.push(el("div", "also " + (l.mp.modes.every(function (m) { return l.mp.via.indexOf(m) >= 0; }) ? "" :
          l.mp.modes.join(", ") + ": ") + l.mp.via +
          (l.mp.cores < 2 ? "; one core" : "; also two cores") +
          (!mpMode() && l.mp.other_code ? "; speeds shown are for SPSC, choose a mode above for its speeds" : ""), "tag"));
        var li = mpMode() && (l.mp.lock_isr || {})[st.board];
        if (li) {   // the lock form, the configuration this view shows, in the ISR test (main and an interrupt, SPSC)
          fold.push(el("div", "the lock form in the ISR test (SPSC): " + runsText({errors: li.errors,
            runs_with_errors: li.runs_with_errors, runs: li.runs}) + (li.not_counted ? "; " + li.not_counted +
            (li.not_counted > 1 ? " runs" : " run") + " not counted: starved by the interrupt load" : ""), "sub"));
          fold.push(summaryLine([li.summary]));
        }
      }
      if (fold.length) {
        var det = el("details", null, "libmore");
        det.appendChild(el("summary", "more"));
        fold.forEach(function (d) { det.appendChild(d); });
        name.appendChild(det);
      }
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
      var sb = l.stress[st.board], sc, nic = l.no_interrupt_checks;
      if (nic) { sc = el("td", "not applicable", "mute"); sc.appendChild(el("div", nic.why + " (" + nic.where + ")", "sub")); }
      else if (mpMode()) {   // the SPSC count is not this mode's: the mode's own count where it was tested, else no number
        var ms = !r.nomode && ((l.mp.stress || {})[st.board] || {})[mpMode()];
        var m2 = !r.nomode && ((l.mp.stress_two_cores || {}).pico2 || {})[mpMode()];
        if (ms) sc = modeStressCell(l, ms, ((l.mp.stress_also || {})[st.board] || {})[mpMode()]);
        else if (m2) sc = twoCoresPointer(m2, "Pico 2, " + m2.form.replace(/^(MPSC|SPMC), /, ""), [summaryLine([m2.summary])]);
        else sc = el("td", stressOn(l, r.nomode).length ? testedOn(stressOn(l, r.nomode)) : "not tested", "mute");
      }
      else if (!sb && twoCoresOnly(l)) {
        var tr2 = ((l.capabilities || {}).two_cores || {}).result || {}, oc = tr2.one_core, more2 = [];
        if (tr2.records) more2.push(recordsLine(tr2));
        if (oc) more2.push("also run on one core in the same campaign: " + runsText(oc));
        sc = twoCoresPointer(twoCoresOnly(l), "Pico 2", more2);
      }
      else if (!sb) sc = el("td", "not tested", "mute");
      else if (l.no_concurrency_claim) sc = el("td", "observed: " + (sb.errors ? num(sb.errors) + " errors in " +
        sb.runs_with_errors + " of " + sb.runs + " runs" : "0 errors in " + sb.runs + " runs"), "mute");
      else if (sb.errors) sc = el("td", num(sb.errors) + " in " + sb.runs_with_errors + " of " + sb.runs + " runs", "bad");
      else {
        sc = el("td"); sc.appendChild(el("strong", "0")); sc.appendChild(document.createTextNode(" in " + sb.runs + " runs"));
        if (r.state === "errors") sc.appendChild(el("div", "errors on another board", "bad"));
      }
      if (!mpMode() && !nic && sb && l.stress_tested_commits) sc.appendChild(el("div", stressTested(l), "sub"));
      if (!mpMode() && sb && sb.not_counted) sc.appendChild(el("div", sb.not_counted + (sb.not_counted > 1 ? " runs" : " run") +
        " not counted: starved by the interrupt load", "sub"));
      if (!mpMode() && !nic && sb && (l.stress_summaries || {})[st.board]) moreIn(sc, [summaryLine(l.stress_summaries[st.board])]);
      sc.classList.add("r");
      tr.appendChild(sc);
      var sm = l.smp.pico2, tc;
      if (mpMode()) tc = twoCoresModeCell(l, sm);
      else if (!l.two_cores_documented) tc = twoCoresCell(l, sm);
      else if (!sm) tc = el("td", "–", "mute");
      else if (sm.errors) tc = el("td", num(sm.errors) + " in " + sm.runs_with_errors + " of " + sm.runs + " runs", "bad");
      else { tc = el("td"); tc.appendChild(el("strong", "0")); tc.appendChild(document.createTextNode(" in " + sm.runs + " runs")); }
      var tres = ((l.capabilities || {}).two_cores || {}).result;
      if (!mpMode() && sm && l.two_cores_documented && tres && tres.records) moreIn(tc, [recordsLine(tres)]);
      if (!mpMode() && sm && l.two_cores_documented && sm.not_counted) tc.appendChild(el("div", sm.not_counted +
        (sm.not_counted > 1 ? " runs" : " run") + " not counted: starved", "sub"));
      tc.classList.add("tc");   // wraps: a documentation quote under it can be long
      tr.appendChild(tc);
      var gr = genmcRes(l);
      tr.appendChild(gr && gr.text ? el("td", gr.text) : el("td", gr ? testedOn(gr.on) : "not tested", "mute"));
      var ct = contractOf(l), cc;
      if (ct && l.no_concurrency_claim) {
        cc = el("td", "observed: " + (ct.verdict === "pass" ? "passes" : "fails"), "mute");
        cc.appendChild(el("div", num(ct.trials) + " trials", "sub"));
      } else if (ct) {
        cc = el("td");   // the verdict in a badge of its colour (site/verdicts.py), the text unchanged
        cc.appendChild(el("span", ct.verdict, ct.verdict === "pass" ? "v-ok" : "v-bad"));
        cc.appendChild(el("div", num(ct.trials) + " trials", "sub"));
        var rc = mpMode() === "MPSC" && l.contract["MPSC reserve/commit"];
        if (rc) cc.appendChild(el("div", "reserve/commit: " + rc.verdict + ", " + num(rc.trials) + " trials", "sub"));
      } else if (l.no_interrupt_checks) cc = el("td", "not applicable", "mute");   // the stress cell gives the reason
      else if (l.single_context) cc = el("td", "not claimed", "mute");
      else cc = el("td", !formOf(l) && contractOn(l).length ? testedOn(contractOn(l)) : "not tested", "mute");
      tr.appendChild(cc);
      tb.appendChild(tr);
    });
    // Supported, not tested: after the measured rows, in a group of their own; no number, no verdict, no colour
    var sup = supportedRows(rs);
    if (sup.length) {
      tb.appendChild(sepRow("Supported, not tested: no numbers"));
      sup.forEach(function (x) {
        var l = x.lib, tr = el("tr"), name = el("td"), a = el("a", l.name);
        a.href = l.url; name.appendChild(a);
        name.appendChild(versionLine(l, ""));
        name.appendChild(el("div", "supported, not tested: " + (mpMode() || "SPSC") + (st.cores === "2" ? " on two cores" : "") +
          (x.lock ? " with app's lock" : ""), "sub"));
        var sf = moreLines(l);
        sf.push(el("div", "its documentation: " + x.line, "tag"));
        var sdet = el("details", null, "libmore");
        sdet.appendChild(el("summary", "more"));
        sf.forEach(function (d) { sdet.appendChild(d); });
        name.appendChild(sdet);
        tr.appendChild(name);
        if (w) tr.appendChild(el("td", "–", "mute"));
        tr.appendChild(el("td", l.license)); tr.appendChild(el("td", l.lang));
        for (var i = 3; i < COLS.length; i++) tr.appendChild(el("td", "–", "mute"));
        tb.appendChild(tr);
      });
    }
    $("cmp-count").textContent = rs.length + " of " + D.libs.length + " configurations shown" +
      (sup.length ? "; " + sup.length + " supported, not tested" : "") +
      (mpMode() ? ". Speeds: each library's " + mpMode() + " mode, one caller at a time" : "");
    var b = D.boards.filter(function (x) { return x.id === st.board; })[0];
    // version 2's numbers: the clock of its records and their method version (site/series_info.py); version 1's: its record's clock
    // (a list of short items in the page's fold "Where these numbers come from": srcItems)
    var src = b.name + " (" + b.core + ", " + (two() ? b.bench2.clock_mhz : b.clock_mhz) + " MHz). " +
      (two() && b.bench2.method_text ? b.bench2.method_text + " " : "") + "Speed: " +
      (two() ? "benchmark version 2, each configuration in an image of its own (" + b.bench2.records + ", commit " + b.bench2.commit +
        ", " + b.bench2.passes + " passes" + (b.bench2.measure ? ", measure " + b.bench2.measure : "") + "), " + b.bench2.compiler + " " + b.bench2.opt + " (Rust: " + b.bench2.rustc +
        ", same opt-level), code in flash" + (b.bench2.far_bytes ? ", library code that is not inlined at least " + b.bench2.far_bytes +
        " bytes from its caller" : "") + "; small numbers: lowest and highest mean with the image at " +
        b.bench2.placements.length + " placements. No other library's code is in the image, so with a cache this is the best case" +
        (b.size ? ". Code and RAM: " + b.size.record + (b.size.tools ? " (" + b.size.tools + ")" : "") : "") :
      (mpMode() ? (b.mp_bench ? b.mp_bench.record : "no record of the modes on this board")
                 : b.bench.record + (b.rust_bench ? " and, for the Rust libraries, " + b.rust_bench.record : "") +
                   (b.nordic_bench ? "; for Nordic's nrf_ringbuf, " + b.nordic_bench.record : "")) +
      (b.bench.tools ? " (" + b.bench.tools + ")" : "") + ", " +
      b.bench.compiler + " " + b.bench.opt + (b.rust_bench && b.rust_bench.rustc ? " (Rust: " + b.rust_bench.rustc.split(" (")[0] + ", same opt-level)" : "") +
      ", code in flash" +
      (!mpMode() && b.bench.placement ? "; small numbers: lowest and highest mean with the library code at " + b.bench.placement.shifts.length +
        " placements (moved by " + b.bench.placement.shifts[0] + " to " + b.bench.placement.shifts[b.bench.placement.shifts.length - 1] + " bytes)" : "") +
      (b.size ? ". Code and RAM: " + b.size.record + (b.size.tools ? " (" + b.size.tools + ")" : "") : "")) +
      ". ISR stress: " +
      (b.stress ? b.stress.valid_runs + " valid runs" + (b.stress.parts ? " in " + b.stress.parts + " parts, each library in one" : "") + ", campaign " + b.stress.campaign : "no campaign") + "." +
      (D.contract ? " One-core contract check (same for every board): " + contractRuns() + ", up to " +
        D.contract.interrupts_per_call + " interrupts per call." : "");
    var ul = $("cmp-src");
    ul.textContent = "";
    srcItems(src).forEach(function (t) { ul.appendChild(el("li", t)); });
  }

  // a group's heading row: its text in a block that keeps to the visible width while the table scrolls sideways
  function sepRow(text) {
    var tr = el("tr", null, "sep"), td = el("td"), d = el("div", text);
    d.setAttribute("style", "position:sticky;left:6px;max-width:calc(100vw - 48px);white-space:normal");
    td.colSpan = COLS.length + 1; td.appendChild(d); tr.appendChild(td);
    return tr;
  }
  // the stored runs of the one-core contract check (libs.json contract.runs; one run before 2026-12-09)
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
    if ($("cmp-v2-note")) $("cmp-v2-note").hidden = !HAS2;
    $("cmp-topo").addEventListener("change", function (e) { st.topo = e.target.value; update(); });
    $("cmp-cores").addEventListener("change", function (e) { st.cores = e.target.value; update(); });
    function reset() { st.w = { push: 0, pop: 0, block: 0, dma: 0 }; st.f = { nosingle: true }; st.lang = ""; st.topo = ""; st.cores = ""; st.sort = "name"; st.dir = 1; }
    function load() {
      reset(); st.sort = null; readHash();
      // an address with weights and no sort key is ranked by them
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
