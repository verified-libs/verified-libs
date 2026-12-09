#!/usr/bin/env python3
"""The tools version of a row (site/tools_version.py) on small trees made here: a library's row carries the tag
RELEASE names for its library; a row of no library (a control, a mutant, a hardware unit, a baseline) carries the
newest tools version up to RELEASE's tools tag whose proof file lists its records with MATCH (the reviewer's rulings,
2026-12-08: a tag made on its checks alone rebuilt no record; 2026-12-09: a proof file that does not list a record
says nothing about it). Usage: site/test_tools_version.py   exit 1 if a case is not as expected"""
import json, os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_version   # noqa: E402

bad = 0


EVERY = ["records/crc/rp2350/crc_ref.json", "records/crc/rp2350/adapter_hw_crc32.json",
         "records/crc/stm32g474/adapter_hw_crc32.json", "records/pools/nrf5340/adapter_ref_primask.json",
         "records/bench-v2/nrf5340/adapter_lwrb.json"]


def tree(w, tools, proofs, libs=(("etl", "tools-v1.2"),), records=EVERY):
    """PROOFS: a file name, or (file name, {record: result}); a bare name lists every record with MATCH."""
    t = tempfile.mkdtemp(dir=w)
    lines = [f"tools {tools} 5d852a00251e", "site 6bfc0692f067"] + [f"lib {l} 0123456789ab {tag}" for l, tag in libs]
    open(os.path.join(t, "RELEASE"), "w").write("\n".join(lines) + "\n")
    os.makedirs(os.path.join(t, tools_version.PROOFS))
    for r in records:
        os.makedirs(os.path.dirname(os.path.join(t, r)), exist_ok=True)
        open(os.path.join(t, r), "w").write("{}\n")
    for p in proofs:
        n, rows = (p, {r: "MATCH" for r in records}) if isinstance(p, str) else p
        open(os.path.join(t, tools_version.PROOFS, n), "w").write(
            "# proof\n# record\tresult\tthe verify line\n" + "".join(f"{r}\t{v}\tline\n" for r, v in rows.items()))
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
    # a proof file that lists only some records (tools-v1.4: the stress records alone; the reviewer, 2026-12-09)
    v14 = ("tools-v1.4.tsv", {"records/stress/2026-12-02/x.json": "MATCH"})
    t = tree(w, "tools-v1.4", PROOFS + [v14], records=EVERY + ["records/stress/2026-12-02/x.json"])
    check("a partial proof: a CRC unit's row keeps the proof that listed its records", tools_version.cell(t, "crc", "adapter_hw_crc32"), "tools v1.2")
    check("a partial proof: the pools reference keeps v1.2", tools_version.cell(t, "pools", "adapter_ref_primask"), "tools v1.2")
    check("a partial proof: a baseline with no record of its own keeps v1.2", tools_version.cell(t, "pools", "adapter_ref"), "tools v1.2")
    check("a partial proof: a ring-buffer row (named by its text) keeps v1.2", tools_version.cell(t, "rb", "control"), "tools v1.2")
    check("a library's row is not touched by the proofs", tools_version.cell(t, "rb", "ETL queue"), "tools v1.2")
    v14b = ("tools-v1.4.tsv", {"records/crc/rp2350/adapter_hw_crc32.json": "MATCH", "records/crc/stm32g474/adapter_hw_crc32.json": "MATCH"})
    t = tree(w, "tools-v1.4", PROOFS + [v14b])
    check("every record of the row in the newer proof with MATCH: the newer version", tools_version.cell(t, "crc", "adapter_hw_crc32"), "tools v1.4")
    check("the same proof, another row it does not list: the older version", tools_version.cell(t, "crc", "crc_ref"), "tools v1.2")
    check("the same proof: a baseline of the kind with no record of its own takes it", tools_version.cell(t, "crc", "crc_none"), "tools v1.4")
    v14c = ("tools-v1.4.tsv", {"records/crc/rp2350/adapter_hw_crc32.json": "MATCH"})
    t = tree(w, "tools-v1.4", PROOFS + [v14c])
    check("one of the row's two records in the newer proof: the older version", tools_version.cell(t, "crc", "adapter_hw_crc32"), "tools v1.2")
    v14d = ("tools-v1.4.tsv", {"records/crc/rp2350/adapter_hw_crc32.json": "MATCH", "records/crc/stm32g474/adapter_hw_crc32.json": "DIFFERS"})
    t = tree(w, "tools-v1.4", PROOFS + [v14d])
    check("a record of the row DIFFERS in the newer proof: the older version", tools_version.cell(t, "crc", "adapter_hw_crc32"), "tools v1.2")
    t = tree(w, "tools-v1.4", PROOFS + [v14], records=EVERY + ["records/protobuf/host/pb_ref.json", "records/protobuf/rp2350/pb_x.json"])
    check("a host record (no image) is not the row's record: the series' proof", tools_version.cell(t, "protobuf", "pb_ref"), "tools v1.2")
    t = tree(w, "tools-v1.4", [v14])
    check("no proof file lists the row's records: no version ('–')", tools_version.cell(t, "crc", "adapter_hw_crc32"), "–")
    e = tempfile.mkdtemp(dir=w)
    check("no RELEASE: no column", tools_version.cell(e, "rb", "x"), None)
print(f"{bad} case(s) not as expected")
sys.exit(1 if bad else 0)
