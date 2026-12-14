#!/usr/bin/env python3
"""Decode the rb-mp-stress result block into a table and a JSON record.

Usage: decode.py WORDS_FILE META_JSON OUT_JSON
Exit code 0 only if every library in a mode it documents (except the known,
already documented finding) is error-free AND the control (an SPSC queue
used with two producers / two consumers) is caught.
"""
import json
import sys

MAGIC = 0x564C4D31
import os
# Further MPSC libraries (extra/, held back from the public tree): only in a
# WITH_EXTRA=1 firmware ("with_extra" in the meta data), in firmware order
# before the control.
EXTRA_MPSC, KNOWN_FINDING, EXTRA_MULTICORE = [], {}, set()


def load_extra():
    global EXTRA_MPSC, KNOWN_FINDING, MULTICORE_DOCUMENTED
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "extra"))
    from mp_extra import EXTRA_MPSC as X, KNOWN_FINDING as K, MULTICORE_DOCUMENTED as M
    EXTRA_MPSC, KNOWN_FINDING = X, K
    MULTICORE_DOCUMENTED = MULTICORE_DOCUMENTED | M
    LIBS[1][-1:-1] = X


LIBS = {1: ["pxq RingBuffer_PackedState, Topology::MPSC", "pxq RingBuffer_PackedState, Topology::MPMC",
            "RIOT tsrb", "wizard97 + PRIMASK macros", "DNedic lockfree mpmc::Queue",
            "heapless mpmc::Queue (Rust)", "pxq RingBuffer_PackedState, Topology::MPSC, reserve/commit",
            "control: jnk0le Ringbuffer (SPSC) with two producers"],
        2: ["pxq RingBuffer_PackedState, Topology::SPMC", "pxq RingBuffer_PackedState, Topology::MPMC",
            "RIOT tsrb", "wizard97 + PRIMASK macros", "DNedic lockfree mpmc::Queue",
            "heapless mpmc::Queue (Rust)", "control: jnk0le Ringbuffer (SPSC) with two consumers"]}
# OWN=1 (the bench's own rows of 2026-12-09, "own": true in per_lib): MP libraries 9-11, in firmware order before
# the control, by their bench names; 11 is pxq's CrossCore form with OneCoreLock for the OneCoreLock layout.
OWN = {1: ["lwrb + PRIMASK lock (C)", "FreeRTOS stream buffer in critical sections (C)",
           "pxq Topology::CrossCore MPSC, OneCoreLock (C++)"],
       2: ["lwrb + PRIMASK lock (C)", "FreeRTOS stream buffer in critical sections (C)",
           "pxq Topology::CrossCore SPMC, OneCoreLock (C++)"]}
# The OneCoreLock layout (result mode + 0x200, main.c SMP_MODE=2, RP2350): documented there are the forms made for
# it (pxq README.md:358, :526) and those built for several cores (below); the others are reported, not counted.
ONE_CORE_LOCK_DOCUMENTED = {"pxq Topology::CrossCore MPSC, OneCoreLock (C++)",
                            "pxq Topology::CrossCore SPMC, OneCoreLock (C++)"}
# SMP mode (roles on two cores, RP2350): only these are built for several
# cores (compare-and-swap); the others are single-core (interrupt-lock)
# designs, reported but not counted there.
# heapless mpmc::Queue: compare-and-swap where the core has it (RP2350); on
# Cortex-M0+ through portable-atomic's critical sections (one core only).
MULTICORE_DOCUMENTED = {"DNedic lockfree mpmc::Queue", "heapless mpmc::Queue (Rust)"}
# XLOCK=1 (tools-v1.9, "xlock": true in per_lib): MP libraries 12-17, in firmware order before the control (after OWN's
# when both), by their bench (record) names: pxq's two-core forms with a lock that excludes the other core, made for
# the SMP layout (README.md:359, :525, :581 at 1.7.0), so documented there.
XLOCK = {1: ["pxq Topology::CrossCore MPSC, LDREX/STREX lock (C++)", "pxq Topology::CrossCore MPSC, SIO spinlock (C++)",
             "pxq Topology::CrossCore MPSC reserve/commit, LDREX/STREX lock (C++)",
             "pxq Topology::CrossCore MPSC reserve/commit, SIO spinlock (C++)",
             "pxq Topology::CrossCore MPMC, LDREX/STREX lock (C++)", "pxq Topology::CrossCore MPMC, SIO spinlock (C++)"],
         2: ["pxq Topology::CrossCore MPMC, LDREX/STREX lock (C++)", "pxq Topology::CrossCore MPMC, SIO spinlock (C++)"]}
MULTICORE_DOCUMENTED = MULTICORE_DOCUMENTED | set(XLOCK[1])
# MPMC=1 (tools-v1.9, "mpmc": true in per_lib): mode 3, two producers and two consumers, its own table in firmware
# order (main.c MP_IDX_MPMC: 1, 4, 5, OWN's 9-10, XLOCK's 16-17, the control); the check is the multiset only
LIBS[3] = ["pxq RingBuffer_PackedState, Topology::MPMC", "DNedic lockfree mpmc::Queue", "heapless mpmc::Queue (Rust)",
           "control: an SPSC queue with two producers and two consumers"]
OWN[3] = ["lwrb + PRIMASK lock (C)", "FreeRTOS stream buffer in critical sections (C)"]
XLOCK[3] = XLOCK[2]
# EMBCH=1 (tools-v1.10.6, "embch": true in per_lib): MP library 18 in every mode, in firmware order after XLOCK's and
# before the control: embassy-sync Channel (Rust), a critical-section mutex, one core
EMBCH = {1: ["embassy-sync Channel (Rust)"], 2: ["embassy-sync Channel (Rust)"], 3: ["embassy-sync Channel (Rust)"]}
MPMC_ORDER_CHECK = "none: multiset only"
BOARDS = {1: "nRF5340 DK, application core (Cortex-M33)", 2: "NUCLEO-G0B1RE", 3: "NUCLEO-G474RE",
          4: "NUCLEO-H723ZG",
          5: "SAM D20 Xplained Pro", 6: "Raspberry Pi Pico 2 H"}
FIELDS = ["transferred", "errors", "first_error_at", "first_error_got", "first_error_want",
          "full_or_empty_a", "full_or_empty_b", "irqs_a", "irqs_b", "moved_a", "moved_b", "mismatch"]
HDR = ["magic", "mode", "done", "transfers", "nlibs", "board_id", "clock_hz", "timer_prescaler",
       "main_seed", "seed_a", "seed_b", "code_in_sram"]


# record form 2 (tools-v1.4.2, the reviewer's ruling (b), 2026-12-09): the control by a name of the tools' own (its
# source is fixed by the record's tree commit, source_commit; control_form2), and only the pins of the record's libraries
def control_form2(name):
    """the control by a name of the tools' own (its source is fixed by the record's tree commit, source_commit)"""
    if not name.startswith("control: "):
        return name
    if name.endswith("producers and two consumers"):
        return "control: an SPSC queue with two producers and two consumers"
    return "control: an SPSC queue with two " + ("producers" if name.endswith("producers") else "consumers")


def record_form():
    """--record-form 1: the records as decoded before tools-v1.4.2 (an old dump decodes to its stored record byte for
    byte); the default, form 2: see control_form2."""
    if "--record-form" in sys.argv:
        i = sys.argv.index("--record-form")
        f = int(sys.argv[i + 1])
        del sys.argv[i:i + 2]
        if f not in (1, 2):
            sys.exit(f"--record-form {f}: 1 or 2")
        return f
    return 2


def main():
    form = record_form()
    words_file, meta_file, out_file = sys.argv[1:4]
    if json.load(open(meta_file)).get("with_extra"):
        load_extra()
    if ((json.load(open(meta_file)).get("per_lib") or {}).get("own")):
        for m in (1, 2, 3):
            LIBS[m][-1:-1] = OWN[m]
    if ((json.load(open(meta_file)).get("per_lib") or {}).get("xlock")):
        for m in (1, 2, 3):
            LIBS[m][-1:-1] = XLOCK[m]
    if ((json.load(open(meta_file)).get("per_lib") or {}).get("embch")):
        for m in (1, 2, 3):
            LIBS[m][-1:-1] = EMBCH[m]
    seq = "-DSEQ_CHECK=1" in (json.load(open(meta_file)).get("build_flags") or "").split()
    fields = FIELDS + (["seq_outside_window", "seq_max_gap"] if seq else [])   # SEQ_CHECK: two more words per slot
    w = [int(x, 16) for x in open(words_file).read().split()]
    h = dict(zip(HDR, w[:len(HDR)]))
    if h["magic"] != MAGIC:
        sys.exit(f"bad magic {h['magic']:#010x}")
    if h["done"] != 1:
        sys.exit("not finished")
    smp = bool(h["mode"] & 0x100)
    oc = bool(h["mode"] & 0x200)
    mode = h["mode"] & 0xFF
    names = LIBS[mode]
    if h["nlibs"] != len(names):
        sys.exit(f"layout mismatch: {h['nlibs']} libs")
    pos = len(HDR)
    libs = []
    for name in names:
        lib = {"name": name, **dict(zip(fields, w[pos:pos + len(fields)]))}
        pos += len(fields)
        lib["n/a"] = lib["transferred"] == 0xFFFFFFFF   # main.c NOT_AVAILABLE
        lib["absent"] = lib["transferred"] == 0xFFFFFFFE  # main.c NOT_IN_IMAGE (one-library image)
        lib["starved"] = not lib["n/a"] and not lib["absent"] and lib["transferred"] < h["transfers"]
        if lib["absent"]:
            continue                                     # not in this image: not in the record
        libs.append(lib)
    if not libs:
        sys.exit("no library of this mode in the image")
    meta = json.load(open(meta_file))
    if form == 2:
        for lib in libs:
            lib["name"] = control_form2(lib["name"])
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "nrf5340-rb-stress"))
        from libpins import pins_for
        meta["libs_pinned"] = pins_for([lib["name"] for lib in libs if not lib["n/a"]], meta.get("libs_pinned") or [])
        meta["record_form"] = 2

    mode_name = {1: "MPSC: interrupts A (low prio) and B (high prio) produce, main consumes",
                 2: "SPMC: main produces, interrupts A (low prio) and B (high prio) consume",
                 3: "MPMC: interrupt A (low prio) and main produce, interrupt B (high prio) and main consume"}[mode]
    if smp:
        mode_name = {1: "MPSC on two cores: core 1 and core 0's main loop produce, core 0's main loop consumes",
                     2: "SPMC on two cores: core 0's main loop produces, core 1 and core 0's main loop consume",
                     3: "MPMC on two cores: core 0's main loop and core 1 each produce and consume"}[mode]
    if oc:
        mode_name = {1: "MPSC on two cores, OneCoreLock layout: interrupt A and core 0's main loop produce, core 1 consumes",
                     2: "SPMC on two cores, OneCoreLock layout: core 1 produces, interrupt A and core 0's main loop consume"}[mode]
    record = {"schema": "rb-mp-stress/0.1", "mode": mode_name, "transfers": h["transfers"],
              "params": {"board": BOARDS.get(h["board_id"], h["board_id"]), "clock_hz": h["clock_hz"],
                         "timer_prescaler": h["timer_prescaler"], "main_seed": f"{h['main_seed']:#010x}",
                         "seed_a": f"{h['seed_a']:#010x}", "seed_b": f"{h['seed_b']:#010x}",
                         "code_in_sram": bool(h["code_in_sram"])},
              "smp": smp, **({"one_core_lock_layout": True} if oc else {}),
              # SEQ_CHECK=1 (main.c, seqcheck.h; 2026-12-09): the one-core SPMC order check exact
              **({"order_check": "sequence (32-bit, reconstructed from the producer's count; seqcheck.h)"}
                 if "-DSEQ_CHECK=1" in (json.load(open(meta_file)).get("build_flags") or "").split() and mode != 3 else {}),
              # MPMC (tools-v1.9): the multiset per value and producer after the drain, no order check
              **({"order_check": MPMC_ORDER_CHECK} if mode == 3 else {}),
              "libs": libs, **meta}
    json.dump(record, open(out_file, "w"), indent=2)

    side = "full" if mode in (1, 3) else "empty"
    moved = "pushed" if mode in (1, 3) else "popped"
    print(f"{record['params']['board']}, {h['clock_hz'] // 1_000_000} MHz; {mode_name}; {h['transfers']} values per library")
    print(f"{'library':54} {'values':>7} {'errors':>7} {'lost+dup':>8} {moved + ' A/B':>15} {side + ' A/B':>13} {'irqs A/B':>15}")
    for l in libs:
        if l["n/a"]:
            print(f"{l['name']:54}     n/a (cannot be built for this core)")
            continue
        print(f"{l['name']:54} {l['transferred']:7} {l['errors']:7} {l['mismatch']:8} "
              f"{l['moved_a']:>7}/{l['moved_b']:<7} {l['full_or_empty_a']:>6}/{l['full_or_empty_b']:<6} "
              f"{l['irqs_a']:>7}/{l['irqs_b']:<7}" + ("  STARVED" if l["starved"] else ""))
    control = next((l for l in libs if l["name"].startswith("control")), None)
    # a one-library image (ONLY=n) without the control: nothing to catch
    control_caught = control is None or control["errors"] > 0 or control["mismatch"] > 0
    documented = MULTICORE_DOCUMENTED | (ONE_CORE_LOCK_DOCUMENTED if oc else set())
    two = smp or oc
    # record form 2 (tools-v1.6): a campaign runs only the modes its configurations' use files declare: every one counts
    real = [l for l in libs if not l["name"].startswith("control") and l["name"] not in KNOWN_FINDING
            and not l["n/a"] and (form == 2 or not two or l["name"] in documented)]
    if two and form == 1:
        for l in libs:
            if not l["name"].startswith("control") and l["name"] not in documented and not l["n/a"]:
                print(f"note: {l['name']}: {l['errors']} errors, {l['mismatch']} lost+dup; "
                      "single-core design, not in its documented mode on two cores")
    real_ok = all(l["errors"] == 0 and l["mismatch"] == 0 for l in real)
    starved = [l["name"] for l in libs if l["starved"]]
    for l in libs:
        if l["name"] in KNOWN_FINDING and not l["n/a"]:
            print(f"note: {l['name']}: {l['errors']} errors, {l['mismatch']} lost+dup "
                  f"(known finding, see {KNOWN_FINDING[l['name']]})")
    for n in starved:
        print(f"note: {n}: starved (fewer values than requested), not counted")
    print(f"\nlibraries in their documented mode error-free: {real_ok}; control caught: "
          + ("(not in this image)" if control is None else str(control_caught)))
    sys.exit(0 if real_ok and control_caught and not starved else 1)


if __name__ == "__main__":
    main()
