#!/usr/bin/env python3
"""What every kind's data and table generators share (site/<kind>_data.py, site/<kind>_tables.py), so that a new kind
writes only what its tests mean. Each piece is taken over from the kinds' own copies with their output byte for byte
the same.
  load(): the kind's configurations (the libraries' by name, then our own rows by name), their roles checked, our
          reference made again from the records in this tree (site/ref_rows.py).
  record(), one_measure(): a record a result names, read once; the one measure id of a table's records.
  slug(), fold(), between(), settle(): the results page's writer: a heading's anchor, a fold-out, the text between
          a page's markers, the page written or checked.
  tools_cell(), tools_md(), tools_head(): a results table's Tools column (site/tools_version.py), none without a
          RELEASE.
  SITE_ID, records_dir(), PAGE_ORDER, page_key(), before_off(), board_facts(): a board's facts, from its results'
          "run", and its place on the pages.
  source(): the data's source block, the records' directory, the commits measured at and the toolchain images.
  F0, F1, rtext(), span(): a range of cycles as the tables write it ("17–21", one number where both ends show the
          same, "–" for none) and the span of ranges over rows.
  btext(): a size in bytes as the tables write it ("?" where the size result has none)."""
import json
import os
import re
import sys
from decimal import ROUND_HALF_UP, Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import config_files   # noqa: E402
import ref_rows       # noqa: E402
import tools_version  # noqa: E402


def load(root, kind, roles, noun="row", name=lambda u: u["full_name"], each=None):
    """[(id, use, {key: result}, ours)] of the kind (its directory under libs/<lib>/ and kinds/): the libraries'
    configurations by name(use), then our own rows by name; roles: the roles our own rows may have (a library's
    configuration has none), noun: what the refusal calls our row; each(directory, use) -> use: what the kind adds to a
    library's use"""
    def by_name(cs):
        return sorted(cs, key=lambda x: name(x[1]).lower())
    out = []
    for d, use, res in by_name(config_files.configs(root, kind, config_files.as_written)):
        if each:
            use = each(d, use)
        if use.get("role"):
            sys.exit(f"{d}: a library's configuration has no role")
        out.append((use["id"], use, res, False))
    for d, use, res in by_name(config_files.ours(root, kind, config_files.as_written)):
        if use.get("role") not in roles:
            sys.exit(f"{d}: our own {noun}'s role must be {', '.join(roles[:-1])} or {roles[-1]}")
        out.append((use["id"], use, res, True))
    return ref_rows.remake(out, kind, root)   # our reference: its range from the records in this tree


# The board ids of the ring buffers' data and the repeat scripts (kinds/crc/repeat.sh), by records directory.
SITE_ID = {"nrf5340": "nrf5340dk", "rp2350": "pico2", "stm32g474": "nucleo-g474re", "stm32h723": "nucleo-h723zg",
           "stm32g0b1": "nucleo-g0b1re", "samd20": "sam-d20-xpro"}
SITE_DIR = {v: k for k, v in SITE_ID.items()}   # board id -> records directory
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


def before_off(board, clock_hz):
    """The sentence above a board's cache-off tables for records measured at clock_hz, or None."""
    return BEFORE_OFF.get((board, clock_hz))


def records_dir(bid):
    """a board's records directory (records/<kind>/<directory>/), by its id"""
    return SITE_DIR.get(bid, bid)


def page_key(name, tie):
    """the sort key of a board (by its name) in the pages' order; boards not in it after them, by tie"""
    return (PAGE_ORDER.index(name) if name in PAGE_ORDER else 99, tie)


def board_facts(bid, run):
    """a board's facts from a result's "run": id, records_dir, name, board_decoded, core, clock_hz and the sentence
    above its cache-off tables (note_cache_off), in this order"""
    return {"id": bid, "records_dir": records_dir(bid), "name": run["board"], "board_decoded": run["board_decoded"],
            "core": run["core"], "clock_hz": run["clock_hz"], "note_cache_off": before_off(run["board"], run["clock_hz"])}


def source(records, paths, images=True):
    """the data's source block of the records at paths (as results name them): records (their directory under the
    tree, as the data names it), the commits measured at and, with images, the toolchain images, each sorted"""
    recs = [record(p) for p in paths]
    out = {"records": records, "commits": sorted({r["bench_commit"] for r in recs})}
    if images:
        out["toolchain_image"] = sorted({r.get("toolchain_image") for r in recs})
    return out


# a licence's short name as the pages show it, where the name alone is easily read as something else; the data's filter
# values and the links keep the name itself
LICENCE_SHOWN = {"Unlicense": "Unlicense (public domain)"}


_RECORDS = {}


def record(path):
    """a record a result names (its path from the tree's root), read once"""
    if path not in _RECORDS:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            _RECORDS[path] = json.load(f)
    return _RECORDS[path]


def one_measure(ids, where, named=False):
    """the one measure id (site/measure.py) of a table's records; more than one stops the build (where: what the
    refusal names; named: it lists them)"""
    ids = sorted(set(ids))
    if len(ids) != 1:
        sys.exit(f"{where}: records of {len(ids)} measure ids" + (f" ({', '.join(ids)})" if named else "")
                 + ": one table cannot hold them")
    return ids[0]


def tools_cell(kind, adapter):
    """a results table's Tools cell for a configuration of the kind (its unit_kind), None when the tree has no
    RELEASE (then no table has the column)"""
    return tools_version.cell(ROOT, kind, adapter)


def tools_md(kind, adapter):
    """the Tools cell as a part of a Markdown row (" tools v1.2 |"), "" without the column"""
    v = tools_cell(kind, adapter)
    return "" if v is None else f" {v} |"


def tools_head(kind, ref, head="Tools"):
    """the Tools column's head and separator parts (" Tools |", "---|"), ("", "") without the column; ref: a
    configuration the kind always has"""
    return ("", "") if tools_cell(kind, ref) is None else (f" {head} |", "---|")


def half_up(digits):
    """a number with so many decimals, a value exactly halfway rounded up, as the comparison pages (toFixed,
    Math.round) and the MCP server show it"""
    return lambda v: str(Decimal(v).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP))


F0, F1 = half_up(0), half_up(1)   # whole cycles; one decimal (per byte)


def rtext(r, fmt=F0):
    """a range [lo, hi] as the tables write it: one number where both ends show the same, "–" for none"""
    if not r:
        return "–"
    lo, hi = fmt(r[0]), fmt(r[1])
    return lo if lo == hi else f"{lo}–{hi}"


def span(rs, fmt=F0):
    """the span of ranges over rows (those with none left out), as the summaries write it"""
    rs = [r for r in rs if r]
    return rtext([min(r[0] for r in rs), max(r[1] for r in rs)], fmt) if rs else "–"


def btext(v):
    """a size in bytes as the tables write it: the number, "?" where the size result has none"""
    return "?" if v is None else str(v)


def slug(text):
    """The anchor python-markdown's toc gives a heading of this text (ASCII), so that the fold-outs keep the
    anchors the board and table headings had."""
    t = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", t)


def fold(fid, summary, lines):
    """A fold-out (<details>, closed), its Markdown inside rendered (md_in_html; GitHub: the blank line after it)."""
    return [f'<details id="{fid}" markdown="1">', f"<summary>{summary}</summary>\n"] + lines + ["</details>\n"]


def between(s, ma, mb, body):
    """s with body between the markers ma and mb"""
    i, j = s.index(ma) + len(ma), s.index(mb)
    return s[:i] + body + s[j:]


def settle(path, old, new, check, hint, always=False):
    """check: say whether the page at path is up to date (1 when not; hint: the command that writes it); else write
    new when it differs, or always (the gate's generated-same then names the page among the files written again)"""
    if check:
        if new != old:
            print(f"{path}: not up to date ({hint})")
            return 1
        print(f"{path}: up to date")
        return 0
    if always or new != old:
        with open(path, "w") as f:
            f.write(new)
    return 0
