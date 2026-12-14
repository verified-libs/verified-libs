#!/usr/bin/env python3
"""test_member_record.py: member_record.py (the reviewer's ruling of 2026-12-14) on made-up campaigns: a configuration's
copy holds its own results, the control's and its own image entries and pins, and nothing of another member; the
copy is a filter (the bundle's checksum, the control's result and the run-level fields as the campaign has them);
a configuration whose result no record holds, or a record without a control, stops with nothing written; a
two-interrupt record's coverage file and text keep the configuration's and the control's tables (their "slot": the
position in the mode's firmware table as the record's flags built it). Usage: python3 -I test_member_record.py"""
import hashlib, json, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
Q = {"quote": "made up", "where": "README:1"}
fails = 0


def check(name, cond):
    global fails
    print(("ok   " if cond else "FAIL ") + name)
    fails += not cond


def use(t, i, config, modes):
    d = os.path.join(t, "libs", "x", "rb", "x", "configs", i); os.makedirs(d, exist_ok=True)
    json.dump({"config": config, "interrupts": Q, "concurrent_contexts": Q, "modes": {m: Q for m in modes},
               "cores": {"1": Q}, "zero_copy": None}, open(os.path.join(d, "use.json"), "w"))


def run(*a):
    r = subprocess.run(["python3", "-I", os.path.join(H, "member_record.py")] + list(a), capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def isr_dirs(errors):
    return {x: {"transferred": 1000, "errors": errors, "first_error_at": 0, "first_error_got": 0, "first_error_want": 0,
                "full_events": 1, "empty_events": 1, "irqs": 10} for x in ("isr_to_main", "main_to_isr")}


def img(g, base):
    return {"sha256": f"elf{g}", "image_sha256": f"img{g}", "base": base, "bytes": 100, "bundle": 0, "dir": None}


with tempfile.TemporaryDirectory() as t:
    tree = os.path.join(t, "tree")
    use(tree, "rig", "rigtorp SPSCQueue (C++)", ["SPSC"])
    use(tree, "poly", "polycratia spscring (C++)", ["SPSC"])
    use(tree, "lwrb", "lwrb (C)", ["SPSC"])
    use(tree, "lwrbl", "lwrb + PRIMASK lock (C)", ["MPSC", "SPMC", "MPMC"])
    # an ISR campaign: rigtorp (14) and polycratia (17) in one bundle with the control (35)
    camp = os.path.join(t, "overnight-20990101T000000Z"); os.makedirs(camp)
    names = {14: "rigtorp SPSCQueue (C++)", 17: "polycratia spscring (C++)", 35: "broken (negative control)"}
    rows = ["run\tstart_utc\tmode\tprescaler\tcache\tcode\ttransfers\tmain_seed\tisr_seed\texit\trecord\tpower_cycled\topt\tlto\tcompiler"]
    for k, mode in enumerate(("single", "block")):
        rec = {"schema": "nrf5340-rb-stress/0.2", "transfers": 1000, "params": {"board_id": 3, "clock_hz": 170000000},
               "libs": [dict(isr_dirs(5 if g == 35 else 0), name=n, **{"n/a": False}) for g, n in names.items()],
               "time": f"2099-01-01T00:0{k}:00Z", "board": "NUCLEO-G474RE", "core": "Cortex-M4F, 170 MHz",
               "mode": mode + ": made up", "smp": False, "code_location": "flash", "fw_sha256": "fw",
               "starved": ["rigtorp SPSCQueue (C++) / isr_to_main"], "did_not_finish": ["rigtorp SPSCQueue (C++)"],
               "not_run": [], "libs_pinned": ["rigtorp-spscqueue aaaa", "polycratia-spscring bbbb", "etl cccc"],
               "per_lib": {"one_library_per_reset": True, "not_run": [0, 1, 2], "bundle_of_libs": True,
                           "bundle_libs": [14, 17, 35], "unfinished": []},
               "images": {"kind": "per_library", "bundles": [{"bundle": 0, "sha256": "bundle0", "boot_sha256": "boot0",
                                                              "flash_bytes": 9000, "libs": [14, 17, 35]}],
                          "libs": {"14": img(14, "0x08001000"), "17": img(17, "0x08002000"), "35": img(35, "0x08003000")}}}
        f = f"stm32g474-rb-stress-{mode}-2099010100000{k}Z.json"
        json.dump(rec, open(os.path.join(camp, f), "w"))
        rows.append(f"{k}\t2099-01-01T00:0{k}:00Z\t{mode}\t0\t1\tflash\t1000\t0x1u\t0x2u\t0\t/somewhere/{f}\tno\t-O2\t0\tgcc")
    open(os.path.join(camp, "runs.tsv"), "w").write("\n".join(rows) + "\n")
    open(os.path.join(camp, "libs.txt"), "w").write("14,17\n")
    open(os.path.join(camp, "options.json"), "w").write("{}\n")
    open(os.path.join(camp, "report.md"), "w").write("rigtorp and polycratia\n")
    out = os.path.join(t, "out-poly")
    rc, msg = run("isr", tree, "poly", camp, out)
    check("ISR: a member's copy is written", rc == 0 and os.path.isdir(out))
    recs = sorted(f for f in os.listdir(out) if f.endswith(".json") and "-stress-" in f)
    r = json.load(open(os.path.join(out, recs[0]))) if recs else {}
    orig = os.path.join(camp, recs[0]) if recs else None
    check("ISR: every record of the campaign that holds its result", len(recs) == 2)
    check("ISR: its result and the control's, no other member's",
          [l["name"] for l in r.get("libs", [])] == ["polycratia spscring (C++)", "broken (negative control)"])
    check("ISR: its own image entries and the control's, the bundle's libs cut, its checksums kept",
          sorted(r["images"]["libs"]) == ["17", "35"] and r["images"]["bundles"][0]["libs"] == [17, 35]
          and r["images"]["bundles"][0]["sha256"] == "bundle0" and r["images"]["libs"]["17"]["image_sha256"] == "img17")
    check("ISR: its own pins only", r.get("libs_pinned") == ["polycratia-spscring bbbb"])
    check("ISR: the per-library lists cut, another member's starved and unfinished parts gone",
          r["per_lib"]["bundle_libs"] == [17, 35] and r["per_lib"]["not_run"] == [] and r["starved"] == []
          and r["did_not_finish"] == [])
    o = json.load(open(orig))
    check("ISR: the run-level fields as the campaign has them",
          all(r[k] == o[k] for k in ("mode", "time", "smp", "params", "fw_sha256", "code_location", "board")))
    check("ISR: member_copy names the original and its sha256",
          r.get("member_copy", {}).get("of") == recs[0]
          and r["member_copy"]["of_sha256"] == hashlib.sha256(open(orig, "rb").read()).hexdigest()
          and r["member_copy"]["kept"] == [17, 35])
    rt = open(os.path.join(out, "runs.tsv")).read()
    check("ISR: runs.tsv with the record column as the file's name", "/somewhere/" not in rt and recs[0] in rt)
    check("ISR: libs.txt its own slot", open(os.path.join(out, "libs.txt")).read().strip() == "17")
    rep = open(os.path.join(out, "report.md")).read()
    check("ISR: report.md made again from the copy, no other member in it", "polycratia" in rep and "rigtorp" not in rep)
    allout = "".join(open(os.path.join(out, f)).read() for f in os.listdir(out))
    check("ISR: no file of the copy names the other member", "rigtorp" not in allout)
    os.makedirs(os.path.join(t, "again"))
    rc2, _ = run("isr", tree, "poly", camp, os.path.join(t, "again", "out-poly"))   # the same name: report.md's title is it
    same = rc2 == 0 and all(open(os.path.join(out, f), "rb").read() == open(os.path.join(t, "again", "out-poly", f), "rb").read()
                            for f in os.listdir(out))
    check("ISR: the same campaign and configuration give the same copy", same)
    rc, msg = run("isr", tree, "lwrb", camp, os.path.join(t, "out-lwrb"))
    check("ISR: a configuration whose result no record holds stops, nothing written",
          rc == 2 and not os.path.exists(os.path.join(t, "out-lwrb")))
    bad = os.path.join(t, "overnight-20990101T000001Z"); os.makedirs(bad)
    for f in recs:
        x = json.load(open(os.path.join(camp, f))); x["libs"] = x["libs"][:2]; json.dump(x, open(os.path.join(bad, f), "w"))
    open(os.path.join(bad, "runs.tsv"), "w").write(open(os.path.join(camp, "runs.tsv")).read())
    rc, msg = run("isr", tree, "poly", bad, os.path.join(t, "out-bad"))
    check("ISR: a record without the control's result stops, nothing written",
          rc == 2 and not os.path.exists(os.path.join(t, "out-bad")))
    rc, msg = run("isr", tree, "poly", camp, out)
    check("ISR: an existing copy is never written over", rc == 2)

    # a two-interrupt campaign (MPMC, OWN=1): lwrb + PRIMASK lock (slot 9) and DNedic (4) in one bundle with the
    # control (7); a run of lwrb, a run of DNedic. Firmware table of MPMC with OWN only: [1, 4, 5] then OWN [9, 10]
    # then the control: positions 0-2, 3-4, 5 (use_modes.mp_tables)
    mp = os.path.join(t, "mp-campaign-20990101T000000Z"); os.makedirs(mp)
    def mpe(n, err):
        return {"name": n, "transferred": 1000, "errors": err, "first_error_at": 0, "first_error_got": 0,
                "first_error_want": 0, "full_or_empty_a": 1, "full_or_empty_b": 1, "irqs_a": 5, "irqs_b": 5, "moved_a": 500,
                "moved_b": 500, "mismatch": 0, "n/a": False, "absent": False, "starved": False}
    ctl = "control: an SPSC queue with two producers and two consumers"
    CE = {"interrupts": 100, "in_library": 30, "executed": 8, "hit": 8, "hit10": 8, "unseen": 0, "masked": 1, "median": 10.0,
          "min": 2, "functions": [{"function": "f", "interrupts": 30}]}
    rows = ["run\tstart_utc\tmode\tprescaler\tcode\ttransfers\tmain_seed\tseed_a\tseed_b\texit\trecord\tpower_cycled\taim"]
    cov = []
    for k, (n, slot, pos) in enumerate((("lwrb + PRIMASK lock (C)", 9, 3), ("DNedic lockfree mpmc::Queue", 4, 1))):
        rec = {"schema": "rb-mp-stress/1", "transfers": 1000, "params": {"board": "NUCLEO-G474RE", "clock_hz": 170000000},
               "libs": [mpe(n, 0), mpe(ctl, 3)], "time": f"2099-01-01T00:0{k}:00Z", "board": "NUCLEO-G474RE",
               "core": "Cortex-M4F", "mode": "MPMC: made up", "smp": False, "code_location": "flash", "fw_sha256": "fw",
               "libs_pinned": ["lwrb dddd" if slot == 9 else "lockfree-dnedic eeee"],
               "per_lib": {"one_library_per_reset": True, "images": "per_lib", "libs_run": [7, slot], "own": True,
                           "mpmc": True, "bundle_libs": [4, 7, 9], "unfinished": []},
               "images": {"bundles": [{"bundle": 0, "sha256": "mpbundle", "boot_sha256": "b", "flash_bytes": 9000,
                                       "libs": [68, 71, 73]}],
                          "libs": {"68": img(68, "0x08001000"), "71": img(71, "0x08002000"), "73": img(73, "0x08003000")}}}
        f = f"stm32g474-rb-mp-stress-mpmc-perlib-cov-aim1w160-2099010100000{k}Z.json"
        json.dump(rec, open(os.path.join(mp, f), "w"))
        json.dump({"record": f, "cov": {"aim": 1}, "libs": [dict(CE, slot=pos, library="slot %d" % pos), dict(CE, slot=5, library="slot 5")]},
                  open(os.path.join(mp, f[:-5] + ".cov.json"), "w"))
        cov.append(f"## {f}\nmode MPMC\n\n### slot {pos}\nits table\n\n### slot 5\nthe control's table\n")
        rows.append(f"{k}\t2099-01-01T00:0{k}:00Z\tmpmc\t1\tflash\t1000\t0x1u\t0x2u\t0x3u\t0\t{f}\tno\t1")
    open(os.path.join(mp, "runs.tsv"), "w").write("\n".join(rows) + "\n")
    open(os.path.join(mp, "coverage.txt"), "w").write("\n".join(cov))
    out = os.path.join(t, "out-lwrbl")
    rc, msg = run("mp", tree, "lwrbl", mp, out)
    if rc:
        print(msg[-600:])
    check("two-interrupt: a member's copy is written (its own run only)", rc == 0 and
          sorted(f for f in os.listdir(out) if f.endswith(".json") and not f.endswith(".cov.json")) ==
          ["stm32g474-rb-mp-stress-mpmc-perlib-cov-aim1w160-20990101000000Z.json"] if rc == 0 else False)
    if rc == 0:
        f = "stm32g474-rb-mp-stress-mpmc-perlib-cov-aim1w160-20990101000000Z"
        r = json.load(open(os.path.join(out, f + ".json")))
        check("two-interrupt: its image entry and the control's (selection indices 73, 71), the bundle's libs cut",
              sorted(r["images"]["libs"]) == ["71", "73"] and r["images"]["bundles"][0]["libs"] == [71, 73]
              and r["per_lib"]["bundle_libs"] == [7, 9])
        c = json.load(open(os.path.join(out, f + ".cov.json")))
        check("two-interrupt: the coverage file keeps its position (3) and the control's (5)",
              [x["slot"] for x in c["libs"]] == [3, 5])
        ct = open(os.path.join(out, "coverage.txt")).read()
        check("two-interrupt: the coverage text keeps its record's section only, with its and the control's tables",
              f in ct and "20990101000001Z" not in ct and "### slot 3" in ct and "### slot 5" in ct)
        check("two-interrupt: runs.tsv without the other configuration's run",
              "20990101000001Z" not in open(os.path.join(out, "runs.tsv")).read())
    broken = os.path.join(t, "mp-campaign-20990101T000001Z"); os.makedirs(broken)
    for f in os.listdir(mp):
        open(os.path.join(broken, f), "w").write(open(os.path.join(mp, f)).read())
    for f in os.listdir(broken):
        if f.endswith(".cov.json"):
            c = json.load(open(os.path.join(broken, f))); [x.pop("in_library") for x in c["libs"]]
            json.dump(c, open(os.path.join(broken, f), "w"))
    rc, msg = run("mp", tree, "lwrbl", broken, os.path.join(t, "out-broken"))
    check("a failure while writing (the report cannot be made) leaves nothing, no partial directory either",
          rc != 0 and not os.path.exists(os.path.join(t, "out-broken")) and not os.path.exists(os.path.join(t, ".member_record.out-broken")))
print(f"test_member_record: {fails} cases not as expected")
sys.exit(1 if fails else 0)
