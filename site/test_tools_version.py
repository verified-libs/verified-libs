#!/usr/bin/env python3
"""The tools version of a row (site/tools_version.py) on small trees made here: a library's row carries the tag
RELEASE names for its library; a row of no library (a control, a mutant, a hardware unit, a baseline) carries the
newest tools version up to RELEASE's tools tag that has a proof file (the reviewer's ruling, 2026-12-08: a tag made
on its checks alone rebuilt no record). Usage: site/test_tools_version.py   exit 1 if a case is not as expected"""
import json, os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_version   # noqa: E402

bad = 0


def tree(w, tools, proofs, libs=(("etl", "tools-v1.2"),)):
    t = tempfile.mkdtemp(dir=w)
    lines = [f"tools {tools} 5d852a00251e", "site 6bfc0692f067"] + [f"lib {l} 0123456789ab {tag}" for l, tag in libs]
    open(os.path.join(t, "RELEASE"), "w").write("\n".join(lines) + "\n")
    os.makedirs(os.path.join(t, tools_version.PROOFS))
    for p in proofs:
        open(os.path.join(t, tools_version.PROOFS, p), "w").write("# proof\n")
    os.makedirs(os.path.join(t, "site/data"))
    json.dump({"rb": {"ETL queue": "etl"}}, open(os.path.join(t, "site/data/row-library.json"), "w"))
    return t


def check(label, got, want):
    global bad
    ok = got == want
    print(f"{'ok  ' if ok else 'FAIL'} {label}: {got!r}" + ("" if ok else f", wanted {want!r}"))
    bad += not ok


with tempfile.TemporaryDirectory() as w:
    PROOFS = ["tools-v1.0.tsv", "tools-v1.1.tsv", "tools-v1.2.tsv", "tools-v1.3-host-side.tsv"]
    t = tree(w, "tools-v1.3.1", PROOFS)
    check("a library's row: its RELEASE line", tools_version.cell(t, "rb", "ETL queue"), "tools v1.2")
    check("a control's row, tools-v1.3.1 without a proof: the newest proof, v1.2", tools_version.cell(t, "rb", "control"),
          "tools v1.2")
    check("the host-side file is no proof", tools_version.proven(t, "tools-v1.3.1"), "tools-v1.2")
    t = tree(w, "tools-v1.2", PROOFS)
    check("tools-v1.2 with its proof: v1.2", tools_version.cell(t, "crc", "crc_ref"), "tools v1.2")
    t = tree(w, "tools-v1.1", PROOFS)
    check("a newer proof than RELEASE's tools tag is not taken", tools_version.cell(t, "crc", "crc_ref"), "tools v1.1")
    t = tree(w, "tools-v1.10", PROOFS + ["tools-v1.9.tsv"])
    check("versions compare as numbers (v1.9 before v1.10)", tools_version.proven(t, "tools-v1.10"), "tools-v1.9")
    t = tree(w, "tools-v1.3.1", [])
    check("no proof file: no version ('–')", tools_version.cell(t, "pools", "adapter_ref"), "–")
    t = tree(w, "tools-v1.3.1", PROOFS, libs=())
    check("the column is there when RELEASE has a tools line", tools_version.cell(t, "rb", "x") is not None, True)
    check("tools_of for a row of no library", tools_version.tools_of(tools_version.release(t), {}, "rb", "x"), "tools-v1.2")
    e = tempfile.mkdtemp(dir=w)
    check("no RELEASE: no column", tools_version.cell(e, "rb", "x"), None)
print(f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
