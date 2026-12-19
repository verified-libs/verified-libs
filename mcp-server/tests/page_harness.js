// Runs site/compare.js itself, without a browser, for the parity test
// (tests/test_parity.py). A small stand-in for the page gives the script what
// it asks for; after each load the table is read back as text.
//
//   gjs page_harness.js COMPARE_JS DATA_JSON FRAGMENTS_FILE
//   (COMPARE_JS may be several files joined by ":", read one after the other: the ring buffers' page is
//   site/compare-core.js:site/compare.js, as site/build.py puts them in one <script>)
//   (compare.js with libs.json, compare-crc.js with crc.json, or compare-pools.js with pools.json)
//
// FRAGMENTS_FILE: one address fragment per line. Output: one JSON line per
// fragment: {hash, written, header, rows, seps, count, src, note, hidden}, and first one
// line with the engine's order of the printable ASCII characters.
const GLib = imports.gi.GLib;

function read(path) {
  const [ok, bytes] = GLib.file_get_contents(path);
  if (!ok) throw new Error("cannot read " + path);
  return new TextDecoder().decode(bytes);
}

function Node(tag) {
  this.tag = tag; this.text = null; this.children = []; this.className = ""; this.listeners = {};
  const self = this;
  this.classList = { add: function (c) { self.className += " " + c; },
                    toggle: function (c, on) { if (on) self.className += " " + c; } };
}
// what the phone's fold-out row (compare.js) copies of a cell: its text and its children
Object.defineProperty(Node.prototype, "childNodes", {
  get: function () {
    const t = this.text != null ? [Object.assign(new Node("#text"), { text: this.text })] : [];
    return t.concat(this.children);
  }
});
Node.prototype.cloneNode = function () {
  const n = new Node(this.tag); n.text = this.text; n.className = this.className;
  n.children = this.children.map(function (c) { return c.cloneNode(); });
  return n;
};
Object.defineProperty(Node.prototype, "textContent", {
  get: function () { return flat(this).join(""); },
  set: function (v) { this.children = []; this.text = v === "" ? null : String(v); }
});
Node.prototype.appendChild = function (c) { this.children.push(c); return c; };
Node.prototype.setAttribute = function () {};
Node.prototype.addEventListener = function (name, fn) { this.listeners[name] = fn; };

// The texts of a node, in document order: its own, then its children's.
function flat(n) {
  let out = n.text != null ? [n.text] : [];
  n.children.forEach(function (c) { out = out.concat(flat(c)); });
  return out;
}

function run(src, data, fragment) {
  // the ring buffers' page reads #libdata, the CRC page (compare-crc.js) #crcdata, the pools page #poolsdata,
  // the timers page #timersdata, the Protocol Buffers page #protobufdata
  const byId = { libdata: { textContent: data }, crcdata: { textContent: data }, poolsdata: { textContent: data },
                 timersdata: { textContent: data }, protobufdata: { textContent: data } };
  const document = {
    getElementById: function (id) { return byId[id] || (byId[id] = new Node("#" + id)); },
    createElement: function (tag) { return new Node(tag); },
    createTextNode: function (t) { const n = new Node("#text"); n.text = String(t); return n; }
  };
  const location = { hash: fragment };
  let written = null;
  const history = { replaceState: function (a, b, h) { written = h; } };
  const window = { addEventListener: function () {} };
  new Function("document", "location", "history", "window", src)(document, location, history, window);

  // an empty table (the pools page before its first series is published): no header, no rows
  const table = byId["cmp-table"], thead = table.children[0] || new Node("thead"), tbody = table.children[1] || new Node("tbody");
  if (!thead.children.length) thead.children.push(new Node("tr"));
  const rows = [], seps = [];
  // a phone's parts of the ring buffers' table are left out: its mark cells (class mkc) repeat the stress cells, and
  // the fold-out row under a row (class det) repeats that row's cells
  function shown(c) { return !/\bmkc\b/.test(c.className); }
  tbody.children.forEach(function (tr) {
    if (tr.className === "sep") seps.push([rows.length, tr.children[0].textContent]);
    else if (tr.className !== "det") rows.push(tr.children.filter(shown).map(flat));
  });
  return {
    hash: fragment, written: written,
    // a column's name in full: its title where the header shows a short name (with the sort mark the header shows)
    header: thead.children[0].children.filter(shown).map(function (th) {
      return th.title ? th.title + (/ [▲▼↑↓]$/.exec(th.textContent) || [""])[0] : th.textContent;
    }),
    rows: rows, seps: seps,
    count: byId["cmp-count"].textContent, src: byId["cmp-src"].textContent,
    note: byId["cmp-note"] ? byId["cmp-note"].textContent : null,
    // the timers page's part of the note in its fold "How to read this page"
    note_more: byId["cmp-note-more"] ? byId["cmp-note-more"].textContent : null,
    // the elements the script hid on this render (the timers page hides the choices that do nothing in a view)
    hidden: Object.keys(byId).filter(function (k) { return byId[k].hidden === true; }).sort()
  };
}

// a.js:b.js: one after the other, as site/build.py inlines them; after the shared part (compare-core.js) the fold
// layer is turned off (VL.fold a no-op): parity compares the page's data cells and count line with the MCP's text,
// and the fold (a library's rows folded into one, with its marks and its sentence in the count line) is a view over
// the same rows that adds no data (it is checked by hand in a browser when its code changes; lab/RUNBOOK.md)
const src = ARGV[0].split(":").map(function (p) {
  return read(p) + (/compare-core\.js$/.test(p) ? "\nVL.fold = function () {};\n" : "");
}).join(""), data = read(ARGV[1]);
const chars = [];
for (let c = 32; c < 127; c++) chars.push(String.fromCharCode(c));
chars.sort(function (a, b) { return a.localeCompare(b); });
print(JSON.stringify({ ascii_order: chars.join("") }));
read(ARGV[2]).split("\n").forEach(function (line) {
  if (line !== "") print(JSON.stringify(run(src, data, line)));
});
