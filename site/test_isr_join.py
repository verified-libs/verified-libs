#!/usr/bin/env python3
"""A ring-buffer configuration's ISR campaigns of one date are one cell (site/gen_libdata.py merge_isr), on small
made-up trees: two campaigns of one date, one measuring commit and one library pin join (the counts summed, the
second campaign's result file named in "joined"); of two dates the newer stands alone, as before; one date with another
measuring commit or another pin stops the build. Usage: site/test_isr_join.py   exit 1 if a case is not as expected"""
import json, os, shutil, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_libdata   # noqa: E402

bad = 0
B = "nrf5340dk"
K = f"isr|{B}|SPSC|1"


def check(name, got, want):
    global bad
    if got != want:
        bad += 1
        print(f"FAIL {name}: {got!r}, expected {want!r}")
    else:
        print(f"ok   {name}")


def put(root, path, obj):
    os.makedirs(os.path.dirname(os.path.join(root, path)), exist_ok=True)
    json.dump(obj, open(os.path.join(root, path), "w"))


def tree(campaigns):
    """campaigns: [(name, date, runs, errors, commit, pin)]: one configuration's ISR result per campaign, each naming
    a directory of two records"""
    root = tempfile.mkdtemp(prefix="vl-isr-join.")
    c = "libs/x/rb/x/configs/x"
    put(root, c + "/use.json", {"schema": "vl-use/1", "config": "x", "boards": [{"id": B}]})
    for name, date, runs, errors, commit, pin in campaigns:
        for i in (1, 2):
            put(root, f"{c}/records/{name}/rec-{i}.json", {"source_commit": commit, "libs_pinned": [f"x {pin}"]})
        put(root, f"{c}/results/isr-{B}-SPSC-1c-{date}-{name}.json",
            {"schema": "vl-result/1", "config": "x", "test": "isr", "board": B, "mode": "SPSC", "cores": 1,
             "date": date, "tools": "tools-v1.0", "records_in_release": True, "source": [f"{c}/records/{name}"],
             "values": {"runs": runs, "errors": errors, "runs_with_errors": min(errors, 1), "not_counted": 0}})
    return root


def cell(root):
    return gen_libdata.configs(root)[0][2][K]


root = tree([("a-flash", "2026-12-15", 9, 0, "c1", "p1"), ("b-sram", "2026-12-15", 4, 0, "c1", "p1")])
r = cell(root)
check("one date, one commit and pin: the runs summed", (r["runs"], r["errors"], r["runs_with_errors"]), (13, 0, 0))
check("the first campaign's file stays the cell's file", r["file"].endswith("-a-flash.json"), True)
check("the second campaign's file is named", [j["file"].rsplit("-", 1)[-1] for j in r.get("joined", [])], ["sram.json"])
shutil.rmtree(root)

root = tree([("a-flash", "2026-12-14", 9, 0, "c1", "p1"), ("b-sram", "2026-12-15", 4, 1, "c1", "p1")])
r = cell(root)
check("two dates: the newer alone", (r["runs"], r["errors"], r.get("joined")), (4, 1, None))
shutil.rmtree(root)

for what, second in (("measuring commit", ("b-sram", "2026-12-15", 4, 0, "c2", "p1")),
                     ("library pin", ("b-sram", "2026-12-15", 4, 0, "c1", "p2"))):
    root = tree([("a-flash", "2026-12-15", 9, 0, "c1", "p1"), second])
    try:
        cell(root)
        check(f"one date, another {what}: the build stops", "built", "stopped")
    except SystemExit as e:
        check(f"one date, another {what}: the build stops", "cannot be one cell" in str(e), True)
    shutil.rmtree(root)

print("all as expected" if not bad else f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
