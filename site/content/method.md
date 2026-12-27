# Method: how the embedded ring buffers are measured and tested

How we benchmark and test ring buffer (FIFO) libraries in C, C++ and Rust on
six Cortex-M microcontroller boards: cycles per push and pop, flash and RAM,
interrupt stress tests, and model checks with GenMC.

<!-- written by site/kinds_page.py: opening -->
The method of one of the six kinds of library so far ([all kinds](kinds.md));
the other kinds': [CRC calculation](method-crc.md), [fixed-block memory
pools](method-pools.md), [software timers](method-timers.md), [Protocol
Buffers encoders and decoders](method-protobuf.md) and [the cryptographic
primitives](method-crypto.md).
<!-- end of opening -->

## Hardware

| Board | Core | Clock | Flash wait states | Cycle counter |
|---|---|---|---|---|
| nRF5340 DK (application core) | Cortex-M33 | 64 MHz | – | DWT CYCCNT |
| NUCLEO-G0B1RE | Cortex-M0+ | 64 MHz | 2 | SysTick |
| NUCLEO-G474RE | Cortex-M4F | 170 MHz (boost mode) | 4 | DWT CYCCNT |
| NUCLEO-H723ZG | Cortex-M7 | 520 MHz (VOS0; method version 3) | 3 | DWT CYCCNT |
| SAM D20 Xplained Pro | Cortex-M0+ | 48 MHz | 1 | SysTick |
| Raspberry Pi Pico 2 H (RP2350) | 2 x Cortex-M33 | 150 MHz | flash clock divider 3 | DWT CYCCNT |

One Linux machine drives all boards over their debug probes. A `counter-check`
firmware confirms on each board that the counter counts core cycles, with the
timing routine the benchmark uses.

## Method version 3

In force since 2026-11-26 ([change log](changes.md#log-2026-11-26-v3)). The
results and comparison pages say which version each board's records are of.

Each board runs at the clock of its vendor's start-up code or board template,
never at one that needs an option byte, with the fewest flash wait states the
reference manual allows there.

| Board | Source of clock and wait states |
|---|---|
| NUCLEO-H723ZG | ST's template (`STM32CubeH7`), AXI bus at 260 MHz; RM0468 Table 16: 3 wait states for 210–275 MHz at VOS0. Before: 64 MHz, 7 wait states. 550 MHz needs an option byte (CPU_FREQ_BOOST). |
| NUCLEO-G474RE | RM0440 Table 9: 4 wait states. ST's template (`STM32CubeG4`) has 8; only on this board do the two differ. |
| NUCLEO-G0B1RE | ST's template; RM0444 Table 13. |
| nRF5340 DK | The clock divider's reset value, kept by Nordic's start-up code. |
| Raspberry Pi Pico 2 | The boot ROM, as for an SDK image. |
| SAM D20 Xplained Pro | Allowed for its part (ATSAMD20J18A-AUT, 85 °C grade). |

- The boards' option registers are read before each series, without writing, and
  kept in the [records](../../records/README.md) (`option_registers`); a record
  says so where they were read after it.
- The nRF5340's boot stub opens the debug port; the measured code is unchanged.
- The NUCLEO-H723ZG and the nRF5340 DK were measured again. The other boards'
  images are the same byte for byte, so their records stand.
- Stress tests on the NUCLEO-H723ZG ran at 64 MHz up to 2026-11-22, at 520 MHz
  since 2026-12-01.

Cycles at another clock are not times: with the cache off the H723 takes more
cycles at 520 MHz than at 64 MHz, and far less time
([the arithmetic](method-crc.md#the-nucleo-h723zg-at-520-mhz)).

## Toolchain

One pinned container image builds everything: arm-none-eabi-gcc 14.2.1 with
newlib-nano, clang 21 for clang runs, GenMC for model checking. Each record
stores the toolchain, flags, firmware hash and library commits (`libs.lock`), and
the commit of our tools it was measured with. The version at a row can be newer:
its library last passed our checks with that one ([reproduce](reproduce.md)).

From tools v1.21.42 on, the benchmark's C libraries, our adapters and pxq (C++)
are compiled without `-ffreestanding`, before that with it; the other C++ and
the Rust code never had it. With the flag GCC calls `memcpy` even for a copy of
a few bytes. The stress tests' firmware has it in every version.

On 2026-12-26 the speed and size of QuantumLeaps LFRB and of micoring's
single-context form are from builds without the flag; those of the other C
libraries, micoring's other forms and pxq are from builds with it, and were not
measured again. We built every configuration both ways:

- Most images are the same byte for byte. In the others the code is from 24 bytes
  smaller to 12 bytes larger without the flag. What differs is the set-up, which
  is not timed, or a read: the FreeRTOS stream buffer's, pxq's block read and, on
  the Cortex-M0+ only, the block read of diffstorm cb, RT-Thread and micoring.
- For these reads we estimate at most about 2 %, from an emulator, for one
  Cortex-M4 and one Cortex-M0+ build. We have no estimate for the Cortex-M7 and
  M33, nor for pxq's two forms with the Pico 2's SIO lock.

## Benchmark

| What | How |
|---|---|
| Operations | push and pop of one byte, bursts, blocks of 4, 16 and 64 bytes, and the zero-copy (DMA) calls where a library has them |
| Timing | around a single call, with the cycle counter; the timing call's own overhead is measured and subtracted |
| Settings | cache on and off, code in flash and in SRAM |
| Image | one per configuration (benchmark version 2), beside a fixed part that is the same bytes in every image of a board: no number depends on another library |
| Placement | eight images per configuration, moved by 0, 4 ... 28 bytes, each run in two passes |
| Shown | the mean at placement 0, in cycles, and the range over all sixteen runs; no median |
| Check | a baseline, the same code and data in every image, must measure the same in every run of a board |

A library the compiler inlines pays no call: ETL's three queues, heapless
`spsc::Queue` and `mpmc::Queue`, DNedic lockfree `mpmc::Queue`, Mbed CE
CircularBuffer, polycratia spscring and rt-spsc; of pxq ⚠ the single-byte push and
pop. A library compiled on its own lies at least 6144 bytes from its caller, the
same for every library. What that distance costs a single byte
([report](../../reports/2026-11-23-bench-v2-far-call.md)):

| Board | Cycles |
|---|---|
| NUCLEO-G0B1RE, NUCLEO-G474RE | 0 |
| nRF5340 DK, SAM D20 | -2 to +6 |
| Pico 2, cache on | less than 1 |
| NUCLEO-H723ZG, cache on | 3 to 15 (median 6) |

- `memcpy` lies in the fixed part, beside an inlined library. A library compiled
  on its own pays the distance once more when it copies a block with it.
- On the three ST boards many numbers depend on where the code lies modulo 8
  bytes; the range shows it
  ([report](../../reports/2026-11-23-bench-v2-placement-period.md)).
- Rust libraries are compiled with rustc (same optimisation level, the core's
  soft-float target) into the same C firmware and timed through the same code.
- Version 1, with all libraries in one firmware, is
  [archived](../../records/README.md).

## Code and RAM

What a configuration adds to a firmware, in bytes: flash (code, constants and
initial values) and RAM (static data). The benchmark firmware is linked with
that configuration alone and with no library, and the difference is taken.

- It is for our use of the library: the benchmark's calls, our small adapter, a
  buffer of 127 or 128 bytes, and what the library pulls in (division or atomic
  helpers, a critical section, for the FreeRTOS stream buffer our minimal kernel
  stand-in). Another use, element type or size will differ.
- `memcpy`, `memmove` and `memset` are not counted: every firmware has them.
- The flags are the speeds', without the 32-byte alignment of the timed functions.
- Zero-copy calls are included where a row has zero-copy numbers, except for
  micoring, whose zero-copy interface is a ring type of its own.
- bbqueue brings Rust's panic and formatting code, several kilobytes.

## The comparison page's score

For each speed with a weight, a configuration gets the board's fastest value
divided by its own: 1 for the fastest, 0.5 for twice the cycles, 0 without such
an API. The score is the weighted mean of these, times 100; higher is better.

The speeds are mean cycles per call at placement 0, code in flash, cache or
flash accelerator on. "64-byte block" is cycles per byte, the mean of write and
read. "Zero-copy" is the cycles of the library's own calls around a 64-byte
transfer, the mean of write and read.

## ISR stress test

A timer interrupt and the main loop pass a byte sequence through the buffer in
both directions, with single bytes, blocks and zero-copy. A lost, duplicated,
reordered or torn byte is an error.

| Part | What it does |
|---|---|
| Random interrupts | random periods and pauses, so that the buffer runs full and empty; they can miss a narrow window |
| Interrupt sweep | one interrupt per call, at every delay from its start, one cycle apart, from five fill levels and 256 start positions; then the buffer is drained and the number of bytes checked; the interrupted program counters are recorded |
| Two interrupts | at different priorities, for several producers or consumers |
| Two cores | the other side on the RP2350's second core, for libraries built on C11 or C++ atomics; a verdict only where the documentation names threads or cores ([change log](changes.md#log-2026-12-01-two-cores)) |

- A run counts only if the negative control, a ring buffer with a deliberate
  ordering bug, is caught in it.
- A library is starved when the interrupts leave its other side no time to
  finish. That is never a pass: the run is not counted for that library, and with
  two interrupts not at all.
- Four mutants with one deliberate defect each run beside the libraries. The sweep
  catches each wherever its defect can show; the random modes sometimes miss
  ([report](../../reports/2026-11-13-night-sweep-mutants-wave4.md)).
- Since 2026-11-14 each library runs after a reset of its own, and since the
  campaign of 2026-11-15/16 from an image without other libraries' code. One that
  hangs or overwrites memory cannot change another's result; it is reported as not
  finished, and the run is not error-free. Earlier campaigns are not added to
  these and not on the comparison page.

With two interrupts, each count names the order check that ran:

| Mode | Order check |
|---|---|
| MPSC | exact successor per producer |
| SPMC, one core | increasing, which does not see a reorder of 129 places or more, or exact, for a queue of fewer than 255 values ([change log](changes.md#log-2026-12-09-spmc-order-check)) |
| SPMC on two cores, MPMC | none beyond every value being taken exactly as often as it was put |

The control there is a single-producer buffer used by two producers or two
consumers. Random interrupts catch it less often at slow rates, so at the two
slowest every run aims its interrupts into a push or pop (in the campaign of
2026-11-17/18 half of them). The places hit, per library, are in the reports of
[2026-11-22](../../reports/2026-11-22-lwrb-v3.4.0-rerun.md),
[2026-11-20](../../reports/2026-11-20-publication-rerun.md) and
[2026-11-18](../../reports/2026-11-18-mp-campaign-coverage.md).

## Model checking

Libraries that promise lock-free concurrency with C11 or C++ atomics are checked
with GenMC under the RC11 memory model, for all interleavings of a producer and
a consumer thread. Every pass comes with mutants (a release or acquire weakened
to relaxed) that must fail, and with probes that show the full and empty states
were reached.

pxq is checked as two cores, in its atomics build (Thumb-2, hosts) and its
thread-analysis read mode. Its volatile build on M0/M0+/M23 is not model-checked
([change log](changes.md#log-2026-12-01-genmc-pxq)).

## One-core contract check

GenMC cannot judge libraries that rely on one core (volatile indices, compiler
barriers, interrupt masking): to it such code always has data races. The
[contract check](../../verify/contract/README.md) executes their contract instead,
on the lab host.

- The interrupt's call is made at every instruction of main's call, from every
  start position and fill level of an eight-slot buffer; then at every pair of
  instructions, from the first and last position, with the buffer empty, holding
  one byte, one short of full, and full.
- An interrupt inside a masked section is taken right after it, as on a Cortex-M.
- A configuration passes if every result is one the calls give one after the
  other, and what an ideal FIFO gives, for single bytes, blocks and zero-copy
  ([change log](changes.md#log-2026-12-06-contract-blocks)). pxq is checked in
  both builds.
- The negative control and five mutants must fail in every run.

It does not see what a compiler for the target makes of the code (the interrupt
sweep does), or two cores.

## Wrap check

A ring buffer keeps its place with indices or counters that wrap at the end of the
storage or of their type (2<sup>8</sup>, 2<sup>16</sup>, 2<sup>32</sup>). The other
tests cross few of these wraps. The [wrap check](wrap.html) drives every configuration a library
documents ([`configs.tsv`](../../verify/wrap/configs.tsv)), and the benchmark's own
adapters, across them on the lab host. Every call and byte is compared with a
model FIFO of the documented capacity
([the steps](../../verify/wrap/wrap.cpp)).

| What | How |
|---|---|
| Start positions | indices of 8 or 16 bits: every value; indices modulo the storage: every slot; wider counters: bands around each wrap, with blocks past 2<sup>16</sup> and 2<sup>32</sup> bytes between them |
| Fill levels at a counter's wrap | empty, one element, one short of full, full |
| Calls | single, block, zero length, counts near `SIZE_MAX`; where documented also peek, skip, fill level, free space, clear, zero-copy and overwriting the oldest |
| Element types | those documented; they must come back whole |
| Builds | x86_64, and i386, where `size_t` and `usize` are 32 bits as on the boards: only there does such a counter reach its 2<sup>32</sup> wrap |
| Controls | references that must pass and [planted defects](../../verify/wrap/mutants.c) that must be caught, or the run is not a result |

- A sanitizer run (AddressSanitizer, UndefinedBehaviorSanitizer, x86_64) has the
  verdict "no sanitizer report", not "pass". It stops after the 16-bit crossings
  and leaves out the Rust libraries.
- Not reached: the wrap of a 64-bit counter on a 64-bit host.
- Not run: Nordic's `nrf_ringbuf`, whose licence (clause 4 of `nrf_ringbuf.h`)
  allows it only on Nordic's circuits.
- In this release the Rust part of `verify/wrap` does not build from a fresh clone; the
  C and C++ parts do.
- Not seen: interrupts, a second core, a compiler for the target (the host's, at `-O2`).

## Capabilities

Each library's documentation, at the pinned version, is read with the same six
questions: a producer and a consumer on two cores; more than one of either;
overwriting the oldest data; blocking or async calls; elements other than bytes;
zero-copy areas.

| Answer | Meaning |
|---|---|
| this configuration | documented for the row that is measured |
| another configuration | documented for another topology, class, kernel or build option, which is named |
| only with the application's own lock | a no: the application must lock around the calls |
| no | the documentation says no, or our reading of the calls: "its calls return at once", "its calls take bytes only" |
| not stated | the documentation says nothing, or calls the switch development, test or experimental |

Each answer names what tested it here and whether a benchmark times it
([capability matrix](capabilities.html); file and line in `page/capabilities.json`
of each library under `libs/`). A configuration that changes what the library
promises, or what the user pays by a documented build or template choice, gets a
row of its own once measured. Other forms are "also offers, not measured".

## Campaigns

Campaigns repeat the stress test with new random seeds, interrupt rates, cache
settings and code locations ([reports](reports.html)). The comparison shows each
configuration's newest campaign on a board, built with gcc -O2; those of one day
with the same library version are counted together. Earlier ones also rotated the
flags (-Os, -O3, -O2 with LTO, -Os with LTO) and clang.

## Conflict of interest

pxq RingBuffer_PackedState is written by the project owner and also offered under
a commercial licence (GPL-3.0 or commercial). It is in the comparison because
users can pick it.

- Every pxq row has a ⚠, and `"own": true` in the data files. Not every older
  report carries the mark.
- pxq runs every test the others run, in each of its one-core modes, so it has four
  rows in the multi-producer test. Its two-core form, `Topology::CrossCore` (since
  1.7.0), is model-checked; its `CrossCore<SPSC<>>` ran the stress test on the Pico
  2's two cores on 2026-12-04 with 0 errors ([results](../../RESULTS.md), N7).
- Its one-core modes with several producers or consumers give errors on the Pico
  2's two cores, where they do not promise to work. On the Cortex-M7 its default
  layout allows DMA only in non-cacheable memory; `Topology::CacheAligned` (since
  1.7.0) passed the H723's cached DMA test.
- No test is changed to suit it. Every change to the method is in the
  [change log](changes.md).
- It went from 1.3.2 to 1.4.0, 1.5.0, 1.6.0 and 1.7.0 during these tests, partly
  because of what they showed. Other maintainers get the same offer: a new version
  is tested the same way, and they can review and improve our adapter.
- The owner hears first about pxq. Other maintainers hear when we find something,
  defects first in private, 90 days before publication.
- No result has been repeated outside the project yet, pxq's included
  ([how to](repeats.html)). pxq needs more outside repetitions than the others
  before its results count as equally certain.
- The comparison is sorted by name. A ranking comes only from the reader's
  weights.

## Change log

The last three; all are in the [change log](changes.md).

- <span id="log-2026-12-27-shorter-texts"></span>**2026-12-27, Shorter texts on the site**, and the change log on a
  [page of its own](changes.md). No result changed.
- <span id="log-2026-12-27-records-that-do-not-rebuild"></span>**2026-12-27, Records that do not rebuild with the plain
  command.** For 88 speed records the reproduce page now says
  [how to rebuild them](reproduce.md#records-that-do-not-rebuild-from-a-release-tree). No number changed.
- <span id="log-2026-12-26-lfrb-4-1-0"></span>**2026-12-26, QuantumLeaps LFRB 4.0.2 to 4.1.0.** Its block numbers are now
  the library's own block calls: 2.80 to 12.24 cycles per byte for 64 bytes, before 42.32 to 79.91.

<span id="log-2026-12-27-not-shown"></span>
<span id="log-2026-12-26-measured-again"></span>
<span id="log-2026-12-24-freestanding"></span>
<span id="log-2026-12-23-micoring"></span>
<span id="log-2026-12-22-halves"></span>
<span id="log-2026-12-21-isr-one-day"></span>
<span id="log-2026-12-15-diffstorm-cb"></span>
<span id="log-2026-12-15-results-records"></span>
<span id="log-2026-12-15-contract-crates"></span>
<span id="log-2026-12-15-rust-crates"></span>
<span id="log-2026-12-15-record-copies"></span>
<span id="log-2026-12-14-updates"></span>
<span id="log-2026-12-13-genmc-labels"></span>
<span id="log-2026-12-13-size-step"></span>
<span id="log-2026-12-12-one-core-mpmc"></span>
<span id="log-2026-12-11-bip-buffers-all-boards"></span>
<span id="log-2026-12-10-pico2-cross-core-locks"></span>
<span id="log-2026-12-10-order-check-words"></span>
<span id="log-2026-12-10-supported-configurations"></span>
<span id="log-2026-12-10-g474-exact"></span>
<span id="log-2026-12-10-one-row-one-configuration"></span>
<span id="log-2026-12-09-two-cores-pointer"></span>
<span id="log-2026-12-09-spmc-order-check"></span>
<span id="log-2026-12-09-stress-night"></span>
<span id="log-2026-12-09-phone"></span>
<span id="log-2026-12-09-results-per-configuration"></span>
<span id="log-2026-12-09-mp-modes"></span>
<span id="log-2026-12-08-row-texts"></span>
<span id="log-2026-12-08-own-rows"></span>
<span id="log-2026-12-08-branches"></span>
<span id="log-2026-12-06-contract-blocks"></span>
<span id="log-2026-12-06-new-rows"></span>
<span id="log-2026-12-06-additions"></span>
<span id="log-2026-12-06-xcore-rebuild"></span>
<span id="log-2026-12-05-not-shown"></span>
<span id="log-2026-12-05-wrap"></span>
<span id="log-2026-12-04-capabilities"></span>
<span id="log-2026-12-04-xcore"></span>
<span id="log-2026-12-02-rebuild-parts"></span>
<span id="log-2026-12-02-rb-campaign"></span>
<span id="log-2026-12-03-not-shown-2"></span>
<span id="log-2026-12-03-not-shown"></span>
<span id="log-2026-12-02-not-shown"></span>
<span id="log-2026-12-01-two-cores"></span>
<span id="log-2026-12-01-genmc-pxq"></span>
<span id="log-2026-11-29-pxq"></span>
<span id="log-2026-11-29-dma-cache"></span>
<span id="log-2026-11-28-scope"></span>
<span id="log-2026-11-27-host-file"></span>
<span id="log-2026-11-26-v3"></span>
<span id="log-2026-11-25-parallel"></span>
<span id="log-2026-11-23-host-fixes"></span>
<span id="log-2026-11-23-far-call"></span>
<span id="log-2026-11-23-v2"></span>
<span id="log-2026-11-22-same-image"></span>
<span id="log-2026-11-22-v2-bench"></span>
<span id="log-2026-11-22-lwrb"></span>
<span id="log-2026-11-19-v1"></span>
<span id="log-2026-11-17-control"></span>
<span id="log-2026-11-15-new-series"></span>
<span id="log-2026-11-14-memcpy"></span>
<span id="log-2026-11-13-no-rank"></span>
Links to older entries lead here; the entries are in the [change log](changes.md).
