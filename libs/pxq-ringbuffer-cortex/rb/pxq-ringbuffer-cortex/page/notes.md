<!-- vl-note 000010 N1 -->
- **[N1]** pxq up to 1.5.0 uses `volatile` for its documented contract (ISR ↔ main
  loop on one core). Under the C11 model that is a data race by definition, so
  it was checked against its contract (the one-core contract check), not with
  the plain C11 check. From 1.6.0 its shared indices are relaxed atomics on
  Thumb-2 (Cortex-M3/M4/M7/M33) and on hosts; `volatile` stays on
  Cortex-M0/M0+/M23 only (pxq's change log). The contract check builds the
  library for the lab host, where the default is the atomics build; on
  2026-12-01 every pxq configuration was checked at 1.7.0 in both builds
  (the volatile one with `RB_ATOMIC_INDEX=0`, the code of Cortex-M0/M0+/M23):
  pass, with the same trial counts. On the two Cortex-M0+ boards the
  volatile build is in the ISR stress test (at 1.7.0 since the campaign of
  2026-12-01/02).
  Since 2026-12-01 the atomics build of 1.7.0 is model-checked with GenMC as
  two cores, in the library's thread-analysis read mode (two 16-bit loads;
  GenMC cannot explore the default one-load read); the volatile build is not
  model-checked ([GenMC](verify/genmc/README.md)).
<!-- vl-note 000050 N5 -->
- **[N5]** pxq 1.4.0 copies blocks with an element loop instead of `memcpy`. That
  makes the single-byte pop faster (31 → 20 cycles) but 64-byte blocks about
  2.2× slower (3.1 → 6.8 cycles/byte with code in flash, about 3× slower from
  SRAM). The unreleased 1.4.1 (`fix/word-copy`, `01f54417`) uses the loop up
  to 8 bytes and `memcpy` above. It measured 17 / 20 for one byte and 3.0
  cycles/byte at 64 bytes. Which version is faster depends on the C library's
  `memcpy`: with ST's toolchain it is a byte loop. Linked against newlib's
  byte-loop `memcpy` stub (as ST ships it), 1.4.0 is the fastest of the three
  from 16 bytes up (64 bytes, flash -O2: 1.3.2 575 / 575, 1.4.0 465 / 402,
  1.4.1 566 / 564 cycles). See
  [the 2026-11-08 report](reports/2026-11-08-pxq-1.4-night-run.md).
<!-- vl-note 000060 N7 -->
- **[N7]** pxq ⚠: the configurations in the tables are its plain topologies
  (`Topology::SPSC<>`, and `MPSC<>`, `SPMC<>`, `MPMC<>`, which mask
  interrupts), which its documentation gives for one core. With the
  producers or consumers of the locking ones on the Pico 2's two cores they
  give errors, and reserve/commit starves (not counted: not a documented
  use; see
  [the validation report](reports/2026-11-17-mp-per-library-validation.md)).
  For two cores pxq documents `Topology::CrossCore<...>` since 1.7.0 (with
  a lock that excludes the other core where a side is locked). Its
  `CrossCore<SPSC<>>` form, one side on each of the Pico 2's cores, ran the
  ISR stress test's rotation on 2026-12-04 (34 runs, its own image): 0
  errors in 43,532,524 values in the two-core modes and 0 in 31,954,888 in
  the one-core modes; the control was caught in every run
  ([report](reports/2026-12-02-rb-campaign.md), records in
  [`records/stress/2026-12-03-two-core/`](records/stress/2026-12-03-two-core/)).
  The model check runs it as two threads. Its speed is timed in benchmark
  version 2 as a configuration of its own, `pxq Topology::CrossCore` (one
  caller at a time; the speed table above, and the comparison's two-core
  view).
  On the NUCLEO-H723ZG its indices share a cache line with its data; a DMA
  can only use it in non-cacheable memory
  ([DMA report](reports/2026-11-17-dma-producer.md)). That holds for the
  configurations of the tables (pxq's default layout). From 1.7.0 pxq
  documents a layout for DMA in cacheable memory, `Topology::CacheAligned`:
  with it the H723's cached DMA test gave 0 errors (2026-11-29, the report's
  dated note). The two-core runs and the two-interrupt rows in the tables
  are of 1.7.0 (the campaign of 2026-12-01/02).
<!-- vl-note 000070 N8 -->
- **[N8]** pxq ⚠, blocks: the benchmark links every library with
  newlib-nano, named on the linker's command line only
  (`--specs=nano.specs`). pxq's README says it recognises newlib-nano only
  when that option is on the compiler's command line too, and that
  `RB_COPY_LOOP_MAX` should otherwise be set to a large value; this build
  does neither. So on the Thumb-2 boards (nRF5340, G474, H723, Pico 2) its
  `push_n`/`pop_n` copy blocks of more than 8 elements with newlib-nano's
  `memcpy`, a byte loop behind a call, the same `memcpy` the other
  libraries get; on the Cortex-M0+ boards it always uses its element loop.
  pxq's own table (nRF5340, 64 one-byte elements, newlib-nano) gives 366
  cycles with the loop and 381 with `memcpy`, about 4 %. No number here is
  changed; the build is listed for the next method version.
<!-- vl-note 000080 N10 -->
- **[N10]** The MPSC, SPMC and MPMC modes and the reserve/commit calls were also
  model-checked with GenMC (2026-12-13, two threads), with an ideal lock in place
  of the configuration's lock; a lock's own implementation is not model-checked.
