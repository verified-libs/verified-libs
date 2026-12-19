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
import tools_version   # noqa: E402  (a row's tools version, when the tree has a RELEASE)
# The order of the boards on the page, as on the ring buffers' results page (RESULTS.md).
PAGE_ORDER = ["nRF5340 DK", "Raspberry Pi Pico 2 H", "NUCLEO-G474RE", "NUCLEO-H723ZG", "NUCLEO-G0B1RE", "SAM D20 Xplained Pro"]
# A sentence directly above a board's cache-off tables, by the board
# and the clock its records were measured at (clock_hz), so that the page says what the records it shows
# carry: version 2's NUCLEO-H723ZG ran at the reset clock, method version 3's at 520 MHz.
BEFORE_OFF = {
    ("NUCLEO-H723ZG", 64000000): "The NUCLEO-H723ZG runs at 64 MHz with the 7 flash wait states it has after power-on: the "
        "board's 64 MHz build leaves `FLASH_ACR` as after reset (`firmware/common/stm32h723/board.h`). RM0468 "
        "(Table 16) allows 0 or 1 wait states at 64 MHz. The numbers with the cache off carry the 7 wait states; "
        "fewer were not measured.",
    ("NUCLEO-H723ZG", 520000000): "The NUCLEO-H723ZG runs at 520 MHz with 3 flash wait states (voltage scale 0), as "
        "ST's template for the board sets it (`firmware/common/stm32h723/board.h`, method version 3). RM0468 "
        "(Table 16) requires 3 wait states for its AXI clock of 260 MHz. The numbers with the cache off carry the 3 "
        "wait states.",
}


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


def before_off(board, clock_hz):
    """The sentence above a board's cache-off tables for records measured at clock_hz, or None."""
    return BEFORE_OFF.get((board, clock_hz))


CORE = {"Cortex-M0+": "M0+", "Cortex-M4": "M4", "Cortex-M4F": "M4", "Cortex-M7": "M7", "Cortex-M33": "M33"}


HW_CLASS = "hardware unit"
HW_TEXT = "The board's CRC unit, driven by our code; not a library"
HW_LABEL = "the board's CRC unit, driven by our code; not a library"   # in the name cell of its row, every time


def slug(text):
    """The anchor python-markdown's toc gives a heading of this text (ASCII), so that the fold-outs keep the
    anchors the board and table headings had."""
    t = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", t)


def fold(fid, summary, lines):
    """A fold-out (<details>, closed), its Markdown inside rendered (md_in_html; GitHub: the blank line after it)."""
    return [f'<details id="{fid}" markdown="1">', f"<summary>{summary}</summary>\n"] + lines + ["</details>\n"]


F0, F1 = (lambda v: f"{v:.0f}"), (lambda v: f"{v:.1f}")


def rtext(r, fmt):
    """a range as the tables write it: one number where both ends show the same"""
    if not r:
        return "–"
    lo, hi = fmt(r[0]), fmt(r[1])
    return lo if lo == hi else f"{lo}–{hi}"


def span(rs, fmt):
    """the span of ranges over rows, as the summaries write it"""
    rs = [r for r in rs if r]
    return rtext([min(r[0] for r in rs), max(r[1] for r in rs)], fmt) if rs else "–"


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
                tcol = tools_version.cell(ROOT, "crc", rows[0]["adapter"]) is not None
                t.append("| Configuration | " + ("Tools | " if tcol else "") + "Class | Table | Flash bytes | RAM bytes | 16 B | per byte |")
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
                    tv = tools_version.cell(ROOT, "crc", r["adapter"])
                    t.append(f"| {name}{mark} | " + (f"{tv} | " if tv is not None else "")
                             + f"{c['class']} | {c['table']} | {r['flash_bytes'] if r['flash_bytes'] is not None else '?'} | "
                             f"{r['ram_bytes'] if r['ram_bytes'] is not None else '?'} | "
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
    a, b = "<!-- table:crc -->\n", "<!-- /table:crc -->"
    i, j = s.index(a) + len(a), s.index(b)
    page_dir = os.path.relpath(os.path.dirname(os.path.abspath(path)), ROOT)
    new = s[:i] + "\n" + page_block(crc_data.build(), page_dir) + "\n" + s[j:]
    if check:
        if new != s:
            print(f"{path}: not up to date (python3 -I site/crc_tables.py --write {path})")
            return 1
        print(f"{path}: up to date")
        return 0
    open(path, "w").write(new)
    return 0


def main():
    if sys.argv[1:2] in (["--write"], ["--check"]) and len(sys.argv) == 3:
        return write_page(sys.argv[2], sys.argv[1] == "--check")
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
