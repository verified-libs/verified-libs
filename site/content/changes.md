# Change log

What changed in how the ring buffer benchmarks and tests are made, newest first, and which numbers each change touched.

Changes that concern every kind of library are here too. A kind's own changes are at the foot of its method page
([all kinds](kinds.md)). The ring buffers' method is on [its own page](method.md).

## January 2027

- <span id="log-2027-01-02-spscring"></span>**2027-01-02, polycratia spscring `f6e9d97` to `c68f8a5`.** New is `try_front`, a look
  at the next element in place; the [wrap check](method.md#wrap-check) compares it with the pop that follows: pass. The images are the
  same, so no board was run again: speed and stress results are those of `f6e9d97`. No number changes.

## December 2026

- <span id="log-2026-12-30-lockfree-3-0-2"></span>**2026-12-30, DNedic lockfree 3.0.1 to 3.0.2.** `mpmc::Queue` has a new algorithm: one push or pop
  takes 2.2 to 3.7 times the cycles. Flash 244–256 → 416–476 bytes, RAM 1,036 → 1,172 bytes. `spsc::RingBuf`: up to 12 %
  more cycles, flash 440–508 → 460–524 bytes. `spsc::BipartiteBuf`: the same code in what we build. All tests ran again.
  The two faults fixed in 3.0.2: [finding](../../verify/findings/lockfree-mpmc-full-empty/README.md).
- <span id="log-2026-12-30-not-shown"></span>**2026-12-30, Fewer rows in the tables, the comparison and the counts.** No other number changes.
- <span id="log-2026-12-29-ranges"></span>**2026-12-29, Ranges in the notes of the results page counted again.** They had not followed the
  tables. No measurement changed.
- <span id="log-2026-12-29-not-shown"></span>**2026-12-29, Fewer rows in the tables, the comparison and the counts.** No other number changes.
- <span id="log-2026-12-28-not-shown"></span>**2026-12-28, Fewer rows in the tables, the comparison and the counts.** No other number changes.
- <span id="log-2026-12-27-shorter-texts"></span>**2026-12-27, Shorter texts on the site**, and this change log on a page of its own. No result changed.
- <span id="log-2026-12-27-not-shown"></span>**2026-12-27, Fewer rows in the tables, the comparison and the counts.** No other number
  changes.
- <span id="log-2026-12-27-records-that-do-not-rebuild"></span>**2026-12-27, Records that do not rebuild with the plain command.**
  Since release-53 (2026-12-26), built without `-ffreestanding`, 88 of the ring buffers' speed records no longer rebuild
  from a release tree. The reproduce page now says
  [how to rebuild them](reproduce.md#records-that-do-not-rebuild-from-a-release-tree); each of the 88 has been
  rebuilt that way. No number changed.
- <span id="log-2026-12-26-lfrb-4-1-0"></span>**2026-12-26, QuantumLeaps LFRB 4.0.2 to 4.1.0.** Its block numbers are now
  its own block calls, new in 4.1.0; before, loops over single calls. 64 bytes: 42.32 to 79.91 → 2.80 to 12.24
  cycles per byte. Flash 256 to 276 → 484 to 524 bytes, RAM 140 as before. Push and pop moved by 2 cycles at most. The
  stress tests and host checks ran again: no error.
- <span id="log-2026-12-26-measured-again"></span>**2026-12-26, micoring's single-context form measured again**, built
  without `-ffreestanding` ([toolchain](method.md#toolchain)). Cache on, mean over the placements: push 6 to 32 % fewer
  cycles, pop 13 % fewer to 1 % more, 64 bytes 1 % fewer to 2 % more. Cache off, push: 1 % (nRF5340), 10 % (G474), 13 %
  (H723), 22 % (Pico 2) more; 6 and 7 % fewer on the Cortex-M0+. Same code size.
- <span id="log-2026-12-24-freestanding"></span>**2026-12-24, The compiler flag `-ffreestanding` is described**
  ([toolchain](method.md#toolchain)). Without it some one-byte calls, micoring's single-context push among them, can take
  fewer cycles than shown that day. No number changed.
- <span id="log-2026-12-23-micoring"></span>**2026-12-23, micoring 1.0.0 to 1.0.1; five rows instead of two.** New: three
  SPSC modes, and zero-copy timed in all five. In the two old rows blocks are now copied with `memcpy`:
  36.8 to 131.4 → 3.4 to 13.6 cycles per byte; push and pop moved by -3 to +5 cycles. Flash 564–672 → 704–1072 bytes
  (single-context), 724–832 → 872–1296 (atomic SPSC).
- <span id="log-2026-12-22-halves"></span>**2026-12-22, A value exactly halfway between two shown numbers is rounded up**
  on the results page too. Two cells of its speed table change by one in the last digit. No measurement changed.
- <span id="log-2026-12-21-isr-one-day"></span>**2026-12-21, Stress campaigns of one day with the same library version are
  counted together.** Cells on five boards counted 13 runs instead of 9, still without an error.
- <span id="log-2026-12-15-results-records"></span>**2026-12-15, The results page reads the newest records, as the
  comparison does.** Cells on the Pico 2 move by one cycle: DNedic `spsc::RingBuf` push 83 → 84, RT-Thread with interrupt lock push 58 → 59. No measurement changed.
- <span id="log-2026-12-15-contract-crates"></span>**2026-12-15, The contract check builds each Rust library from its own
  crate.** Since the change below it had stopped before checking any library. No shown result changes.
- <span id="log-2026-12-15-rust-crates"></span>**2026-12-15, Each Rust library is built as its own crate**; before, all in
  one. The numbers of the pools and the timers are the same.
- <span id="log-2026-12-15-record-copies"></span>**2026-12-15, Each configuration has its own copy of its records** under
  its library, with the SHA-256 of the whole record ([records](../../records/README.md)). No number changes.
- <span id="log-2026-12-14-updates"></span>**2026-12-14, polycratia spscring `2cf940c` to `f6e9d97`.** Its images are the
  same. pxq on the Pico 2: 17 stress runs shown, before 21.
  Speed measured again in the same runs: the Pico 2's 50 configurations move by −1.0 to +1.4 %, its usual spread with the
  cache on; on the five other boards the same.
- <span id="log-2026-12-13-genmc-labels"></span>**2026-12-13, Three GenMC results named an older commit in their label**:
  rigtorp SPSCQueue, polycratia spscring and QuantumLeaps LFRB. Run again with the right one: pass, with 1136, 6132 and 7118
  executions as before.
- <span id="log-2026-12-13-size-step"></span>**2026-12-13, Code and RAM of every configuration come from one size step**
  (tools v1.17.1). 15 configurations get a size for the first time; of 39 with an earlier one 33 are the same. rigtorp
  `SPSCQueue`: RAM 64 bytes less, flash 12 to 48 more. Five others move by 4 bytes of flash on some boards.
- <span id="log-2026-12-12-one-core-mpmc"></span>**2026-12-12, MPMC on one core measured, MPSC and SPMC again**, for
  DNedic's `mpmc::Queue`, lwrb with a PRIMASK lock and pxq
  `Topology::MPMC`: 8 runs per board and mode, 0 errors in every valid run. DNedic's is no longer listed on the two
  Cortex-M0+ boards: it does not link there.
- <span id="log-2026-12-11-bip-buffers-all-boards"></span>**2026-12-11, DNedic
  `spsc::BipartiteBuf` on all six boards**: speed, and the ISR stress test with 17 runs per board and 0 errors. On four
  boards the option registers were read after the series, as each record notes. No other number changes.
- <span id="log-2026-12-10-pico2-cross-core-locks"></span>**2026-12-10, pxq's six `Topology::CrossCore` lock forms on the
  Pico 2's two cores**: 24 runs, 8 per mode, 0 errors; four have speed rows. First results of the bip buffer above,
  whose block call moves one contiguous region and can move fewer elements than asked.
- <span id="log-2026-12-10-order-check-words"></span>**2026-12-10, Each two-interrupt count names the order check that
  ran** ([stress test](method.md#isr-stress-test)). No number changes.
- <span id="log-2026-12-10-supported-configurations"></span>**2026-12-10, The comparison also lists configurations a
  library documents before we measure them** (56, "Supported, not tested"), and each configuration only on the boards it
  applies to. No number changes.
- <span id="log-2026-12-10-g474-exact"></span>**2026-12-10, The two-interrupt test on the NUCLEO-G474RE under the exact
  order check**: pxq's `MPMC`, `MPSC` and `SPMC`, RIOT `tsrb` and DNedic's `mpmc::Queue`, 8 runs each, 0 errors.
  These counts replace the earlier ones. From tools v1.7 the control is our own single-producer queue.
- <span id="log-2026-12-10-one-row-one-configuration"></span>**2026-12-10, The comparison has one row per measured
  configuration, every cell from its own result file** (48 rows, before 38). Results outside a configuration's documented
  use are no longer shown, nor is benchmark version 1. No count that is still shown changes.
- <span id="log-2026-12-09-two-cores-pointer"></span>**2026-12-09, The stress column shows a two-core configuration's
  two-core count**: pxq's `Topology::CrossCore`, 0 errors in 13 runs, and in 46 with `OneCoreLock`. No number changes.
- <span id="log-2026-12-09-spmc-order-check"></span>**2026-12-09, The one-core SPMC order check: its limit, and an exact
  check** (tools v1.4.1). The earlier check does not see a reorder of 129 places or more and calls a legal gap of 128
  an error: 3 false ones on the nRF5340, 0 under the exact check. The other SPMC counts
  of 2026-12-01/02 and 2026-12-09 are under the earlier one.
- <span id="log-2026-12-09-stress-night"></span>**2026-12-09, The lock form of lwrb, and
  Nordic `nrf_ringbuf`, in the ISR stress test**: 13 runs per board, 0 errors. Two interrupts: 0 errors but the 3 false
  ones above; control caught in 1020 of 1024 runs. The counts are in `records/campaign/`, the runs' records not in the
  release.
- <span id="log-2026-12-09-phone"></span>**2026-12-09, The comparison pages are shorter on a phone**; the details are in
  each row's "more". No number changes.
- <span id="log-2026-12-09-results-per-configuration"></span>**2026-12-09, A result stands only on the configuration and
  mode it was measured on.** Other cells say "tested on" or "not tested". No number changes.
- <span id="log-2026-12-09-mp-modes"></span>**2026-12-09, Speed of four more modes** on the six boards: pxq's
  `Topology::CrossCore` with MPSC and with SPMC inside, lwrb with a PRIMASK lock. The option registers were read right after this series, not before. No other number changes.
- <span id="log-2026-12-08-row-texts"></span>**2026-12-08, Each fact stands once per row** of the comparison. No number
  changes.
- <span id="log-2026-12-08-own-rows"></span>**2026-12-08, A row of ours (references, controls, mutants) shows the newest
  tools version that rebuilt its records.** No number changes.
- <span id="log-2026-12-08-branches"></span>**2026-12-08, One branch per library**, one for the tools and one for the site;
  each release joins them (`LAYOUT.md`). A row names the tools version its library last passed its checks on. Whether the
  release tree builds a record's images is read from the record's ledger line ([reproduce](reproduce.md)). No number changes.
- <span id="log-2026-12-06-contract-blocks"></span>**2026-12-06, The [contract
  check](method.md#one-core-contract-check) judges blocks and zero-copy calls too.** Until then an error in the bytes of a
  block could pass. Every configuration keeps its verdict. The trial count of rigtorp `SPSCQueue` changes: 106,246 → 107,068.
- <span id="log-2026-12-06-new-rows"></span>**2026-12-06, More configurations**, among them pxq `Topology::CrossCore`. No other number
  changes.
- <span id="log-2026-12-06-additions"></span>**2026-12-06, A record stands without a rebuild if the sources only gained
  files or lines at the end of their tables.** No longer needed since 2026-12-08. No number changes.
- <span id="log-2026-12-06-xcore-rebuild"></span>**2026-12-06, The ten two-core stress records of pxq on the Pico 2 rebuild
  with the public instructions**, byte for byte. From 2026-12-04 they had not. No number changes.
- <span id="log-2026-12-05-wrap"></span>**2026-12-05, The [wrap check](method.md#wrap-check) is new**
  ([results](wrap.html)). No other number changes.
- <span id="log-2026-12-04-capabilities"></span>**2026-12-04, What each library offers is read by one rule**
  ([capabilities](method.md#capabilities)). The two-core cell no longer says "single-core design" where a documentation
  says nothing: it says "not stated", "no" or names the other configuration. No number changes.
- <span id="log-2026-12-04-xcore"></span>**2026-12-04, pxq's two-core form `Topology::CrossCore<Topology::SPSC<>>` (1.7.0)
  in the ISR stress test on the Pico 2**: 34 runs, 0 errors. No other number changes.
- <span id="log-2026-12-02-rebuild-parts"></span>**2026-12-02, A record of a campaign run in parts rebuilds with the
  settings of its run**; the 18 of the SAM D20 of that day match byte for byte. No number changes.
- <span id="log-2026-12-02-rb-campaign"></span>**2026-12-02, QuantumLeaps LFRB 4.0.2, rigtorp SPSCQueue v2.0.1, polycratia
  spscring `2cf940c7`.** rigtorp and polycratia were measured again; the others'
  images are the same. The stress results shown are now of 2026-12-01/02, with pxq 1.7.0, before of 2026-11-21/22.
- <span id="log-2026-12-01-two-cores"></span>**2026-12-01, The marks for two cores and concurrency follow each library's
  documentation, not its build.** "Documented for two cores": 13 rows → 10. No statement on concurrency, no verdict:
  the contract check reads 33 pass, 2 fail, 2 observed, before 34 and 3. GenMC: 12 libraries, before 10. Arduino
  SafeRingBufferN: LGPL-2.1-or-later. No measured number changes.
- <span id="log-2026-12-01-genmc-pxq"></span>**2026-12-01, pxq 1.7.0 is model-checked** as two cores, in its atomics build
  and its thread-analysis read mode; the volatile build on M0/M0+/M23 is not. The contract check passes both builds with the
  same trial counts. No number changes.

## November 2026

- <span id="log-2026-11-29-pxq"></span>**2026-11-29, pxq 1.7.0.** The configurations whose images changed were measured again
  on the NUCLEO-G474RE, nRF5340 DK, NUCLEO-H723ZG and Pico 2 (SPSC: 4 bytes more flash). Its stress rows stayed at v1.5.0
  until 2026-12-02. lwrb's contract trials changed with v3.4.0, 405,151 → 147,161, pass both times.
- <span id="log-2026-11-29-dma-cache"></span>**2026-11-29, The H723's cached DMA test also runs pxq's
  `Topology::CacheAligned<SPSC<>>`** ([report](../../reports/2026-11-17-dma-producer.md#pxq-170-cachealigned)).
- <span id="log-2026-11-28-scope"></span>**2026-11-28, This repository publishes what is needed to trace and repeat a
  number.** The decision log, the plans and five report pages no number rests on were removed; earlier commits still hold
  them. Links to documents that are no longer published lead here.
- <span id="log-2026-11-27-host-file"></span>**2026-11-27, A recorded fix may add a host-side script** that a series' commit
  did not have, named with its contents, reason and control in `records/host-fixes.json`. A change to what is built still
  needs a rebuild that matches byte for byte. First use: the [pools](method-pools.md#log-2026-11-27-isr).
- <span id="log-2026-11-26-v3"></span>**2026-11-26, [Method version 3](method.md#method-version-3).** Clocks and wait states
  by one rule: the NUCLEO-H723ZG runs at 520 MHz, before 64. Option registers are in every record. The nRF5340 and the H723
  were measured again; the H723's archived records are not comparable. The other boards' numbers stand. A median beside
  the mean was left out: it needs every benchmark again.
- <span id="log-2026-11-25-parallel"></span>**2026-11-25, Several boards run at the same time**, after a proof that the
  numbers are the same ([report](../../reports/2026-11-26-parallel-runs-proof.md)). The Pico 2 still writes its flash alone:
  the proof did not test it.
- <span id="log-2026-11-23-host-fixes"></span>**2026-11-23, A fix of how runs are read or recorded does not start a new
  series.** Each is listed in `records/host-fixes.json` with its control.
- <span id="log-2026-11-23-far-call"></span>**2026-11-23, A far call for every library**: each lies at least 4 KB from the
  code that calls it (6144 bytes in the published series). In the
  [first run](../../reports/2026-11-23-bench-v2-first-run.md) a far call cost 6 to 10 cycles more on the Cortex-M7, so
  version 2 is not comparable with version 1 there.
- <span id="log-2026-11-23-v2"></span>**2026-11-23, Benchmark version 2 published, version 1 archived.** The pages show
  version 2; version 1's records stay linked.
- <span id="log-2026-11-22-same-image"></span>**2026-11-22, A record stands as long as its image does**: the published tree
  must build the image it was measured from, byte for byte, and run and judge it the same way. For the CRC kind since
  2026-11-24, the pools since 2026-11-26, the concurrency series since 2026-11-27.
- <span id="log-2026-11-22-v2-bench"></span>**2026-11-22, Benchmark version 2**: one image per configuration, at eight
  placements ([benchmark](method.md#benchmark)). Numbers are per placement and shown as ranges.
- <span id="log-2026-11-22-lwrb"></span>**2026-11-22, lwrb v3.4.0.** Single bytes go through
  `lwrb_write_byte`/`lwrb_read_byte`. Every test ran again at one commit
  ([report](../../reports/2026-11-22-lwrb-v3.4.0-rerun.md)).
- <span id="log-2026-11-19-v1"></span>**2026-11-19, Version 1 published**, its method frozen on 2026-11-18.
- <span id="log-2026-11-17-control"></span>**2026-11-17, The control is not made easier to catch.** The stress test's reach
  is measured and shown, not tuned.
- <span id="log-2026-11-15-new-series"></span>**2026-11-15, A changed method starts a new series.** Numbers of different
  method versions are not mixed in one table.
- <span id="log-2026-11-14-memcpy"></span>**2026-11-14, Every library uses the same `memcpy`**, the C library's, so a
  difference is the library's own.
- <span id="log-2026-11-13-no-rank"></span>**2026-11-13, No ranking.** The comparison sorts and filters; it does not rank.

## The longer entries

The entries up to 2026-12-26 were longer. Their full text, with every old and new number per board, is in the
[method page of release-54](https://github.com/verified-libs/verified-libs/blob/release-54/site/content/method.md#change-log).
