"""The wrap check's page (wrap.html) and its line on each library's page, from the results files.

The results files are verify/wrap/results/<date>-<library>-<arch>-<flavour>.tsv, one per library (on the library's
branch), machine-written by verify/wrap/results.py from a run's log, each with its run's control rows: one row
per configuration or control, with its verdict, set, architecture, flags, image, commit and the run's gate. Held
rows are never in them (results.py writes those to verify/wrap/held). A row is shown only for a library that
libs.json shows. Every row of a results file must belong to a control or to a library in LIBRARY below, so that a
configuration cannot be shown under the wrong name or silently left out.
"""
import csv
import glob
import html
import os
import re

# A results row's full name (its library and configuration columns) -> the library as libs.json names it.
LIBRARY = [
    ("pxq ", "pxq"), ("RIOT tsrb", "RIOT tsrb"), ("Contiki-NG ringbuf", "Contiki-NG ringbuf"),
    ("lwrb", "lwrb"), ("AndersKaloer Ring-Buffer", "AndersKaloer Ring-Buffer"), ("ETL ", "ETL"),
    ("QP LFRB", "QuantumLeaps LFRB"), ("rigtorp SPSCQueue", "rigtorp SPSCQueue"),
    ("wizard97 RingBufCPP", "wizard97 RingBufCPP"), ("EmbeddedArtistry circular_buffer", "EmbeddedArtistry circular_buffer"),
    ("micoring", "micoring"), ("polycratia spscring", "polycratia spscring"), ("rt-spsc", "rt-spsc"),
    ("diffstorm cb", "diffstorm cb"), ("DNedic lockfree", "DNedic lockfree"), ("Zephyr ring_buf", "Zephyr ring_buf"),
    ("FreeRTOS stream buffer", "FreeRTOS stream buffer"), ("Arduino RingBufferN", "Arduino RingBufferN"),
    ("Arduino SafeRingBufferN", "Arduino SafeRingBufferN"), ("RT-Thread rt_ringbuffer", "RT-Thread rt_ringbuffer"),
    ("Mbed CE CircularBuffer", "Mbed CE CircularBuffer"), ("moodycamel ReaderWriterQueue", "moodycamel ReaderWriterQueue"),
    ("heapless spsc::Queue", "heapless"), ("bbqueue", "bbqueue"), ("embassy-sync Pipe", "embassy-sync Pipe"),
]
# A shown library the check does not run, and why (verify/wrap/configs.tsv has its reading).
NOT_RUN = {"Nordic nrf_ringbuf": "not run on the host: its licence allows use with a Nordic chip only "
                                 "(nrf_ringbuf.h:22-23, clause 4: \"must only be used with a Nordic Semiconductor "
                                 "ASA integrated circuit\")"}
COLS = ["library", "configuration", "cap", "sweep", "levels", "crossings", "starts", "calls", "bytes", "verdict",
        "set", "arch", "flags", "image", "commit", "gate"]
KINDS = [("x86_64", "plain", "x86_64, -O2"), ("i386", "plain", "i386 (-m32: a 32-bit size_t), -O2"),
         ("x86_64", "asan", "the sanitizer run (x86_64, fast form)")]


def e(s):
    return html.escape(str(s), quote=True)


def library_of(full):
    for prefix, lib in LIBRARY:
        if full.startswith(prefix):
            return lib
    return None


def read(root):
    """[(file name, kind (arch, flavour), [rows])], the newest results file of each library, architecture and flavour
    (verify/wrap/results/<date>-<library>-<arch>-<flavour>.tsv, each library's file from its branch)."""
    newest = {}
    for path in sorted(glob.glob(os.path.join(root, "verify/wrap/results/*.tsv"))):
        m = re.match(r"(\d{4}-\d\d-\d\d)-(.+)-(x86_64|i386)-(plain|asan)\.tsv$", os.path.basename(path))
        if not m:
            raise SystemExit(f"wrap_pages: a results file not named date-library-arch-flavour.tsv: {path}")
        newest[(m.group(2), m.group(3), m.group(4))] = path   # sorted by date: the last one wins
    out = []
    for (_, arch, flav), path in sorted(newest.items()):
        with open(path, encoding="utf-8") as f:
            lines = [l for l in f if not l.startswith("#")]
        rows = list(csv.DictReader(lines, delimiter="\t"))
        if not rows or list(rows[0].keys()) != COLS:
            raise SystemExit(f"wrap_pages: {path}: not a results file of verify/wrap/results.py")
        out.append((os.path.basename(path), (arch, flav), rows))
    return out


def summary(root, shown):
    """{library: {kind: [pass, all], "configs": set, "caps": set}} for the libraries in `shown`, and the runs."""
    runs = read(root)
    libs = {}
    for name, kind, rows in runs:
        for r in rows:
            if r["library"] == "control":
                continue
            full = (r["library"] + " " + r["configuration"]).strip()
            lib = library_of(full)
            if lib is None:
                raise SystemExit(f"wrap_pages: {name}: a row of no known library: {full!r}")
            if lib not in shown:
                continue
            d = libs.setdefault(lib, {"configs": set(), "caps": set()})
            d["configs"].add(full)
            d["caps"].add(int(r["cap"]))
            ok = r["verdict"] in ("pass", "pass (fast)", "no sanitizer report (fast)", "no sanitizer report")
            k = d.setdefault(kind, [0, 0])
            k[0] += ok
            k[1] += 1
    return libs, runs


def slug(lib):
    return "w-" + re.sub(r"[^a-z0-9]+", "-", lib.lower()).strip("-")


def cell(k, flav):
    if not k:
        return '<td class="mute">not run in this form</td>'
    word = "pass" if flav == "plain" else "no sanitizer report"
    if k[0] == k[1]:
        return f"<td>{word}: {k[0]} of {k[1]}</td>"
    return f"<td><strong>{k[1] - k[0]} of {k[1]} not {e(word)}</strong></td>"


def caps(s):
    v = sorted(s)
    return f"{v[0]}" if len(v) == 1 else f"{v[0]} to {v[-1]} ({len(v)} sizes)"


def line(d, rust=False):
    """The line on a library's page (capability_pages.wrap_line), without its link."""
    parts = []
    for arch, flav, _ in KINDS:
        k = d.get((arch, flav))
        if flav == "plain":
            parts.append(f"{arch}: {k[0]} of {k[1]} pass" if k else f"{arch}: not run in this form")
        elif k:
            parts.append(f"sanitizer run (x86_64, fast form): no sanitizer report in {k[0]} of {k[1]}")
        else:
            parts.append("not in the sanitizer run" + (" (Rust code is not instrumented)" if rust else ""))
    return f"{len(d['configs'])} configurations, capacities {caps(d['caps'])}; " + "; ".join(parts)


RUST = {"heapless", "bbqueue", "embassy-sync Pipe"}


def page(root, shown, repo):
    libs, runs = summary(root, shown)
    rows = []
    for lib in sorted(shown, key=str.lower):
        if lib in NOT_RUN:
            rows.append(f'<tr id="{slug(lib)}"><td>{e(lib)}</td><td colspan="5">{e(NOT_RUN[lib])}</td></tr>')
            continue
        d = libs.get(lib)
        if not d:
            rows.append(f'<tr id="{slug(lib)}"><td>{e(lib)}</td><td colspan="5" class="mute">not in the check yet</td></tr>')
            continue
        libpage = "lib-" + re.sub(r"[^a-z0-9]+", "-", lib.lower()).strip("-") + ".html"
        rows.append(f'<tr id="{slug(lib)}"><td><a href="{libpage}">{e(lib)}</a></td><td class="n">{len(d["configs"])}</td><td>{e(caps(d["caps"]))}</td>'
                    + "".join('<td class="mute">not in it: Rust code is not instrumented</td>' if (f == "asan" and lib in RUST)
                            else cell(d.get((a, f)), f) for a, f, _ in KINDS) + "</tr>")
    head = ("<tr><th>Library</th><th>Configurations</th><th>Capacities</th>"
            + "".join(f"<th>{e(t)}</th>" for _, _, t in KINDS) + "</tr>")
    runs_ = {}   # a run (its date, set and build) -> its libraries' files and its control rows (each file carries them)
    for name, (arch, flav), rs in runs:
        r0 = rs[0]
        k = (r0["set"], arch, flav, name[:10], r0["flags"], r0["commit"], r0["gate"])
        d = runs_.setdefault(k, {"files": [], "ctl": set()})
        d["files"].append(name)
        d["ctl"] |= {tuple(r.values()) for r in rs if r["library"] == "control"}
    files = []
    for (st, arch, flav, date, flags, commit, gate), d in sorted(runs_.items()):
        links = ", ".join(f'<a href="{e(repo)}/verify/wrap/results/{e(n)}"><code>{e(n)}</code></a>' for n in sorted(d["files"]))
        files.append(f'<tr><td>{e(date)}</td><td>{e(st)}</td><td>{e(arch)}, {e(flags)}</td><td><code>{e(commit)}</code></td>'
                     f'<td>{e(gate)}</td><td class="n">{len(d["ctl"])}</td><td>{links}</td></tr>')
    fhead = "<tr><th>Date</th><th>Set</th><th>Build</th><th>Commit</th><th>Controls gate</th><th>Control rows</th><th>Results files</th></tr>"
    return ("The wrap check: every ring buffer across its counters' wrap",
            f"""<h1>The wrap check: every ring buffer across its counters' wrap</h1>
<p>Each configuration a library documents is driven on the lab host through the whole range of its indices and
counters, across their wrap, and every byte read is compared with a model FIFO. It runs on x86_64 and, with a
32-bit <code>size_t</code> as on the boards, on i386; a second build with AddressSanitizer and UndefinedBehaviorSanitizer
looks for out-of-bounds and undefined accesses. How it works, what it crosses and what it does not see:
<a href="method.html#wrap-check">Method: the wrap check</a>. One row per shown library, in the order of their
names; no ranking.</p>
<div class="tw"><table class="cmp"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>
<p class="sub">"pass": every byte read was the one the model FIFO gives, in every phase, and the configuration's
documented capacity held (exactly, or within the range a library documents where its room depends on where the reader is). A count is of configurations (a library's types, sizes and build options, as
<code>verify/wrap/configs.tsv</code> lists them with the documentation's words). The sanitizer run is the fast form:
it stops after the 16-bit crossings and leaves the 2<sup>32</sup> crossings to the plain runs.</p>
<h2>The runs</h2>
<p>The newest results file of each library and build, by the run that wrote them (each file carries its run's
control rows). A run counts only if its controls gate is met: the reference FIFOs pass and every planted defect is
caught where it must be.</p>
<div class="tw"><table><thead>{fhead}</thead><tbody>{"".join(files)}</tbody></table></div>""",
            "The wrap check of embedded ring buffer libraries: every documented configuration driven across its "
            "counters' wrap on x86_64 and i386, with a sanitizer run; results per library, no ranking.")
