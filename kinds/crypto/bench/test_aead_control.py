#!/usr/bin/env python3
"""test_aead_control.py: the AEAD host test (../test_aead.c) shown able to fail, inside the toolchain image, without any
library under test: the control adapter (../aead_control.c, OpenSSL behind the kind's interface) must pass every set, and
the same adapter with one fault put in must fail, in exactly the sets named here. Fault 15 is a read, which only the address
sanitizer sees; fault 14 is seen over all sets. x86_64, with and without the sanitizers (the image has no 32-bit libcrypto).
Prints one line per fault; exit 1 when one is not as expected. Run with python3 -I after make gen."""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
ALL = {"Wycheproof, valid", "Wycheproof, changed tags", "RFC 8439 examples", "generated lengths", "in place", "streamed", "refusals",
       "input shorter than the tag", "edge cases", "block counter", "board sets"}
# fault: (what it does, the sets that must fail; no other set may)
FAULTS = {
    0: ("none", set()),
    1: ("one bit of every sealed tag", {"Wycheproof, valid", "RFC 8439 examples", "generated lengths", "in place", "edge cases", "board sets"}),
    2: ("every tag accepted", {"Wycheproof, changed tags", "refusals", "edge cases", "board sets"}),
    3: ("byte 11 of the tag not compared", {"refusals", "board sets"}),
    4: ("the plaintext left behind a refused tag, zeroed as documented", {"Wycheproof, changed tags", "refusals", "edge cases"}),
    5: ("a full block of padding at multiples of 16", {"Wycheproof, valid", "generated lengths", "in place", "refusals", "edge cases", "board sets"}),
    6: ("additional data without a message", {"Wycheproof, valid", "generated lengths", "in place", "edge cases", "board sets"}),
    7: ("the second message on one key setup", {"Wycheproof, valid", "RFC 8439 examples", "edge cases", "board sets"}),
    8: ("one byte written past the output", {"Wycheproof, valid", "RFC 8439 examples", "generated lengths", "in place", "edge cases", "board sets"}),
    9: ("in place, a message longer than 64 bytes", {"Wycheproof, valid", "RFC 8439 examples", "in place", "board sets"}),
    10: ("streamed, a piece across a 64-byte block", {"streamed", "board sets"}),
    11: ("an input at an address 3 past a word", {"Wycheproof, valid", "edge cases", "board sets"}),
    12: ("the block counter wraps where a refusal is documented", {"block counter"}),
    13: ("a message shorter than a block accepted with any tag", {"Wycheproof, changed tags", "refusals", "edge cases"}),
    14: ("two outputs after a refused tag, none documented", set()),
    15: ("an input shorter than the tag read past its end", set()),
}


def build(work, fault, san):
    exe = os.path.join(work, f"t{fault}{'s' if san else ''}")
    f = ["-O1", "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all"] if san else ["-O2", "-g"]
    r = subprocess.run(["gcc", "-std=c11", "-Wall", "-Wextra", "-Werror"] + f + ["-I", KIND, "-I", f"{KIND}/build/gen", f"-DFAULT={fault}",
                        "-DVL_TEST_ADAPTER=adapter_control"] + [f"{KIND}/{s}" for s in ("aead_control.c", "test_aead.c", "kat_aead.c", "ref_sha256.c")]
                       + ["-o", exe, "-l:libcrypto.so.3"], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"fault {fault}: the test does not build:\n{r.stderr[:3000]}")
    return exe


def run(exe):
    r = subprocess.run([exe], capture_output=True, text=True, timeout=600, env=dict(os.environ, ASAN_OPTIONS="detect_leaks=0"))
    sets = {f[2]: (int(f[3]), int(f[4])) for f in (ln.split("\t") for ln in r.stdout.splitlines()) if f[0] == "KAT"}
    san = re.search(r"AddressSanitizer: (\S+)|runtime error: (.*)", r.stderr)
    return r, sets, {n for n, (v, p) in sets.items() if p != v}, (san.group(1) or san.group(2)) if san else None


def main():
    bad = 0
    with tempfile.TemporaryDirectory() as work:
        for k, (what, want) in FAULTS.items():
            for san in (False, True):
                r, sets, failed, rep = run(build(work, k, san))
                if k == 0:
                    good = r.returncode == 0 and set(sets) == ALL and not failed and rep is None and "REFUSED\tcontrol (OpenSSL)\t zeroed" in r.stdout
                elif k == 15:            # only the sanitizer sees a read
                    good = (rep == "heap-buffer-overflow" and r.returncode != 0) if san else True
                elif k == 8 and san:     # stopped at the first one
                    good = r.returncode != 0
                elif k == 14:
                    good = r.returncode == 1 and not failed and "FAIL control (OpenSSL): the output after a refused tag" in r.stdout
                else:
                    good = r.returncode == 1 and rep is None and failed == want
                bad += not good
                print(f"{'ok ' if good else 'BAD'} fault {k:2}{' sanitizers' if san else ''}: {what}: exit {r.returncode}, "
                      + (f"{sum(v for v, _ in sets.values())} vectors pass" if k == 0 and good else "fails in " + (", ".join(sorted(failed)) or "no set"))
                      + (f"; {rep}" if rep else ""))
                if not good:
                    print("    wanted: " + (", ".join(sorted(want)) or "-") + "\n    " + "\n    ".join((r.stdout + r.stderr).splitlines()[-14:]))
    print(f"test_aead_control: {bad} cases not as expected")
    return bad != 0


if __name__ == "__main__":
    sys.exit(main())
