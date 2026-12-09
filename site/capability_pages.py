"""The capability matrix (capabilities.html) and one page per library (lib-<name>.html) of the ring-buffer kind.

Written by site/build.py from site/data/libs.json (site/gen_libdata.py), which carries each shown configuration's
readings of site/data/capabilities.json: a held configuration is not in libs.json, so it has neither a row in the
matrix nor a page, with no hand edit. One matrix row per library (a configuration's "library"), in the order of the
names; no ranking. A reading's value is shown by a symbol and its words, never by a colour.
"""
import html
import re

# The symbols: one per meaning, with the words that say it (the legend, a cell's title, the library page).
SYM = {
    "timed": ("✓", "documented; tested and timed here"),
    "tested": ("(✓)", "documented; tested here, not timed"),
    "docs": ("○", "documented; not measured"),
    "applock": ("⊘", "only with the application's own lock around the calls"),
    "no": ("✕", "its documentation says no, or its calls do not offer it (the cell says which)"),
    "not stated": ("–", "its documentation says nothing"),
    "not read": ("?", "not read yet"),
}
# A symbol's colour is an addition to its shape (the shape and the words carry the meaning): its class, site/build.py's CSS.
# A check mark always means tested here; a symbol without one is not tested here.
CLS = {"timed": "s-ok", "tested": "s-ok", "docs": "s-docs", "no": "s-no"}
ORDER = ["timed", "tested", "docs", "applock", "no", "not stated", "not read"]   # a library's cell: its first

# The readings (capabilities.json, method.html#capabilities): key, column, what it asks.
READ_COLS = [("two_cores", "Two cores", "a producer and a consumer on two cores"),
             ("several", "Several producers or consumers", "MPSC, SPMC or MPMC"),
             ("overwrite", "Overwrite when full", "a write on a full buffer replaces the oldest data"),
             ("blocking", "Blocking or async calls", "a call that waits for space or data, or an async call"),
             ("element_types", "Element types beyond bytes", "elements other than bytes"),
             ("zero_copy", "Zero-copy (DMA)", "an area of the buffer handed out to write or read in place, as for DMA")]
# Readings whose "this configuration" is the row itself, timed and tested in its modes (site/gen_libdata.py checks it);
# the others are timed only where the reading says so.
ROW_TIMED = ("two_cores", "several")


def slug(library):
    return "lib-" + re.sub(r"[^a-z0-9]+", "-", library.lower()).strip("-") + ".html"


def e(s):
    return html.escape(str(s), quote=True)


def ticks(s):
    """A note's text (markdown in libs.json): `code` as code, the rest escaped."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", e(s))


def reading_key(r, k):
    """The symbol of one configuration's reading k (capabilities.json's value and what tested it)."""
    v = r.get("value", "not read")
    if v in ("this configuration", "another configuration"):
        if r.get("timed") or (k in ROW_TIMED and (v == "this configuration" or r.get("row") or r.get("modes") or r.get("form"))):
            return "timed"
        if r.get("result") or (r.get("tested") and r.get("tested") != "none"):
            return "tested"
        return "docs"
    return {"with the application's lock": "applock", "no": "no", "not stated": "not stated"}.get(v, "not read")


def sym(key):
    """A symbol as shown: hidden from a screen reader (the words say it), with its colour class if it has one."""
    c = " " + CLS[key] if key in CLS else ""
    return f'<span class="capsym{c}" aria-hidden="true">{SYM[key][0]}</span>'


def words(r, k):
    """The symbol's key and the words of one reading: a "no" that is our reading of its calls says so, not "its
    documentation says no"."""
    key = reading_key(r, k)
    t = SYM[key][1]
    if r.get("value") == "no":
        t = r["text"] if r.get("by") == "calls" else "its documentation says no"
    return key, t


def groups(libs):
    out = {}
    for l in libs:
        out.setdefault(l["library"], []).append(l)
    return sorted(out.items(), key=lambda kv: kv[0].lower())


def cell(key, tip):
    return f'<td class="capc" title="{e(tip)}">{sym(key)}<span class="vh">{e(tip)}</span></td>'


def matrix(libs):
    rows = []
    for name, confs in groups(libs):
        tds = [f'<td><a href="{slug(name)}">{e(name)}</a><div class="sub">{len(confs)} configuration'
               f'{"s" if len(confs) != 1 else ""} shown</div></td>']
        for k, _, _ in READ_COLS:
            best = min(confs, key=lambda l: ORDER.index(reading_key(l["capabilities"][k], k)))["capabilities"][k]
            tds.append(cell(*words(best, k)))
        rows.append("<tr>" + "".join(tds) + "</tr>")
    head = ("<tr><th>Library</th>" + "".join(f'<th title="{e(t)}">{e(h)}</th>' for _, h, t in READ_COLS)
            + "</tr>")
    used = {reading_key(l["capabilities"][k], k) for l in libs for k, _, _ in READ_COLS}
    legend = "".join(f'<li>{sym(k)} {e(SYM[k][1])}</li>' for k in ORDER if k in used)
    return f"""<h1>What each ring buffer library documents, and what we tested of it</h1>
<p>One row per library, in the order of their names; there is no ranking. A cell says what the library's own
documentation offers, read at the version we test, and how much of it was tested or timed here. The symbols carry the
meaning; the colour is an addition. Each cell also carries its words for a screen reader and as a tooltip. A library's page has the
documentation's words, the file and line, and the records.</p>
<ul class="caplegend">{legend}</ul>
<p class="sub">A library with more than one configuration shows the furthest any of them goes; its page has each
configuration. Every column is read for every configuration by one rule
(<a href="method.html#capabilities">Method: capabilities</a>): "documented" counts a form the library ships, in this
configuration or another one (another topology, class, type or build option); "tested" names the test here (the stress
test, GenMC, <a href="wrap.html">the wrap check</a>); "timed" means a benchmark row times it.</p>
<div class="tw"><table class="cmp capm"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>"""


def reading_html(r, k, repo):
    key, t = words(r, k)
    v = r.get("value", "not read")
    parts = [f'{sym(key)} <strong>{e(v)}</strong> <span class="sub">({e(t)})</span>']
    if r.get("config"):
        parts.append(f"configuration: <code>{e(r['config'])}</code>")
    if r.get("row"):
        parts.append(f"its row here: {e(r['row'])}")
    if r.get("modes"):
        parts.append("tested and timed in the producer/consumer modes")
    if r.get("form"):
        parts.append("timed as a configuration of its own (benchmark version 2), shown in the comparison's two-core view")
    if r.get("tested") and r["tested"] != "none":
        parts.append(f"tested: {e(r['tested'])}")
    res = r.get("result")
    if res:
        errs = (f"{res['errors']} errors in {res['runs_with_errors']} of {res['runs']} runs" if res.get("errors")
                else f"0 errors in {res['runs']} runs")
        rec = f' (<a href="{e(repo + "/" + res["records"])}">records</a>)' if res.get("records") else ""
        parts.append(f"result: {errs}{rec}" + ("" if r.get("form") else ", not timed"))
    if r.get("quote"):
        parts.append(f"its documentation: “{e(r['quote'])}”")
    if r.get("text") and r.get("by") != "calls":   # a calls-based "no" has its words in the line above
        parts.append(e(r["text"]))
    if r.get("where"):
        parts.append(f"where: <code>{e(r['where'])}</code>")
    return "<br>".join(parts)


def measured(l, boards):
    out = []
    if l.get("size"):
        out.append(f"code size on {len(l['size'])} of {len(boards)} boards")
    if l.get("speed2") or l.get("speed"):
        sp = l.get("speed2") or l.get("speed")
        out.append("timed (push, pop, block)" + ("; the zero-copy (DMA) mode" if l.get("zero_copy") else "") +
                   (f", on {len(sp)} of {len(boards)} boards" if len(sp) < len(boards) else "") +
                   (", benchmark version 2 only" if l.get("version2_only") else ""))
    names = {b["id"]: b["name"] for b in boards}
    for b, why in (l.get("not_available") or {}).items():
        out.append(f"{names.get(b, b)}: {why}")
    if l.get("two_cores_form"):
        f = l["two_cores_form"]
        out.append(f"its form for two cores, {f['config']}, timed as a configuration of its own on {len(f['speed2'])} "
                   "boards (benchmark version 2)" + (f"; one-core contract check: {f['contract']['verdict']}"
                                                     if f.get("contract") else ""))
    if l.get("no_interrupt_checks"):
        n = l["no_interrupt_checks"]
        out.append(f"the ISR stress test and the one-core contract check: not applicable, {n['why']} ({n['where']})")
    # each result with the configuration it was measured on where the row has more than one (its producer/consumer
    # modes; the owner, 2026-12-09)
    spsc = " (SPSC)" if l.get("mp") else ""
    st = l.get("stress") or {}
    if st:
        runs, errs = sum(v["runs"] for v in st.values()), sum(v["errors"] for v in st.values())
        out.append(f"ISR stress test{spsc}: {errs} errors in {runs} runs on {len(st)} boards")
    if (l.get("mp") or {}).get("two_interrupt_test"):
        out.append("two-interrupt stress test (" + ", ".join(l["mp"]["two_interrupt_test"]) + "): on the results page")
    sm = l.get("smp") or {}
    if sm:
        runs, errs = sum(v["runs"] for v in sm.values()), sum(v["errors"] for v in sm.values())
        out.append(f"two-core stress test{spsc}: {errs} errors in {runs} runs ({', '.join(sorted(sm))})")
    if l.get("contract"):
        out.append("one-core contract check: " + ", ".join(f"{m} {v['verdict']}" for m, v in l["contract"].items()))
    if l.get("genmc"):
        of = l.get("genmc_of") or ["SPSC"]
        out.append(f"GenMC ({', '.join(of)}): {l['genmc']}" if l.get("mp") or l.get("genmc_of") else f"GenMC: {l['genmc']}")
    for mode, g in ((l.get("mp") or {}).get("genmc") or {}).items():
        out.append(f"GenMC ({mode}): {g}")
    if l.get("mp"):
        out.append(f"producer/consumer modes timed: {', '.join(l['mp']['modes'])}")
    return out


def wrap_line(name, wrap):
    """The wrap check's line for a library (site/wrap_pages.py), with its link, or None."""
    if not wrap or name not in wrap:
        return None
    import wrap_pages
    return (f'<p><a href="wrap.html#{wrap_pages.slug(name)}">The wrap check</a>: '
            f'{e(wrap_pages.line(wrap[name], name in wrap_pages.RUST))}</p>')


def library_page(name, confs, boards, repo, published=(), wrap=None):
    l0 = confs[0]
    pin = ", ".join(sorted({((("v" if l["version"][0].isdigit() else "") + l["version"] + " ") if l.get("version") else "") + f"({l['commit']})" for l in confs}))
    # the tools version its library's branch passed its own check on (RELEASE; libs.json "tools")
    import tools_version
    tools = ", ".join(sorted({tools_version.shown(l["tools"]) for l in confs if l.get("tools")}))
    if tools:
        pin += f", with {tools}"
    body = [f"<h1>{e(name)}</h1>",
            f'<p><a href="{e(l0["url"])}">{e(l0["url"])}</a> · {e(l0["lang"])} · {e(l0["license"])} · tested at {e(pin)}</p>',
            '<p class="sub">What its documentation offers and what we tested of it. No ranking: the '
            '<a href="capabilities.html">capability matrix</a> has every library, the <a href="compare.html">comparison</a> '
            'the numbers.</p>']
    for k, h, t in READ_COLS:
        body.append(f"<h2>{e(h)}</h2><p class=\"sub\">{e(t)}</p>")
        rows = "".join(f"<tr><td>{e(l['name'])}</td><td>{reading_html(l['capabilities'][k], k, repo)}</td></tr>" for l in confs)
        body.append(f'<div class="tw"><table><thead><tr><th>Configuration</th><th>Reading</th></tr></thead><tbody>{rows}</tbody></table></div>')
    seen, offers = set(), []
    for l in confs:
        for o in l.get("also_offers") or []:
            if o["what"] not in seen:
                seen.add(o["what"])
                offers.append(o)
    body.append("<h2>Also documented, not in the tables</h2>")
    if offers:
        rows = "".join(f"<tr><td>{e(o['what'])}</td><td>{e(o['kind'])}</td><td><code>{e(o['where'])}</code></td>"
                       f"<td>{e(o['tested'] if o['tested'] != 'none' else 'not tested')}</td></tr>" for o in offers)
        body.append('<div class="tw"><table><thead><tr><th>What</th><th>Kind</th><th>Where</th><th>Tested here</th></tr></thead>'
                    f"<tbody>{rows}</tbody></table></div>")
    else:
        body.append("<p>Nothing more listed from its documentation.</p>")
    body.append("<h2>What we measured</h2>")
    w = wrap_line(name, wrap)
    if w:
        body.append(w)
    for l in confs:
        m = measured(l, boards)
        body.append(f"<h3>{e(l['name'])}</h3>" + ("<ul>" + "".join(f"<li>{e(x)}</li>" for x in m) + "</ul>" if m else "<p>Nothing measured.</p>"))
    notes, seen = [], set()
    for l in confs:
        for n in l.get("notes") or []:
            if n["id"] not in seen:
                seen.add(n["id"])
                notes.append(n)
    if notes:
        body.append("<h2>Notes</h2><ul>" + "".join(f"<li><strong>[{e(n['id'])}]</strong> {ticks(n['text'])}</li>" for n in notes) + "</ul>")
    fins = sorted({f for l in confs for f in (l.get("findings") or []) if f in published})
    if fins:
        body.append("<h2>Findings</h2><ul>" + "".join(f'<li><a href="finding-{e(f)}.html">{e(f)}</a></li>' for f in fins) + "</ul>")
    desc = f"What the {name} ring buffer library documents (two cores, several producers or consumers, more) and what verified-libs tested and timed of it."
    return f"{name}: what it documents and what was tested", "".join(body), desc


def pages(data, repo, published=(), wrap=None):
    """{file name: (title, body, description)}: the matrix and one page per library."""
    libs = data["libs"]
    out = {"capabilities.html": ("Ring buffer libraries: what each documents, and what was tested", matrix(libs),
                                 "A matrix of ring buffer libraries: two cores, several producers or consumers, overwrite, "
                                 "blocking calls, element types and zero-copy, as each library's documentation offers them "
                                 "and as far as they were tested here; no ranking.")}
    for name, confs in groups(libs):
        out[slug(name)] = library_page(name, confs, data["boards"], repo, published, wrap)
    return out
