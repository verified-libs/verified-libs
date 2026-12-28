#!/usr/bin/env python3
"""The pools kind's tables for its results page (site/content/results-pools.md),
written from the kind's data (site/pools_data.py: each configuration's own
files, use.json and results/*.json, the same files as the comparison page's) so
that the page cannot drift from them, as site/crc_tables.py does for the CRC
kind.

Usage: python3 -I site/pools_tables.py --write|--check site/content/results-pools.md
       python3 -I site/pools_tables.py      (print the block)

Per board a fold-out (<details>, closed by default; anchor: the board's
name as a heading's anchor) whose summary line says the board, its clock
and method version, how many configurations and the span of the pattern
SUMMARY's alloc with the cache on; inside it one table (bytes, init, the
pattern SUMMARY's alloc and free, cache on and off, what each library
documents) and a nested fold-out "Every pattern on this board" (anchor
<board>-every-pattern) with the table of bytes and init and one table per
pattern. One row per configuration in the order of the data (the libraries by
name, then our row; not a ranking), our row with interrupts off labelled in
its name cell every time, and the reference free list, the baseline timed in
the same images, as the last row. Every cycle figure is the range over the
eight placements (min-max) of the mean of the scenario's calls, first pass,
the counter-read overhead subtracted. Two rows differ only where their
ranges do not overlap. A configuration's notes (its use file's) are numbered
in the order they first appear.

--write PAGE: replaces the text between <!-- table:pools --> and
<!-- /table:pools --> with the block, the text between <!-- text:pools-tables -->
and <!-- /text:pools-tables --> with "What the tables show" (site/pools_texts.py),
and in the method page beside it (method-pools.md) the text between
<!-- text:pools-placements --> and <!-- /text:pools-placements --> with "What the
placements show"; --check PAGE: exit 1 if one of them differs.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import kindgen   # noqa: E402  (the results page's writer, a row's tools version)
import library_parts as P   # noqa: E402  (the library pages' sentences and cells)


def tc(adapter):
    """A results table's Tools cell for a pools configuration ("" when the tree has no RELEASE: no column)."""
    return kindgen.tools_md("pools", adapter)


def th(head="Tools"):
    """The Tools column's head and its separator part ("" without a RELEASE)."""
    return kindgen.tools_head("pools", "adapter_ref", head)
import crc_tables   # noqa: E402  (the board order and the sentence above a board's cache-off numbers)

PAGE_ORDER = crc_tables.PAGE_ORDER
SCENARIOS = [   # (key, what is timed: one line each, from kinds/pools/README.md "The image")
    ("pair", "alloc, then free of the same block, 256 times, the pool almost empty"),
    ("pair_full", "the same with 31 of the 32 blocks held"),
    ("fill_drain_lifo", "8 times: 32 allocs, then 32 frees in reverse order"),
    ("fill_drain_fifo", "8 times: 32 allocs, then 32 frees in the order of the allocs"),
    ("mixed", "512 calls from a fixed seed, the pool between 25 % and 75 % full"),
    ("empty", "256 allocs on an exhausted pool, each of which must fail; no free"),
]
INIT_TEXT = "one call that creates the pool in the adapter's storage"
OPS = ("alloc", "free")
OURS_LABEL = "our reference free list with interrupts off; not a library"
BASE_NAME = "reference free list (ours)"
BASE_TEXT = "Reference free list (baseline), not a library"
BASE_LABEL = "reference free list (ours; the baseline, timed in the same images; not a library)"
ONE_CONTEXT_HTML = ('<div class="onectx"><strong>Measured in one context.</strong> Use from interrupts is not tested in '
                    'this series; the last column is what each library documents.</div>')
CLAIM_HEAD = "Documented use from interrupts (not tested)"
# With records of the concurrency series (site/pools_isr.py) the box says where the test is, and the claims
# column is what each library documents beside what was observed.
ISR_CONTEXT_HTML = ('<div class="onectx"><strong>Use from interrupts was tested</strong> in a series of its own, the '
                    'concurrency series: an interrupt at every cycle of a call, on every board (one limit for long '
                    'calls on the Pico 2: <a href="method-pools.html#use-from-interrupts">method</a>), with controls that must be caught. What it observed is in each '
                    'board\'s fold-out "Use from interrupts"; a library used in a way it does not document is never '
                    'called failing. The numbers in the tables are of one context.</div>')
CLAIM_HEAD_ISR = "Documented use from interrupts"
SUMMARY = "pair"   # the one pattern of the results page: the plan's "common driver pattern"


range_text = kindgen.rtext   # a range in whole cycles, as the tables write it


def claim_cell(c):
    """What a library documents about use from interrupts, as the pages write it: its words, then its source."""
    if not c:
        return "–"
    t = c["text"].replace("|", "\\|")
    return t + (f" (source: {c['source'].replace('|', '/')})" if c.get("source") else "")


slug, fold = kindgen.slug, kindgen.fold


def span_of(rgs, key, cache="on"):
    """The span of a number over rows' ranges, as the tables write it ("17–212"), or "–"."""
    return kindgen.span([rg[cache].get(key) for rg in rgs])


def isr_fold(board, bid, data, D, page_dir):
    """The nested fold-out of a board with what the concurrency series observed (site/pools_isr.py)."""
    import pools_isr
    has = [r for r in D["rows"] if r["board"] == bid and r.get("isr")] + \
          [r for r in D.get("baseline_isr", []) + D.get("isr_controls", []) if r["board"] == bid]
    bdir = next(b["records_dir"] for b in D["boards"] if b["id"] == bid)
    cfg = {c["adapter"]: c for c in D["configurations"]}
    mine = [(cfg[r["adapter"]], r) for c in D["configurations"] for r in D["rows"]
            if r["board"] == bid and r["adapter"] == c["adapter"]]
    vnotes = [n["md"] for c, r in mine if c.get("variant_of") and r.get("isr") for n in c["notes"]]
    lines = ["**Use from interrupts.** What the concurrency series observed with an interrupt at every cycle of "
             "the main context's alloc or free, cache off and on"
             + (" (except as said below for long calls with the cache off)" if bdir in pools_isr.BOARD_NOTE and has else "")
             + ", in the classes of its method: within the "
             "library's documentation (passed, or a finding), ours, outside the library's documentation (only what "
             "was observed), and our controls, which must be caught. The longest wait of an interrupt is shown "
             "where the configuration takes interrupts off as built. Not part of any score. A library is tested "
             "only in the use its documentation covers: where it documents no use from interrupts, the cell is "
             "“not documented”.\n"
             + ("" if has else "\n*The series has not run on this board yet.*\n")
             + (f"\n{pools_isr.BOARD_NOTE[bdir]}\n" if bdir in pools_isr.BOARD_NOTE and has else "")
             + "".join(f"\n{n}\n" for n in vnotes),
             f"| Configuration |{th()[0]} {CLAIM_HEAD_ISR} | Observed in the concurrency series | Trials | "
             "Instructions reached by an interrupt |",
             "|---|" + th()[1] + "---|---|---:|---:|"]

    def row(name, adapter, doc, sm, na=False):
        if not sm:
            return f"| {name} |{tc(adapter)} {claim_cell(doc)} | {'not documented' if na else '–'} | – | – |"
        cov = sm["coverage"]
        link = pools_isr.verdicts.md(f"[{pools_isr.cell(sm)}]({os.path.relpath(sm['record'], page_dir)})", sm["tone"])
        return (f"| {name} |{tc(adapter)} {claim_cell(doc) if doc is not False else '–'} | {link} | "
                f"{sm['trials']} | {'–' if not cov else f'{cov[0]} of {cov[1]}'} |")
    names = {c["adapter"]: name for name, c, _ in data}
    for c, r in mine:   # every configuration with a result on the board; one not timed says so in its name cell
        name = names.get(c["adapter"]) or (f"[{c['name']}]({os.path.relpath(r['record'], page_dir)})"
                                           + ("; a build of its own, not timed above" if c.get("variant_of") else "; not timed"))
        lines.append(row(name, c["adapter"], c["documented_interrupts"], r.get("isr"),
                         na=c["role"] == "library" and not c["use"]["interrupts"]))
    bi = next((x for x in D.get("baseline_isr", []) if x["board"] == bid), None)
    lines.append(row(BASE_LABEL + "; the control without a lock", "adapter_ref", D.get("baseline_documented"), bi))
    for x in D.get("isr_controls", []):
        if x["board"] == bid:
            lines.append(row(x["name"], x["adapter"], False, x))
    lines += ["", f"<p class=\"mute\">Colours: {pools_isr.verdicts.LEGEND}</p>", ""]
    return fold(slug(board) + "-use-from-interrupts", "Use from interrupts on this board (the concurrency series)", lines)


def page_block(D, page_dir):
    """The block of the results page: per board one fold-out, closed, whose summary says the board, its clock and
    method version, how many configurations and the span of the pair alloc with the cache on; inside it the table
    of the pattern SUMMARY, and a nested fold-out "Every pattern on this board" with the table of bytes and init and
    one table per pattern. The one-context note stays visible above the first fold-out, and stands above each
    board's table. The fold-outs carry the anchors <board> and <board>-every-pattern (slug)."""
    if not D["published"]:
        return ("**The first board series of this kind is not published yet:** there are no records under "
                "[`records/pools`](../../records/README.md). The tables appear here, written from the records, "
                "when the series is published.\n")
    import series_info
    isr = "isr_source" in D
    out = []
    context = ISR_CONTEXT_HTML if isr else ONE_CONTEXT_HTML
    claim_head = CLAIM_HEAD_ISR if isr else CLAIM_HEAD
    commits = D["source"]["commits"]
    libs = [c for c in D["configurations"] if c["role"] == "library"]
    timed = [r for r in D["rows"] if r["cycles"]]
    tl = {r["adapter"] for r in timed} & {c["adapter"] for c in libs}
    nlibs = len({c["library"] for c in libs if c["adapter"] in tl})
    out.append(f"{len(tl)} configurations of {nlibs} libraries and {len({r['adapter'] for r in timed}) - len(tl)} configuration of ours on "
               f"{len(D['boards'])} boards, {len(timed)} records; series at commit{'s' if len(commits) > 1 else ''} "
               + ", ".join(f"`{c}`" for c in commits) + ".\n")
    out.append(context + "\n")
    used = []   # (configuration's name, note) in the order the notes first appear
    for b in D["boards"]:
        board, bid = b["name"], b["id"]
        base = next((x["cycles"] for x in D["baseline"] if x["board"] == bid), None)
        data = []
        for c in D["configurations"]:
            r = next((x for x in D["rows"] if x["board"] == bid and x["adapter"] == c["adapter"]), None)
            if not r or not r["cycles"]:   # the tables are of the timing series; a configuration not timed is in the
                continue                   # fold "Use from interrupts" only
            name = f"[{c['name']}]({os.path.relpath(r['record'], page_dir)})"
            for n in c["notes"]:
                if (c["name"], n["md"]) not in used:
                    used.append((c["name"], n["md"]))
                name += f"[{used.index((c['name'], n['md'])) + 1}]"
            if c["role"] == "ours":
                name += f" ({OURS_LABEL})"
            data.append((name, c, r))
        note = b["note_cache_off"]
        nlib = sum(1 for _, c, _ in data if c["role"] == "library")
        inner = [f"{b['board_decoded']}, {b['clock_hz'] / 1e6:.0f} MHz. "
                 + series_info.method_text(b["method_version"], b["clock_hz"], []) + "\n", context + "\n"]
        inner.append(f"Pattern `{SUMMARY}`: {dict(SCENARIOS)[SUMMARY]}. Cycles per call, and of the one call of init: "
                     "the range over the eight placements, first pass. Flash: code and constants; RAM: beyond the "
                     "blocks and their canaries.\n")
        inner.append(f"| Configuration · pin |{th()[0]} Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | "
                     f"alloc, cache on | free, cache on | alloc, cache off | free, cache off | {claim_head} |")
        inner.append("|---|" + th()[1] + "---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
        for name, c, r in data:
            fl, ram, rg = r["flash_bytes"], r["ram_bytes"], r["cycles"]
            inner.append(f"| {name}{' · ' + c['pin'] if c.get('pin') else ''} |{tc(c['adapter'])} {c.get('lock') or '–'} | {kindgen.btext(fl)} | "
                         f"{kindgen.btext(ram)} | {range_text(rg['on']['init'])} | {range_text(rg['off']['init'])} | "
                         + " | ".join(range_text(rg[k][f'{SUMMARY}/{o}']) for k in ("on", "off") for o in OPS)
                         + f" | {claim_cell(c['documented_interrupts'])} |")
        inner.append(f"| {BASE_LABEL} |{tc('adapter_ref')} none | – | – | {range_text(base['on']['init'])} | {range_text(base['off']['init'])} | "
                     + " | ".join(range_text(base[k][f'{SUMMARY}/{o}']) for k in ("on", "off") for o in OPS)
                     + f" | {claim_cell(D.get('baseline_documented'))} |")
        inner.append("")
        inner.append(f"The same numbers with your own weights: the [comparison page for this board]"
                     f"(compare-pools.html#board={bid}&scen={SUMMARY}).\n")
        every = ["**Bytes and init.** Flash: the library's and the adapter's code and constants at `-O2`, measured in "
                 f"the board's images; RAM: beyond the 32 blocks of 32 bytes and the canaries. Init: cycles of {INIT_TEXT}, "
                 "the range over the eight placements, first pass.\n",
                 f"| Configuration |{th()[0]} Library | Pin | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | {claim_head} |",
                 "|---|" + th()[1] + "---|---|---|---:|---:|---:|---:|---|"]
        for name, c, r in data:
            fl, ram, rg = r["flash_bytes"], r["ram_bytes"], r["cycles"]
            every.append(f"| {name} |{tc(c['adapter'])} {c.get('library') or '–'} | {c.get('pin') or '–'} | {c.get('lock') or '–'} | "
                         f"{kindgen.btext(fl)} | {kindgen.btext(ram)} | "
                         f"{range_text(rg['on']['init'])} | {range_text(rg['off']['init'])} | {claim_cell(c['documented_interrupts'])} |")
        every.append(f"| {BASE_LABEL} |{tc('adapter_ref')} – | – | none | – | – | "
                     f"{range_text(base['on']['init'])} | {range_text(base['off']['init'])} | {claim_cell(D.get('baseline_documented'))} |")
        every.append("")
        for sc, text in SCENARIOS:
            every.append(f"**`{sc}`**: {text}. Cycles per call: the range over the eight placements, first pass.\n")
            every.append(f"| Configuration |{th()[0]} alloc, cache on | free, cache on | alloc, cache off | free, cache off |")
            every.append("|---|" + th()[1] + "---:|---:|---:|---:|")
            for name, adapter, rg in [(n, c["adapter"], r["cycles"]) for n, c, r in data] + [(BASE_LABEL, "adapter_ref", base)]:
                every.append(f"| {name} |{tc(adapter)} "
                             + " | ".join(range_text(rg[k][f'{sc}/{o}']) for k in ("on", "off") for o in OPS) + " |")
            every.append("")
        if isr:
            inner += isr_fold(board, bid, data, D, page_dir)
        inner += fold(slug(board) + "-every-pattern", "Every pattern on this board: bytes and init, and "
                      + ", ".join(f"<code>{k}</code>" for k, _ in SCENARIOS), every)
        if note:
            inner.append(f"Cache off: {note}\n")
        summ = (f"<strong>{board}</strong>, {b['clock_hz'] / 1e6:.0f} MHz, method version {b['method_version']}: "
                f"{nlib} configurations and a row of ours, <code>{SUMMARY}</code> alloc "
                f"{span_of([r['cycles'] for _, _, r in data], f'{SUMMARY}/alloc')} cycles with the cache on")
        out += fold(slug(board), summ, inner)
    if used:
        names = []
        for n, _ in used:
            if n not in names:
                names.append(n)
        out += fold("notes-to-the-tables", "Notes to the tables: " + ", ".join(names),
                    [f"[{i + 1}] {md}\n" for i, (_, md) in enumerate(used)])
    return "\n".join(out).rstrip() + "\n"


def block(page_dir=None):
    import pools_data
    return page_block(pools_data.build(), os.path.relpath(page_dir or os.path.join(ROOT, "site/content"), ROOT))


PAGES = {"results": "site/content/results-pools.md"}


def between(s, name, body):
    """s with body between <!-- name --> and <!-- /name -->"""
    return kindgen.between(s, f"<!-- {name} -->\n", f"<!-- /{name} -->", body)


def page_text(path):
    """(the page as it is, the page with the block and the text written from the data between their markers)"""
    import pools_data
    import pools_texts
    s = open(path).read()
    new = between(s, "table:pools", "\n" + block(os.path.dirname(os.path.abspath(path))) + "\n")
    return s, between(new, "text:pools-tables", "\n" + pools_texts.tables_md(pools_data.build()) + "\n")


def method_text(path):
    """(the method page as it is, the method page with "What the placements show" written from the data)"""
    import pools_data
    import pools_texts
    s = open(path).read()
    return s, between(s, "text:pools-placements", "\n" + pools_texts.placements_md(pools_data.build(), pools_texts.records(ROOT)) + "\n")


def write_page(path, check):
    bad = 0
    for p, (s, new) in ((path, page_text(path)),
                        (os.path.join(os.path.dirname(path), "method-pools.md"), method_text(os.path.join(os.path.dirname(path), "method-pools.md")))):
        bad |= kindgen.settle(p, s, new, check, f"python3 -I site/pools_tables.py --write {path}")
    return bad


def main():
    a = sys.argv[1:]
    if a[:1] in (["--write"], ["--check"]) and len(a) == 2:
        return write_page(a[1], a[0] == "--check")
    if a:
        sys.exit(__doc__)
    print(block(), end="")
    return 0


def library_part(D, cs, name):
    """a library's part of the library pages (site/library_pages.py) from this kind's data: its configurations' sentences and table"""
    key = SUMMARY
    rows_of = lambda c: [(b, r) for b in D["boards"] for r in D["rows"] if r["board"] == b["id"] and r["adapter"] == c["adapter"]]
    lead, rows = [], []
    for c in cs:
        rs = [(b, r) for b, r in rows_of(c) if r["cycles"]]
        if rs:
            of = lambda op: P.over_boards([(b["name"], r["cycles"]["on"][f"{key}/{op}"]) for b, r in rs], "cycles", P.F0)
            lead.append((c, "", f"alloc {of('alloc')}, free {of('free')}, with the cache on; "
                         + P.join(filter(None, [P.nums([r["flash_bytes"] for _, r in rs], "bytes of flash"),
                                              P.nums([r["ram_bytes"] for _, r in rs if r["ram_bytes"]], "bytes of RAM beyond the blocks")])) + f" {P.on_boards(len(rs))}."))
    for b in D["boards"]:
        for c in cs:
            for bb, r in rows_of(c):
                if bb is not b:
                    continue
                cy, isr = r["cycles"], r.get("isr")
                rows.append([P.board_cell(b["name"], b["core"], b["clock_hz"] / 1e6), P.short(c["name"], name), c.get("lock") or P.DASH]
                            + ([P.rtext(cy["on"]["init"])] + [P.rtext(cy[x][f"{key}/{o}"]) for x in ("on", "off") for o in OPS] if cy else [P.DASH] * 5)
                            + ([P.btext(r["flash_bytes"]), P.btext(r["ram_bytes"])] if cy else [P.DASH] * 2)
                            + [isr["text"] if isr else "not documented" if not c["use"]["interrupts"] else P.DASH, P.record(r["record"])])
    head = ["Board", "Configuration", "Lock as built", "Init, cycles, cache on", "Alloc, cycles, cache on", "Free, cycles, cache on",
            "Alloc, cycles, cache off", "Free, cycles, cache off", "Flash bytes", "RAM bytes beyond the blocks",
            "Observed with an interrupt at every cycle of a call", "Record"]
    says = lambda c: "documented use from interrupts: " + P.md(claim_cell(c["documented_interrupts"])) if c.get("documented_interrupts") else None
    return [{"what": "memory pool", "name": "Memory pool", "lead": lead,
             "intro": f"{D['blocks']} blocks of {D['block_size']} bytes; {dict(SCENARIOS)[key]}.",
             "tables": [(None, head, rows)], "built": P.built(cs, name, says)}]


def library_name(cs):
    """the library's name, its owner's left out"""
    return cs[0]["library"].split("/")[-1]


if __name__ == "__main__":
    sys.exit(main())
