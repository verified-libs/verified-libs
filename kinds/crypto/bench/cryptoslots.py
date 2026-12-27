#!/usr/bin/env python3
"""The slots of the cryptographic-primitives kind's benchmark images: ../slots.txt, by the rules of version 2, as
kinds/crc/bench/crcslots.py (from the kind skeleton's). The program is version 2's own, used unchanged
(firmware/nrf5340-rb-bench/oneslots.py: 256 KB segments, 4 KB units, the first unit of a segment free, a slot is the
image at its largest placement on the board where it is largest plus a quarter of its code, eight placements, "a line
is added or the lines of the one configuration that changed are replaced; no other line is touched"). Only its files
are this kind's: the configurations (../configs.txt) and the table (../slots.txt).

Every kind has a range of segments of its own in one numbering (the ring buffers 0 to 99, CRC 100 to 199, pools 200 to
299, timers 512 to 599, Protocol Buffers 608 to 699, the kind skeleton 704 to 799; bundle numbers 300, 301 and 400
are reserved, kinds/timers/bench/timerslots.py), so the bundles of two kinds never meet: this kind 800 to 895 (800 a
multiple of every board's segments per bundle: 1, 2, 4, 16). A new kind takes the next free range.

A configuration whose ../build.txt boards name some boards only (wolfCrypt's Thumb-2 assembly: none on the Cortex-M0+)
has no size on the others: its slot is sized for its own boards, and the others leave it empty, as the slots are one
table for every board (as kinds/crc/bench/crcslots.py with its boards.txt).

The kind has three families of images, SHA-256's, ChaCha20-Poly1305's and those of AES (a build.txt line with prim=), each
with a fixed part of its own, and every bundle holds one family: SHA-256 has the segments 800 to 815, ChaCha20-Poly1305
816 to 847, the primitives of AES those from 848 on (each a multiple of 16, the most segments a bundle has). In every AEAD segment the last 32 KB are kept free: there
lies the bundle's vector block (gen-aead.py), once per bundle, in its first segment (onecrypto.py), at the same address
in every bundle of a board. It is kept free in every segment because the table is one for all boards.

Usage: python3 -I cryptoslots.py assign SIZES.json...   (onecrypto.py sizes, all six boards)
       python3 -I cryptoslots.py free ADAPTER
       python3 -I cryptoslots.py show
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
RB = os.path.join(KIND, "../../firmware/nrf5340-rb-bench")
sys.path.insert(0, RB)
import oneslots  # noqa: E402

FIRST_SEGMENT = 800
KIND_SEGMENTS = 96     # the kind's range: 800 to 895
AEAD_SEGMENT = 816     # the AEAD primitives' first segment; SHA-256's lie before it
LONG_SEGMENT = 848     # the first of the AEAD primitives of AES, whose images have a program of their own (onecrypto.py "aead-long")
BLOCK_BYTES = 32768    # gen-aead.py ROOM
BLOCK_UNITS = set(range((oneslots.SEG - BLOCK_BYTES) // oneslots.UNIT, oneslots.SEG // oneslots.UNIT))

oneslots.HERE = KIND                                   # configs.txt
oneslots.TABLE = os.path.join(KIND, "slots.txt")
oneslots.HEAD = """# The slots of the cryptographic-primitives kind's benchmark images (bench/cryptoslots.py writes this file,
# bench/onecrypto.py builds from it), by the rules of version 2 (firmware/nrf5340-rb-bench/oneslots.py). One image per
# line; segments of 256 KB, the same table for every board; the kind's segments are 800 to 895. A line is added, or the
# lines of the one configuration that changed are replaced: no other line is touched, because an image's bytes depend
# on its line.
#
# adapter                 placement segment offset  bytes
"""
_used = oneslots.used
_write = oneslots.write
_configs = oneslots.configs


def check_range(lines):
    high = [s for _, _, s, _, _ in lines if s >= FIRST_SEGMENT + KIND_SEGMENTS]
    if high:
        sys.exit(f"slots.txt: a slot in segment {max(high)}, behind the kind's last ({FIRST_SEGMENT + KIND_SEGMENTS - 1})")
    aead, aes = aead_adapters(), aead_adapters("aes-")
    for a, p, s, o, b in lines:
        if (s >= AEAD_SEGMENT) != (a in aead) or (s >= LONG_SEGMENT) != (a in aes):
            sys.exit(f"slots.txt: {a} p{p} in segment {s}: SHA-256's segments are {FIRST_SEGMENT} to {AEAD_SEGMENT - 1}, "
                     f"ChaCha20-Poly1305's {AEAD_SEGMENT} to {LONG_SEGMENT - 1}, those of AES from {LONG_SEGMENT} on")
        if a in aead and o + b > oneslots.SEG - BLOCK_BYTES:
            sys.exit(f"slots.txt: {a} p{p}: its slot reaches into the {BLOCK_BYTES // 1024} KB of the vector block")


def write(lines):
    """Nothing is written if a new slot would lie behind the kind's range."""
    check_range(lines)
    _write(lines)


def aead_adapters(prim=""):
    """the adapters of the AEAD primitives: build.txt's lines with prim=, whose value starts with prim"""
    out = set()
    for ln in open(os.path.join(KIND, "build.txt")):
        f = ln.split("#")[0].rstrip("\n").split("\t")
        if any(x.strip().startswith("prim=" + prim) for x in f[1:]):
            out.add(f[0].strip())
    return out


class Segments(dict):
    """segment -> units in use, of the AEAD primitives: in a segment not used yet the vector block's units are taken"""
    def setdefault(self, s, first):
        return dict.setdefault(self, s, set(first) | BLOCK_UNITS)


def used_aead(lines, first=AEAD_SEGMENT):
    """for the AEAD primitives: the segments before theirs count as full, and the vector block's units as taken"""
    u = Segments(used(lines))
    for s in range(first):
        u[s] = set(range(oneslots.SEG // oneslots.UNIT))
    for s in u:
        u[s] |= BLOCK_UNITS
    return u


def used(lines):
    """The segments before the kind's range count as full, so no slot goes there."""
    u = _used(lines)
    low = [s for s in u if s < FIRST_SEGMENT]
    if low:
        sys.exit(f"slots.txt: a slot in segment {low[0]}, before the kind's first ({FIRST_SEGMENT})")
    check_range(lines)
    for s in range(FIRST_SEGMENT):
        u[s] = set(range(oneslots.SEG // oneslots.UNIT))
    return u


def show(lines, flash=None):
    """The kind's segments only; flash writes per board as version 2 counts them."""
    u = _used(lines)
    segs = sorted(u)
    free = sum(oneslots.SEG // oneslots.UNIT - len(u[s]) for s in segs)
    print(f"{len(lines)} images of {len({a for a, *_ in lines})} configurations in {len(segs)} segments"
          + (f" ({segs[0]} to {segs[-1]})" if segs else "") + f", {free} units of {oneslots.UNIT // 1024} KB free in them")
    for board, flen in (flash or {}).items():
        per = flen // oneslots.SEG
        only = read_boards()
        bundles = sorted({s // per for a, p, s, o, b in lines if board in only.get(a, {board})})
        print(f"  {board}: {per} segments per bundle, {len(bundles)} flash writes for all images (bundles {bundles})")


def read_boards():
    """{adapter: its boards} for the configurations build.txt gives to some boards only; one that is not measured (measured=no) has no image, so no size and no slot"""
    out = {}
    for ln in open(os.path.join(KIND, "build.txt")):
        f = ln.split("#")[0].rstrip("\n").split("\t")
        b = next((x.partition("=")[2].split() for x in f[1:] if x.strip().startswith("boards=")), ["all"])
        if f[0].strip() and b != ["all"] and "measured=no" not in (x.strip() for x in f[1:]):
            out[f[0].strip()] = set(b)
    return out


class SizesOfAllBoards:
    """json for oneslots.main: a configuration of some boards only gets, on a board without it, the largest size it
    has on its boards, so that oneslots sizes its slot for those boards (crcslots.py's)"""
    def __init__(self, paths):
        self.d = {os.path.abspath(p): json.load(open(p)) for p in paths}
        for a, on in read_boards().items():
            have = [d["bytes"][a] for d in self.d.values() if d["board"] in on and a in d["bytes"]]
            if len(have) != len(on):
                sys.exit(f"{a}: sizes of {len(have)} of its {len(on)} boards (build.txt)")
            for d in self.d.values():
                if d["board"] not in on:
                    if a in d["bytes"]:
                        sys.exit(f"{a}: a size for {d['board']}, which build.txt does not name")
                    d["bytes"][a] = max(have)

    def load(self, fh):
        return self.d[os.path.abspath(fh.name)]


def main():
    oneslots.used = used
    oneslots.write = write
    oneslots.show = show
    if sys.argv[1:2] == ["show"]:
        show(oneslots.read())
        return
    if sys.argv[1:2] == ["assign"]:
        oneslots.json = SizesOfAllBoards(sys.argv[2:])
        aead, aes = aead_adapters(), aead_adapters("aes-")
        if aead:   # the families one after the other, each in its own segments
            for mine, first in ((aes, LONG_SEGMENT), (aead - aes, AEAD_SEGMENT)):
                if mine:
                    oneslots.configs = lambda mine=mine: [c for c in _configs() if c[0] in mine]
                    oneslots.used = lambda lines, first=first: used_aead(lines, first)
                    oneslots.main()
            oneslots.used = used
            oneslots.configs = lambda: [c for c in _configs() if c[0] not in aead]
    oneslots.main()


if __name__ == "__main__":
    main()
