#!/usr/bin/env python3
"""test_cryptoslots.py: the crypto kind's slot program (kinds/crypto/bench/cryptoslots.py assign) on made-up configurations and sizes of
six boards, without a build: a configuration on every board and one on four boards get their eight slots each; a configuration that is
not measured (build.txt measured=no), on every board or on some, needs no size and gets no slot, and moves no line of the others; a
measured configuration of some boards without its sizes still stops the program, and nothing is written.
Usage: python3 -I test_cryptoslots.py   exit 0: as expected"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
BOARDS = ["nrf5340", "rp2350", "samd20", "stm32g0b1", "stm32g474", "stm32h723"]
FOUR = ["nrf5340", "rp2350", "stm32g474", "stm32h723"]
ALL, SOME = "adapter_made_up_all", "adapter_made_up_some"
fails = 0


def check(cond, what):
    global fails
    print(("ok   " if cond else "FAIL ") + what)
    fails += not cond


def line(a, boards, *more):
    return "\t".join([a, "lang=c", "prim=aes-ccm", f"boards={boards}", *more]) + "\n"


with tempfile.TemporaryDirectory() as t:
    K = os.path.join(t, "kinds", "crypto")
    os.makedirs(os.path.join(K, "bench"))
    os.makedirs(os.path.join(t, "firmware", "nrf5340-rb-bench"))
    shutil.copy(os.path.join(ROOT, "kinds/crypto/bench/cryptoslots.py"), os.path.join(K, "bench"))
    shutil.copy(os.path.join(ROOT, "firmware/nrf5340-rb-bench/oneslots.py"), os.path.join(t, "firmware/nrf5340-rb-bench"))
    table = os.path.join(K, "slots.txt")

    def assign(build, sized):
        """the program over these build lines; sized: {adapter: its boards with a size}"""
        open(os.path.join(K, "build.txt"), "w").write(build)
        open(os.path.join(K, "configs.txt"), "w").write(f"{ALL} c Made up (C)\n{SOME} c Made up, some boards (C)\n")
        fs = []
        for b in BOARDS:
            fs.append(os.path.join(t, b + ".json"))
            json.dump({"board": b, "flash_bytes": 262144, "place": 28, "far_bytes": 6144, "fixed_bytes": 9000,
                       "bytes": {a: 20000 for a, on in sized.items() if b in on}}, open(fs[-1], "w"))
        r = subprocess.run([sys.executable, "-I", os.path.join(K, "bench/cryptoslots.py"), "assign", *fs], capture_output=True, text=True)
        return r, [ln.split()[0] for ln in open(table) if ln.startswith("adapter")] if os.path.exists(table) else []

    two, sizes = line(ALL, "all") + line(SOME, " ".join(FOUR)), {ALL: BOARDS, SOME: FOUR}
    r, got = assign(two, {ALL: BOARDS})
    check(r.returncode != 0 and "sizes of 0 of its 4 boards" in r.stderr and not got, "a measured configuration of four boards without sizes: stopped, nothing written")
    r, got = assign(two, sizes)
    check(r.returncode == 0 and got.count(ALL) == 8 and got.count(SOME) == 8, f"one on every board, one on four: eight slots each ({r.stderr.strip()[-200:]})")
    before = open(table).read() if os.path.exists(table) else ""
    r, got = assign(two + line(ALL + "_small", "all", "measured=no") + line(ALL + "_asm", " ".join(FOUR), "measured=no"), sizes)
    check(r.returncode == 0 and "0 new slots" in r.stdout and open(table).read() == before,
          f"two that are not measured, on every board and on four: no size asked for, no slot, no line moved ({r.stderr.strip()[-200:]})")
print(f"test_cryptoslots: {fails} cases not as expected")
sys.exit(1 if fails else 0)
