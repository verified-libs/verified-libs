#!/usr/bin/env python3
"""The GPL-3.0-only files, both ways (the old export's licence check, lab/tools/public-export.py at bbfebf3; the
reviewer's ruling, 2026-12-07: it runs in the release gate). In the release tree:
  - a C or C++ file (.c .h .cpp .hpp .cc .hh .cxx .hxx) that #includes a header of the list (lines "PATH-PREFIX|*
    HEADER": the header applies to files under that prefix, or everywhere) carries "SPDX-License-Identifier:
    GPL-3.0-only" in its first five lines;
  - every file that carries that line is named in kinds/protobuf/LICENSE-NOTES.md's section "**Under GPL-3.0-only**"
    (up to "**Under MIT"; backticked paths, relative to kinds/protobuf), and every file named there is in the tree with
    the line.
The list of headers is a held file (the held helper branch's kinds/protobuf/held/gpl-headers.txt), never in a release:
it is given as HEADERS. A list that is missing or empty stops the check (the export took an empty list as "no GPL
headers"; here a check that cannot run fails).
Usage: licence.py TREE HEADERS   exit 1 on a file of either way, 2 if a list is missing
"""
import os, re, sys

C_SUFFIXES = (".c", ".h", ".cpp", ".hpp", ".cc", ".hh", ".cxx", ".hxx")
GPL_LINE = re.compile(r"^\s*(?://|#|/\*|\*|--)?\s*SPDX-License-Identifier:\s*GPL-3\.0-only\b")
NOTES = "kinds/protobuf/LICENSE-NOTES.md"


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    tree, hfile = sys.argv[1:]
    if not os.path.isfile(hfile):
        print(f"licence: the list of GPL headers {hfile} is missing")
        sys.exit(2)
    headers = [tuple(l.split(None, 1)) for l in open(hfile, encoding="utf-8").read().splitlines()
               if l.strip() and not l.startswith("#")]
    headers = [(p, h.strip()) for p, h in headers]
    if not headers:
        print(f"licence: the list of GPL headers {hfile} is empty")
        sys.exit(2)
    notes_p = os.path.join(tree, NOTES)
    if not os.path.isfile(notes_p):
        print(f"licence: {NOTES} is not in the tree")
        sys.exit(2)
    m = re.search(r"\*\*Under GPL-3\.0-only\*\*(.*?)\*\*Under MIT", open(notes_p, encoding="utf-8").read(), re.S)
    named = {"kinds/protobuf/" + n for n in re.findall(r"`([^`\s]+\.[A-Za-z0-9]+)`", m.group(1))} if m else set()
    bad, marked, includers = [], set(), 0
    for d, ds, fs in os.walk(tree):
        ds[:] = [x for x in ds if x not in (".git", "__pycache__")]
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), tree)
            try:
                text = open(os.path.join(d, f), encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            if any(GPL_LINE.match(l) for l in text.splitlines()[:5]):
                marked.add(rel)
            if rel.endswith(C_SUFFIXES):
                names = [h for p, h in headers if p == "*" or rel.startswith(p)]
                if names and re.search(r'^\s*#\s*include\s*[<"](?:[^">]*/)?(' + "|".join(re.escape(n) for n in names)
                                       + r')[">]', text, re.M):
                    includers += 1
                    if rel not in marked:
                        bad.append(f"{rel}: includes a GPL-3.0-only header without the line SPDX-License-Identifier: GPL-3.0-only")
    bad += [f"{f}: GPL-3.0-only, but not named in {NOTES}" for f in sorted(marked - named)]
    bad += [f"{f}: named in {NOTES}, but not in the tree with the line SPDX-License-Identifier: GPL-3.0-only"
            for f in sorted(named - marked)]
    for b in bad:
        print("FAIL " + b)
    print(f"{len(headers)} GPL headers, {includers} files include one, {len(marked)} carry the line, "
          f"{len(named)} named in {NOTES}; {len(bad)} problem(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
