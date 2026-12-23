#!/usr/bin/env python3
"""The kinds of library: site/kinds.json, the one list a new kind is added to, in the order the kinds were added.
Each entry names what the shared code needs of a kind, so that no shared file names a kind by hand:
  key, name, compare, results, method: its key in the overview's address and its three pages;
  unit_kind: its kind in the libraries' units (rb, crc, ...); text: what the pages say of it (site/kinds_page.py);
  icon: its card's icon; data: its data file under site/; module: its data generator (site/<module>.py, whose
  build_refusals() names what is not up to date); compare_page: its comparison page's title, data element id,
  script and description; descriptions: its results and method pages' descriptions for search engines;
  library_page: its part of the library pages (site/library_pages.py): its module and where its configurations are;
  without it the kind has none;
  counts, block: the overview's counts and block (module.function); series: its records' directories
  (site/tools_version.py); generators: the release gate's commands, "data" first for every kind, then "pages";
  mcp: its MCP module (mcp-server/<module>.py: data loader, tools), or "builtin" where mcp-server/server.py holds it.
Usage: python3 -I site/kinds_registry.py generators   (the release gate's generator commands, one per line)"""
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, "kinds.json")
KINDS = json.load(open(FILE, encoding="utf-8"))["kinds"]


def hook(spec):
    """'module.function' of site/ (or of a directory on sys.path) as a function"""
    mod, fn = spec.rsplit(".", 1)
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    return getattr(importlib.import_module(mod), fn)


def generators():
    return [g for part in ("data", "pages") for k in KINDS for g in k["generators"][part]]


if __name__ == "__main__":
    if sys.argv[1:] == ["generators"]:
        print("\n".join(generators()))
    else:
        sys.exit(__doc__)
