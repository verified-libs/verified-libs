#!/usr/bin/env python3
"""smokelist.py BOARD: the images of a smoke of the timers concurrency series on BOARD (rp2350, stm32g474, ...), as
run-timers.py's --adapter takes them: our two controls, our reference with interrupts off, and the first C and the
first Rust library of ../configs.txt that bundle 400 of the board holds (../isr-slots.txt). The list goes to stdout;
stderr says which libraries were taken, or that the tree has none of a language. Exit 2: the board has no bundle 400."""
import os, sys

OURS = ["adapter_ref", "adapter_broken_unmask", "adapter_ref_primask"]


def rows(name):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", name)
    return [ln.split() for ln in open(p, encoding="utf-8") if ln.strip() and not ln.startswith("#")]


def main(board):
    here = {r[0] for r in rows("isr-slots.txt") if r[1:3] == [board, "400"]}
    if not set(OURS) <= here:
        sys.exit(f"smokelist.py: bundle 400 of {board!r} does not hold {', '.join(OURS)} (isr-slots.txt)")
    out = list(OURS)
    for lang, word in (("c", "C"), ("rust", "Rust")):
        a = next((r[0] for r in rows("configs.txt") if r[1] == lang and r[0] in here and r[0] not in OURS), None)
        print(f"smoke, the first {word} library of bundle 400: {a or 'none in this tree'}", file=sys.stderr)
        out += [a] if a else []
    print(",".join(out))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        main(sys.argv[1])
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr); sys.exit(2)
        raise
