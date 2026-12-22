#!/usr/bin/env python3
"""test_main_aead.py [ADAPTER...]: the boards' AEAD program (main_aead.c) run on the host, inside the toolchain image: built
for x86_64 with the address and undefined-behaviour sanitizers and a stand-in for the board support (a counter that
counts calls), linked with the control adapter (../aead_control.c), and with each configuration named that has a host
build; its result block read by run-crypto.py's own reader and compared as a board's run is. So the program, the
generator's expected answers and the reader agree before any image is written. The control with a fault must be seen.
Nothing here is a measurement. After make gen (and, for a configuration, make test). Exit 1 when one is not as expected."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)


sys.path.insert(0, HERE)
import hostbuild  # noqa: E402  (its flags)


def load(name, f):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, f))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


STUB = {"board.h": """#pragma once
#include <stdint.h>
#include "bench.h"
#define BOARD_ID 1
#define BOARD_READ_OVERHEAD 0
static uint32_t ticks;
static inline void board_init(void) { }
static inline uint32_t board_clock_hz(void) { return 1; }
static inline int board_counter_running(void) { return 1; }
static inline void board_cache(int on) { (void)on; }
static inline uint32_t time_call(rb_op op, uintptr_t a, uintptr_t b, uint32_t *ret) { *ret = op(a, b); return ++ticks; }
#include <stdio.h>
#define board_idle() fwrite((const void *)&results, 1, sizeof results, stdout)
""", "board_uart.h": "", "select.h": "#define VL_SELECT_DEFINE static const uint32_t SEL[4] = { 0, 0, 0, 7 }; static uint32_t VTOR = 0x1000;\n",
        "block.h": "#include \"kat_aead_host.h\"\n"}


def program(work, objs, defs, adapter):
    d = os.path.join(work, "stub")
    os.makedirs(d, exist_ok=True)
    for f, t in STUB.items():
        open(os.path.join(d, f), "w").write(t)
    src = open(os.path.join(HERE, "main_aead.c")).read()
    vtor = "*(volatile uint32_t *)0xE000ED08u"
    if src.count(vtor) != 1:
        sys.exit("main_aead.c: no VTOR line")
    open(os.path.join(work, "main_host.c"), "w").write('#include "block.h"\n' + src.replace(vtor, "VTOR").replace('"../', '"'))
    exe = os.path.join(work, "prog")
    r = subprocess.run(["gcc", "-std=gnu11", "-w"] + hostbuild.VARIANTS["x86_64-sanitizers"] + ["-I", d, "-I", HERE,
                        "-I", KIND, "-I", f"{KIND}/build/gen", f"-DBENCH_ADAPTER={adapter}", "-DAEAD_BLOCK_ADDR=((uintptr_t)AEAD_BLOCK)"] + defs
                       + [os.path.join(work, "main_host.c")] + objs + ["-o", exe, "-l:libcrypto.so.3", "-lm", "-lpthread", "-ldl"], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{adapter}: main_aead.c does not build on the host:\n{r.stderr[:3000]}")
    r = subprocess.run([exe], capture_output=True, env=dict(os.environ, ASAN_OPTIONS="detect_leaks=0"))
    return r


def main():
    rc, exp = load("run_crypto", "run-crypto.py"), json.load(open(f"{KIND}/build/gen/kat_aead_expected.json"))
    bad = 0

    def check(what, r, want):
        nonlocal bad
        if r.returncode or len(r.stdout) != 4 * rc.AEAD_NWORDS:
            why, head = f"exit {r.returncode}, {len(r.stdout)} bytes: {r.stderr.decode()[-300:]}", None
        else:
            words = [int.from_bytes(r.stdout[i:i + 4], "little") for i in range(0, len(r.stdout), 4)]
            head, ops, base = rc.decode_aead(words)
            why = rc.differs_aead(head, ops, exp)
        good = want(why)
        bad += not good
        n = sum(k["cases"] for k in head["kat"]) if head else 0
        print(f"{'ok ' if good else 'BAD'} {what}: " + (why or f"{n} known answers and {sum(1 for o in ops if o)} timed operations as expected"))
        return head

    with tempfile.TemporaryDirectory() as work:
        common = [f"{KIND}/{s}" for s in ("kat_aead.c", "ref_sha256.c")]
        for fault, what, want in ((0, "the control", lambda w: w == ""), (1, "the control, one bit of every tag", lambda w: "KNOWN ANSWERS DIFFER" in w),
                                  (2, "the control, every tag accepted", lambda w: "nothing timed" in w),
                                  (11, "the control, an input at an address 3 past a word", lambda w: "KNOWN ANSWERS DIFFER" in w)):
            check(what, program(work, [f"{KIND}/aead_control.c"] + common, [f"-DFAULT={fault}"], "adapter_control"), want)
        for a in sys.argv[1:]:
            o = f"{KIND}/build/host/x86_64-sanitizers/{a}"
            objs = [f"{o}/{f}" for f in sorted(os.listdir(o)) if f.endswith(".o") and f not in ("test_aead.o", "kat_aead.o", "ref_sha256.o")]
            rust = f"{KIND}/build/host/rust/{a}/release"
            if os.path.isdir(rust):
                objs += [os.path.join(rust, f) for f in os.listdir(rust) if f.endswith(".a")]
            check(a, program(work, objs + common, [], a), lambda w: w == "")
    print(f"test_main_aead: {bad} not as expected")
    return bad != 0


if __name__ == "__main__":
    sys.exit(main())
