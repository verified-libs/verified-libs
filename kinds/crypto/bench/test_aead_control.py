#!/usr/bin/env python3
"""test_aead_control.py: the AEAD host test (../test_aead.c) shown able to fail, inside the toolchain image, without any
library under test: the control adapter (../aead_control.c, OpenSSL behind the kind's interface) must pass every set, and
the same adapter with one fault put in must fail, in exactly the sets named here. Faults 15, 17 and 18 are reads, which only the address
sanitizer sees, and it stops at a write past an output (8) before any set ends; fault 14 is seen over all sets; 16 is
none: a library that documents nothing may leave the plaintext, and the class must be that one alone. x86_64, with and without the sanitizers (the image has no 32-bit libcrypto).
Prints one line per fault; exit 1 when one is not as expected. Run with python3 -I after make gen."""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
ALL = {"Wycheproof, valid", "Wycheproof, changed tags", "RFC 8439 examples", "generated lengths", "in place", "streamed", "an operation given up", "refusals",
       "input shorter than the tag", "pointer offsets and repeated calls", "block counter", "board sets"}
# fault: (what it does, the sets that must fail; no other set may)
sys.path.insert(0, HERE)
import hostbuild  # noqa: E402  (its flags and its reading of the reports)

FAULTS = {
    0: ("none", set()),
    1: ("one bit of every sealed tag", {"Wycheproof, valid", "RFC 8439 examples", "generated lengths", "in place", "an operation given up", "pointer offsets and repeated calls", "board sets"}),
    2: ("every tag accepted", {"Wycheproof, changed tags", "refusals", "pointer offsets and repeated calls", "board sets"}),
    3: ("byte 11 of the tag not compared", {"refusals", "board sets"}),
    4: ("the plaintext left behind a refused tag, zeroed as documented", {"Wycheproof, changed tags", "refusals", "pointer offsets and repeated calls"}),
    5: ("a full block of padding at multiples of 16", {"Wycheproof, valid", "generated lengths", "in place", "an operation given up", "refusals", "pointer offsets and repeated calls", "board sets"}),
    6: ("additional data without a message", {"Wycheproof, valid", "generated lengths", "in place", "an operation given up", "pointer offsets and repeated calls", "board sets"}),
    7: ("the second message on one key setup", {"Wycheproof, valid", "RFC 8439 examples", "pointer offsets and repeated calls", "board sets"}),
    8: ("one byte written past the output", {"Wycheproof, valid", "RFC 8439 examples", "generated lengths", "in place", "an operation given up", "pointer offsets and repeated calls", "board sets"}),
    9: ("in place, a message longer than 64 bytes", {"Wycheproof, valid", "RFC 8439 examples", "in place", "board sets"}),
    10: ("streamed, a piece across a 64-byte block", {"streamed", "board sets"}),
    11: ("an input at an address 3 past a word", {"Wycheproof, valid", "pointer offsets and repeated calls", "board sets"}),
    12: ("the block counter wraps where a refusal is documented", {"block counter"}),
    13: ("a message shorter than a block accepted with any tag", {"Wycheproof, changed tags", "refusals", "pointer offsets and repeated calls"}),
    14: ("two outputs after a refused tag, none documented", set()),
    15: ("an input shorter than the tag read past its end", set()),
    16: ("no fault: the plaintext left behind a refused tag, nothing documented", set()),
    17: ("one byte read past the message", set()),
    18: ("one byte read past the additional data", set()),
    20: ("no fault of the answers: a shift into the sign bit, recorded and not deciding", set()),
    21: ("a shift by the whole width of an int, which decides", set()),
    19: ("shorter tags taken, their last byte not compared", {"shorter tags"}),
    25: ("a streamed operation given up before, and the new start keeps something of it", {"an operation given up"}),
    26: ("the same, seen by the one-call form alone", {"an operation given up"}),
}


# AES-GCM: what differs. A fault of a message, a nonce or a tag shows in NIST's cases and in our wrap cases too
ENC, DEC, WRAP, FAR = "NIST CAVP, encrypt", "NIST CAVP, decrypt", "counter wrap, ours", "long messages"
ALL_GCM = (ALL - {"RFC 8439 examples", "block counter"}) | {ENC, DEC, WRAP, FAR, "shorter tags"}
GCM_FAULTS = FAULTS | {
    1: (FAULTS[1][0], FAULTS[1][1] - {"RFC 8439 examples"} | {ENC, WRAP, FAR, "shorter tags"}),
    2: (FAULTS[2][0], FAULTS[2][1] | {DEC, "shorter tags"}),
    4: (FAULTS[4][0], FAULTS[4][1] | {DEC, "shorter tags"}),
    5: (FAULTS[5][0], FAULTS[5][1] | {ENC, DEC, WRAP, "shorter tags"}),
    6: (FAULTS[6][0], FAULTS[6][1] | {ENC, DEC, "shorter tags"}),
    7: (FAULTS[7][0], FAULTS[7][1] - {"RFC 8439 examples"} | {ENC, WRAP}),
    8: (FAULTS[8][0], FAULTS[8][1] - {"RFC 8439 examples"} | {ENC, WRAP, FAR, "shorter tags"}),
    9: (FAULTS[9][0], FAULTS[9][1] - {"RFC 8439 examples"} | {WRAP, FAR}),
    11: (FAULTS[11][0], FAULTS[11][1] | {ENC, WRAP}),
    13: (FAULTS[13][0], {DEC, "refusals", "shorter tags", "pointer offsets and repeated calls"}),
    12: ("byte 4100 of a message", {WRAP, FAR}),
    22: ("a nonce of another length than 12", {"Wycheproof, valid", ENC, DEC, WRAP, "board sets"}),
    23: ("no fault: 128-bit keys, 12-byte nonces and whole tags only", set()),
    24: ("no fault: 256-bit keys and nonces of 12 and 16 bytes only", set()),
}
# AES-CCM: a shorter tag is another tag, so "nonce and tag lengths" is run in the place of "shorter tags"; the control is written out, so a
# fault of a length field (27 to 30) is one of its own
LENS, LONG, LONG_AAD, TOO_LONG = "nonce and tag lengths", "long messages", "long additional data", "too long for the nonce"
ALL_CCM = (ALL - {"RFC 8439 examples", "block counter"}) | {ENC, DEC, LENS, LONG, LONG_AAD, TOO_LONG}
def ccm(k, *more): return FAULTS[k][0], (FAULTS[k][1] - {"RFC 8439 examples"}) | set(more)
CCM_FAULTS = {k: v for k, v in FAULTS.items() if k not in (12, 19)} | {
    1: ccm(1, ENC, LENS, LONG, LONG_AAD, TOO_LONG),
    2: ccm(2, DEC, LENS),
    3: ccm(3, LENS),
    4: ccm(4, DEC, LENS),
    5: ccm(5, ENC, DEC, LENS, LONG, LONG_AAD, TOO_LONG),
    6: ccm(6, ENC, DEC, LENS),
    7: ccm(7, ENC, LENS, LONG, LONG_AAD),
    8: ccm(8, ENC, LENS, LONG, LONG_AAD, TOO_LONG),
    9: ccm(9, LONG),
    11: ccm(11, ENC),
    13: (FAULTS[13][0], {DEC, LENS, "refusals", "pointer offsets and repeated calls"}),      # Wycheproof's changed tags have 16 bytes of message
    12: ("byte 4100 of a message", {LONG}),
    19: ("shorter tags, their last byte not compared", {LENS}),
    22: ("a nonce of another length than 13", {"Wycheproof, valid", ENC, DEC, LENS, LONG, "board sets"}),
    23: ("no fault: 128-bit keys, 13-byte nonces and whole tags only, an operation to be ended first, nothing said of a message too long", set()),
    24: ("no fault: 256-bit keys, nonces of 12 and 13 bytes, at most 65,519 bytes of message and 65,279 of additional data", set()),
    27: ("the message's length counted in 16 bits", {LONG}),
    28: ("0xFF00 to 0xFFFF bytes of additional data counted in 2 bytes", {LONG_AAD}),
    29: ("a message too long for its nonce taken", {TOO_LONG}),
    30: ("the tag's length not in the first block", {"Wycheproof, valid", ENC, DEC, LENS, "board sets"}),
}
CLEAN = (0, 16, 20, 23, 24)       # nothing may fail
PRIMS = {"ChaCha20-Poly1305": (FAULTS, ALL, [], None), "AES-GCM": (GCM_FAULTS, ALL_GCM, ["-DCONTROL_GCM"], "kat_aead_nist.bin"),
         "AES-CCM": (CCM_FAULTS, ALL_CCM, ["-DCONTROL_CCM"], "kat_aead_nist_ccm.bin")}


def build(work, fault, san, which):
    exe = os.path.join(work, f"t{fault}{'s' if san else ''}")
    f = san if isinstance(san, list) else hostbuild.VARIANTS["x86_64-sanitizers" if san else "x86_64"]
    r = subprocess.run(["gcc", "-std=c11", "-Wall", "-Wextra", "-Werror"] + f + ["-I", KIND, "-I", f"{KIND}/build/gen", f"-DFAULT={fault}",
                        "-DVL_TEST_ADAPTER=adapter_control"] + which + [f"{KIND}/{s}" for s in ("aead_control.c", "test_aead.c", "kat_aead.c", "ref_sha256.c")]
                       + ["-o", exe, "-l:libcrypto.so.3"], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"fault {fault}: the test does not build:\n{r.stderr[:3000]}")
    return exe


def run(exe, nist):
    r = subprocess.run([exe] + nist, capture_output=True, text=True, timeout=600, env=dict(os.environ, ASAN_OPTIONS="detect_leaks=0"))
    sets = {f[2]: (int(f[3]), int(f[4])) for f in (ln.split("\t") for ln in r.stdout.splitlines()) if f[0] == "KAT"}
    san = re.search(r"AddressSanitizer: (\S+)|runtime error: (.*)", r.stderr)
    return r, sets, {n for n, (v, p) in sets.items() if p != v}, (san.group(1) or san.group(2)) if san else None


def main():
    return sum(faults(p) for p in PRIMS) != 0


def faults(prim):
    (table, every, which, nist), bad = PRIMS[prim], 0
    nist = [f"{KIND}/build/gen/{nist}"] if nist else []
    control = "control (OpenSSL's AES)" if prim == "AES-CCM" else "control (OpenSSL)"
    print(prim)
    with tempfile.TemporaryDirectory() as work:
        for k, (what, want) in table.items():
            for san in (False, True):
                r, sets, failed, rep = run(build(work, k, san, which), nist)
                if k in CLEAN:
                    # what such a library does not take; Wycheproof's changed tags have nonces of 12 bytes
                    left = ({WRAP, "shorter tags", "an operation given up", TOO_LONG} | ({"Wycheproof, changed tags"} if prim == "AES-CCM" else set())) & every if k == 23 else set()
                    good = r.returncode == 0 and set(sets) == every - left and not failed and rep is None \
                        and f"REFUSED\t{control}\t {'plaintext' if k == 16 else 'zeroed'}\n" in r.stdout
                elif k in (15, 17, 18):  # only the sanitizer sees a read
                    good = (rep == "heap-buffer-overflow" and r.returncode != 0) if san else not failed
                elif k == 8 and san:
                    good = rep == "heap-buffer-overflow" and r.returncode != 0
                elif k == 21:
                    good = ("shift exponent" in (rep or "") and r.returncode != 0) if san else not failed
                elif k == 14:
                    good = r.returncode == 1 and not failed and f"FAIL {control}: the output after a refused tag" in r.stdout
                else:
                    good = r.returncode == 1 and rep is None and failed == want
                bad += not good
                print(f"{'ok ' if good else 'BAD'} fault {k:2}{' sanitizers' if san else ''}: {what}: exit {r.returncode}, "
                      + (f"{sum(v for v, _ in sets.values())} vectors pass" if k in CLEAN and good else "fails in " + (", ".join(sorted(failed)) or "no set"))
                      + (f"; {rep}" if rep else ""))
                if not good:
                    print("    wanted: " + (", ".join(sorted(want)) or "-") + "\n    " + "\n    ".join((r.stdout + r.stderr).splitlines()[-14:]))
            if k in (0, 20):             # the build that only collects: hostbuild.py's "reports"
                r = subprocess.run([build(work, k, ["-O1", "-g", "-fsanitize=shift-base"], which)] + nist, capture_output=True, text=True)
                got = hostbuild.reports(r.stderr, "shift-base")
                good = r.returncode == 0 and [x["file"] for x in got] == (["aead_control.c"] if k else [])
                bad += not good
                print(f"{'ok ' if good else 'BAD'} fault {k:2} reports: exit {r.returncode}, {len(got)} places {[(x['file'], x['line']) for x in got]}")
    print(f"test_aead_control: {prim}: {bad} cases not as expected")
    return bad


if __name__ == "__main__":
    sys.exit(main())
