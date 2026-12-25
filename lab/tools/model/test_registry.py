#!/usr/bin/env python3
"""test_registry.py: the shared tools' registry (tools-v1.21.28: the kinds' descriptors give check-lib.sh's and
prove.sh's verify scripts, listing.sh's series, readinv.py's maps, lib-mirror.py's locks, and the kinds' own rows of
ownership.tsv and host-side.txt). In this tools tree: every verify script, lock, readinv lock and table, and own ownership row's
path exists (or its .tools lines); each series has one script; each kind's order is its own; listing.sh puts the special directories in their
series (a dated record by its name without the date, the copies' and sizes directories by their rules, a stress
campaign's non-stress file left out). Usage: python3 -I test_registry.py   exit 0: as expected"""
import os
import subprocess
import sys
import tempfile

H = os.path.dirname(os.path.abspath(__file__))
T = os.path.normpath(os.path.join(H, "..", "..", ".."))
sys.path.insert(0, H)
import kinds  # noqa: E402

fails = 0


def check(cond, what):
    global fails
    print(("ok   " if cond else "FAIL ") + what)
    fails += not cond


reg = kinds.registry()
orders = [int(kinds.one(d, "order", "0")) for _, d in reg]
check(len(set(orders)) == len(orders) and all(orders), f"each kind its own order ({[k for k, _ in reg]})")
ver = kinds.reg_verify()
check(len({s for s, *_ in ver}) == len(ver), f"each series one verify script ({len(ver)})")
check(all(os.path.isfile(os.path.join(T, p)) for _, p, _, _ in ver), "every verify script exists")
locks = kinds.reg_list("lock")
ex = lambda p: os.path.isfile(os.path.join(T, p)) or os.path.isfile(os.path.join(T, p + ".tools"))   # noqa: E731  (a tools tree: X.tools)
check(locks and all(ex(p) for p in locks), f"every lock file exists ({len(locks)})")
ri = kinds.reg_readinv()
check(all(ex(l) for _, _, _, l, _, _ in ri), "every readinv lock exists")
check(all(ex(t) or "/held/" in t for *_, ts, _ in [x[:5] + (x[5],) for x in ri] for t in ts),
      "every readinv table exists (a held one where its library is joined)")
missing = []
for name in ("ownership.tsv",):   # (host-side.txt names files of every tag since bbfebf3's export, some gone since)
    for f in kinds.own_files(name):
        for l in open(f):
            w = l.rstrip("\n").split("\t")
            if l.startswith("#") or not l.strip():
                continue
            p = w[1]
            if not (ex(p) or os.path.isdir(os.path.join(T, p)) or "/build/" in p or "/held/" in p):
                missing.append(p)
check(not missing, f"every own row's path exists ({missing[:3]})")
with tempfile.TemporaryDirectory() as t:
    c = os.path.join(t, "libs", "lx", "k", "u", "configs", "c", "records")
    files = {"timers-2026-12-19/nrf5340.json": "timers", "timers-sizes/nrf5340.json": "timers",
             "timers-sizes-2026-12-19/nrf5340.json": "timers", "pools-isr-b301-2026-12-19/samd20.json": "pools-isr",
             "crc-sizes/m4.json": "crc-sizes", "crc-sizes-2026-12-20/m4.json": "crc-sizes", "rb-size-2026-12-16/rp2350.json": "rb-size",
             "overnight-20261216T071829Z-x/nrf5340-rb-stress-block-1.json": "stress-campaigns",
             "campaign-20261122/nrf5340.json": "copies", "bench-v2-2026-12-16/nrf5340.json": "bench-v2", "odd/x.json": "unknown:odd"}
    for f in list(files) + ["overnight-20261216T071829Z-x/report.json"]:
        os.makedirs(os.path.dirname(os.path.join(c, f)), exist_ok=True)
        open(os.path.join(c, f), "w").write("{}")
    out = subprocess.run(["bash", os.path.join(H, "listing.sh"), t], capture_output=True, text=True).stdout
    got = {l.split("\t")[2].split("/records/")[1]: l.split("\t")[0] for l in out.splitlines()}
    check(got == files, f"listing.sh: every directory in its series, the campaign's report left out ({ {k: v for k, v in got.items() if files.get(k) != v} })")
print(f"test_registry: {fails} cases not as expected")
sys.exit(1 if fails else 0)
