#!/usr/bin/env python3
"""A check that claims.tsv and the tests class each point alike: for every library row of claims.tsv, the
adapter's fields (early, late_doc, order_doc, stop_doc; timer.h) and contract.c's classes of S1 and S2 say the
same as the row's class column. Reads only the sources here (no build).
Usage: python3 -I check_claims.py      exit 0: every row agrees"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
fails = []


def fields(path):
    s = open(os.path.join(HERE, path)).read()
    return {k: v for k, v in re.findall(r"\.(early|late_doc|order_doc|stop_doc) = (\w+)", s)}


ADAPTERS = {
    "adapter_coro_htimer": "adapter_coro_htimer.c",
    "adapter_coro_timer": "adapter_coro_timer.c",
    "adapter_mbed_ticker": "adapter_mbed_ticker.c",
    "adapter_wheel_machines": "adapter_wheel_machines.c",
    "adapter_multitimer": "adapter_multitimer.c",
    "adapter_app_timer": "adapter_app_timer.h",
    "adapter_app_timer_cc": "adapter_app_timer.h",
    "adapter_app_timer_fr": "adapter_app_timer.h",
    "adapter_app_timer_rw": "adapter_app_timer.h",
    "adapter_equeue": "adapter_equeue.c",
    "adapter_timeout": "adapter_timeout.c",
    "adapter_lwip": "adapter_lwip.c",
    "adapter_threadx": "adapter_threadx.c",
    "adapter_embassy": "adapter_embassy.c",
    "adapter_rtic": "adapter_rtic.c",
}
contract = open(os.path.join(HERE, "contract.c")).read()
S = {a: (s1, s2) for a, s1, s2 in re.findall(r"\{ &(adapter_\w+), (\w+), (\w+) \}", contract)}
CLS = {"WITHIN": "within its documentation", "OUTSIDE": "outside its documentation", "NA": "not applicable"}

rows = [l.rstrip("\n").split("\t") for f in ("claims.tsv", "held/claims.tsv") if os.path.exists(os.path.join(HERE, f))
        for l in open(os.path.join(HERE, f)) if l.strip() and not l.startswith("#")]   # the held rows beside, when there
seen = set()
for adapter, point, documented, source, cls in (r for r in rows if r[0] != "adapter"):   # each file's column header aside
    if adapter not in ADAPTERS:
        fails.append(f"{adapter}: not an adapter of the tests")
        continue
    seen.add((adapter, point))
    f = fields(ADAPTERS[adapter])
    if point == "C2":
        want = "1" if "one tick early allowed" in cls else "0"
        ok = cls.startswith("judged") and f.get("early") == want
    elif point == "C2a":
        ok = f.get("late_doc") == ("1" if cls.startswith("judged") else "0")
    elif point == "C3":
        want = {"observed": "ORDER_NONE", "judged for the same time; observed across times": "ORDER_SAME_ACT",
                "judged": "ORDER_DUE"}.get(cls)
        ok = f.get("order_doc") == want
    elif point == "stop's answer":
        ok = f.get("stop_doc") == ("1" if cls == "judged" else "0")
    elif point in ("S1", "S2"):
        s = S.get(adapter)
        ok = s is not None and CLS.get(s[0 if point == "S1" else 1]) == cls
    else:
        ok = False
    print(("ok   " if ok else "FAIL ") + f"{adapter} {point}: {cls}")
    if not ok:
        fails.append(f"{adapter} {point}")
for a in ADAPTERS:
    for p in ("C2", "C2a", "C3", "stop's answer", "S1", "S2"):
        if (a, p) not in seen:
            fails.append(f"{a} {p}: no row")
            print(f"FAIL {a} {p}: no row")
print(f"{len(fails)} failed" if fails else "every row agrees")
sys.exit(1 if fails else 0)
