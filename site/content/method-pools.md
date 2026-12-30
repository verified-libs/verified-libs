# Method: how fixed-block memory pools are measured and checked

Fixed-block memory pool libraries in C, C++ and Rust, benchmarked on six Cortex-M microcontroller
boards: cycles per alloc and free, flash and RAM. Every call is checked, and a pool that its library
documents for interrupts is tested with an interrupt at every cycle of a call.

<!-- written by site/kinds_page.py: opening -->
The method of one of the six kinds of library so far ([all kinds](kinds.md));
the other kinds': [embedded ring buffers](method.md), [CRC
calculation](method-crc.md), [software timers](method-timers.md), [Protocol
Buffers encoders and decoders](method-protobuf.md) and [the cryptographic
primitives](method-crypto.md).
<!-- end of opening -->

Numbers: [results](results-pools.md), [comparison](compare-pools.html). Details and output:
[`kinds/pools/README.md`](../../kinds/pools/README.md).

## <span id="what-a-pool-is-here"></span>What is measured

A pool hands out blocks of one size from storage fixed at start: `alloc` gives a block or none, `free`
takes it back. One shape is measured: 32 blocks of 32 bytes. Each configuration stands behind the
same small interface ([`pool.h`](../../kinds/pools/pool.h)).

After one timed `init`, six scenarios run with the cache off, then on:

| Scenario | What is timed |
|---|---|
| `pair` | 256 times alloc, then free of the same block, the pool almost empty |
| `pair_full` | the same with 31 of the 32 blocks held |
| `fill_drain_lifo` | 8 times: 32 allocs, then 32 frees in reverse order |
| `fill_drain_fifo` | 8 times: 32 allocs, then 32 frees in the order of the allocs |
| `mixed` | 512 calls from a fixed seed, the pool between 25 % and 75 % full |
| `empty` | 256 allocs on an exhausted pool (each must fail); no free |

These cycles are of one context: no interrupt calls the pool while it is timed.

<span id="the-libraries-and-their-versions"></span>The versions are in [`libs.lock`](../../kinds/pools/libs.lock).
MemoryPool is measured at its main branch, commit `5073178`, because of its only release, v0.1.0: blocks of 32
bytes overlap there, and it does not build for arm-none-eabi. The author fixed both (pull request #4, merged
2024-05-14, and a commit of 2024-05-15), with no release since.

## <span id="the-reference-and-our-row"></span>Cycles

Each configuration has firmware images of its own, at eight placements: its code moved by 0, 4 ... 28
bytes ([as for the ring buffers](method.md#benchmark)), under
[method version 3](method.md#method-version-3). Each image runs in two passes. A number on the pages is
the mean of a scenario's calls, the first included, less the cost of reading the cycle counter, as the
range over the placements, first pass. Two rows differ only where their ranges do not overlap. The records
also hold the second pass and each scenario's minimum, maximum and first call.

A library's own lock, as built, is part of its cycles: interrupts off, LDREX/STREX, an atomic bitmap or
none. Two rows are ours, not a library:

- **Reference free list** ([`adapter_ref.c`](../../kinds/pools/adapter_ref.c)), the baseline in every
  image and the last row: a linked list through the free blocks, no lock, one load and one store per
  operation.
- **Reference free list, interrupts off**: the same list with PRIMASK set around each call, the price of
  the simplest lock on each core.

## Bytes

Read from the board images: each image's link map against that of a null image, the same program with a
pool that does nothing.

- Flash: the library's and the adapter's code and constants at `-O2`.
- RAM: what the pool needs beyond the 32 blocks and the canaries around them (1056 bytes, the same for
  every library), that is its control data and any overhead per block.

## Compiler flags

The C libraries and our adapters are compiled without `-ffreestanding` in our tools from v1.21.42 on, and
with it before; C++ and Rust code never with it ([what the flag does](method.md#toolchain)).

On 2026-12-26 RIOT memarray's cycles and bytes on the nRF5340 DK, Pico 2, NUCLEO-G474RE and NUCLEO-H723ZG
are from builds without the flag. With it each free called `memcpy` there, and init once per block. On the two
Cortex-M0+ boards its image is the same byte for byte either way.

The other C libraries' numbers, and all records of the interrupt series, are from builds with the flag. We
built every configuration both ways, and these images are the same but for pool-allocator's and ThreadX's.
There the set-up code differs: init can take other cycles than shown, and flash be a few bytes less. They were
not measured again.

## <span id="what-is-checked-on-every-call"></span><span id="checked-on-the-host"></span>What is checked, and what a pass means

After every call, on the boards outside the timed window and on the host:

- `alloc` gives a block exactly when fewer than 32 are held;
- the block lies in the pool, at the promised alignment, and is not held already;
- the pattern its holder wrote into it is intact at the free;
- the canary words around the pool are intact, and all blocks come back at the end.

| On the host | What must be caught |
|---|---|
| 64 random sequences of 20,000 calls and the boards' scenarios, for every configuration; C and C++ also under ASan and UBSan | four broken builds of the reference: a block handed out twice, a block lost, a write outside the pool, a misaligned block |
| CBMC on the reference: with 4 blocks, after every sequence of 8 calls, the free list is exactly the blocks not held | two broken builds of the list |
| Miri on the Rust adapters: atomic-pool passes; heapless's board path is Arm assembly, which Miri cannot run | |

A pass says that no fault was seen in these calls. A run with a fault gives no record. Some code runs
only on the boards, where the checks after each call are its only test in one context: CMSIS-RTX's
LDREX/STREX variant, heapless's LL/SC stack, and atomic-pool's single-core path on the Cortex-M0+.

## Use from interrupts

A series of its own; its results are in no score. An interrupt calls `alloc` or `free` while the main
context is inside its own `alloc` or `free`. Is a block handed out twice or lost, is the pool's state
corrupted, or is an answer given that no order of the calls gives?

**On the boards** a one-shot SysTick interrupt comes d cycles after it is armed, for d = 1, 2, 3 … until it
has come after the call 16 times in a row: so at every cycle of the call. This is done for seven start states
(0 to 32 blocks held), main's alloc or free, five patterns of the interrupt's calls, four arrangements of the
free list, and the cache off and on.

**On the host** the same trials run with an interrupt at every instruction (x86 single-step), judged by the
same code. CMSIS-RTX's LDREX/STREX variant is checked there on a model of the exclusive monitor.

**What a result means.** Where a library documents use from interrupts
([`claims.tsv`](../../kinds/pools/claims.tsv)), it passed or there is a finding. Where it documents none, or
only with a lock it is not built with, its cell says so: the result is not shown, and it is never called
failing. A pass is not a proof: a trial covers the states it tried.

**The controls.** Three builds of ours must be caught on every board: the reference without a lock, and two
with interrupts on again too early, in `alloc` and in `free`. A board that missed one has no records.

**The longest wait** of an interrupt is the largest delay seen for a configuration, less the smallest for the
reference without a lock in the same image: for this pool and these calls, not a bound for every use.

**C_Allocator** is timed without its lock (`ALLOC_LOCK_NONE`, its default on a bare-metal toolchain). With
interrupts it is tested in a second build, with `ALLOC_LOCK_CMSIS_RTOS2`, which masks interrupts (CMSIS 6
headers, no kernel, `-D__PROGRAM_START=_start`; bundle 301). That build is not timed.

**What it cannot show:**

- more than one core, a thread waiting for a block, two interrupts in one call or nested ones, another
  compiler or optimisation level;
- on the Cortex-M4 (NUCLEO-G474RE) and M33 (nRF5340 DK), an interrupt at the one instruction right after a
  library turns interrupts on again: it was taken only after it. On the Cortex-M0+ boards and the M7 one
  landed there. The architecture allows both (Armv7-M B5.2.3, Armv8-M B3.18); the host check covers it;
- on the Pico 2 with the cache off, the later part of a call longer than about 2,900 cycles: the sweep reaches
  4,096 cycles, about 1,200 of them before the call. It leaves
  out the end of at least 177 of the 244 cases of pool-allocator with interrupts off (the build that passed
  there), and of at least 174 of the build without a lock (its calls take a mean of up to 11,902 cycles). With the cache on, and on the other boards, every sweep
  went on past the end of the call.

Each record lists the instructions that no interrupt landed on (`unreached`).

## What differs per board

- What the cache switch covers and the flash wait states: [the CRC method](method-crc.md#what-differs-per-board).
- heapless is not on the two Cortex-M0+ boards: its pool needs LDREX/STREX, as it documents, which that core
  does not have.

## What is not measured

- Other pool shapes, several threads or cores, and code run from RAM.
- Pools that live inside an RTOS and cannot be built alone, and allocators of several block sizes.

## What the placements show

<!-- text:pools-placements -->

The figures in this section are those of the first series
([report](../../reports/2026-11-26-pools-first-series.md)), from the records
under [`records/pools`](../../records/README.md); those of atomic-pool;
heapless pool, BoxPool; lwIP memp and MemoryPool Fixed are from their
records of 2026-12-13 on the nRF5340 DK, the Raspberry Pi Pico 2 H, the
NUCLEO-G474RE and the NUCLEO-H723ZG; C_Allocator fb_allocator's, CMSIS-RTX
osRtxMemoryPool's and ThreadX block pool's are from their records of
2026-12-13 on the nRF5340 DK, the Raspberry Pi Pico 2 H and the
NUCLEO-H723ZG; memx's are from its records of 2026-12-18 on the nRF5340 DK,
the Raspberry Pi Pico 2 H, the NUCLEO-G474RE, the NUCLEO-H723ZG, the
NUCLEO-G0B1RE and the SAM D20 Xplained Pro; those of pool-allocator, hash;
pool-allocator, hash, volatile; pool-allocator, linear and pool-allocator,
linear, volatile are from their records of 2026-12-17 on the nRF5340 DK, the
Raspberry Pi Pico 2 H, the NUCLEO-G474RE, the NUCLEO-H723ZG, the
NUCLEO-G0B1RE and the SAM D20 Xplained Pro; RIOT memarray's are from its
records of 2026-12-25 on the nRF5340 DK, the Raspberry Pi Pico 2 H, the
NUCLEO-G474RE and the NUCLEO-H723ZG.

**The measurement repeats, but for one board.** On five of the six boards
every mean of the series is the same in both passes, and the baseline
measures the same in every image of a board. On the Raspberry Pi Pico 2 H,
101 of 5376 means differ between the passes, all of them a configuration's
and with the cache on, by at most 9.1 % (CMSIS-RTX osRtxMemoryPool, `init`);
the shortest call is the same in both passes in 99 of the 101. The tables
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
Raspberry Pi Pico 2 H, 37 % on the NUCLEO-G474RE, 10 % on the NUCLEO-G0B1RE
and 593 % on the NUCLEO-H723ZG (pool-allocator, linear, volatile,
`fill_drain_lifo` free: 149–1033); on the SAM D20 Xplained Pro it is 0,
every figure the same at all eight placements. With the cache on it is at
most 11 % on the nRF5340 DK, 6 % on the Raspberry Pi Pico 2 H, 45 % on the
NUCLEO-G474RE, 21 % on the NUCLEO-H723ZG, 12 % on the NUCLEO-G0B1RE and 9 %
on the SAM D20 Xplained Pro. The CRC kind's numbers move with the placement
in the same way ([CRC method](method-crc.md), "What the placements show").

**What this means for the tables.** A difference between two configurations
is a difference only where their ranges over the eight placements do not
overlap. Every table therefore shows the range, and a single placement says
little on the NUCLEO-H723ZG with the cache off. What the tables show, row by
row, is on the [results page](results-pools.md#what-the-tables-show).

<!-- /text:pools-placements -->

## The comparison page's score

For each value with a weight, a row gets the smallest value shown divided by its own; the score is the weighted
mean of these, times 100, to one decimal. The cycles are ranges, so the score is one too: its low end uses the
row's upper ends, its high end the row's lower ends, both against the smallest lower end shown. Bytes are exact.
The rows are ordered by the high end, ties by name. "Overlaps above" marks a score not told apart from the one
above it, judged before rounding.

The values are the cycles of one alloc and one free in the chosen scenario, and flash and RAM together. A
value a row does not have (no free in `empty`) counts 0. Our row with interrupts off is scored like any
row; the reference has no score. Correctness, what a library documents about interrupts, language,
licence, the lock and the API are not in it. The marks "overlaps" beside the cycles, against a
configuration you chose, are judged on the numbers as shown, in whole cycles.

## Change log

<details id="change-log" markdown="1">
<summary><strong>Change log</strong>: what changed in the pools' method, newest first; the changes that concern every kind are in the <a href="changes.html">change log</a></summary>

- <span id="log-2026-12-29-not-shown"></span>**2026-12-29**: fewer rows in the tables, the comparison and the counts. No other number changes.
- <span id="log-2026-12-29-long-calls"></span>**2026-12-29**: the limit of the interrupt sweep on the Pico 2 with the cache off names pool-allocator, whose
  calls it does not cover to the end in most of its cases ([above](#use-from-interrupts)). No number changed.
- <span id="log-2026-12-28-not-shown"></span>**2026-12-28**: fewer rows in the tables, the comparison and the counts. No other number changes.
- <span id="log-2026-12-26-measured-again"></span>**2026-12-26**: RIOT memarray measured again without `-ffreestanding` on the four boards that are not
  Cortex-M0+: free 60 to 84 % fewer cycles, alloc from 11 % fewer to 1 % more, init 62 to 81 % fewer, flash
  16 bytes smaller.
- <span id="log-2026-12-24-freestanding"></span>**2026-12-24**: the flag `-ffreestanding` is described ([compiler flags](#compiler-flags)). No number changed.
- <span id="log-2026-12-22-halves"></span>**2026-12-22**: a value exactly halfway between two shown numbers is rounded up on every page: 25 cells of
  the results page change by one in the last digit. No measurement changed.
- <span id="log-2026-12-16-pools-records"></span>**2026-12-16**: "What the placements show" reads the newest records: 105 of 4224 means differ between the
  passes, by at most 9.1 % (before 111, 7.4 %). No measurement changed.
- <span id="log-2026-12-14-heapless-094"></span>**2026-12-14**: heapless pool 0.9.1 to 0.9.4. Our adapter needs no table any more: alloc and free 13 to 41 %
  faster, init from 8 % faster to 68 % slower, flash 404 → 262 bytes (H723 412 → 262), RAM 136 → 132. The
  pool's own code costs the same.
- <span id="log-2026-12-12-not-applicable"></span>**2026-12-12**: the interrupt results of RIOT memarray, C_Allocator without its lock and
  MemoryPool, which document no use from interrupts, are no longer shown. No number changes.
- <span id="log-2026-11-28-cal-lock"></span>**2026-11-28**: C_Allocator with its interrupt-masking lock in the interrupt series
  ([above](#use-from-interrupts)).
- <span id="log-2026-11-27-isr"></span>**2026-11-27**: the interrupt series ([above](#use-from-interrupts)). On the Pico 2 with the cache off a run takes
  about 26 minutes. A check of a record was added after it ([every kind](changes.md#log-2026-11-27-host-file)).
- <span id="log-2026-11-26-first"></span>**2026-11-26**: first series, 11 configurations on six boards (10 on the Cortex-M0+), method version 3
  ([every kind](changes.md#log-2026-11-26-v3)).
- <span id="log-2026-11-26-memorypool"></span>**2026-11-26**: MemoryPool measured at `main` `5073178`, not its release
  ([why](#the-libraries-and-their-versions)).

</details>
