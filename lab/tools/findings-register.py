#!/usr/bin/env python3
"""Check the findings register: verify/findings/register.tsv (public) and its held twin lab/held/findings-register.tsv.

Not wired into lab/tools/preflight.py yet (the reviewer, 2026-12-05). Run: python3 -I lab/tools/findings-register.py
[--root DIR]. Exit 0 and "findings register: ok" when every check holds; otherwise one line per failure and exit 1.

The checks:
  1. both files have the register's columns, every row all of them; an id is in one file once;
  2. every unit of units/status.tsv with an `until` date (held, off comparison, finding held) has a row in the twin;
  3. no unit and no id is in both files;
  4. no twin row's id, unit or library, no held name (site/held-names.txt) and no embargoed word (site/embargo.txt)
     is anywhere in the public file;
  5. a public row is released: its embargo_until is "-", its unit (if it has one) is shown in units/status.tsv;
  6. states, channels and dates are of the register's form (a channel may be several, "; " between); a public row's cells are all filled;
  7. a public row with state "fixed" has fixed_in, an https upstream_link, a recheck_commit, and its finding page:
     verify/findings/<id>/README.md exists and <id> is in PUBLISH_FINDINGS (site/site.conf).
"""
import argparse
import os
import re
import sys

COLS = ["id", "kind", "unit", "library", "found_at", "what", "reported", "channel", "embargo_until", "state",
        "state_date", "fixed_in", "upstream_link", "recheck_commit", "page"]
STATES = {"reported", "acknowledged", "fix promised", "fixed", "addressed", "declined", "no answer"}
CHANNELS = {"mail", "form", "advisory"}
PUBLIC = "verify/findings/register.tsv"
TWIN = "lab/held/findings-register.tsv"
DATE = re.compile(r"^\d{4}-\d\d-\d\d$")


def lines(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return [l.rstrip("\n") for l in f if l.strip() and not l.startswith("#")]


def table(root, rel, bad):
    ls = lines(root, rel)
    if not ls or ls[0].split("\t") != COLS:
        bad.append(f"{rel}: the first line that is not a comment is not the register's columns")
        return []
    rows = []
    for n, l in enumerate(ls[1:], 2):
        v = l.split("\t")
        if len(v) != len(COLS):
            bad.append(f"{rel}: row {n} has {len(v)} cells, not {len(COLS)}")
            continue
        rows.append(dict(zip(COLS, v)))
    return rows


def units(root):
    """{unit: (status, until)} from units/status.tsv."""
    out = {}
    for l in lines(root, "units/status.tsv"):
        v = l.split("\t")
        out[v[0]] = (v[4], v[5])
    return out


def published(root):
    for l in lines(root, "site/site.conf"):
        if l.startswith("PUBLISH_FINDINGS="):
            return {f.strip() for f in l.split("=", 1)[1].split(",") if f.strip()}
    return set()


def check(root):
    bad = []
    pub, twin = table(root, PUBLIC, bad), table(root, TWIN, bad)
    for rel, rows in ((PUBLIC, pub), (TWIN, twin)):
        seen = set()
        for r in rows:
            if r["id"] in seen:
                bad.append(f"{rel}: id {r['id']} twice")
            seen.add(r["id"])
            if r["state"] and r["state"] not in STATES:
                bad.append(f"{rel}: {r['id']}: state {r['state']!r} is not one of {sorted(STATES)}")
            # a channel, or several in the order used ("mail; the project's advisory"): each part names one
            if r["channel"] and not all(any(re.search(rf"\b{c}\b", part) for c in CHANNELS)
                                        for part in r["channel"].split("; ")):
                bad.append(f"{rel}: {r['id']}: channel {r['channel']!r}: a part names none of {sorted(CHANNELS)}")
            for k in ("reported", "state_date", "embargo_until"):
                if r[k] not in ("", "-") and not DATE.match(r[k]):
                    bad.append(f"{rel}: {r['id']}: {k} {r[k]!r} is not a date")
    st = units(root)
    twin_units = {r["unit"] for r in twin if r["unit"] != "-"}
    pub_units = {r["unit"] for r in pub if r["unit"] != "-"}
    # 2. every unit with an embargo date has a twin row
    for u, (status, until) in sorted(st.items()):
        if until not in ("", "-") and u not in twin_units:
            bad.append(f"units/status.tsv: {u} ({status} until {until}) has no row in {TWIN}")
    for u in sorted((twin_units | pub_units) - set(st)):
        bad.append(f"a register row names unit {u}, which units/status.tsv does not have")
    # 3. nothing in both
    for u in sorted(twin_units & pub_units):
        bad.append(f"unit {u} is in both files")
    for i in sorted({r["id"] for r in twin} & {r["id"] for r in pub}):
        bad.append(f"id {i} is in both files")
    # 4. nothing of the twin, no held name, no embargoed word in the public file
    with open(os.path.join(root, PUBLIC), encoding="utf-8") as f:
        text = f.read().lower()
    for r in twin:
        words = {r["id"], r["unit"], r["library"], r["library"].split(" (")[0]} - {"-", ""}
        for w in sorted(words):
            if w.lower() in text:
                bad.append(f"{PUBLIC}: names {w!r} of the held row {r['id']}")
    for w in lines(root, "site/held-names.txt"):
        if re.search(w, text, re.IGNORECASE):
            bad.append(f"{PUBLIC}: a held name matches: {w}")
    for w in lines(root, "site/embargo.txt"):
        if w.lower() in text:
            bad.append(f"{PUBLIC}: an embargoed word: {w}")
    # 5-7. a public row is released and complete
    pubf = published(root)
    for r in pub:
        i = r["id"]
        if r["embargo_until"] != "-":
            bad.append(f"{PUBLIC}: {i}: embargo_until is {r['embargo_until']!r}, not '-' (a released finding)")
        if r["unit"] != "-" and st.get(r["unit"], ("",))[0] != "shown":
            bad.append(f"{PUBLIC}: {i}: its unit {r['unit']} is not shown in units/status.tsv")
        empty = [k for k in COLS if not r[k]]
        if empty:
            bad.append(f"{PUBLIC}: {i}: empty cells: {', '.join(empty)}")
        if r["state"] == "fixed":
            for k in ("fixed_in", "recheck_commit"):
                if r[k] in ("", "-"):
                    bad.append(f"{PUBLIC}: {i}: fixed, but no {k}")
            if not r["upstream_link"].startswith("https://"):
                bad.append(f"{PUBLIC}: {i}: fixed, but no https upstream_link")
            if not os.path.isfile(os.path.join(root, "verify/findings", i, "README.md")):
                bad.append(f"{PUBLIC}: {i}: fixed, but verify/findings/{i}/README.md does not exist")
            elif r["page"] != f"verify/findings/{i}/README.md":
                bad.append(f"{PUBLIC}: {i}: page is {r['page']!r}, not verify/findings/{i}/README.md")
            if i not in pubf:
                bad.append(f"{PUBLIC}: {i}: fixed, but not in PUBLISH_FINDINGS (site/site.conf): no finding page")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    a = ap.parse_args()
    bad = check(os.path.abspath(a.root))
    for b in bad:
        print(b)
    if bad:
        print(f"findings register: {len(bad)} failures")
        return 1
    print("findings register: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
