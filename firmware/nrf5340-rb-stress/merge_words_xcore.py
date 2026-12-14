#!/usr/bin/env python3
# The two-core copy of merge_words.py (2026-12-03, the reviewer's ruling): merge_words.py as of 3fd09d8 (its bytes on main
# since; blob 54c3b307a60e), with the additions for library 41, pxq's two-core form on the RP2350 (XCORE=1), that
# were in merge_words.py itself at e093749. merge_words.py stays as it is, so no other test's host side changes; only the two-core
# runs (rb-night.sh xsmoke/xnight, overnight_xcore.sh, run_xcore.sh) use this copy. Its difference from merge_words.py
# is kept in xcore-diffs/ and checked by test_xcore.sh, so a change to either shows.
"""One result block from the blocks of a PER_LIB=1 run (run.sh): one library
per reset, the whole block read after each library.

Usage: merge_words.py NLIBS OUT WORDS_0 WORDS_1 ... WORDS_{NLIBS-1}
  A WORDS_l of "-": library l was not run (run.sh LIBS); its rows stay zero.

Library l's rows are taken from WORDS_l only (read right after it ran, so a
library that wrote over memory cannot change the rows of the libraries
before it). Header and run parameters come from the first block given. Interrupt sweep:
capacity and the per-library sweep arrays likewise from WORDS_l; the
coverage bitmap is the union, the PCs outside it the sum. The layout is
main.c's struct results (as decode.py reads it). Each block is read by its own number of libraries (header word 4):
since 2026-12-02 one image's block can be longer (run.sh XCORE=1); the result has NLIBS libraries.
"""
import sys

NDIRS, FIELDS = 2, 8
ROW = NDIRS * FIELDS


def split(b):
    """A block's parts by its own number of libraries (b[4]): the RP2350's image of library 41 (run.sh XCORE=1,
    2026-12-02) holds 42, the other images 40, so the blocks of one run differ in length."""
    n = b[4]
    p = {"n": n, "hdr": b[:6], "rows": [b[6 + l * ROW:6 + (l + 1) * ROW] for l in range(n)]}
    q = 6 + n * ROW
    p["mid"] = b[q:q + 7]
    want = q + 7
    if b[1] & 0x200:   # interrupt sweep: reps, cov_base, cov_words, cov_outside, cap[n], 8 x [n][2], bitmap
        q += 7
        p["sw"] = b[q:q + 4]
        cov_words = b[q + 2]
        cap = q + 4
        p["cap"] = b[cap:cap + n]
        arrays = cap + n
        p["arrays"] = [[b[arrays + k * n * NDIRS + l * NDIRS:arrays + k * n * NDIRS + (l + 1) * NDIRS] for l in range(n)]
                       for k in range(8)]
        cov = arrays + 8 * n * NDIRS
        p["cov"] = b[cov:cov + cov_words]
        want = cov + cov_words
    if b[5] != NDIRS or len(b) != want:
        sys.exit(f"layout mismatch: nlibs {n}, ndirs {b[5]}, {len(b)} words (expected {want})")
    return p


def main():
    nlibs, out, files = int(sys.argv[1]), sys.argv[2], sys.argv[3:]
    if len(files) != nlibs:
        sys.exit(f"{len(files)} blocks for {nlibs} libraries")
    blocks = [None if f == "-" else split([int(x, 16) for x in open(f).read().split()]) for f in files]
    if not any(blocks):
        sys.exit("no library was run")
    for l, b in enumerate(blocks):
        if b and not l < b["n"] <= nlibs:
            sys.exit(f"layout mismatch: library {l}'s block holds {b['n']} libraries (at most {nlibs})")
    first = next(b for b in blocks if b)
    zrow = [0] * ROW
    w = list(first["hdr"])
    w[4] = nlibs
    w[2] = 1   # done: every library was run (the ones that did not finish are named in the meta data)
    for l, b in enumerate(blocks):
        w += b["rows"][l] if b else zrow
    w += first["mid"]
    if first["hdr"][1] & 0x200:   # interrupt sweep
        sw = list(first["sw"])
        sw[3] = sum(b["sw"][3] for b in blocks if b)                  # PCs outside the bitmap
        w += sw
        w += [b["cap"][l] if b else 0 for l, b in enumerate(blocks)]
        for k in range(8):
            for l, b in enumerate(blocks):
                w += b["arrays"][k][l] if b else [0] * NDIRS
        cov = [0] * len(first["cov"])
        for b in blocks:
            if b:
                if len(b["cov"]) != len(cov):
                    sys.exit("layout mismatch: coverage bitmaps of different sizes")
                cov = [x | y for x, y in zip(cov, b["cov"])]
        w += cov
    with open(out, "w") as fh:
        fh.write("\n".join(f"{x:08x}" for x in w) + "\n")


if __name__ == "__main__":
    main()
