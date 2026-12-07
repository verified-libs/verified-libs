#!/usr/bin/env python3
"""Checks of the Protocol Buffers kind's pages and data (site/protobuf_data.py):

- the committed data and pages are what the generator writes, and none of them names a held configuration
  (site/data/protobuf-held.txt): not its adapter, not its name;
- with VL_PROTOBUF_SHOW_HELD=1 every configuration of kinds/protobuf/configs.txt is in the data (the internal preview);
- every board's two controls are caught; every shown row's checks have a class where the read check is classed;
- a cell the record flags in pass_agreement.outside carries the mark and both passes' means, and no other cell does;
- the held records are left out of the export (site/embargo-paths.txt).

    python3 -I site/test_protobuf_data.py
"""
import json
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import protobuf_data as pd   # noqa: E402

FAILED = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILED.append(what)


def held_rows():
    held = {l.split()[0] for l in open(pd.HELD) if l.strip() and not l.startswith("#")} if os.path.exists(pd.HELD) else set()
    return [(a, n) for a, k, n in pd.configs() if a in held]


def main():
    data = open(pd.OUT).read()
    check(data == pd.text(), "site/data/protobuf.json is what protobuf_data.py writes")
    for path, (old, new) in ((pd.PAGE, pd.page_text()), (pd.METHOD_PAGE, pd.method_text())):
        check(old == new, f"{os.path.relpath(path, ROOT)} is up to date")
    texts = {"protobuf.json": data, "results-protobuf.md": open(pd.PAGE).read(),
             "method-protobuf.md": open(pd.METHOD_PAGE).read()}
    for a, n in held_rows():
        for f, t in texts.items():
            check(not re.search(r"\b" + re.escape(a) + r"\b", t) and n not in t, f"{f} does not name the held {a}")
    env = dict(os.environ, VL_PROTOBUF_SHOW_HELD="1")
    allc = json.loads(subprocess.run([sys.executable, "-I", os.path.join(HERE, "protobuf_data.py")], env=env,
                                     capture_output=True, text=True, check=True).stdout)
    want = [a for a, k, _ in pd.configs() if k != "control"]
    check([c["adapter"] for c in allc["configs"]] == want, "with VL_PROTOBUF_SHOW_HELD=1 every configuration is in the data")
    D = json.loads(data)
    for b in D["boards"]:
        check(len(b["controls"]) == 2 and all(c["tone"] == "ok" and c["text"].startswith("caught") for c in b["controls"].values()),
              f"{b['name']}: both controls caught")
        for a, row in b["rows"].items():
            check(row["checks"]["guards"]["class"] == "within", f"{b['name']} {a}: the guard words judged")
            if a in pd.READ_CLASS:
                check(row["checks"]["read"]["class"] == pd.READ_CLASS[a], f"{b['name']} {a}: the read check classed")
    for bd, name in pd.BOARDS:
        for f, r in pd.load().get(bd, {}).items():
            r = r[1]
            out = {(o["key"]) for o in r["pass_agreement"]["outside"] if o["part"] == "cycles"}
            row = next((b["rows"].get(f) for b in D["boards"] if b["name"] == name), None)
            if not row:
                continue
            for cache, ms in row["cycles"].items():
                for m, ops in ms.items():
                    for op, c in ops.items():
                        key = f"{cache}/{m}/{op}"
                        if key in out:
                            o = [x for x in r["pass_agreement"]["outside"] if x["key"] == key][0]
                            check("⚑" in c["text"] and f"{o['means'][0]:.1f}" in c["text"] and f"{o['means'][1]:.1f}" in c["text"],
                                  f"{name} {f} {key}: flagged with both passes' means")
                        else:
                            if "⚑" in c["text"]:
                                check(False, f"{name} {f} {key}: a mark without a flag")
    ep = os.path.join(HERE, "embargo-paths.txt")
    if os.path.exists(ep) and os.path.exists(pd.HELD):   # the lab's tree: its held records are left out of the export
        paths = [l.strip() for l in open(ep) if l.strip() and not l.startswith("#")]
        held_files = [os.path.relpath(f, ROOT) for a, _ in held_rows()
                      for f in glob.glob(os.path.join(ROOT, "records/protobuf/**", a + ".json"), recursive=True)]
        check(held_files, "the held records found")
        for p in held_files:
            check(any(p == x or p.startswith(x.rstrip("/") + "/") for x in paths), f"{p} left out of the export")
    else:   # a release tree (the branch model): no held list and no held record in it; the output lock checks
        print("note a tree without the lab's lists (a release tree): the held records' check is the lab's")
    print("all as expected" if not FAILED else f"{len(FAILED)} failed")
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
