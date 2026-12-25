#!/usr/bin/env python3
"""test_flashlog.py: flashlog.py (the flash wear store, step 1) without a board: a made-up ELF and Intel HEX file, a
stand-in for probe-rs read, and probe-rs log files in its own JSON-lines form (--log-file; the messages as the probe-rs
0.32 binary holds them: "Erasing sector at address", a flash algorithm's "Erase sector addr:", "Erasing entire chip",
"Flashing page at address", "Skipping programming, dry run!"). Checks: (1) the load ranges of an ELF and a HEX file;
(2) the units they cover per chip (the G474's 2 KB pages, the H723's 128 KB sectors); (3) differed per unit from a read
(yes, no; unknown when the read fails); (4) the rows from a log with erase lines (source "probe-rs log", erased only
where named, a probe-rs sector larger than the table's unit); (5) a log with no erase and no programming (a check that
wrote nothing, the dry run's own message) adds no row; (6) a chip erase: every unit of the chip;
(7) the SAM D20 (no log): rows only when its tool says it wrote; (8) a store that cannot be written warns and never
raises; (9) the tools tag from a RELEASE file. Every row goes to a temporary VL_WEAR_DIR.
Usage: python3 -I test_flashlog.py   exit 0: as expected"""
import importlib.util
import io
import json
import os
import struct
import sys
import tempfile
from contextlib import redirect_stderr

H = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("flashlog", os.path.join(H, "flashlog.py"))
fl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fl)
fails = 0


def check(cond, what):
    global fails
    print(("ok   " if cond else "FAIL ") + what)
    fails += not cond


def elf(path, segs):
    """a minimal ELF32 with one PT_LOAD per (address, bytes)"""
    phoff, n = 52, len(segs)
    data_off = phoff + 32 * n
    hdr = b"\x7fELF" + bytes([1, 1, 1]) + bytes(9)
    hdr += struct.pack("<HHIIIIIHHHHHH", 2, 40, 1, 0, phoff, 0, 0, 52, 32, n, 40, 0, 0)
    ph, body, off = b"", b"", data_off
    for a, b in segs:
        ph += struct.pack("<IIIIIIII", 1, off, a, a, len(b), len(b), 5, 4)
        body += b
        off += len(b)
    open(path, "wb").write(hdr + ph + body)


def ihex(path, segs):
    out = []
    for a, b in segs:
        out.append(":02000004%04X%02X" % (a >> 16, -(6 + (a >> 24) + (a >> 16 & 255)) & 255))
        for k in range(0, len(b), 16):
            rec = bytes([len(b[k:k + 16]), (a + k) >> 8 & 255, (a + k) & 255, 0]) + b[k:k + 16]
            out.append(":" + (rec + bytes([-sum(rec) & 255])).hex().upper())
    out.append(":00000001FF")
    open(path, "w").write("\n".join(out) + "\n")


def jlog(path, msgs):
    with open(path, "w") as fh:
        for m in msgs:
            fh.write(json.dumps({"timestamp": "2026-12-20T00:00:00Z", "level": "INFO", "fields": {"message": m},
                                 "target": "probe_rs::flashing::flasher"}) + "\n")


def fake_read(flash, fail=False):
    """probe-rs read b32 ADDR N against a dict address -> byte (0xff where unset)"""
    def probe(args, limit=60):
        if fail:
            return 1, "Error: no probe"
        i = args.index("b32")
        a, n = int(args[i + 1], 16), int(args[i + 2])
        lines = []
        for k in range(0, n, 4):
            ws = [struct.unpack("<I", bytes(flash.get(a + 4 * (k + j) + q, 0xFF) for q in range(4)))[0]
                  for j in range(min(4, n - k))]
            lines.append(f"{a + 4 * k:08x}: " + " ".join(f"{w:08x}" for w in ws))
        return 0, "\n".join(lines) + "\n"
    return probe


def rows(d, board):
    p = os.path.join(d, f"{board}.tsv")
    return [l.rstrip("\n").split("\t") for l in open(p)] if os.path.exists(p) else []


with tempfile.TemporaryDirectory() as t:
    os.environ["VL_WEAR_DIR"] = os.path.join(t, "wear")
    PR = ["--chip", "STM32G474RE", "--probe", "0483:374e:SERIAL1"]
    seg_a = (0x08000000, bytes(range(256)) * 12)          # 3072 bytes: units 0x08000000, 0x08000800
    seg_b = (0x08001000, b"\x11" * 100)                    # unit 0x08001000
    e = os.path.join(t, "bundle7.elf")
    elf(e, [seg_a, seg_b])
    h = os.path.join(t, "part0.hex")
    ihex(h, [seg_a, seg_b])

    # (1) load ranges
    check(fl.segments(e) == sorted([seg_a, seg_b]), "ELF: the PT_LOAD segments")
    hs = fl.segments(h)
    joined = {}
    for a, b in hs:
        for k, x in enumerate(b):
            joined[a + k] = x
    want = {}
    for a, b in (seg_a, seg_b):
        for k, x in enumerate(b):
            want[a + k] = x
    check(joined == want, "Intel HEX: the same bytes at the same addresses")
    # (2) units
    check(fl.covered("stm32g474", fl.segments(e)) == {0x08000000: 2048, 0x08000800: 2048, 0x08001000: 2048},
          "G474: three 2 KB units")
    check(fl.covered("stm32h723", fl.segments(e)) == {0x08000000: 131072}, "H723: one 128 KB sector")
    check(fl.board_of_chip(PR) == "stm32g474" and fl.board_of_chip(["--chip", "RP235x"]) == "rp2350",
          "board from --chip")

    # (3) differed: unit 0 as on the board, unit 1 one byte off, unit 2 erased flash
    flash = dict(want)
    flash[0x08000900] ^= 1
    for k in range(100):
        flash[0x08001000 + k] = 0xFF
    w = fl.Write("stm32g474", PR, e, "bundle 7", fake_read(flash))
    check(w.differed == {0x08000000: "no", 0x08000800: "yes", 0x08001000: "yes"}, "differed: no, yes, yes")
    check(w.args()[:1] == ["--log-file"], "a probe-rs board gets --log-file")
    with redirect_stderr(io.StringIO()):
        w2 = fl.Write("stm32g474", PR, e, "bundle 7", fake_read(flash, fail=True))
    check(set(w2.differed.values()) == {"unknown"}, "a failed read: differed unknown")
    w3 = fl.Write("stm32g474", PR, e, "bundle 7", compare=False)
    check(set(w3.differed.values()) == {"unknown"}, "compare=False: no read, differed unknown")
    for x in (w2, w3):
        os.remove(x.log)

    # (4) a log with erase lines in both forms: units 0 and 1 named, unit 2 not
    jlog(w.log, ["Flashing ranges for algo", "Erasing sector at address 0x08000000", "Erase sector addr: 0x08000800",
                 "Flashing page at address 0x08000000"])
    check(w.done() is True, "a log with erases: a write")
    r = rows(os.environ["VL_WEAR_DIR"], "stm32g474")
    check([(x[5], x[6], x[7], x[8], x[9]) for x in r] ==
          [("0x08000000", "2048", "yes", "no", "probe-rs log"), ("0x08000800", "2048", "yes", "yes", "probe-rs log"),
           ("0x08001000", "2048", "no", "yes", "probe-rs log")], "rows: erased where named, differed as read")
    check(all(x[2] == "stm32g474" and x[3] == "SERIAL1" and x[4] == "bundle 7" for x in r), "rows: board, probe, what")
    check(not os.path.exists(w.log), "the log file is removed")
    # a probe-rs sector of 4 KB over two 2 KB units (addresses 4 KB apart)
    w = fl.Write("stm32g474", PR, e, "bundle 7b", compare=False)
    jlog(w.log, ["Erasing sector at address 0x08000000", "Erasing sector at address 0x08001000"])
    w.done()
    r = [x for x in rows(os.environ["VL_WEAR_DIR"], "stm32g474") if x[4] == "bundle 7b"]
    check([x[7] for x in r] == ["yes", "yes", "yes"], "a 4 KB probe-rs sector marks both 2 KB units erased")

    # (5) nothing written: no row (the dry run's own message; a check that found the image there)
    n0 = len(rows(os.environ["VL_WEAR_DIR"], "stm32g474"))
    for msgs in (["Skipping programming, dry run!"], []):
        w = fl.Write("stm32g474", PR, e, "bundle 8", compare=False)
        jlog(w.log, msgs)
        check(w.done() is False, f"no erase, no programming ({msgs or 'empty log'}): not a write")
    # a real probe-rs 0.32 log of a dry run on the G474 (its flashing lines; 2026-12-20, no write): not a write
    w = fl.Write("stm32g474", PR, e, "bundle 8b", compare=False)
    import shutil
    shutil.copy(os.path.join(H, "testdata", "flashlog-dryrun-stm32g474.jsonl"), w.log)
    check(w.done() is False, "a real dry-run log (fixture): not a write")
    check(len(rows(os.environ["VL_WEAR_DIR"], "stm32g474")) == n0, "a check that wrote nothing adds no row")

    # (6) a chip erase in the log: every unit of the chip
    w = fl.Write("stm32g474", PR, e, "bundle 9", compare=False)
    jlog(w.log, ["Erasing entire chip."])
    w.done()
    r = [x for x in rows(os.environ["VL_WEAR_DIR"], "stm32g474") if x[4] == "bundle 9"]
    check(len(r) == 256 and all(x[7] == "yes" and x[9] == "probe-rs log" for x in r)
          and sum(x[8] == "unknown" for x in r) == 256, "chip erase: every unit of the chip (256 of 2 KB), from the log")

    # (7) the SAM D20: no log; its tool's word decides
    se = os.path.join(t, "samd.elf")
    elf(se, [(0x0, b"\x22" * 600)])
    SPR = ["--chip", "ATSAMD20J18A", "--probe", "03eb:2111:SAMSER"]
    w = fl.Write("samd20", SPR, se, "bundle 3", fake_read({}))
    check(w.args() == [], "SAM D20: no --log-file (OpenOCD)")
    check(w.done(wrote_by_caller=False) is False and rows(os.environ["VL_WEAR_DIR"], "samd20") == [],
          "SAM D20, nothing written: no row")
    w = fl.Write("samd20", SPR, se, "bundle 3", fake_read({}))
    w.done(wrote_by_caller=True)
    r = rows(os.environ["VL_WEAR_DIR"], "samd20")
    check(len(r) == 3 and all(x[6] == "256" and x[7] == "yes" and x[8] == "yes" and x[9] == "load ranges" for x in r),
          "SAM D20, written: three 256 B rows from the load ranges, differed yes")

    # (8) a store that cannot be written: a warning, no exception, the run goes on
    bad = os.path.join(t, "not-a-dir")
    open(bad, "w").write("x")
    os.environ["VL_WEAR_DIR"] = bad
    err = io.StringIO()
    try:
        with redirect_stderr(err):
            w = fl.Write("stm32g474", PR, e, "bundle 10", compare=False)
            jlog(w.log, ["Erasing sector at address 0x08000000"])
            res = w.done()
        check(res is True and "not in the wear store" in err.getvalue(), "an unwritable store: warned, no exception")
    except Exception as x:  # noqa: BLE001
        check(False, f"an unwritable store raised {x!r}")
    os.environ.pop("VL_WEAR_DIR")
    with redirect_stderr(io.StringIO()):
        w = fl.Write("no-such-board", PR, e, "bundle 11")
    check(w.args() == [] and w.done() is None, "an unknown board: no log argument, nothing recorded, no exception")

    # (9) the tools tag from a RELEASE file above the module
    tree = os.path.join(t, "tree", "firmware", "common")
    os.makedirs(tree)
    open(os.path.join(t, "tree", "RELEASE"), "w").write("tools-v9.9.9 0123456789ab\n")
    check(fl.tools_tag(os.path.join(tree, "flashlog.py")) == "tools-v9.9.9", "the tools tag from RELEASE")

# (10) the runners' download() (run-one.py, which every bench runner calls): a stand-in probe-rs on PATH answers read
# with the flash and download by writing its --log-file; the rows land in VL_WEAR_DIR, the output is the stand-in's own
# (no log text in it), and an unwritable store does not stop the download
with tempfile.TemporaryDirectory() as t:
    bindir = os.path.join(t, "bin")
    os.makedirs(bindir)
    fake = os.path.join(bindir, "probe-rs")
    open(fake, "w").write("""#!/usr/bin/env python3
import json, sys
a = sys.argv[1:]
if a[0] == "read":
    i = a.index("b32"); base, n = int(a[i + 1], 16), int(a[i + 2])
    print("\\n".join(f"{base + 4 * k:08x}: ffffffff" for k in range(n))); sys.exit(0)
if a[0] == "download":
    if "--log-file" in a:
        with open(a[a.index("--log-file") + 1], "w") as fh:
            fh.write(json.dumps({"fields": {"message": "Erasing sector at address 0x08000000"}}) + "\\n")
    print("      Finished in 0.10s"); sys.exit(0)
sys.exit(2)
""")
    os.chmod(fake, 0o755)
    os.environ["PATH"] = bindir + os.pathsep + os.environ["PATH"]
    os.environ["VL_WEAR_DIR"] = os.path.join(t, "wear")
    # run-one.py as a joined tree holds it: decode.py beside it (decode.py.tools in the tools' own checkout), flashlog.py
    # in ../common
    import shutil
    rb, cm = os.path.join(t, "fw", "nrf5340-rb-bench"), os.path.join(t, "fw", "common")
    os.makedirs(rb)
    os.makedirs(cm)
    src = os.path.join(H, "..", "nrf5340-rb-bench")
    shutil.copy(os.path.join(src, "run-one.py"), rb)
    if os.path.exists(os.path.join(src, "decode.py")):
        shutil.copy(os.path.join(src, "decode.py"), rb)
    else:   # the keyed lines of the tools' file, their keys taken off as the join does
        import re
        open(os.path.join(rb, "decode.py"), "w").write("".join(
            re.sub(r"^[0-9]{6}(?:-[A-Za-z0-9_.-]+)?\t", "", line) for line in open(os.path.join(src, "decode.py.tools"))))
    shutil.copy(os.path.join(H, "flashlog.py"), cm)
    rs = importlib.util.spec_from_file_location("run_one", os.path.join(rb, "run-one.py"))
    v2 = importlib.util.module_from_spec(rs)
    rs.loader.exec_module(v2)
    e = os.path.join(t, "bundle5.elf")
    elf(e, [(0x08000000, b"\x33" * 3000)])
    out = v2.download("stm32g474", PR, e, "bundle 5", ["--preverify"], "bundle 5: flash write", limit=30)
    check(out.strip().splitlines()[-1].strip() == "Finished in 0.10s", "download(): the tool's own output, its last line")
    r = rows(os.environ["VL_WEAR_DIR"], "stm32g474")
    check([(x[5], x[7], x[8], x[9]) for x in r] == [("0x08000000", "yes", "yes", "probe-rs log"),
                                                     ("0x08000800", "no", "yes", "probe-rs log")],
          "download(): two rows, the first unit erased as logged, both differ from the erased flash")
    os.environ["VL_WEAR_DIR"] = os.path.join(t, "bundle5.elf")   # a file, not a directory
    err = io.StringIO()
    with redirect_stderr(err):
        out = v2.download("stm32g474", PR, e, "bundle 5", ["--preverify"], "bundle 5: flash write", limit=30)
    check("Finished" in out and "not in the wear store" in err.getvalue(), "download(): an unwritable store, the write goes on")
    os.environ.pop("VL_WEAR_DIR")

    # (11) the shell scripts' form, flashlog.py download WHAT ARGS...: probe-rs's output and exit code passed through,
    # the write recorded, also when the download fails after an erase
    import subprocess
    os.environ["VL_WEAR_DIR"] = os.path.join(t, "wear2")
    open(fake, "a").write("")
    fail_fake = os.path.join(t, "bin2")
    os.makedirs(fail_fake)
    open(os.path.join(fail_fake, "probe-rs"), "w").write("""#!/usr/bin/env python3
import json, sys
a = sys.argv[1:]
with open(a[a.index("--log-file") + 1], "w") as fh:
    fh.write(json.dumps({"fields": {"message": "Erasing sector at address 0x08000800"}}) + "\\n")
print("Error: flashing failed"); sys.exit(1)
""")
    os.chmod(os.path.join(fail_fake, "probe-rs"), 0o755)
    cli = [sys.executable, "-I", os.path.join(H, "flashlog.py"), "download", "shell fw.elf"] + PR + ["--preverify", e]
    r = subprocess.run(cli, capture_output=True, text=True)
    check(r.returncode == 0 and r.stdout.strip() == "Finished in 0.10s", "CLI: probe-rs's output and exit code 0")
    check(len(rows(os.environ["VL_WEAR_DIR"], "stm32g474")) == 2, "CLI: the write recorded (board from --chip)")
    env = dict(os.environ, PATH=fail_fake + os.pathsep + os.environ["PATH"])
    r = subprocess.run(cli, capture_output=True, text=True, env=env)
    r2 = rows(os.environ["VL_WEAR_DIR"], "stm32g474")
    check(r.returncode == 1 and "flashing failed" in r.stdout, "CLI: a failed download's exit code 1 and output")
    check(len(r2) == 4 and r2[-1][5] == "0x08000800" and r2[-1][7] == "yes", "CLI: a failed download's erase recorded")
    os.environ.pop("VL_WEAR_DIR")

print(f"test_flashlog: {fails} cases not as expected")
sys.exit(1 if fails else 0)
