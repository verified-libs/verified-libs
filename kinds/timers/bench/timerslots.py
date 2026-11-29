#!/usr/bin/env python3
"""The slots of the timers kind's one-context images: ../slots.txt, by the rules of version 2, as the pools
kind's poolslots.py (lab/plans/2026-11-28-timers-cost.md, section 3). The program is version 2's own, used
unchanged (firmware/nrf5340-rb-bench/oneslots.py: 256 KB segments, 4 KB units, the first unit of a segment free, a
slot is the image at its largest placement on the board where it is largest plus a quarter of its code, eight
placements, "a line is added or the lines of the one configuration that changed are replaced; no other line is
touched"). Only its files are this kind's: the configurations (../configs.txt, less those of ../sizes-only.txt,
which get no slot) and the table (../slots.txt).

The kind's segments are FIRST_SEGMENT = 512 to 599: the ring buffers have 0 to 99, the CRC kind 100 to 199, the
pools kind 200 to 299. 512 is a multiple of 1, 2, 4 and 16 segments per bundle, so no bundle number holds a
segment of this kind and one of another; and no bundle number of the range, on any board, is one of the bundles
numbered outside the segments (RESERVED: the concurrency series' 300 and 301 of the pools kind, 400 of this kind).
The program stops if another kind's table reaches FIRST_SEGMENT, or if a bundle number would meet another kind's
or a reserved one, on any board (1, 2, 4 or 16 segments per bundle).

Usage: python3 -I timerslots.py assign SIZES.json...   (onetimer.py sizes, all six boards)
       python3 -I timerslots.py free ADAPTER
       python3 -I timerslots.py show
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
RB = os.path.join(KIND, "../../firmware/nrf5340-rb-bench")
sys.path.insert(0, RB)
import oneslots  # noqa: E402

FIRST_SEGMENT = 512
KIND_SEGMENTS = 88     # the kind's range: 512 to 599
RESERVED = (300, 301, 400)
PER_BUNDLE = (1, 2, 4, 16)    # the boards' segments per bundle (flash / 256 KB)

oneslots.HERE = KIND                                   # configs.txt
oneslots.TABLE = os.path.join(KIND, "slots.txt")
oneslots.HEAD = """# The slots of the timers kind's one-context images (bench/timerslots.py writes this
# file, bench/onetimer.py builds from it), by the rules of version 2
# (firmware/nrf5340-rb-bench/oneslots.py). One image per line; segments of
# 256 KB, the same table for every board; the kind's segments are 512 to 599.
# A line is added, or the lines of the one configuration that changed are
# replaced: no other line is touched, because an image's bytes depend on
# its line.
#
# adapter                 placement segment offset  bytes
"""
_used = oneslots.used
_write = oneslots.write
_configs = oneslots.configs


def sizes_only():
    """../sizes-only.txt: the configurations measured for their bytes only, which get no slot."""
    out = set()
    for ln in open(os.path.join(KIND, "sizes-only.txt")):
        f = ln.split("#")[0].split(None, 1)
        if f:
            out.add(f[0])
    return out


def configs():
    """configs.txt without the configurations of sizes-only.txt."""
    skip = sizes_only()
    return [c for c in _configs() if c[0] not in skip]
OTHER_TABLES = (os.path.join(RB, "slots.txt"), os.path.join(KIND, "../crc/slots.txt"),
                os.path.join(KIND, "../pools/slots.txt"))


def check_range(lines):
    high = [s for _, _, s, _, _ in lines if s >= FIRST_SEGMENT + KIND_SEGMENTS]
    if high:
        sys.exit(f"slots.txt: a slot in segment {max(high)}, behind the kind's last ({FIRST_SEGMENT + KIND_SEGMENTS - 1})")


def write(lines):
    """Nothing is written if a new slot would lie behind the kind's range."""
    check_range(lines)
    check_bundles(lines)
    _write(lines)


def used(lines):
    """The segments before the kind's count as full, so no slot goes there."""
    u = _used(lines)
    low = [s for s in u if s < FIRST_SEGMENT]
    if low:
        sys.exit(f"slots.txt: a slot in segment {low[0]}, before the kind's first ({FIRST_SEGMENT})")
    check_range(lines)
    check_bundles(lines)
    for s in range(FIRST_SEGMENT):
        u[s] = set(range(oneslots.SEG // oneslots.UNIT))
    return u


def other_segments():
    """{segment: table} of the other kinds' tables (ring buffers, CRC, pools)."""
    out = {}
    for t in OTHER_TABLES:
        for ln in open(t):
            f = ln.split("#")[0].split()
            if len(f) == 5:
                out[int(f[2])] = os.path.relpath(t, KIND)
    return out


def check_bundles(lines):
    """No bundle number holds segments of this kind and of another, or is a reserved one, on any board."""
    other = other_segments()
    if other and max(other) >= FIRST_SEGMENT:
        sys.exit(f"{other[max(other)]} reaches segment {max(other)}, the timers kind starts at {FIRST_SEGMENT}")
    ours = {s for _, _, s, _, _ in lines} | set(range(FIRST_SEGMENT, FIRST_SEGMENT + KIND_SEGMENTS))
    for per in PER_BUNDLE:
        mine = {s // per for s in ours}
        meet = mine & {s // per for s in other}
        if meet:
            b = min(meet)
            sys.exit(f"at {per} segments per bundle, bundle {b} holds segments of this kind and of "
                     f"{', '.join(sorted({t for s, t in other.items() if s // per == b}))}")
        res = mine & set(RESERVED)
        if res:
            sys.exit(f"at {per} segments per bundle, the kind's bundle {min(res)} is a reserved number {RESERVED}")


def show(lines, flash=None):
    """The kind's segments only; flash writes per board as version 2 counts them."""
    u = _used(lines)
    segs = sorted(u)
    free = sum(oneslots.SEG // oneslots.UNIT - len(u[s]) for s in segs)
    print(f"{len(lines)} images of {len({a for a, *_ in lines})} configurations in {len(segs)} segments"
          + (f" ({segs[0]} to {segs[-1]})" if segs else "") + f", {free} units of {oneslots.UNIT // 1024} KB free in them")
    for board, flen in (flash or {}).items():
        per = flen // oneslots.SEG
        bundles = sorted({s // per for a, p, s, o, b in lines})
        print(f"  {board}: {per} segments per bundle, {len(bundles)} flash writes for all images (bundles {bundles})")


def main():
    check_bundles(oneslots.read() if os.path.exists(oneslots.TABLE) else [])
    oneslots.used = used
    oneslots.write = write
    oneslots.show = show
    oneslots.configs = configs
    have = {a for a, *_ in oneslots.read()} if os.path.exists(oneslots.TABLE) else set()
    if have & sizes_only() and sys.argv[1:2] != ["free"]:
        sys.exit(f"slots.txt: {', '.join(sorted(have & sizes_only()))} of sizes-only.txt has slots (free them first)")
    if sys.argv[1:2] == ["show"]:
        show(oneslots.read())
        return
    oneslots.main()


if __name__ == "__main__":
    main()
