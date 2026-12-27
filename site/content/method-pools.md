# Method: how fixed-block memory pools are measured and checked

<!-- written by site/kinds_page.py: opening -->
The method of one of the six kinds of library so far ([all kinds](kinds.md));
the other kinds': [embedded ring buffers](method.md), [CRC
calculation](method-crc.md), [software timers](method-timers.md), [Protocol
Buffers encoders and decoders](method-protobuf.md) and [the cryptographic
primitives](method-crypto.md).
<!-- end of opening -->

The numbers are on the [results page](results-pools.md) and the
[comparison page](compare-pools.html). The details, the host checks' output
and the sizes from the cross builds are in
[`kinds/pools/README.md`](../../kinds/pools/README.md); what changed in the
method, in the [change log](#change-log). This page says what
they add up to.

## What a pool is here

A library that hands out blocks of one size from storage fixed at start,
with `alloc` (a block, or none left) and `free`. Each configuration is one
pool of one block size behind one small interface
([`kinds/pools/pool.h`](../../kinds/pools/pool.h)): `init`, `alloc`, `free`,
the region the blocks lie in and the alignment the library promises (taken
from its code). One shape is measured: **32 blocks of 32 bytes**. A
library whose pool is not of one block size, or that cannot be built
without its kernel, is left out, with the reason in the kind's README
("Left out").

## Use from interrupts

**The numbers of these pages are of one context:** no interrupt calls a pool
while it is timed. Whether a pool stays correct when an interrupt calls it
is tested by a series of its own, the concurrency series
([change log](#log-2026-11-27-isr); records under
[`records/pools-isr`](../../records/README.md)). What it observed is in
each board's fold-out "Use from interrupts" on the
[results page](results-pools.md) and in a column of the
[comparison page](compare-pools.html); it is part of no score.

- **What it asks.** An interrupt calls `alloc` or `free` on the same pool
  while the main context is inside its own `alloc` or `free`. Is a block
  then handed out twice, or lost? Is the pool's state corrupted, or an
  answer given that no order of the calls gives? And, where a
  configuration takes interrupts off, how long does an interrupt wait?
- **How, on the boards.** SysTick is a one-shot interrupt, armed d cycles
  before main's call, for d = 1, 2, 3 … until the interrupt has come after
  the call 16 times in a row: so the interrupt comes at every cycle of the
  call. This is done for:
  - seven start states (0 to 32 blocks held);
  - main's alloc or free;
  - five patterns of the interrupt's calls;
  - four arrangements of the free list;
  - the cache off and on.

  Every trial is judged by the same code as the host check
  (`kinds/pools-isr/verdict.h`). The record also says which instructions
  of the configuration's code an interrupt came at.
- **On the host,** the same trials with an interrupt at every instruction
  (x86 single-step). CMSIS-RTX's LDREX/STREX variant, which the
  Cortex-M4, M7 and M33 boards run, is checked there on a model of the
  exclusive monitor.
- **Each library as it documents itself** (`kinds/pools/claims.tsv`), in
  three classes:
  - *within its documentation:* passed, or a finding;
  - *outside its documentation:* the library documents no use from
    interrupts, or only with a lock it is not built with. It was run all
    the same and is never called failing. Its results are not shown: a
    library is tested only in the use its documentation covers, and its
    cell says "not applicable" ([change log](#log-2026-12-12-not-applicable));
  - *ours:* our reference with interrupts off.
- **C_Allocator twice.** Its one-context numbers are of the build with no
  lock (`ALLOC_LOCK_NONE`, the library's default on a bare-metal
  toolchain), which is *outside its documentation* here. The series also
  ran a build of its own with the library's lock option
  `ALLOC_LOCK_CMSIS_RTOS2`, *within its documentation*. That build:
  - is built against CMSIS 6 headers, with no kernel linked, and with
    `-D__PROGRAM_START=_start`, as CMSIS sets it for picolibc;
  - only saves PRIMASK and masks interrupts in the lock;
  - ran in a bundle of its own (bundle 301), with the three controls again.

  It is not timed in one context.
- **Controls.** On every board, three builds of ours must be caught:
  - our reference without a lock;
  - two builds with interrupts on again too early, in `alloc` and in `free`.

  A board whose controls were not all caught has no records.
- **The interrupts-off time.** It is read in the same sweep: when the
  interrupt runs, it reads how many cycles ago SysTick ran out. The
  largest such latency of a configuration, less the smallest of the
  reference without a lock in the same image, is the longest an interrupt
  waited because the configuration had interrupts off. It is for this
  pool shape and these calls, cache off and on; it is not a bound for
  every use.
- **What it cannot show:**
  - more than one core;
  - a thread waiting for a block (the pools run without their kernels);
  - two interrupts in one call, or nested interrupts;
  - another compiler or optimisation level.
  - on some cores, the one instruction right after a library turns
    interrupts on again. Whether the sweep reaches it depends on the core
    family, as the coverage of our controls showed:
    - Cortex-M0+ (NUCLEO-G0B1RE, SAM D20 Xplained Pro) and Cortex-M7
      (NUCLEO-H723ZG): yes, an interrupt landed on it;
    - Cortex-M4 (NUCLEO-G474RE) and Cortex-M33 (nRF5340 DK): no, an
      interrupt pending there was taken only after it.

    The architecture allows both (Armv7-M B5.2.3, Armv8-M B3.18). The host
    check, which takes the interrupt at the unmask itself, covers that
    instruction. Every record lists, per function of the configuration, the
    instructions that no interrupt landed on (`coverage`, `per_function`,
    `unreached`), so for each row a reader can see what the sweep did not
    reach.
  - on the Raspberry Pi Pico 2 with the cache off, the later part of a long
    call. The sweep moves the interrupt up to 4,096 cycles after it is armed,
    and there about 1,200 of those come before the call. So a call longer
    than about 2,900 cycles is interrupted only in its first part. Of the
    first series' calls, Contiki-NG's longest (a mean of up to 7,436 cycles)
    and perhaps C_Allocator's (up to 2,539) are that long. On every other
    board the longest call with the cache off is 1,132 cycles. The record's
    coverage per function (`unreached`) names the instructions no interrupt
    landed on.

  It is not a proof: a trial covers the states it tried.

What the timed series shows about locking: the **lock as built**, the
library's own code around a call in the build measured (interrupts off,
LDREX/STREX, an atomic bitmap, or none), and its cost in cycles, which is
part of every number. Our own row "reference free list, interrupts off"
gives the price of the simplest lock on each core.

## What is measured

One image per configuration and placement, under method version 3
([change log](method.md#log-2026-11-26-v3): each board at the clock of the vendor's start-up
code or template, with the fewest flash wait states its manual allows at
that clock, and the board's option registers recorded with every record). In each image the board's `time_call()`
counts the cycles of every call, less the board's counter-read overhead.
After one timed `init`, six scenarios, with the cache off, then on:

| Scenario | What is timed |
|---|---|
| `pair` | 256 times alloc, then free of the same block, the pool almost empty |
| `pair_full` | the same with 31 of the 32 blocks held |
| `fill_drain_lifo` | 8 times: 32 allocs, then 32 frees in reverse order |
| `fill_drain_fifo` | 8 times: 32 allocs, then 32 frees in the order of the allocs |
| `mixed` | 512 calls from a fixed seed, the pool between 25 % and 75 % full |
| `empty` | 256 allocs on an exhausted pool (each must fail); no free |

A number on the pages is the mean of a scenario's calls (the first call
included) as the range over **eight placements** of the code (the same
configuration built eight times with its code moved by 0, 4 ... 28
bytes), first pass. Each image runs in two passes. Two rows differ only
where their ranges do not overlap: where the code lies can move a number
more than repetition does ([CRC method](method-crc.md), "What the
placements show").

**Bytes**, measured in the board images themselves: each image's link map
is compared with that of a null image (the same harness and reference with a
pool that does nothing), so the harness, the reference and the start-up code
count for no configuration ([README](../../kinds/pools/README.md), "Sizes").
Flash: the library's and the adapter's code and constant data at `-O2`.
RAM: what the pool needs beyond the 32 blocks of 32 bytes and the canaries
around them (1056 bytes, the same for every library): its control data and
any overhead per block.

## Compiler flags

In our tools from v1.21.42 on, the C libraries and our adapters are compiled
without `-ffreestanding`; in earlier versions with it. C++ and Rust code is
without it in every version. With the flag GCC calls `memcpy` even to copy
one pointer, as RIOT memarray does on the Cortex-M4, M7 and M33: once in each
free, and in its init once for each block. A record names the commit of our
tools that it was measured with. The version at a row can be a newer one: it
is the one its library last passed our checks with.

On 2026-12-26 the cycles and bytes of RIOT memarray on the nRF5340 DK, the
Pico 2, the NUCLEO-G474RE and the NUCLEO-H723ZG are from builds without the
flag. On the two Cortex-M0+ boards its image is the same byte for byte either
way, so its records there stand. The cycles and bytes of the other C
libraries are from builds with the flag, as are the records of the interrupt
series. We built every configuration both ways and compared the images. The
other libraries' are the same byte for byte, but for pool-allocator's and
ThreadX's. In those two only the code of the set-up differs. So their init
can take other cycles than shown, and their flash be a few bytes less; alloc
and free are the same code. They were not measured again.

## What is checked on every call

Every call is checked on the board, outside the timed window, as in the
host test:
- `alloc` gives a block exactly when fewer than 32 are held, and none when
  all 32 are;
- the block lies in the pool's region, at the promised alignment, and is
  not one already held;
- each holder writes a pattern of its own into its block and finds it
  intact at the free, which catches overlapping blocks;
- canary words before and after the pool's memory are intact after every
  call;
- all blocks come back at the end.

A fault stops the run's result from counting: a run with a fault gives no
run file, and a configuration without every run gives no record.

## The reference, and our row

**The reference free list** ([`adapter_ref.c`](../../kinds/pools/adapter_ref.c)):
a singly linked list threaded through the free blocks, no lock, one load
and one store per operation. It is ours, not a library, and has three
parts:
- *the baseline* of every image, timed in the same image as the
  configuration, and shown as the last row of every table;
- *the reference* of the host test: the same random sequence must give the
  same answers (a block or none, and the count held);
- *the control*: four broken builds of it (a block handed out twice, a
  block lost, a write outside the pool, a misaligned block) must fail the
  host test, and do.

**Our row with interrupts off**: the same list with interrupts off
(PRIMASK) around each call, a configuration of its own, labelled "not a
library" in every row. It is scored like any row on the comparison page,
and the filter "Kind of row" takes it out.

## The libraries and their versions

The set, the pins and the licences are in the kind's README ("The set");
the libraries are fetched at the commits in
[`kinds/pools/libs.lock`](../../kinds/pools/libs.lock), never copied into
this repository.

## Checked on the host

Before any board, on the host ([README](../../kinds/pools/README.md),
"The host test, and that it can fail"):
- **The host test**: for every configuration, 64 random sequences of
  20 000 calls and the board's scenario patterns, with the checks above
  after every call. The four broken builds of the reference must fail it.
- **ASan and UBSan** over the same test, for the C and C++ code.
- **CBMC on the reference**: for 4 blocks and every sequence of 8 calls,
  the free list is exactly the blocks not held, without repeats; the two
  broken builds of the list are refuted.
- **Miri** on the Rust adapters: atomic-pool's test passes; heapless's
  board path is Arm assembly, which Miri cannot run.

**Where the host differs from the boards.** Some code runs only on the
boards, and there the per-call checks of the bench image are its only
test: CMSIS-RTX's LDREX/STREX variant (Cortex-M4, M7 and M33), heapless's
LL/SC stack, and atomic-pool's single-core path on the Cortex-M0+. The
README lists every such difference per row.

## What the placements show

<!-- text:pools-placements -->

The figures in this section are those of the first series
([report](../../reports/2026-11-26-pools-first-series.md)), from the records
under [`records/pools`](../../records/README.md); those of atomic-pool;
heapless pool, BoxPool; lwIP memp and MemoryPool Fixed are from their
records of 2026-12-13 on the nRF5340 DK, the Raspberry Pi Pico 2 H, the
NUCLEO-G474RE and the NUCLEO-H723ZG; C_Allocator fb_allocator's, CMSIS-RTX
osRtxMemoryPool's, Contiki-NG memb's, ETL etl::pool's and ThreadX block
pool's are from their records of 2026-12-13 on the nRF5340 DK, the Raspberry
Pi Pico 2 H and the NUCLEO-H723ZG; memx's are from its records of 2026-12-18
on the nRF5340 DK, the Raspberry Pi Pico 2 H, the NUCLEO-G474RE, the
NUCLEO-H723ZG, the NUCLEO-G0B1RE and the SAM D20 Xplained Pro; those of
pool-allocator, hash; pool-allocator, hash, volatile; pool-allocator, linear
and pool-allocator, linear, volatile are from their records of 2026-12-17 on
the nRF5340 DK, the Raspberry Pi Pico 2 H, the NUCLEO-G474RE, the
NUCLEO-H723ZG, the NUCLEO-G0B1RE and the SAM D20 Xplained Pro; RIOT
memarray's are from its records of 2026-12-25 on the nRF5340 DK, the
Raspberry Pi Pico 2 H, the NUCLEO-G474RE and the NUCLEO-H723ZG.

**The measurement repeats, but for one board.** On five of the six boards
every mean of the series is the same in both passes, and the baseline
measures the same in every image of a board. On the Raspberry Pi Pico 2 H,
107 of 6144 means differ between the passes, all of them a configuration's
and with the cache on, by at most 9.1 % (CMSIS-RTX osRtxMemoryPool, `init`);
the shortest call is the same in both passes in 105 of the 107. The tables
show the first pass.

**A mean includes the first call.** Each scenario's mean is over all its
calls, the first included. Per image the baseline runs first, then the
configuration; each with the cache off, then on; each time `init`, then the
six scenarios in the order of the table under "What is measured"
(`kinds/pools/bench/main.c`, `run_all`). The first call adds at most 12.6 %
to a mean on the Raspberry Pi Pico 2 H (C_Allocator fb_allocator, `pair`
alloc with the cache on: a first call of 1760 cycles in a mean of 60), at
most 2.0 % on the NUCLEO-H723ZG, and less than 1 % on the other four boards.

**Where the code lies moves the numbers more than repetition does.** The
same configuration, built eight times with its code moved by 0, 4 ... 28
bytes, gives different means. With the cache off the largest spread over the
eight placements, `init` aside, is 154 % on the nRF5340 DK, 7 % on the
Raspberry Pi Pico 2 H, 37 % on the NUCLEO-G474RE, 15 % on the NUCLEO-G0B1RE
and 593 % on the NUCLEO-H723ZG (pool-allocator, linear, volatile,
`fill_drain_lifo` free: 149–1033); on the SAM D20 Xplained Pro it is 0,
every figure the same at all eight placements. With the cache on it is at
most 11 % on the nRF5340 DK, 6 % on the Raspberry Pi Pico 2 H, 45 % on the
NUCLEO-G474RE, 35 % on the NUCLEO-H723ZG, 12 % on the NUCLEO-G0B1RE and 9 %
on the SAM D20 Xplained Pro. The CRC kind's numbers move with the placement
in the same way ([CRC method](method-crc.md), "What the placements show").

**What this means for the tables.** A difference between two configurations
is a difference only where their ranges over the eight placements do not
overlap. Every table therefore shows the range, and a single placement says
little on the NUCLEO-H723ZG with the cache off. What the tables show, row by
row, is on the [results page](results-pools.md#what-the-tables-show).

<!-- /text:pools-placements -->

## What is not measured

- Use from interrupts or from several threads (above), and the time a
  pool keeps interrupts off.
- Other pool shapes than 32 blocks of 32 bytes.
- Pools that live inside an RTOS and cannot be built alone, and memory
  allocators of several block sizes.
- heapless on the Cortex-M0+: its documentation says its pool needs
  LDREX/STREX, which the Cortex-M0+ does not have.
- Code run from RAM: every configuration runs from flash.

## Change log

<details id="change-log" markdown="1">
<summary><strong>Change log</strong>: what changed in the pools' method, newest first; the changes that concern every kind are on the <a href="method.html#change-log">ring buffers' method page</a></summary>

- <span id="log-2026-12-26-measured-again"></span>**2026-12-26, RIOT memarray measured again on four boards.** Its cycles and bytes
  on the nRF5340 DK, the Pico 2, the NUCLEO-G474RE and the NUCLEO-H723ZG are from new builds, in which the libraries' C
  code and our adapters are compiled without `-ffreestanding`. With that flag its free calls `memcpy` to copy one pointer, and
  its init does so for each block ([compiler flags](#compiler-flags)). What moved, from the old build to the new, is
  given here for init and for the pattern `pair` on the four boards: the mean over the eight placements, new against old.
    - free: 60 to 84 % fewer cycles with the cache on, 63 to 72 % fewer with it off.
    - alloc: from 10 % fewer to 1 % more with the cache on, from 11 % fewer to the same with it off.
    - init: 62 to 69 % fewer with the cache on, 74 to 81 % fewer with it off.
    - Flash: 16 bytes smaller.
    - Not measured again, and unchanged: memarray on the two Cortex-M0+ boards, every other pool, and the interrupt
      series.

  The sentence on the flag above the results tables is gone.
- <span id="log-2026-12-24-freestanding"></span>**2026-12-24, The compiler flag `-ffreestanding` is described.** The C code is
  compiled with it. In a build without it RIOT memarray's free has no call of `memcpy` on the Cortex-M4, M7 and M33, so
  it can take fewer cycles there than shown. The [section on compiler flags](#compiler-flags) says so, and so does a
  sentence on the results page. No number changed.
- <span id="log-2026-12-22-halves"></span>**2026-12-22, A value exactly halfway between two shown numbers is rounded up.**
  The results page rounded it to the even digit and the comparison page up, so the two could differ by one in the last
  digit. Both now round up: 25 cells of this kind's results page change by one in the last digit. No measurement
  changed.
- <span id="log-2026-12-16-pools-records"></span>**2026-12-16, The pools method page reads the same records as the pools tables.**
  Its section 'What the placements show' read the archive's records only, so since 2026-12-13 it named fewer
  configurations than the tables show and gave the pass figures of the older records (111 of 4224 means differ, by at
  most 7.4 %). It now reads each configuration's newest records: 105 of 4224, by at most 9.1 %. No measurement changed.
- <span id="log-2026-12-14-heapless-094"></span>**2026-12-14, heapless pool 0.9.4; our adapter changed with it.**
    - heapless moves from 0.9.1 to 0.9.4.
    - **The change in these numbers comes from our adapter, not from the library.**
        - At 0.9.4 a heapless `Box` can be turned into a raw pointer and back. Our adapter therefore no longer keeps
          a table of the live boxes, which it had to at 0.9.1. The earlier numbers included that table's work on
          every alloc and free.
        - The pool's own code costs the same at both versions: the same instructions in pop and push.
    - **Cycles.**
        - Alloc and free are 13 to 41 % faster per call on our boards.
        - `init` is slower with the cache on: up to +68 % on single runs on the NUCLEO-H723ZG. On the Raspberry Pi
          Pico 2 it is 8 % faster.
        - Why `init` moved: the adapter now hands all 32 blocks to a fresh pool on every `init`. The old one, after
          its first call, only cleared its table. So the old `init` number was the table's, not the pool's.
    - **Size.** Flash 404 → 262 bytes (H723 412 → 262), RAM 136 → 132.
        - The table's code is gone from the flash.
        - The table's 128 bytes are gone from the RAM, but the library's block is 4 bytes longer at 0.9.4, which
          takes the same 128 bytes for 32 blocks. The RAM moves by the old adapter's 4-byte flag.
    - **The concurrency series.** It still passes.
        - The new adapter is shorter, so the test has fewer instructions to interrupt (91, not 143) and fewer trials
          inside a call: e.g. 57528 trials on the G474, where 67052 were shown.
    - **"What the placements show"** now takes heapless pool's figures from its 0.9.4 records. Four of its numbers
      move:
        - on the Pico 2, 111 of 4224 means differ between the passes, by at most 7.4 % (heapless, `mixed` free);
        - the shortest call is the same in 110 of the 111;
        - the nRF5340's largest spread with the cache on is 11 %.
    - **The other configurations measured in the same runs (tools v1.18.1).**
        - They are the same on the G474 (3), H723 (9) and nRF5340 (9). On the Pico 2 (9) they move by −4.6 to +5.5 %.
        - Each concurrency verdict is the same as before on all four boards.
        - Beside such a board's record link, the page now shows that record's own date and tools. The row's tools
          stays its library's last passed check.
- <span id="log-2026-12-12-not-applicable"></span>**2026-12-12, Each library only in the use its documentation covers.**
    - The concurrency series' results of the five libraries that document
      no use from interrupts (ETL, RIOT memarray, Contiki-NG memb,
      C_Allocator without its lock, MemoryPool) are no longer shown. Their
      cells say "not applicable", and what each library documents is under
      its name. Their records stay in the tree.
    - Each configuration's documented use and its results are now read
      from its own files on its library's branch, by the same rule as the
      ring buffers'.
    - No number changes.
- <span id="log-2026-11-28-cal-lock"></span>**2026-11-28, C_Allocator with its interrupt-masking lock.**
    - A second C_Allocator row in the concurrency series, built with its
      documented `ALLOC_LOCK_CMSIS_RTOS2` option (PRIMASK masking, no kernel
      linked), in a bundle of its own (bundle 301), with the three controls
      again ([above](#use-from-interrupts)).
    - The earlier row (no lock) and its records are unchanged.
- <span id="log-2026-11-27-isr"></span>**2026-11-27, The concurrency series** ([above](#use-from-interrupts)).
    - What the series tests: use from interrupts, on the boards and on the
      host.
    - A run that stops is read without a write, and recorded as where its
      sweep stopped.
    - On the Pico 2 with the cache off a run takes about 26 minutes.
    - Its records are held by the same-image rule, with a check of a record
      added after the series ([every kind](method.md#log-2026-11-27-host-file)).
- <span id="log-2026-11-26-first"></span>**2026-11-26, First series.**
    - 11 configurations on six boards (10 on the Cortex-M0+), 32 blocks of
      32 bytes.
    - Sizes from the link map against a null image.
    - Measured under method version 3 ([every kind](method.md#log-2026-11-26-v3)).
- <span id="log-2026-11-26-memorypool"></span>**2026-11-26, MemoryPool at its head, not its release.**
  Measured at `main` `5073178` (after v0.1.0), for the reason
  [above](#the-libraries-and-their-versions).

</details>
