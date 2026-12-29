"""The measure id of a record: which numbers can be compared in one column (the branch model, step 2c; the field
list is for the reviewer to rule on). A hash over the fields of a record that decide how its numbers are made:

  result_version       the firmware's result layout and its counting (main.c RESULT_VERSION)
  toolchain_image      the container image the images were built in (compilers, their versions)
  code_location        flash or SRAM
  clock_hz             the core clock the board ran at (wait states follow from it)
  runs                 calls timed per number (timers on the Raspberry Pi Pico 2 since tools-v1.21.51: not in the record, as
                       the number differs with the cache off and on; fixed_sha256 has both)
  scenarios            ring buffers: the call patterns timed (single, burst, blocks, DMA)
  lens, offsets        CRC: the lengths and offsets timed
  overhead_subtracted  whether the empty call's cost is taken off
  far_bytes            how far the library's code is placed from its caller
  fixed_sha256         the bytes of the fixed part of the image (harness, timer, the measuring code)
  boot_image_sha256    the bytes of the boot image that selects the image under test
  passes               how many passes over the placements
  layout               CRC: the order of the image's parts
  blocks, block_size   pools: the pool's geometry
  ns, mode             timers: the timer counts timed, the series' mode
  placements           the placements the image was built at (the "place" of each of the record's images): the
                       ranges are over them

Covered by a field above, so not a field of its own (the reviewer's questions, 2026-12-07):
  compiler flags (optimisation level, LTO): the fixed part has them too, so a change changes fixed_sha256; the
                       compilers themselves are toolchain_image's. Not covered: a flag of the library's code and
                       our adapter alone (the cryptographic primitives' -ffreestanding, off from tools-v1.21.41 on, and the ring
                       buffers' and the pools', off from tools-v1.21.42 on: a record's
                       bench_commit says which tools it was measured with)
  the cache setting:   set by the fixed part's start-up code (fixed_sha256); flash or SRAM is code_location
  wait states, flash settings: set by the fixed part's clock set-up for clock_hz (fixed_sha256, clock_hz); the
                       board's option registers are read only to show they are the board's defaults, so not in it
  interrupt and DMA producer settings: those of the ISR stress test, whose rows are version 1's records
                       (archive v1), which no measure id covers; the version 2 benchmark has no interrupt load

Not in it, on purpose: the record's schema (rb-bench/2 and /3 differ only in whether the option registers were read,
which changes no number), the language, the library and what it offers (timers: the operations it has, its
counter's width, periodic timers; they are the library's, not the method's), its adapter and pins, the commit measured at, the time, the
measured values themselves, the board's option registers (checked to be the board's defaults). Two records with the
same fixed image and toolchain and the same settings have the same id; a change of the harness's bytes, the
toolchain or a setting gives a new one. Shown as "m-" and 12 hexadecimal digits."""
import hashlib
import json

FIELDS = ("result_version", "toolchain_image", "code_location", "clock_hz", "runs", "scenarios", "lens", "offsets",
          "overhead_subtracted", "far_bytes", "fixed_sha256", "boot_image_sha256", "passes", "layout",
          "blocks", "block_size", "ns", "mode")


def measure_id(rec):
    m = {k: rec[k] for k in FIELDS if k in rec}
    if rec.get("images") and all(isinstance(im, dict) and "place" in im for im in rec["images"]):
        m["placements"] = sorted(im["place"] for im in rec["images"])
    return "m-" + hashlib.sha256(json.dumps(m, sort_keys=True).encode()).hexdigest()[:12]
