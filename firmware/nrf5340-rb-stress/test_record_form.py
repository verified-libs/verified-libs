#!/usr/bin/env python3
"""test_record_form.py: record form 2 of decode.py (tools-v1.4.2, the reviewer's ruling (b), 2026-12-09) on a stored dump
(test-data/record-form/isr-words.txt: a 33-library block run of 2026-11-12, numbers only) with made-up metadata:
  - form 2 names only the libraries of the image (per_lib.bundle_libs) and pins only theirs (libpins.py);
    form 1 (--record-form 1) names every slot and keeps every pin, as before;
  - zero-copy mode (the same dump as version 3): a library that moved data is never n/a in form 2, whether or not a
    list names it (form 1: n/a by the ZERO_COPY list, as the records of 2026-12-09 were written); one that moved
    nothing is n/a;
  - libpins.py names only libraries of the three decoders' tables.
Usage: python3 test_record_form.py   exit 0: as expected"""
import importlib.util, json, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import decode
sys.path.insert(0, H)
from libpins import NONE, PINS, none
fails = 0


def check(name, cond):
    global fails
    print(("ok   " if cond else "FAIL ") + name)
    fails += not cond


def run(words, meta, form):
    with tempfile.TemporaryDirectory() as t:
        open(f"{t}/w.txt", "w").write("\n".join(f"{x:08x}" for x in words) + "\n")
        json.dump(meta, open(f"{t}/m.json", "w"))
        a = ["python3", os.path.join(H, "decode.py"), f"{t}/w.txt", f"{t}/m.json", f"{t}/r.json"]
        subprocess.run(a + (["--record-form", "1"] if form == 1 else []), capture_output=True, text=True)
        return json.load(open(f"{t}/r.json"))


w = [int(x, 16) for x in open(os.path.join(H, "test-data/record-form/isr-words.txt")).read().split()]
nlibs, ndirs, nf = w[4], w[5], len(decode.FIELDS)
keep = [0, 1, 2, 5]   # slots of the 33-library block (its layout predates the control's slot 35)
meta = {"per_lib": {"bundle_libs": keep},
        "libs_pinned": ["pxq-ringbuffer-cortex 0001", "lwrb 0002", "anders-ringbuffer 0003", "made-up-other 0004"]}
r2, r1 = run(w, meta, 2), run(w, meta, 1)
check("form 2: the image's libraries only", [l["name"] for l in r2["libs"]] == [decode.LIBS[i] for i in keep])
check("form 2: their pins only", r2["libs_pinned"] == meta["libs_pinned"][:3] and r2.get("record_form") == 2)
check("form 1: every slot and every pin", len(r1["libs"]) == nlibs and r1["libs_pinned"] == meta["libs_pinned"]
      and "record_form" not in r1)
check("the counts are the same in both forms", all(a == b for a, b in
      ((x, next(y for y in r1["libs"] if y["name"] == x["name"])) for x in r2["libs"])))
# zero-copy: the same dump as version 3; AndersKaloer (slot 2) moved data and no list names it; slot 1 made empty
v3 = list(w)
v3[1] = (w[1] & ~0xFF) | 3
for d in range(ndirs):
    p = 6 + (1 * ndirs + d) * nf
    v3[p:p + nf] = [0] * nf
z2, z1 = run(v3, meta, 2), run(v3, meta, 1)
by = lambda r, i: next(l for l in r["libs"] if l["name"] == decode.LIBS[i])
check("zero-copy, form 2: a library that moved data is not n/a (no list names it)",
      decode.LIBS[2] not in decode.ZERO_COPY and by(z2, 2)["n/a"] is False)
check("zero-copy, form 2: a library that moved nothing is n/a", by(z2, 1)["n/a"] is True)
check("zero-copy, form 1: n/a by the list, as before", by(z1, 2)["n/a"] is True)
# the tables' names (libpins.py may name only these)
names = set(decode.LIBS)
spec = importlib.util.spec_from_file_location("mpdecode", os.path.join(H, "..", "rb-mp-stress", "decode.py"))
mpd = importlib.util.module_from_spec(spec); spec.loader.exec_module(mpd)
names |= {n for m in mpd.LIBS.values() for n in m} | {n for m in mpd.OWN.values() for n in m} | {n for m in mpd.XLOCK.values() for n in m}
names |= {mpd.control_form2(n) for m in mpd.LIBS.values() for n in m}
spec = importlib.util.spec_from_file_location("xdecode", os.path.join(H, "decode_xcore.py"))
xd = importlib.util.module_from_spec(spec); spec.loader.exec_module(xd)
names |= set(xd.LIBS)
# PINS and NONE name only libraries of the tables (a library left out pins nothing in form 2: libpins.py)
stale = sorted(n for n in set(PINS) | NONE if n not in names)
check(f"libpins.py: each library it names is one of the tables' ({len(set(PINS))} with pins)" +
      (f" (not in a table: {stale})" if stale else ""), not stale)
print(f"{fails} cases not as expected")
sys.exit(1 if fails else 0)
