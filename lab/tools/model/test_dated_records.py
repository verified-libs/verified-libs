#!/usr/bin/env python3
"""test_dated_records.py TREE: the four kinds' dated records (tools-v1.21.23: configs/<id>/records/<series>-<date>/
<board>.json with tools.txt beside it, kinds.py place's dated:<dir>) read by the writers, on a copy of a release-style
tree (TREE: a fixture). Per case a library's fixed record is laid again in the dated form with every run time one day
later (a newer run of the same images) and the kind's writer runs on the tree before and after: every result written
before is written again byte-identical (the fixed record's results stay as history), and the new ones are those of the
dated record alone: the same as the fixed record's but for date, source and tools (the tag in tools.txt). Cases:
timers cycles and ISR, pools cycles and ISR (bundle 300, and 301 where the tree has a bundle-301 record), CRC
cycles (and the size result that goes with it), Protocol Buffers. Then a dated record with the SAME date as the fixed
one: the writer stops ("two results"), as before any page could show the tie.
And kinds.py place: OUT's fixed layout laid as dated records into a worktree's configurations, tools.txt beside them,
a second place of the same bytes a no-op, other bytes exit 3 and nothing rewritten, a held record laid fixed.
Usage: python3 -I test_dated_records.py TREE   exit 0: as expected"""
import datetime
import filecmp
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import kinds  # noqa: E402

fails = 0


def check(cond, what):
    global fails
    print(("ok   " if cond else "FAIL ") + what)
    fails += not cond


def shift(x, days):
    if isinstance(x, dict):
        return {k: (later(v, days) if k == "time" and isinstance(v, str) else shift(v, days)) for k, v in x.items()}
    if isinstance(x, list):
        return [shift(v, days) for v in x]
    return x


def later(t, days):
    d = datetime.date.fromisoformat(t[:10]) + datetime.timedelta(days=days)
    return d.isoformat() + t[10:]


def files(d):
    return {os.path.relpath(f, d) for f in glob.glob(os.path.join(d, "**", "*"), recursive=True) if os.path.isfile(f)}


def writer(tree, out, kind):
    shutil.rmtree(out, ignore_errors=True)
    return subprocess.run([sys.executable, "-I", os.path.join(H, "write_configs.py"), tree, out, "--kind", kind],
                          capture_output=True, text=True)


def gives_results(rec):
    """a board record the writer makes results of: not a host record, and an ISR record with a scenario it shows"""
    if rec.get("schema", "").endswith("-host/1"):
        return False
    if rec.get("schema") == "timers-isr/1":
        return "within" in (rec.get("class") or {}).values()
    return True


def lib_record(tree, kind, pat):
    """a fixed record of a library's adapter (not ours, not held) that gives results: (path, board dir, adapter, lib,
    unit dir)"""
    for f in sorted(glob.glob(os.path.join(tree, pat))):
        if "/held/" in f:
            continue
        rec = json.load(open(f))
        if not gives_results(rec):
            continue
        ad = rec.get("adapter")
        own = kinds.owner(tree, kind, ad)
        if own == "the tools' own":
            continue
        u = next((u for u, cs in kinds.units(tree, own, kind).items() if ad in cs), None)
        if u:
            return f, f.split(os.sep)[-2], ad, own, u
    return None


def case(tree, wo, kind, pat, series, name, same_date=False):
    hit = lib_record(tree, kind, pat)
    if not hit:
        check(False, f"{name}: the tree has a library's record at {pat}")
        return
    f, fb, ad, lib, u = hit
    rec = json.load(open(f))
    days = 0 if same_date else 1
    new = shift(rec, days)
    day = kinds.run_date(new)
    dd = os.path.join(u, "configs", kinds.config_id(ad), "records", f"{series}-{day}")
    os.makedirs(dd)
    json.dump(new, open(os.path.join(dd, f"{fb}.json"), "w"), indent=1)
    open(os.path.join(dd, "tools.txt"), "w").write("tools-vTEST\n")
    out = os.path.join(wo, "after")
    r = writer(tree, out, kind)
    shutil.rmtree(dd)
    if same_date:
        check(r.returncode != 0 and "two results" in r.stdout + r.stderr,
              f"{name}: a dated record on the fixed one's date: the writer stops (two results)")
        return
    before = os.path.join(wo, f"before-{kind}")
    a, b = files(before), files(out)
    gone = a - b
    same = all(filecmp.cmp(os.path.join(before, x), os.path.join(out, x), shallow=False) for x in a & b
               if not x.startswith("not-migrated"))
    added = sorted(b - a)
    check(r.returncode == 0 and not gone and same, f"{name}: every result of before written again, byte-identical "
          f"({len(a)} files; exit {r.returncode}{', ' + (r.stdout + r.stderr).strip()[-200:] if r.returncode else ''})")
    rel = os.path.relpath(os.path.join(dd, f"{fb}.json"), tree)
    ok = bool(added)
    for x in added:
        d = json.load(open(os.path.join(out, x)))
        ok &= d["source"] == [rel] and d["date"] == day and d["tools"] == "tools-vTEST" or (d["test"] == "size" and d["date"] == day)
        old = os.path.join(before, x.replace(day, later(day, -1)) if days else x)
        if os.path.isfile(old):
            o = json.load(open(old))
            ok &= all(o[k] == d[k] for k in o if k not in ("date", "source", "tools"))
        else:
            ok = False
    check(ok, f"{name}: {len(added)} new results, the dated record's ({', '.join(os.path.basename(x) for x in added)})"
              f", equal to the fixed record's but for date, source and tools")


def test_place(t):
    """kinds.py place over a made-up worktree and OUT (the timers descriptor's series)"""
    wt = os.path.join(t, "wt")
    u = os.path.join(wt, "libs", "lx", "timers", "lx-unit")
    os.makedirs(os.path.join(u, "configs", "lx-one"))
    open(os.path.join(u, "unit.tsv"), "w").write("# unit\tkind\trepository\tconfigurations\tcomparison\n"
                                                 "timers/lx-unit\ttimers\thttps://example.invalid/lx.git\tadapter_lx_one\tshown\n")
    out = os.path.join(t, "out")
    cyc = {"schema": "timers-bench/1", "adapter": "adapter_lx_one", "time": "2027-01-01T00:00:00Z",
           "images": [{"place": 0, "runs": [{"time": "2027-01-03T05:00:00Z"}, {"time": "2027-01-02T23:00:00Z"}]}]}
    isr = {"schema": "timers-isr/1", "adapter": "adapter_lx_one", "time": "2027-01-04T01:00:00Z", "bundle": 401}
    for p, x in (("records/timers/samd20/adapter_lx_one.json", cyc), ("records/timers-isr/401/samd20/adapter_lx_one.json", isr),
                 ("records/timers/sizes/samd20.json", {"schema": "timers-sizes/1"}),
                 ("records/timers-isr/held/samd20/adapter_lx_one.json", isr)):
        os.makedirs(os.path.dirname(os.path.join(out, p)), exist_ok=True)
        json.dump(x, open(os.path.join(out, p), "w"))
    run = lambda: subprocess.run([sys.executable, "-I", os.path.join(H, "kinds.py"), "place", wt, "lx", "timers", out,   # noqa: E731
                                  "0123456789abcdef", "tools-vT"], capture_output=True, text=True)
    r = run()
    c = os.path.join(u, "configs", "lx-one", "records")
    want = {os.path.join(c, "timers-2027-01-02", "samd20.json"), os.path.join(c, "timers-2027-01-02", "tools.txt"),
            os.path.join(c, "timers-isr-2027-01-04", "samd20.json"), os.path.join(c, "timers-isr-2027-01-04", "tools.txt"),
            os.path.join(u, "files", "records", "timers-isr", "held", "samd20", "adapter_lx_one.json")}
    got = {f for f in glob.glob(os.path.join(wt, "**", "*"), recursive=True) if os.path.isfile(f)} - {os.path.join(u, "unit.tsv")}
    check(r.returncode == 0 and got == want, f"place: dated records under the configuration by their earliest run's date, "
          f"tools.txt beside them, a held record fixed, the sizes record not the library's (exit {r.returncode}; {sorted(os.path.relpath(x, wt) for x in got ^ want)})")
    check(open(os.path.join(c, "timers-2027-01-02", "tools.txt")).read() == "tools-vT\n" and
          open(os.path.join(c, "timers-2027-01-02", "samd20.json"), "rb").read() ==
          open(os.path.join(out, "records/timers/samd20/adapter_lx_one.json"), "rb").read(), "place: the record's bytes as made; tools.txt the tag")
    r = run()
    check(r.returncode == 0 and r.stdout.count("there already, the same bytes") == 4, "place again, the same bytes: nothing rewritten, exit 0")
    cyc["images"][0]["runs"][0]["time"] = "2027-01-02T23:30:00Z"
    json.dump(cyc, open(os.path.join(out, "records/timers/samd20/adapter_lx_one.json"), "w"))
    before = open(os.path.join(c, "timers-2027-01-02", "samd20.json"), "rb").read()
    r = run()
    check(r.returncode == 3 and "STOP:" in r.stdout and open(os.path.join(c, "timers-2027-01-02", "samd20.json"), "rb").read() == before,
          "place, the same date with other bytes: exit 3 (update.sh: stop f), the record there unchanged")


def main(a):
    if len(a) != 1:
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory(dir=os.path.expanduser("~/vl-scratch") if os.path.isdir(os.path.expanduser("~/vl-scratch")) else None) as t:
        test_place(t)
        tree = os.path.join(t, "tree")
        shutil.copytree(a[0], tree, symlinks=True)
        wo = os.path.join(t, "w")
        os.makedirs(wo)
        for k in ("timers", "pools", "crc", "protobuf"):
            r = writer(tree, os.path.join(wo, f"before-{k}"), k)
            check(r.returncode == 0, f"{k}: the writer on the tree as it is")
        case(tree, wo, "timers", "records/timers/*/adapter_*.json", "timers", "timers cycles")
        case(tree, wo, "timers", "records/timers-isr/*/*/adapter_*.json", "timers-isr", "timers ISR")
        case(tree, wo, "pools", "records/pools/*/*.json", "pools", "pools cycles")
        case(tree, wo, "pools", "records/pools-isr/*/*.json", "pools-isr", "pools ISR 300")
        if glob.glob(os.path.join(tree, "records/pools-isr/b301/*/*.json")):
            case(tree, wo, "pools", "records/pools-isr/b301/*/*.json", "pools-isr-b301", "pools ISR 301")
        case(tree, wo, "crc", "records/crc/*/adapter_*.json", "crc", "CRC cycles")
        case(tree, wo, "protobuf", "records/protobuf/*/pb_*.json", "protobuf", "Protocol Buffers")
        case(tree, wo, "timers", "records/timers/*/adapter_*.json", "timers", "timers cycles", same_date=True)
    print(f"test_dated_records: {fails} cases not as expected")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
