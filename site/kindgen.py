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
          RELEASE."""
import json
import os
import re
import sys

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
