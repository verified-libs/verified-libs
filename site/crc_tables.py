#!/usr/bin/env python3
"""The CRC kind's tables for the results page (site/content/results-crc.md), written from the kind's data
(site/crc_data.py: each configuration's own files, the same as the comparison page's) so that the page cannot drift
from them; and the kind's texts by board (the method sentence, the sentences above a board's cache-off tables and
about its CRC unit), which the data carries.

Usage: python3 -I site/crc_tables.py --write|--check site/content/results-crc.md

Per board a fold-out, and inside it per CRC and cache setting one table, one row per configuration:
  class, table      its use file's (README step 2)
  flash, RAM        bytes: table in flash + code (-O2, the board's core), RAM (its size result)
  16 B              cycles of one call on 16 bytes, offset 0
  per byte          (mean at 1024 - mean at 256) / 768, offset 0
each number the range over the eight placements, min-max, first pass. No ranking: the rows are the libraries by
name, the board's CRC unit (on the boards that have one, labelled in its name cell) the last row of the same table.
A configuration's notes (its use file's) are numbered in the order they first appear, once at the end.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import series_info   # noqa: E402  (the method version of a board's records, and the series archived before)
import kindgen   # noqa: E402  (the results page's writer, a row's tools version)
import library_parts as P   # noqa: E402  (the library pages' sentences and cells)
PAGE_ORDER, BEFORE_OFF = kindgen.PAGE_ORDER, kindgen.BEFORE_OFF   # the pages' board order, the sentences above
# a board's cache-off tables (site/kindgen.py)


def method_of(records_dir, recs, link=False, libs=None):
    """{method_version, archived, method_text} of one board's CRC records (site/series_info.py); link: the text in
    markdown, each archived series linked at its public commit. libs: the library (or row) name of each record, in
    the order of recs. A board's records are of one method version, or of versions 2 and 3 on a board where method
    version 3 changed nothing (series_info.unchanged_under_3, the boards the CRC method page names in "Method version
    3"; the reviewer, 2026-12-19): its method_version is then 2, and method_text names the libraries whose rows are
    of version 3."""
    vs = {series_info.method_version(r["schema"]) for r in recs}
    clocks = {r["clock_hz"] for r in recs}
    prefix = f"crc/{records_dir}/"
    unchanged = series_info.unchanged_under_3(prefix)
    if len(clocks) != 1 or not (len(vs) == 1 or (vs == {2, 3} and unchanged)):
        sys.exit(f"records/crc/{records_dir}: records of more than one method version or clock ({sorted(vs)}, {sorted(clocks)})")
    arch = series_info.archived_for(prefix, sorted({r["bench_commit"] for r in recs}))
    v, clock = min(vs), clocks.pop()
    text = series_info.method_text(v, clock, arch, unchanged, link)
    if len(vs) > 1:
        names = sorted({n for r, n in zip(recs, libs or [None] * len(recs))
                        if series_info.method_version(r["schema"]) == 3} - {None}, key=str.lower)
        if not names:
            sys.exit(f"records/crc/{records_dir}: records of method version 3 with no library name")
        both = ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]
        text += (f" The rows of {both} are of method version 3, with the board's option registers in every record; on"
                 f" this board method version 3 builds the images byte for byte the same as version 2 "
                 + ("([method](method-crc.md#method-version-3))" if link else "(method-crc.html, \"Method version 3\")")
                 + ", so they stand in the same table.")
    return {"method_version": v, "archived": arch, "method_text": text}


def versions_of(recs):
    """the words for the method version(s) of a board's records, as a board's heading says them"""
    vs = sorted({series_info.method_version(r["schema"]) for r in recs})
    return "method version " + str(vs[0]) if len(vs) == 1 else "method versions " + " and ".join(map(str, vs))


# A sentence under a board's tables about its CRC unit, by the board and the clock its records were measured
# at, as BEFORE_OFF (decided 2026-11-26): the H723's unit at 520 MHz, against the archived series at 64 MHz.
# (text on the results page with its link, text on the comparison page and in the MCP notes)
HW_UNIT = {
    ("NUCLEO-H723ZG", 520000000): (
        "The board's CRC unit is reached over a bus that runs at half the core clock since method version 3, so its "
        "cycles per byte are 3.0 where the archived series at 64 MHz had 1.5; in time it is faster: 1024 bytes take "
        "3109 cycles at 520 MHz (6.0 µs) against 1567 at 64 MHz (24.5 µs)",
        " ([method](method-crc.md#the-nucleo-h723zg-at-520-mhz)).",
        " (method page, \"The NUCLEO-H723ZG at 520 MHz\")."),
}


def hw_unit_note(board, clock_hz, md=False):
    """The sentence about the board's CRC unit for records measured at clock_hz, or None."""
    t = HW_UNIT.get((board, clock_hz))
    return None if t is None else t[0] + (t[1] if md else t[2])


before_off = kindgen.before_off


CORE = {"Cortex-M0+": "M0+", "Cortex-M4": "M4", "Cortex-M4F": "M4", "Cortex-M7": "M7", "Cortex-M33": "M33"}


HW_CLASS = "hardware unit"
HW_TEXT = "The board's CRC unit, driven by our code; not a library"
HW_LABEL = "the board's CRC unit, driven by our code; not a library"   # in the name cell of its row, every time


slug, fold = kindgen.slug, kindgen.fold


F0, F1 = kindgen.F0, kindgen.F1


rtext, span = kindgen.rtext, kindgen.span   # a range as the tables write it; the span of ranges over rows


def page_block(D, page_dir):
    """The tables of the results page: per board a fold-out whose summary says the board, its clock and method
    version, how many configurations and the span of the 16-byte figure with the cache on; inside it the board's
    lines and one fold-out per CRC and cache setting with its table, the cache on first; the notes once at the end,
    in a fold-out of their own. The fold-outs carry the anchors the headings had (slug)."""
    import crc_data
    cfg = {c["adapter"]: c for c in D["configurations"]}
    order = [c["adapter"] for c in D["configurations"] if c["role"] == "library"] + \
            [c["adapter"] for c in D["configurations"] if c["role"] == "hardware"]
    used = []   # the notes, in the order they first appear
    out = []
    for b in D["boards"]:
        board = b["name"]
        mine = {r["adapter"]: r for r in D["rows"] if r["board"] == b["id"]}
        recs = [crc_data.record(r["record"]) for r in mine.values()]
        method = method_of(b["records_dir"], recs, link=True,
                           libs=[cfg[a]["library"] or cfg[a]["name"] for a in mine])["method_text"]
        libs = {a for a in mine if cfg[a]["role"] == "library"}
        unit = any(cfg[a]["role"] == "hardware" for a in mine)
        inner = [f"{b['board_decoded']}, {b['clock_hz'] / 1e6:.0f} MHz.\n", method + "\n"]
        for crc in D["crcs"]:
            rows = [mine[a] for a in order if a in mine and cfg[a]["crc"] == crc]
            if not rows:
                continue
            for cache in ("on", "off"):
                t = []
                if cache == "off" and b["note_cache_off"]:
                    t.append(b["note_cache_off"] + "\n")
                t.append(f"Cycles, cache {cache}: the range over the eight placements (min–max), first pass.\n")
                tcol = kindgen.tools_cell("crc", rows[0]["adapter"]) is not None
                t.append("| Configuration | " + ("Tools | " if tcol else "") + "Algorithm | Table | Flash bytes | RAM bytes | 16 B | per byte |")
                t.append("|---|" + ("---|" if tcol else "") + "---|---|---:|---:|---:|---:|")
                for r in rows:
                    c = cfg[r["adapter"]]
                    mark = ""
                    for n in c["notes"]:
                        if n["md"] not in used:
                            used.append(n["md"])
                        mark += f"[{used.index(n['md']) + 1}]"
                    name = f"[{c['name']}]({os.path.relpath(r['record'], page_dir)})" + \
                           (f" ({HW_LABEL})" if c["role"] == "hardware" else "")
                    tv = kindgen.tools_cell("crc", r["adapter"])
                    t.append(f"| {name}{mark} | " + (f"{tv} | " if tv is not None else "")
                             + f"{c['class']} | {c['table']} | {kindgen.btext(r['flash_bytes'])} | "
                             f"{kindgen.btext(r['ram_bytes'])} | "
                             f"{rtext(r['cycles'][cache]['0']['16'], F0)} | {rtext(r['per_byte'][cache]['0'], F1)} |")
                t.append("")
                summ = (f"{crc}, cache {cache}: {len(rows)} rows, 16 bytes "
                        f"{span([r['cycles'][cache]['0']['16'] for r in rows], F0)} cycles, "
                        f"{span([r['per_byte'][cache]['0'] for r in rows], F1)} cycles per byte")
                inner += fold(slug(f"{crc}, {board}, cache {cache}"), summ, t)
        hw = hw_unit_note(board, b["clock_hz"], md=True)
        if hw and unit:
            inner.append(hw + "\n")
        summ = (f"<strong>{board}</strong>, {b['clock_hz'] / 1e6:.0f} MHz, {versions_of(recs)}: "
                f"{len(libs)} configurations" + (" and the board's CRC unit" if unit else "")
                + f", a call on 16 bytes {span([r['cycles']['on']['0']['16'] for r in mine.values()], F0)} cycles with the cache on")
        out += fold(slug(board), summ, inner)
    if used:
        out += fold("notes-to-the-tables", f"Notes [1] to [{len(used)}] to the tables",
                    [f"[{i + 1}] {md}\n" for i, md in enumerate(used)])
    return "\n".join(out).rstrip() + "\n"


def write_page(path, check):
    """Replace the text between the markers of path with page_block(); check: exit 1 if it differs."""
    import crc_data
    s = open(path).read()
    page_dir = os.path.relpath(os.path.dirname(os.path.abspath(path)), ROOT)
    new = kindgen.between(s, "<!-- table:crc -->\n", "<!-- /table:crc -->", "\n" + page_block(crc_data.build(), page_dir) + "\n")
    return kindgen.settle(path, s, new, check, f"python3 -I site/crc_tables.py --write {path}", always=True)


def main():
    if sys.argv[1:2] in (["--write"], ["--check"]) and len(sys.argv) == 3:
        return write_page(sys.argv[2], sys.argv[1] == "--check")
    sys.exit(__doc__)


def library_part(D, cs, name):
    """a library's part of the library pages (site/library_pages.py) from this kind's data: its configurations' sentences and table"""
    rows_of = lambda c: [(b, r) for b in D["boards"] for r in D["rows"] if r["board"] == b["id"] and r["adapter"] == c["adapter"]]
    lead, rows = [], []
    for c in cs:
        rs = rows_of(c)
        v = P.over_boards([(b["name"], r["per_byte"]["on"]["0"]) for b, r in rs], "cycles per byte")
        where = re.split("[ ,]", c["table"] or "")[0]   # "flash, computed at compile time", "RAM (copied at start by the image)"
        lead.append((c, f"{c['crc']}, {c['class']}" + (f", the table in {where}: " if where in ("flash", "RAM") else ": "),
                     f"{v} with the cache on; " + P.join(filter(None, [P.nums([r["flash_bytes"] for _, r in rs], "bytes of flash"),
                                                                    P.nums([r["ram_bytes"] for _, r in rs if r["ram_bytes"]], "bytes of RAM")])) + f" {P.on_boards(len(rs))}."))
    for b in D["boards"]:
        for c in cs:
            for bb, r in rows_of(c):
                if bb is b:
                    rows.append([P.board_cell(b["name"], b["core"], b["clock_hz"] / 1e6), P.short(c["name"], name), c["crc"], c["class"], c["table"]]
                                + [P.rtext(r["per_byte"][x]["0"], P.F1) for x in ("on", "off")] + [P.rtext(r["cycles"][x]["0"]["16"]) for x in ("on", "off")]
                                + [P.btext(r["flash_bytes"]), P.btext(r["ram_bytes"]), P.record(r["record"])])
    head = ["Board", "Configuration", "CRC", "Algorithm", "Table", "Cycles per byte, cache on", "Cycles per byte, cache off",
            "16 bytes, cycles, cache on", "16 bytes, cycles, cache off", "Flash bytes", "RAM bytes", "Record"]
    return [{"what": "CRC", "name": "CRC calculation", "lead": lead, "tables": [(None, head, rows)], "built": P.built(cs, name)}]


def library_name(cs):
    """the library's name, its owner's left out"""
    return cs[0]["library"].split("/")[-1]


if __name__ == "__main__":
    sys.exit(main())
