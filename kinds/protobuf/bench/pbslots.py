#!/usr/bin/env python3
"""The slots of the Protocol Buffers kind's board images: ../slots.txt, by the rules of version 2, as the timers kind's
timerslots.py (lab/plans/2026-11-29-protobuf-kind.md, section 6). The rules are version 2's
(firmware/nrf5340-rb-bench/oneslots.py: 256 KB segments, 4 KB units, the first unit of a segment free, a slot is the
image at its largest placement on the board where it is largest plus a quarter of its code, first fit in the order of
the configurations and the placements, "a line is added or the lines of the one configuration that changed are
replaced; no other line is touched"), with one difference: a control (kind "control" in ../configs.txt) gets one image,
at placement 0 (the plan, section 6: "2 control images at one placement").

The kind's segments are FIRST_SEGMENT = 608 to 699. The plan names 600, "a multiple of 1, 2, 4 and 16"; 600 is not a
multiple of 16, so the first multiple of 16 above it is taken (on the Pico 2, 16 segments per bundle, bundle 37 would
hold segments 592 to 607, of the timers kind's range). The ring buffers have 0 to 99, the CRC kind 100 to 199, the pools
kind 200 to 299, the timers kind 512 to 599; RESERVED are the bundles numbered outside the segments (the pools kind's
300 and 301, the timers kind's 400). The program stops if another kind's table reaches FIRST_SEGMENT, or if a bundle
number would meet another kind's or a reserved one, on any board (1, 2, 4 or 16 segments per bundle).

Usage: python3 -I pbslots.py assign SIZES.json...   (onepb.py sizes, all six boards)
       python3 -I pbslots.py free ADAPTER
       python3 -I pbslots.py show
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
RB = os.path.join(KIND, "../../firmware/nrf5340-rb-bench")
sys.path.insert(0, RB)
import oneslots  # noqa: E402

FIRST_SEGMENT = 608
KIND_SEGMENTS = 92     # the kind's range: 608 to 699
RESERVED = (300, 301, 400)
PER_BUNDLE = (1, 2, 4, 16)    # the boards' segments per bundle (flash / 256 KB)
CONTROL_PLACES = (0,)

oneslots.HERE = KIND
oneslots.TABLE = os.path.join(KIND, "slots.txt")
oneslots.HEAD = """# The slots of the Protocol Buffers kind's board images (bench/pbslots.py writes this
# file, bench/onepb.py builds from it), by the rules of version 2
# (firmware/nrf5340-rb-bench/oneslots.py). One image per line; segments of
# 256 KB, the same table for every board; the kind's segments are 608 to 699.
# A line is added, or the lines of the one configuration that changed are
# replaced: no other line is touched, because an image's bytes depend on
# its line.
#
# adapter                 placement segment offset  bytes
"""
HELD = os.path.join(KIND, "held")   # the held configurations' table lines (onepb.py): read beside, written apart
HELD_TABLE = os.path.join(HELD, "slots.txt")
HELD_HEAD = """# The held configurations' slots, in ../slots.txt's form; read beside it (bench/pbslots.py, bench/onepb.py).
"""
OTHER_TABLES = (os.path.join(RB, "slots.txt"), os.path.join(KIND, "../crc/slots.txt"),
                os.path.join(KIND, "../pools/slots.txt"), os.path.join(KIND, "../timers/slots.txt"))


def configs(held_only=False):
    """(adapter, kind) of ../configs.txt and, when there, the held one (held_only: of that one only)."""
    out = []
    paths = [os.path.join(HELD, "configs.txt")] if held_only else [os.path.join(KIND, "configs.txt"),
                                                                    os.path.join(HELD, "configs.txt")]
    for path in paths:
        if not os.path.isfile(path):
            continue
        for ln in open(path):
            f = ln.split("#")[0].split(None, 2)
            if f:
                out.append((f[0], f[1]))
    return out


def read_all():
    """The slots of ../slots.txt and of the held table."""
    lines = oneslots.read() if os.path.exists(oneslots.TABLE) else []
    if os.path.exists(HELD_TABLE):
        t = oneslots.TABLE
        oneslots.TABLE = HELD_TABLE
        try:
            lines += oneslots.read()
        finally:
            oneslots.TABLE = t
    return lines


def write_all(lines):
    """A held configuration's lines into the held table, every other line into ../slots.txt."""
    held = {a for a, _ in configs(held_only=True)}
    oneslots.write([ln for ln in lines if ln[0] not in held])
    if held or os.path.exists(HELD_TABLE):
        t, h = oneslots.TABLE, oneslots.HEAD
        oneslots.TABLE, oneslots.HEAD = HELD_TABLE, HELD_HEAD
        try:
            oneslots.write([ln for ln in lines if ln[0] in held])
        finally:
            oneslots.TABLE, oneslots.HEAD = t, h


def check_range(lines):
    low = [s for _, _, s, _, _ in lines if s < FIRST_SEGMENT]
    high = [s for _, _, s, _, _ in lines if s >= FIRST_SEGMENT + KIND_SEGMENTS]
    if low or high:
        sys.exit(f"slots.txt: a slot in segment {(low or high)[0]}, outside the kind's {FIRST_SEGMENT} to "
                 f"{FIRST_SEGMENT + KIND_SEGMENTS - 1}")


def other_segments():
    """{segment: table} of the other kinds' tables."""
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
        sys.exit(f"{other[max(other)]} reaches segment {max(other)}, the protobuf kind starts at {FIRST_SEGMENT}")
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
    u = oneslots.used(lines)
    segs = sorted(s for s in u if s >= FIRST_SEGMENT)
    free = sum(oneslots.SEG // oneslots.UNIT - len(u[s]) for s in segs)
    print(f"{len(lines)} images of {len({a for a, *_ in lines})} configurations in {len(segs)} segments"
          + (f" ({segs[0]} to {segs[-1]})" if segs else "") + f", {free} units of {oneslots.UNIT // 1024} KB free in them")
    for board, flen in (flash or {}).items():
        per = flen // oneslots.SEG
        bundles = sorted({s // per for a, p, s, o, b in lines})
        print(f"  {board}: {per} segments per bundle, {len(bundles)} flash writes for all images (bundles {bundles})")


def assign(files):
    """oneslots.py's assign, the controls at CONTROL_PLACES only, the segments before FIRST_SEGMENT full."""
    lines = read_all()
    sizes, flash, fars = {}, {}, set()
    for f in files:
        d = json.load(open(f))
        if d["place"] != oneslots.PLACES[-1]:
            sys.exit(f"{f}: sizes at placement {d['place']}, not the largest ({oneslots.PLACES[-1]})")
        sizes[d["board"]], flash[d["board"]] = d["bytes"], d["flash_bytes"]
        fars.add(d["far_bytes"])
    if len(fars) != 1:
        sys.exit("the sizes are not of one distance between adapter and library (far_bytes)")
    far = fars.pop()
    if set(sizes) != set(oneslots.BOARDS):
        sys.exit("sizes of all boards are needed: " + ", ".join(sorted(set(oneslots.BOARDS) ^ set(sizes))) + " missing or unknown")
    u = oneslots.used(lines)
    for s in range(FIRST_SEGMENT):
        u[s] = set(range(oneslots.SEG // oneslots.UNIT))
    have = {(a, p) for a, p, *_ in lines}
    new = 0
    for a, kind in configs():
        missing = [b for b in oneslots.BOARDS if a not in sizes[b]]
        if missing:
            sys.exit(f"{a}: no size for {', '.join(missing)}")
        need = max(sizes[b][a] for b in oneslots.BOARDS)
        n = -(-(need + (need - far) // 4) // oneslots.UNIT)   # units, with a quarter of the code to grow in
        for p in (CONTROL_PLACES if kind == "control" else oneslots.PLACES):
            if (a, p) in have:
                continue
            s = FIRST_SEGMENT
            while True:
                taken = u.setdefault(s, {0})
                first = next((k for k in range(1, oneslots.SEG // oneslots.UNIT - n + 1)
                              if not any(k + i in taken for i in range(n))), None)
                if first is not None:
                    break
                s += 1
            taken |= set(range(first, first + n))
            lines.append((a, p, s, first * oneslots.UNIT, n * oneslots.UNIT))
            new += 1
    check_range(lines)
    check_bundles(lines)
    write_all(lines)
    print(f"{new} new slots")
    show(lines, flash)


def main():
    args = sys.argv[1:]
    lines = read_all()
    check_range(lines)
    check_bundles(lines)
    if args == ["show"]:
        show(lines)
    elif len(args) == 2 and args[0] == "free":
        keep = [ln for ln in lines if ln[0] != args[1]]
        if len(keep) == len(lines):
            sys.exit(f"{args[1]} has no slots")
        write_all(keep)
        print(f"{args[1]}: {len(lines) - len(keep)} slots freed")
    elif len(args) >= 2 and args[0] == "assign":
        assign(args[1:])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
