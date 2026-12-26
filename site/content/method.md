# Method: how the embedded ring buffers are measured and tested

<!-- written by site/kinds_page.py: opening -->
The method of one of the five kinds of library so far ([all kinds](kinds.md));
the other kinds': [CRC calculation](method-crc.md), [fixed-block memory
pools](method-pools.md), [software timers](method-timers.md) and [Protocol
Buffers encoders and decoders](method-protobuf.md).
<!-- end of opening -->

## Hardware

| Board | Core | Clock | Cycle counter |
|---|---|---|---|
| nRF5340 DK (application core) | Cortex-M33 | 64 MHz | DWT CYCCNT |
| NUCLEO-G0B1RE | Cortex-M0+ | 64 MHz | SysTick |
| NUCLEO-G474RE | Cortex-M4F | 170 MHz (boost mode, 4 flash wait states) | DWT CYCCNT |
| NUCLEO-H723ZG | Cortex-M7 | 520 MHz (VOS0, 3 flash wait states; method version 3) | DWT CYCCNT |
| SAM D20 Xplained Pro | Cortex-M0+ | 48 MHz | SysTick |
| Raspberry Pi Pico 2 H (RP2350) | 2 x Cortex-M33 | 150 MHz | DWT CYCCNT |

All boards are driven headless from one Linux machine over their debug
probes, and every board can be power-cycled by switching its USB port, so
long campaigns run unattended. A `counter-check` firmware confirms on each
board that the cycle counter counts core cycles through the same timing
routine the benchmark uses.

## Method version 3

Since 2026-11-26 ([change log](#log-2026-11-26-v3)).
It applies to both kinds' benchmarks and to every series after it. Each
board's records say which version they are of, on the results and
comparison pages.

**The clock rule.** Each board runs at the clock its vendor's start-up
code or board template uses, never at one that needs an option byte, with
the fewest flash wait states the reference manual allows at that clock.
Where the vendor's code and the manual differ, the manual's minimum is
taken and the difference is said.
- *NUCLEO-H723ZG*, the only board whose clock changes: from 64 MHz with
  the 7 wait states it has after power-on to **520 MHz** (voltage scale 0,
  AXI bus at 260 MHz, 3 wait states), as ST's template for the board sets
  it (`STM32CubeH7` `Projects/NUCLEO-H723ZG/Templates`; RM0468 Table 16:
  3 wait states for an AXI clock of 210–275 MHz at VOS0). 550 MHz needs an
  option byte (CPU_FREQ_BOOST) and is not used.
- *NUCLEO-G474RE*: ST's template for the board runs 170 MHz in boost mode
  with 8 wait states (`FLASH_LATENCY_8`, `STM32CubeG4`
  `Projects/NUCLEO-G474RE/Templates/Src/main.c`); RM0440 (Table 9) requires
  4 at 170 MHz in boost mode. We measure at 4, as before. It is the only
  board where the template and the manual differ.
- *The others are unchanged:* NUCLEO-G0B1RE 64 MHz with 2 wait states (ST's
  template and RM0444 Table 13 agree); nRF5340 DK 64 MHz, the reset value
  of its clock divider, which Nordic's start-up code keeps;
  Raspberry Pi Pico 2 150 MHz, with the flash clock divider of 3 that the
  boot ROM leaves and an SDK image also runs at; SAM D20 Xplained Pro
  48 MHz with 1 wait state, allowed for its part (ATSAMD20J18A-AUT, 85 °C
  grade, by Microchip's bill of materials for the board).

**The option registers are recorded.** Before each series, and each job of
it, the board's option registers are read through the debug probe without
writing anything: FLASH_OPTR on the two STM32G boards, FLASH_OPTSR_CUR and
FLASH_OPTSR2_CUR on the H723, UICR.APPROTECT and SECUREAPPROTECT on the
nRF5340, the OTP rows of its critical flags, boot configuration and boot
keys on the Pico 2, and the NVM
user row on the SAM D20 (`lab/tools/read-options.py`). The records of
method version 3 carry them (`option_registers`; record versions
`rb-bench/3` and `crc-bench/2`, [records](../../records/README.md)).

**The nRF5340's boot stub opens the debug port at every boot.** Our boot
stub copies UICR.APPROTECT and SECUREAPPROTECT into the debug access port
at start, so that the board stays reachable after a power-on
(`firmware/common/benchboot.c`). It changes only the stub's bytes: the
measured part of every image is unchanged.

**What was measured again.** At method version 3 a record was kept only if
the tree built its images byte for byte (the same-image rule,
[change log](#log-2026-11-22-same-image)). Since the libraries have
[branches of their own](#log-2026-12-08-branches), a record stands at the tools
version its ledger line names: its images were built again byte for byte
with that version ([Reproduce](reproduce.md)). At version 3, so:
- the NUCLEO-H723ZG (new clock) and the nRF5340 DK (new boot stub) were
  measured again, ring buffers and CRC; their records before method
  version 3 are kept as archived series, checked against their own
  commit and linked from the results pages;
- on the other four boards method version 3 builds the same images byte
  for byte, so their records stand.

**What is not in method version 3:**
- *The median of a scenario's calls beside the mean* was left out
  explicitly (2026-11-26): it would need every benchmark measured
  again.
- *The ISR stress test* is unchanged. Its records are of version 1 of the
  benchmark firmware and were made at the clocks of their time: on the
  NUCLEO-H723ZG at 64 MHz, the reset clock. A new stress series would run
  under method version 3.

**Cycles at another clock are not times.** At 520 MHz the H723's numbers
with the cache off are higher in cycles than at 64 MHz, while the time is
far shorter: the flash's wait states count bus cycles, and the bus runs at
half the core clock. The arithmetic is on the
[CRC method page](method-crc.md#the-nucleo-h723zg-at-520-mhz).

## Toolchain

One pinned container image builds everything: arm-none-eabi-gcc 14.2.1 with
newlib-nano, clang 21 for the libraries in clang runs, and GenMC for model
checking. Library versions are pinned by commit in `libs.lock`. Each result
record stores the toolchain, flags, firmware hash and library commits.

In our tools from v1.21.42 on, the benchmark's C libraries and our adapters
are compiled without `-ffreestanding`; in earlier versions with it. The same
goes for pxq, which is C++; the other C++ code and the Rust code are without
it in every version. With the flag GCC calls `memcpy` even for a copy of a
few bytes. A record names the commit of our tools that it was measured with.
The version at a row can be a newer one: it is the one its library last
passed our checks with.

On 2026-12-26 the speed and size of QuantumLeaps LFRB and of micoring's
single-context form are from builds without the flag. Those of
the other C libraries, of micoring's other forms and of pxq are from builds
with it. We built every configuration both ways and compared the images. Most
are the same byte for byte. In the others what differs is the set-up, which
is not timed, or a read: that of the FreeRTOS stream buffer, and the block
read of pxq and, on the Cortex-M0+ only, of diffstorm cb, RT-Thread and
micoring. For these reads we estimate a difference of at most about 2 %. The
estimate comes from an emulator, for one Cortex-M4 and one Cortex-M0+ build,
not from a board; we have none for the Cortex-M7 and M33, nor for pxq's two
forms with the Pico 2's SIO lock. Without the flag the code of these
configurations is from 24 bytes smaller to 12 bytes larger. They were not
measured again.

The firmware of the stress tests is compiled with the flag in every version.

## Benchmark

Each library operation is timed around a single call with the board's cycle
counter: one byte push and pop, bursts, blocks of 4, 16 and 64 bytes, and
the zero-copy (DMA) API where a library has one, with the cache on and off,
with code in flash and in SRAM. The fixed overhead of the timing call is
measured and subtracted. Numbers are cycles, so boards with different
clocks can be compared.

Each configuration is measured in a firmware image of its own (benchmark
version 2): the timing code is a fixed part, the same bytes in every image
of a board, and the image holds one configuration next to it, so no number
depends on which other libraries were built with it. Every configuration is
built at eight placements (the image moved by 0, 4 ... 28 bytes) and each
image is run in two passes; the pages show the value at placement 0 and the
range over all sixteen runs. A library the compiler inlines pays no call; a
library compiled on its own lies at least 6144 bytes from its caller, the
same for every library
([what the distance costs](../../reports/2026-11-23-bench-v2-far-call.md)).
`memcpy` is in the fixed part: next to the code of an inlined library, and
at that distance from a library compiled on its own, which so pays the
distance once more when it copies a block with `memcpy`. Where `memcpy`
itself lies is the same in every image and is not varied. On the three ST
boards many numbers depend on where the code lies modulo 8 bytes; the
range shows it
([report](../../reports/2026-11-23-bench-v2-placement-period.md)).
The same code and data that is in every image, the baseline, must measure
the same in every run of a board, and is recorded with each run. What changed:
[change log](#log-2026-11-22-v2-bench). In version 1, used until this replaced
it, all libraries were linked into one firmware; its records are kept as an
archived series ([records](../../records/README.md)).

What the distance costs a single byte: nothing on the NUCLEO-G0B1RE and
NUCLEO-G474RE, -2 to +6 cycles on the nRF5340 DK and SAM D20, less than a cycle
on the Pico 2 with its cache on, and 3 to 15 cycles (median 6) on the
NUCLEO-H723ZG with the cache on. Inlined whole, with no call: ETL's three
queues, heapless `spsc::Queue` and `mpmc::Queue`, DNedic lockfree
`mpmc::Queue`, Mbed CE CircularBuffer, polycratia spscring, rt-spsc and Zephyr
ring_buf; of pxq ⚠ the single-byte push and pop. The Rust libraries are
compiled with rustc (the same optimisation level, the core's soft-float
target) into a static library linked into the same C firmware, and are called
and timed through the same code, with the C library's `memcpy`.

## Code and RAM

What a configuration adds to a firmware on a board, in bytes: flash (code,
constants and initial values) and RAM (static data). The benchmark firmware
is linked with that configuration alone and with no library, and the
difference is taken. It is for our use of the library: the benchmark's calls,
our small adapter, a buffer of 127 or 128 bytes, and what the library pulls in
(division or atomic helpers, a critical section, for the FreeRTOS stream
buffer our minimal kernel stand-in). `memcpy`, `memmove` and `memset` are in
every firmware and not counted. The compiler and flags are the speeds',
without the 32-byte alignment of the timed functions. Where a row has
zero-copy numbers, the code of those calls is in the figures too; micoring is
the exception, since its zero-copy interface is a ring type of its own.
bbqueue and embassy-sync Pipe bring Rust's panic and formatting code, several
kilobytes. Another use of the API, element type or size will differ.

## The comparison page's score

For each speed with a weight, a configuration gets the board's fastest value
divided by its own: 1 for the fastest, 0.5 for twice the cycles, 0 without
such an API. The score is the weighted mean of these, times 100; higher is
better. The speeds are mean cycles per call at placement 0, with the code in
flash and the cache or flash accelerator on. "64-byte block": cycles per byte,
the mean of write and read. "Zero-copy": the cycles of the library's own calls
around a 64-byte transfer, the mean of write and read.

## ISR stress test

A timer interrupt and the main loop pass a byte sequence through the buffer
in both directions, single bytes, blocks and zero-copy, with random
interrupt periods and random pauses so the buffer runs full and empty under
preemption. Any lost, duplicated, reordered or torn byte is an error.

A run counts only if the **negative control** (a ring buffer with a
deliberate ordering bug) is caught in it, which shows the run was able to
find such a bug.

A library is **starved** when the interrupt load leaves its other side no
time to finish. That is reported and never counted as a pass: the run is
not counted for that library, and in the multi-producer test below the
whole run is left out.

Random interrupts can miss a narrow window. The **interrupt sweep** does not
rely on chance: for every call it fires one interrupt at every delay from
the start of the call, one cycle apart, from five fill levels and 256 start
positions, and afterwards drains the buffer and checks the number of bytes.
The interrupted program counters are recorded, so the record shows which
instructions of each library function were interrupted.

Four **mutants**, ring buffers with one deliberate defect each, run next to
the libraries and show which mode can find which kind of defect: the sweep
catches every mutant in every run in the directions where its defect can
show, the random modes sometimes miss
([report](../../reports/2026-11-13-night-sweep-mutants-wave4.md)).

Multi-producer and multi-consumer libraries are tested with two interrupts
at different priorities. On the RP2350 the other side can also run on the
second core (SMP). There the libraries built on C11 or C++ atomics run;
a result there is a verdict only where the library's own documentation
names threads or cores, and is shown as observed otherwise
([change log](#log-2026-12-01-two-cores)).

Each count names the order check that ran: an exact successor per producer
(MPSC), increasing or exact per consumer (SPMC on one core), or none beyond
every value being taken exactly as often as it was put (SPMC on two cores,
MPMC).

In the multi-producer test the control is a single-producer buffer used by
two producers or two consumers. Random interrupts catch it less often at
the slow interrupt rates, so at the two slowest rates every run uses
**aimed interrupts** (in the campaign of 2026-11-17/18, half of them): a timer is armed just before each push or pop with a
short random delay, so that the interrupt lands inside the operation
rather than by chance. The runs at those rates also record the address
each interrupt landed on, and the report shows for each library how many
of the places where an interrupt can land were hit
([report of 2026-11-22](../../reports/2026-11-22-lwrb-v3.4.0-rerun.md),
[of 2026-11-20](../../reports/2026-11-20-publication-rerun.md),
[of 2026-11-18](../../reports/2026-11-18-mp-campaign-coverage.md)).

**One library per reset** (night campaigns from 2026-11-14 on; earlier
campaigns ran all libraries in one start, and the two kinds are not added
together). The board is flashed once; for each
library the host selects it, resets the board and reads that library's
results as soon as it reports that it is done. A library that hangs or
overwrites memory then cannot block or change the results of the others; it
is reported as not finished, and the run does not count as error-free. On
boards with a serial port to the host (all six) the selection and the "done"
go over that port, and the debug port is not touched while a library runs.
Since the campaign of 2026-11-15/16 each library also has its own firmware
image, which holds no other library's code; all images lie side by side in
flash with a small boot stub that starts the selected one. Adding or
changing one library therefore cannot change another library's image or
result. The comparison page shows only campaigns run this way.

## Model checking

Libraries that promise lock-free concurrency with C11 or C++ atomics are
checked with GenMC under the RC11 memory model, for all interleavings of a
producer and a consumer thread. Every pass comes with mutants (a release or
acquire weakened to relaxed) that must fail, and with reachability probes
that show the full and empty states were explored. pxq is checked as two
cores, in its atomics build (Thumb-2, hosts) and in its thread-analysis read
mode; its volatile build on M0/M0+/M23 is not model-checked, and the
one-core contract check runs both builds
([change log](#log-2026-12-01-genmc-pxq)).

## One-core contract check

GenMC cannot judge the libraries that rely on one core instead of C11
atomics (volatile indices, compiler barriers, interrupt masking): under the
C/C++ memory model such code always has data races. The
[contract check](../../verify/contract/README.md) executes their contract
instead. The library is compiled for the lab host; main's call runs one
instruction at a time under the trap flag, and the interrupt's call is made
at every instruction, and in a second pass at every pair of instructions,
from every start position and fill level of an eight-slot buffer. Interrupt
masking becomes a flag, so an interrupt inside a masked section is taken
right after it, as on a Cortex-M. A configuration passes if every result
is one the calls give one after the other and also what an ideal FIFO
gives, for single bytes, blocks and zero-copy calls alike
([change log](#log-2026-12-06-contract-blocks)). The negative control and
five mutants must fail in every run. The check does not see what a compiler for the target makes of
the code (the interrupt sweep on the boards does) or two cores.

## Wrap check

A ring buffer keeps its place with indices or counters that wrap: at the end
of the storage, or at the end of their type (2<sup>8</sup>, 2<sup>16</sup>,
2<sup>32</sup>). The speed benchmark and the stress tests run for minutes and
cross few of these wraps. The [wrap check](wrap.html)
([`verify/wrap`](../../verify/wrap/wrap.cpp)) drives every configuration a
library documents, in one context on the lab host, across all of them, and
compares every call and every byte with a model FIFO of the capacity the
documentation gives. A byte lost, repeated or out of place shows, and so does a
push that succeeds on a full buffer or fails with room left.

- **The configurations** are the ones the documentation permits: its element
  types, sizes from the smallest to the largest it allows, and the build
  options that change the index or the lock. Each is listed with the
  documentation's words, file and line, in
  [`verify/wrap/configs.tsv`](../../verify/wrap/configs.tsv). The benchmark's
  own adapters are checked as well, at the benchmark's size.
- **What is crossed:**
  - indices of 8 or 16 bits: every start value;
  - indices reduced modulo the storage: every slot position, for several laps;
  - wider counters: bands of start positions just below and above each wrap.
    Between the bands, blocks of varying size are pumped through, every byte
    checked, past 2<sup>16</sup> and 2<sup>32</sup> bytes.
  - A 64-bit counter on a 64-bit host cannot be wrapped in a run. Its wrap
    is not reached, and a row never says otherwise.
- **The fill levels:** each crossing of a counter's wrap is made at four fill
  levels: empty, one element, one short of full, and full.
- **At each start position:**
  - pop from empty;
  - fill one by one, and push into full, single and as a block;
  - drain one by one;
  - blocks of the capacity, and of capacity less one then two, so that a
    block call crosses the end of the storage;
  - zero-length calls and block counts near `SIZE_MAX`, which must be clamped
    or refused as documented.
- **Where the library has them,** the same checks cover its documented
  further calls (peek, skip, fill level, free space, clear), the overwrite
  mode and zero-copy areas.
  - **The overwrite mode** is driven from full through twice its capacity
    and more without a read. After each overwrite the fill level and the
    contents must be those of a FIFO that drops its oldest element.
  - **Element types other than bytes** must come back whole. A type that
    counts its objects must balance after every lap. An over-aligned type
    must keep its alignment.
- **x86_64 and i386.** Every set runs twice:
  - on x86_64;
  - on i386 with `-m32`, so that `size_t`, `unsigned long` and Rust's `usize`
    are 32 bits, as on the boards.
  - A counter of that type wraps at 2<sup>32</sup> on a board, and only the
    i386 run reaches that wrap.
- **The controls gate.** Every run includes small FIFOs of the harness's own:
  - a reference that must pass, and one that holds 15 to 20 elements depending
    on where the reader is;
  - planted defects that must be caught where they must be:
    - a counter reduced with `%` by a size that is not a power of two (wrong
      at the 2<sup>32</sup> wrap, at each fill level);
    - a block write that does not split at the end of the storage;
    - full reported one element early;
    - an overwrite that loses track after twice the capacity;
    - a varying-capacity FIFO that loses an element.
  - The Rust set has its own reference and two of these defects behind the
    same Rust interface as the libraries.
  - A run whose controls are not all caught is not a result.
- **The sanitizer run** is a kind of its own: the same configurations, built
  with AddressSanitizer and UndefinedBehaviorSanitizer on x86_64.
  - Its verdict is "no sanitizer report", not "pass".
  - Its own control, a write one past its storage, must be stopped by a
    sanitizer report.
  - It runs in the fast form, which stops after the 16-bit crossings. It
    therefore leaves the 2<sup>32</sup> crossings, and the controls planted
    there, to the plain x86_64 and i386 runs, and it names them as left out.
  - The Rust libraries are not in it: the sanitizers do not instrument Rust
    code built with a stable compiler.
- **Results:** one file per set and build, machine-written from the run's
  log, in [`verify/wrap/results`](../../verify/wrap/results). The
  [wrap check page](wrap.html) shows them per library.
- **Not run:** Nordic's `nrf_ringbuf`. Its licence (clause 4 of
  `nrf_ringbuf.h`) says it "must only be used with a Nordic Semiconductor ASA
  integrated circuit", so it is not run on the lab host.
- **What the check does not see:**
  - interrupts and a second core (the stress tests and the contract check
    do);
  - a compiler for the target (it runs on the host, at `-O2`).

## Capabilities

What a configuration can be used for is read from its library's own
documentation at its pin, with the same six questions for every library:
can a producer and a consumer run on two cores; can there be more than one
producer or consumer; does a write on a full buffer replace the oldest data
(overwrite); are there calls that wait for space or data, or async calls
(blocking); can the elements be other than bytes; and does it hand out an
area of the buffer to write or read in place, as for DMA (zero-copy)? Each
answer is *this configuration* (documented
for the row that is measured), *another configuration* (a configuration the
library ships, another topology, class, kernel or build option, which is
named, with its own row, its test result, or "not measured"), *only with
the application's own lock* (a no: the documentation leaves it to the
application to lock around the calls), *no* (the documentation says no),
*not stated* (it says nothing) or *not read*. A form a library offers in
another configuration is never shown as a plain "no". The answers, with
file and line, are in `page/capabilities.json` of each library under `libs/`, and the
[capability matrix](capabilities.html) shows them library by library. A
"no" is the documentation's own where it says so; where it is our reading
of the calls, it says that instead: "its calls return at once" (a
documented call that returns on a full or empty buffer, for blocking) or
"its calls take bytes only" (for element types). A switch the library
marks as development, test or experimental is not a form it ships: its
answer is "not stated", with the switch named.
Each answer also says what tested it here (the stress test, GenMC, the wrap
check) and whether a benchmark times it; for zero-copy, the stress test's
DMA mode runs and is timed for the configurations that offer it.

- **A row of its own,** measured and tested like the others, is for a
  configuration that changes what the library promises (which contexts or
  cores, how many producers or consumers) or what the user pays by a
  documented build or template choice (the lock, the topology, atomics on
  or off). Until it has one, its cells say "another configuration", named,
  and "not measured".
- **Also offers, not measured:** another class or type of the library with
  another shape, blocking or async calls, overwrite, element types beyond
  bytes, and build options for the counter type or the cache line, each
  with its place and what of it is tested (often the wrap check).

## Campaigns

Overnight campaigns repeat the stress test with new random seeds, interrupt
rates, cache settings and code locations, and a report lists every run
with its status. The campaign the comparison shows ran at one commit with
gcc -O2 ([report](../../reports/2026-11-22-lwrb-v3.4.0-rerun.md)); earlier
campaigns also rotated the compiler flags (-Os, -O3, -O2 with LTO, -Os
with LTO, and clang).

## Conflict of interest

pxq RingBuffer_PackedState is written by the project owner, and it is
also offered under a commercial licence (GPL-3.0 or commercial). It is
in the comparison because the comparison is meant to help choose a
library, and leaving out one that users can pick would make it less
useful. This is how we handle it, and where it is not even:

- **Marked.** ⚠ next to every pxq row in the comparison and in the
  tables of the results, and `"own": true` in the data files. Not every
  older report carries the mark.
- **The same tests, in its one-core modes.** pxq runs every test the
  others run, in each of its one-core modes (SPSC, MPSC, SPMC, MPMC,
  producer reservations). That is why it has four rows in the
  multi-producer test: more rows, not better treatment. Its two-core form,
  `Topology::CrossCore<...>` (since 1.7.0), is model-checked, and its
  `CrossCore<SPSC<>>` form ran the ISR stress test on the Pico 2's two
  cores on 2026-12-04 with 0 errors (results, N7). Its
  weaknesses are measured the same way: its one-core modes with several
  producers or consumers mask interrupts, which does nothing against a
  second core, so on the two cores of the Pico 2 they give errors (they
  do not promise to work there, and the results say so); and on the
  Cortex-M7 its default layout puts the indices in a cache line with its
  data, so a DMA can only use it in non-cacheable memory (its
  `Topology::CacheAligned`, since 1.7.0, is for that case and passed the
  H723's cached DMA test).
- **No test is changed to suit it.** Every change to the method is
  recorded in the [change log](#change-log), with how it affects the
  numbers, and in the reports, which are published with the results; anyone can check whether one favours
  pxq.
- **pxq has changed during the project, and the others have not had
  that chance yet.** It went from 1.3.2 to 1.4.0, 1.5.0, 1.6.0 and 1.7.0
  while these tests ran, partly because of what they showed. Every result names the
  version it was measured with. Every other maintainer gets the same
  offer: a new version is tested the same way (diffstorm/cb was, after
  its fix), and each library's adapter, the small piece of code written
  here to drive it, can be reviewed and improved by its maintainer.
- **The owner hears first about pxq; the others hear when we find
  something.** What the lab finds about another library goes to its
  maintainer when found, not at publication; defects first in private,
  with 90 days before publication.
- **Outside repetition.** No result has been repeated outside the
  project yet, pxq's included; [Repeats](repeats.html) shows how to do
  it with one of the boards. In the long run the trust in every result
  here rests on people outside repeating it and getting the same.
  Because the owner has both a library and this comparison, pxq needs
  more outside repetitions than the others before its results count as
  equally certain.
- **No ranking by us.** The comparison is sorted by name until the
  reader sets weights; a ranking comes only from the reader's weights.

## Change log

<details id="change-log" markdown="1">
<summary><strong>Change log</strong>: what changed in the method, newest first, and how it affects the numbers or how to read them; the changes that concern every kind are here, the CRC kind's and the pools' on their method pages</summary>

- <span id="log-PUBDAY-records-that-do-not-rebuild"></span>**PUBDAY, Records that do not rebuild with the plain command.**
  Since release-53 (2026-12-26) our tools build the ring buffers and the pools without `-ffreestanding`, and 88 of the ring
  buffers' speed records no longer rebuild from a release tree. The page on repeating our results did not say so. It does
  now, and says [how to rebuild them](reproduce.md#records-that-do-not-rebuild-from-a-release-tree); each of the 88 has
  been rebuilt that way. No number changed.
- <span id="log-2026-12-26-lfrb-4-1-0"></span>**2026-12-26, QuantumLeaps LFRB updated from 4.0.2 to 4.1.0; its block
  transfers now use the library's own block calls.**
    - Until now LFRB's block numbers were loops over its single calls, because the library had no block call. 4.1.0 adds
      `RingBuf_put_block` and `RingBuf_get_block` in a file of their own, `ring_buf_block.c`, which a user adds to the
      build. The block numbers are now those calls.
    - Blocks of 64 bytes, in cycles per byte: nRF5340 DK 53.59 → 3.55; Pico 2 43.83 → 2.80; SAM D20 75.48 → 12.19; G0B1
      79.91 → 12.24; G474 53.41 → 3.16; H723 42.32 → 3.26.
    - Flash now includes the block calls: 484 to 524 bytes, before 256 to 276. RAM is unchanged at 140 bytes.
    - The code of push and pop is the same as in 4.0.2. Their numbers are measured again; the largest change is 2 cycles
      (pop on the nRF5340 DK).
    - The stress tests on the six boards, the wrap check, the contract check and the GenMC model check were run again on
      4.1.0, now with the block calls. No error was found.
- <span id="log-2026-12-26-measured-again"></span>**2026-12-26, Zephyr's ring buffer and micoring's single-context form measured
  again.** Their speed and size on the six boards are from new builds, in which the libraries' C code and our adapters
  are compiled without `-ffreestanding`. With that flag a copy of a few bytes is a call of `memcpy`
  ([toolchain](#toolchain)). What moved, from the old build to the new, is given here for code in flash with the cache or
  flash accelerator on, over the six boards: the mean over the eight placements, new against old. The tables show the
  value at placement 0 and the range instead.
    - Zephyr ring_buf: one byte takes 31 to 43 % fewer cycles to push and 21 to 39 % fewer to pop; a block of 64 bytes takes
      from 1 % fewer to the same. With CONFIG_SMP: 26 to 38 % fewer, 23 to 34 % fewer, and the same to within 0.2 %. The
      code is 12 to 28 bytes smaller.
    - micoring, single-context: one byte takes 6 to 32 % fewer cycles to push, and from 13 % fewer to 1 % more to pop; a
      block of 64 bytes from 1 % fewer to 2 % more. Its code size is the same.
    - With the cache or accelerator off, Zephyr's two forms take fewer cycles for one byte on every board: 36 to 49 % to
      push and 31 to 48 % to pop. micoring's push takes more than before on three boards: 10 % on the NUCLEO-G474RE, 13 % on
      the NUCLEO-H723ZG and 22 % on the Pico 2. On the nRF5340 DK it takes 1 % more, and on the two Cortex-M0+ boards 6 and
      7 % fewer.
    - Not measured again, and unchanged: every other configuration, and every result of the stress tests and the checks
      on the host.

  The sentence on the flag above the results tables is gone.
- <span id="log-2026-12-24-freestanding"></span>**2026-12-24, The compiler flag `-ffreestanding` is described.** The C code, and
  pxq's C++, is compiled with it. In a build without it Zephyr's ring buffer puts and gets one byte without a call of
  `memcpy`, and micoring's single-context form calls another function when it puts one element, so those operations can
  take fewer cycles than shown. The [toolchain section](#toolchain) says so, and so does a sentence on the results page.
  No number changed.
- <span id="log-2026-12-23-micoring"></span>**2026-12-23, micoring updated from 1.0.0 to 1.0.1; three more of its modes and
  its zero-copy interface measured.**
    - Its rows go from two to five. The single-context mode and the atomic SPSC mode were here before; the padded, the
      shadow, and the padded + shadow SPSC modes are new. All five were measured on the six boards.
    - Block transfers changed most. In 1.0.0 the library's block calls (`mring_push_many`/`mring_pop_many`) called its
      single push or pop once per element. In 1.0.1 they copy the block with one `memcpy`, or two where it crosses the
      end of the storage. Our adapter calls the same two functions as before. The "block" speed cell, in cycles per
      byte, 1.0.0 → 1.0.1:

      | Board | Single-context | Atomic SPSC |
      |---|---|---|
      | nRF5340 DK | 77.0 → 4.3 | 118.4 → 4.4 |
      | Pico 2 | 50.7 → 3.4 | 75.7 → 3.5 |
      | SAM D20 | 91.1 → 13.6 | 131.4 → 13.6 |
      | G0B1 | 91.8 → 13.3 | 128.7 → 13.4 |
      | G474 | 66.5 → 4.9 | 96.9 → 4.9 |
      | H723 | 36.8 → 3.5 | 60.0 → 3.9 |

    - In these two modes single push and pop moved by between 3 cycles less and 5 more. Flash, over the six boards:
      564–672 bytes at 1.0.0, 704–1072 at 1.0.1 in the single-context mode; 724–832 and 872–1296 in the atomic one. It
      holds the single and the block calls and not the zero-copy interface. RAM is unchanged.
    - In the shadow and the padded + shadow mode a block call may move fewer elements than are free or held, and
      returns how many it moved. The measured block transfers there call again for the rest.
    - The zero-copy interface, `mring_zc_t`, is a ring of its own with its own storage. It is timed in all five modes
      and runs in the interrupt stress test in the four SPSC modes.
- <span id="log-2026-12-22-halves"></span>**2026-12-22, A value exactly halfway between two shown numbers is rounded up.**
  The results page rounded it to the even digit and the comparison page up, so the two could differ by one in the last
  digit. Both now round up: two cells of the results page's speed table change by one in the last digit. No
  measurement changed.
- <span id="log-2026-12-21-isr-one-day"></span>**2026-12-21, Interrupt stress campaigns of one day shown together.** Where a
  configuration ran more than one interrupt stress campaign on the same day with the same library version, its cell
  now counts the runs of all of them. This concerns diffstorm cb's campaigns of 2026-12-15: its cells on five boards
  count 13 runs instead of 9, still without an error.
- <span id="log-2026-12-15-diffstorm-cb"></span>**2026-12-15, diffstorm cb updated from 1.3 to 1.5; its block transfers
  now use the library's block calls.**
    - Until now our adapter for diffstorm cb made a block transfer as a loop over the library's element calls
      (`cb_insert`/`cb_remove`), although the library has block calls (`cb_insert_bulk`/`cb_remove_bulk`). From 1.5 on
      the adapter calls them. For this library that changes: the "block" speed cell on every board, in cycles per
      byte (nRF5340 DK 82.1 → 4.0; Pico 2 62.3 → 3.1; SAM D20 131.5 → 13.0; G0B1 141.4 → 13.2; G474 77.9 → 4.2;
      H723 57.8 → 3.5); the block modes of the interrupt stress test, on the Pico 2 also the two-core block modes;
      and flash, which now includes the block calls (nRF5340 DK and Pico 2: 472 → 932 bytes; SAM D20 and G0B1:
      756 → 1248; G474: 464 → 928; H723: 476 → 948). RAM is unchanged (164 bytes). The "push" and "pop" cells and
      the single-element modes mean the same as before.
    - Why: the numbers should show the library's own block path, which is what a user of block transfers calls.
- <span id="log-2026-12-15-results-records"></span>**2026-12-15, The results page reads the same records as the
  comparison page.** Since the records of 2026-12-13 were added, the comparison page has shown each configuration's
  newest speed record, while the results page's speed table and the board lines under it still read an older set of
  records. Where a configuration had been measured again on 2026-12-13, the two pages could differ. Three cells on
  the Pico 2 did, by one cycle after rounding: DNedic lockfree spsc::RingBuf (C++) push (83, now 84), FreeRTOS
  stream buffer (C) push and pop (209 / 172, now 210 / 171) and RT-Thread rt_ringbuffer + interrupt lock (C) push
  (58, now 59). The board lines now also name the configurations measured again on 2026-12-13. Both pages now read
  each configuration's newest record. No measurement changed.
- <span id="log-2026-12-15-contract-crates"></span>**2026-12-15, The host contract check builds each Rust library
  from its own crate.** Since the change of 2026-12-15 ([that entry](#log-2026-12-15-rust-crates)) the contract
  script stopped before checking any library, because it still looked for the Rust adapters in one shared
  directory. It now builds each library's crate from its own directory. No shown result changes: every contract
  result shown was made before that change or with the corrected script.
- <span id="log-2026-12-15-rust-crates"></span>**2026-12-15, Each Rust library built as its own crate; bbqueue's and
  `Pipe`'s flash.**
    - Until now our Rust adapters for bbqueue, heapless and embassy-sync were built as one crate, which every Rust
      configuration's image linked. Now each Rust library is built as its own crate, with its own pins, under its
      library (`libs/<library>/`), and an image links its own library's crate.
    - The ring buffers' Rust configurations (bbqueue, heapless `spsc::Queue` and `mpmc::Queue`, embassy-sync `Pipe`)
      were measured again with the size step on this build. Flash, shown until now → now:

      | Board | bbqueue | embassy-sync `Pipe` |
      |---|---|---|
      | G474 | 7548 → 7476 | 1448 → 1436 |
      | G0B1 | 7656 → 7584 | 1300 → 1288 |
      | H723 | 7596 → 7524 | 1484 → 1472 |
      | SAM D20 | 7724 → 7584 | 1300 → 1288 |
      | nRF5340 | 7492 → 7420 | 1448 → 1436 |
      | Pico 2 | 7492 → 7420 | 1644 → 1632 |

    - bbqueue is 72 bytes smaller on every board. Its image held a panic-location string of embassy-sync, the source
      path of its `ring_buffer.rs` (74 bytes with its terminating NUL); with alignment, flash falls by 72. In the one
      crate, the libraries' string constants were merged into one section that the linker keeps whole, so one
      library's string was in another's image.
    - On the SAM D20 the number shown until now was from 2026-12-12, as bbqueue was not measured again there on
      2026-12-14 ([that entry](#log-2026-12-14-updates)); its build fell by the 68 bytes of that entry too, so the
      shown number moves by 140.
    - `Pipe` is 12 bytes smaller on every board: an 11-byte panic-location string, `src/lib.rs`, and 1 byte of
      alignment.
    - heapless `spsc::Queue` and `mpmc::Queue` are the same on every board. RAM is the same everywhere. No other row
      moves.
    - The pools' and the timers' Rust adapters are split the same way (heapless pool, atomic-pool;
      embassy-time-queue-utils, rtic-time). Their numbers are the same: the new build gives the same flash and RAM
      on every board, and their records keep the tools version they were made with.
    - Each cell shows its newest result, with its date and tools version under "more". The older results stay in the
      tree.
- <span id="log-2026-12-15-record-copies"></span>**2026-12-15, Each configuration's records under its own
  library.**
    - Some records hold several libraries' results in one file: the stress campaigns' records, the size records of
      2026-11-30, the timers' and the CRC kind's size records, and the campaign summaries of 2026-11-22 and
      2026-12-01.
    - Each configuration now has its own copy of each one its results come from, under its library
      (`libs/<library>/<kind>/<unit>/configs/<id>/records/`). A copy holds that configuration's part only. Its
      `member_copy` field names the whole record and its SHA-256, so the copy can be checked against it. The
      configuration's results name its copy.
    - The stress campaigns' copies were there before, but each held the whole campaign. Now each holds its own part.
    - No number changes. The whole records stay in the tree. [The records' README](../../records/README.md) says
      where each copy is and what checks it.
    - Why: each library's records can then be rebuilt and checked from the tools and that library's own files.
- <span id="log-2026-12-14-updates"></span>**2026-12-14, Two libraries updated; the configurations built with them
  measured again.**
    - **polycratia spscring:** moves from commit 2cf940c to f6e9d97.
        - Its images are built byte for byte the same as at the old pin on every board, so its numbers are the same.
        - Its quotes were read again; only their line numbers moved.
        - The new call `try_emplace` is listed under "also offers", not tested.
    - **embassy-sync:** moves from 0.8.0 to 0.9.0 (`Pipe`, `Channel`).
        - `Pipe` is slower at 0.9.0. Median change per board, with the range:

          | Board | Median | Range |
          |---|---|---|
          | G474 | +40.2 % | +28.7 to +74.7 |
          | G0B1 | +25.6 % | +10.7 to +36.7 |
          | H723 | +36.9 % | +18.3 to +52.2 |
          | SAM D20 | +22.8 % | +10.5 to +31.1 |
          | nRF5340 | +42.1 % | +33.6 to +56.2 |
          | Pico 2 | +26.2 % | +20.1 to +33.9 |

          Why: at 0.9.0 its raw mutexes are built on mutex-traits, a blocking mutex that cannot be entered twice.
          Each enter and leave costs four calls and a lock flag. Our builds do not use link-time optimisation. A
          build that uses it may inline those calls; that is not measured here.
        - `Pipe`'s code is much smaller at 0.9.0; RAM is the same (160 bytes).

          | Board | Flash at 0.8.0 | Flash at 0.9.0 |
          |---|---|---|
          | G474 | 6424 | 1448 |
          | G0B1 | 6268 | 1300 |
          | H723 | 6460 | 1484 |
          | SAM D20 | 6268 | 1300 |
          | nRF5340 | 6452 | 1448 |
          | Pico 2 | 6860 | 1644 |

          Why: at 0.8.0, `Pipe` locked through a `RefCell`. The `RefCell`'s panic path for a second borrow brought
          core's formatting code into the image (about 1.8 KB on the Pico 2), and with it core's own strings: its
          source paths and its panic and formatting messages (about 3.5 KB). At 0.9.0 the raw mutex is a plain flag
          with no such panic, so that code and those strings are gone. The old number was what using `Pipe` 0.8.0
          cost in this build. `Pipe`'s own lock code changed little: about 0.66 KB now, 0.82 KB before.

          Corrected 2026-12-15: this entry first said those strings were mostly other adapters' and so our doing.
          They were core's own.
        - In the ISR stress test, `Pipe` now has one starved run on the G0B1, the SAM D20 and the nRF5340, each time
          at the densest interrupt setting.
            - A starved run is one where the interrupt load leaves the other side no time to finish. It is not an
              error, and it is not counted.
            - At 0.8.0 `Pipe` starved on the SAM D20 only. The likely reason for the new ones is the slower lock.
            - Every counted run has 0 errors, and the control is caught.
        - `Channel` passes the two-interrupt stress test on six boards in MPSC, SPMC and MPMC with no errors, the
          control caught. In SPMC on the SAM D20, 2 of its 8 runs starved; at 0.8.0 none did. Its note quotes
          0.9.0's own sentence.
        - The configuration `Pipe` with `ThreadModeRawMutex` is gone. It had no results, so only its "supported,
          not tested" line under the filter goes. The ring buffers now count 104 configurations.
        - `Pipe` now lists `try_write_all` and `wait_full` under "also offers", not tested. Its two-cores reading
          stays "not stated".
    - **Measured again with them (tools v1.18.1):** configurations that shared a written image with these updates
      ran in the same runs. Their library code did not change.
        - Speed: the same, to 0.0 %, on the G474 (5 configurations), G0B1 (5), H723 (10), SAM D20 (1) and nRF5340
          (11). On the Pico 2 (50) they move by −1.0 to +1.4 %, its usual spread with the cache on.
        - Size: 77 of 83 are the same. bbqueue's flash is 68 bytes smaller on its five boards; RAM is the same.
          Why: bbqueue's own code is the same size, but its size image carries our Rust adapter library's merged
          string constants whole. With embassy-sync 0.9.0 one string left that section: the source path of
          embassy-sync's `pipe.rs`, a panic location of 67 bytes (68 with alignment).
        - ISR stress (spscring's and `Pipe`'s groups): every counted run has 0 errors, and the control is caught.
        - Each such cell shows its newest result, with its date and tools version under "more". The older results
          stay in the tree.
        - Where the newest result has fewer runs, the cell shows that number: pxq `RingBuffer_PackedState` and
          Zephyr `ring_buf` on the Pico 2 show 17 runs, where 21 were shown before.

- <span id="log-2026-12-13-genmc-labels"></span>**2026-12-13, GenMC results named an older commit in their label.**
    - The GenMC results of 2026-12-09 for rigtorp SPSCQueue, polycratia spscring and QuantumLeaps LFRB named in their
      "check" label a commit older than the one checked (59a6a938, 9d2445a5 and 0d6354a1). They were made at the pins
      of that day: cd49c7cb, 2cf940c and eff2f103.
    - They were run again on 2026-12-13 with each label taken from the pin. Every verdict is the same: pass, with
      1136, 6132 and 7118 executions as before. polycratia spscring ran at its new pin f6e9d97.
    - The results of 2026-12-09 stay in the tree.
- <span id="log-2026-12-13-size-step"></span>**2026-12-13, Code / RAM from one size step.** Every configuration's
  code and RAM bytes are now measured by one size step (tools v1.17.1, `firmware/nrf5340-rb-bench/rbsize.sh` and
  `rbsize.py`): the benchmark's main of version 2 with that one configuration beside the baseline, against the same
  main with an empty entry, built with `SIZE=1` (no function alignment padding) and the board's flash linker script.
  Flash is text + data; RAM is data + bss less our allocator's arena. Each configuration is built as the tools version
  it is tested with builds it; its record names that version and the step's. Until now the bytes came from the size
  records of 2026-11-30, made with version 1's main per set and an empty image per set; those results stay in the tree,
  and the newest result per board is the one shown.
    - 15 configurations get a size for the first time (63 cells). Four measured configurations still have none, as
      they have no benchmark adapter (embassy-sync `Channel`, pxq `Topology::MPSC` reserve/commit and its two
      cross-core forms): their Code / RAM reads "not tested".
    - Of the 39 configurations with an earlier size, 33 are the same on every board. Six move, in 18 cells:
      rigtorp `SPSCQueue` on all six boards (RAM 444 → 380, on the SAM D20 440 → 376; flash nRF5340 400 → 412,
      G0B1 412 → 460, G474 392 → 420, H723 392 → 428, SAM D20 412 → 460, Pico 2 400 → 412); polycratia spscring
      flash +4 on the nRF5340, G0B1, H723, SAM D20 and Pico 2; heapless `spsc::Queue` flash −4 on the G474 and +4 on
      the G0B1, H723 and SAM D20; heapless `mpmc::Queue`, bbqueue and embassy-sync `Pipe` flash +4 on the H723.
    - Why: the libraries' objects are built as before (the same pins, compiler image and flags); what changed is
      what they are linked into. rigtorp's RAM moves by the padding in front of our allocator's 64-byte-aligned arena,
      which depends on the empty image's bss (rigtorp uses our allocator; its own RAM symbols are unchanged). The flash
      moves come from the link of the new main and empty image; which part of the link accounts for each cell is not
      established.
- <span id="log-2026-12-12-embassy-channel"></span>**2026-12-12, embassy-sync `Channel` on one core.** The
  two-interrupt stress test ran on one core for embassy-sync `Channel` in MPSC, SPMC and MPMC, on all six boards, 8
  runs per board and mode (tools v1.10.7, 2026-12-12). It is measured as a queue of 127 one-byte messages, written
  with `try_send` and read with `try_receive`. 0 errors in every run, and the control was caught. Until now these
  modes were listed for it as supported, not tested. No other number changes.
- <span id="log-2026-12-12-one-core-mpmc"></span>**2026-12-12, One core: MPMC measured, MPSC and SPMC measured
  again.** The two-interrupt stress test ran on one core for five configurations: DNedic lockfree `mpmc::Queue`,
  FreeRTOS stream buffer in critical sections, heapless `mpmc::Queue`, lwrb + PRIMASK lock and pxq `Topology::MPMC`.
  It ran on every board where each one runs, in all three modes, 8 runs per board and mode (tools v1.10.4,
  2026-12-11/12). MPMC on one core is new. These runs replace the five configurations' earlier one-core MPSC and SPMC
  counts: the SPMC runs use the exact order check, and the runs' records are in the release. The earlier result files
  stay in the tree. 0 errors in every valid run; on the SAM D20 the FreeRTOS form starved in 2 of its 8 MPSC runs,
  which are not valid by the test's rule. DNedic's `mpmc::Queue` does not link on the two Cortex-M0+ boards (G0B1,
  SAM D20): its push and pop need a 4-byte atomic compare-and-swap, which ARMv6-M has no instruction for. It is no
  longer listed on those boards.
- <span id="log-2026-12-11-bip-buffers-all-boards"></span>**2026-12-11, The two bip buffers on all six boards.**
  ETL `bip_buffer_spsc_atomic` and DNedic lockfree `spsc::BipartiteBuf` now have speed on the nRF5340, G0B1, G474,
  H723 and SAM D20 too (the Pico 2's came with [the entry before](#log-2026-12-10-pico2-cross-core-locks)), and the
  ISR stress test on all six boards: 17 runs per board, 0 errors, the control caught in every run (tools v1.10.2).
  The new bench records carry the boards' option registers: on the G0B1, G474, H723 and SAM D20 read after the
  series, not before it, as each record notes; on the nRF5340 before. Their sizes are not measured yet. No other
  number changes.
- <span id="log-2026-12-10-pico2-cross-core-locks"></span>**2026-12-10, pxq's cross-core lock forms on the Pico 2;
  results for two bip buffers.** The two-core stress test ran on the Raspberry Pi Pico 2: 24 board runs, 8 per mode
  (MPSC, SPMC, MPMC), from one image that holds all six of pxq's `Topology::CrossCore` lock forms and the control queue;
  each run exercises every form that declares the mode (MPSC: all six; SPMC and MPMC: the two MPMC forms). 0 errors,
  and the control was caught in every run. MPSC is checked as the exact successor per producer; SPMC on two cores and
  MPMC have no order check (counts per value only, and the multiset only)
  ([the order check's words](#log-2026-12-10-order-check-words)). Four of the forms have speed rows on the Pico 2. Two
  bip buffers, listed as supported before, now have results: ETL `bip_buffer_spsc_atomic` and DNedic lockfree
  `spsc::BipartiteBuf`, with speed on the Pico 2 only so far (the other boards follow), and the one-core contract
  check and GenMC on the host. A bip buffer's block call moves one contiguous region: at the end of the buffer it
  moves fewer elements than asked and returns that count, and the rest comes with the next call.
- <span id="log-2026-12-10-order-check-words"></span>**2026-12-10, Each two-interrupt count names the order check
  that ran.** The result files called the MPSC check and the one-core SPMC check "earlier", and the Pico 2's two-core
  SPMC count too, though no order check runs there; each count now names its check (MPSC: exact successor per
  producer, 7-bit sequence; SPMC on one core: increasing per consumer, 8-bit window, or exact; SPMC on two cores: none,
  counts per value only; MPMC: none, multiset only), and no number changes.
- <span id="log-2026-12-10-supported-configurations"></span>**2026-12-10, Configurations listed before they are
  measured; the page as a filter.** The ring buffers' comparison page now also lists the configurations a library's
  documentation declares before any is measured (56, in the group "Supported, not tested"), each with the line that
  declares it; their cells read "–", "not tested" or "not applicable" until a result file comes. The board,
  producer/consumer and cores selectors show a configuration where its documentation declares that use and on the
  boards it applies to; a configuration is no longer listed on a board it does not apply to (before, a library
  licensed for one vendor's chips only was listed on the other boards too). Two cores only on a board with two (the nRF5340, the Pico
  2); with a mode chosen, the stress cells show that mode only. The box "has a zero-copy API" reads the declared
  use, so it also keeps configurations whose zero-copy calls are not timed yet; the box for block calls is now
  "block API measured". No number changes.
- <span id="log-2026-12-10-g474-exact"></span>**2026-12-10, Two interrupts on the NUCLEO-G474RE under the exact
  order check; the tools' own control queue.** The two-interrupt stress test ran again on the NUCLEO-G474RE with
  tools v1.7.1, the SPMC runs under the exact order check
  ([the entry on the SPMC order check](#log-2026-12-09-spmc-order-check)): pxq's `Topology::MPMC` (MPSC and SPMC),
  `Topology::MPSC` (MPSC) and `Topology::SPMC` (SPMC), RIOT `tsrb`, and DNedic's and heapless's `mpmc::Queue` (each
  MPSC and SPMC); 8 runs for each, all valid, 0 errors, the control caught in every run. The comparison page
  shows these counts on the G474 in place of the earlier ones, and their records are in this release; no other
  board's count changes. From tools v1.7 the test's control is the tools' own SPSC queue; the results before
  2026-12-10 used another SPSC queue as the control. The rule for a valid run is unchanged.
- <span id="log-2026-12-10-one-row-one-configuration"></span>**2026-12-10, One row per measured configuration,
  every cell from its own result file.** The ring buffers' comparison page is now made by looping over each
  configuration's own files on its library's branch: what its documentation declares (producer/consumer modes,
  cores, use with interrupts, zero-copy, each with file and line) and one file per result (test, board, mode, cores,
  the numbers, date and source). A library used another way, with a lock, another class or another layout, is a row
  of its own: pxq's `Topology::MPSC`, `SPMC`, `MPMC` and `MPSC` with reserve/commit, `Topology::CrossCore` MPSC and
  SPMC with `OneCoreLock`, lwrb with a PRIMASK lock, the FreeRTOS stream buffer in critical sections, and DNedic's
  and heapless's `mpmc::Queue` (48 rows, were 38). Each cell is the configuration's result; "not tested" where its
  documentation declares that use and there is no result; "not applicable" where it does not declare it. The
  producer/consumer and cores selectors keep the configurations that declare that use and change no number; the mode
  views, the pointers to another configuration's result and the supported-not-tested rows from the readings are gone.
  Results outside a configuration's declared use are no longer shown: the configurations without documented
  interrupt use show speed and size only, two-core counts stand only where the documentation names two cores, and the
  two-interrupt test only where it names that mode. GenMC's cells are "not tested" until its runs are stored per
  configuration. Benchmark version 1 is no longer on the comparison page; its records stay archived. Where a
  configuration has several campaigns on a board, the newest counts; no count of a result still shown changes.
- <span id="log-2026-12-09-two-cores-pointer"></span>**2026-12-09, A two-core configuration's stress
  count in the stress column.** pxq's `Topology::CrossCore`, whose form is two cores, has no count
  of its own in the ISR stress test on one core: its stress column said "not tested" while its
  two-core count stood in the two-cores column. The stress column now shows that count too, "two
  cores: 0 in 13 runs" (the Pico 2), and in the MPSC and SPMC views its count with `OneCoreLock`
  (0 in 46 runs, code in flash and in SRAM); the table's groups and the "0 errors" filter go by
  it. Its runs on one core in the same campaign (0 errors in 21 runs) are in the cell's "more":
  one core is not the form its documentation names. In the MPSC and SPMC views of the boards
  other than the Pico 2 the two-cores column now shows the Pico 2's count of that mode, as the
  other views do. No number changes.
- <span id="log-2026-12-09-spmc-order-check"></span>**2026-12-09, The one-core SPMC order check: its
  limit, and an exact check.** In the two-interrupt stress test's SPMC mode each consumer checks
  that its next value is 1 to 127 ahead of its last, modulo 256; after the run every value must
  have been taken exactly as often as it was put (lost and duplicated values), a count that is
  exact. The order check has two limits. A value 129 to 255 places behind the consumer's last
  passes, so a reorder that large is not seen when every value is still taken once; a queue of at
  most 128 values cannot reorder so far while it works, only a defect could. And a legal gap of
  128 values or more (the other consumer takes that many while this one waits, the main loop
  refilling the queue) is reported as an error. One configuration met that limit on the night of
  2026-12-09: the FreeRTOS stream buffer in critical sections, SPMC, on the nRF5340 with its code
  in SRAM, had 3 order errors in one run, each a step of more than 127 values by the slower
  consumer (132 and 209), with no value lost or duplicated. Tools v1.4.1 add an exact check
  (`SEQ_CHECK`): each consumer rebuilds every value's full sequence number from the producer's
  count and requires it to increase and to lie within the queue's capacity of that count; any
  forward gap is legal. It holds on one core, with the main loop as the producer and a queue of
  fewer than 255 values. Run again with it the same evening on the nRF5340, that configuration
  had legal steps of up to 237 values and 0 errors, 0 values outside the window and 0 lost or
  duplicated; the comparison page shows that run, and the earlier one in the cell's "more". Every
  other SPMC count shown, of 2026-12-01/02 and 2026-12-09, is 0 errors under the earlier check,
  which would not have seen a reorder of 129 places or more. One-core campaigns from now on run
  with the exact check.
- <span id="log-2026-12-09-stress-night"></span>**2026-12-09, Stress tests of lock forms and new
  configurations; summaries instead of records.** On the night of 2026-12-09, with tools v1.4, the
  ISR stress test ran ETL `queue_lockable` with a PRIMASK lock and the lock forms of lwrb (a
  PRIMASK lock around every write and read) and of the FreeRTOS stream buffer (every send and
  receive inside a critical section) on all six boards: 13 runs per board each in the single, block
  and sweep modes (these forms lock each call and have no zero-copy path), all valid, 0 errors;
  and Nordic `nrf_ringbuf` on the nRF5340: 13 runs in the same modes, all valid, 0 errors,
  observed. The two-interrupt stress test ran the lock forms of
  lwrb and the FreeRTOS stream buffer on all six boards and pxq's `Topology::CrossCore` with
  `OneCoreLock` on the Pico 2's two cores: 0 errors, except the FreeRTOS stream buffer's 3 order
  errors on the nRF5340, false errors of the earlier SPMC order check
  ([the entry on the SPMC order check](#log-2026-12-09-spmc-order-check)); the control caught
  in 1020 of 1024 runs. The comparison page shows each
  count on the configuration and in the mode it was measured on: ETL's and Nordic's on their rows,
  the lock forms' ISR counts in the row's "more" and their two-interrupt counts in the MPSC and
  SPMC views of lwrb and the FreeRTOS stream buffer (the configurations those views show),
  CrossCore's in the two-cores column of those views. In the
  MPSC and SPMC views the rows in the two-interrupt test now show their own count on the board
  shown, where before they pointed to the results page; the results page's table of 2026-12-01/02
  is now made from the same counts and reads as before. The runs' records of these campaigns are
  not in this release: each library's counts per board and mode are in the test's summaries
  (`records/campaign/2026-12-09/`, `records/campaign/mp-2026-12-09/`,
  `records/campaign/mp-2026-12-02/`), and each says so. A count in a mode outside a library's
  documented use (two cores, for a library not made for them) is in its summary, marked so, and
  on no row.
- <span id="log-2026-12-09-phone"></span>**2026-12-09, The comparison page on a phone.** Under
  a library's name the ring buffers' comparison page now shows its version and tools version
  ("v3.4.0 · tools v1.2", the owner's library marked in words on that line) and at most one short
  line that tells the row from another of its library; the commit, the documentation's readings,
  file and line, and the other notes are in the row's "more". The group headings are short, the line
  under the table gives the counts, and the texts below the table are short items in closed folds,
  with links to this page's sections. The list of where the numbers come from names both stored
  runs of the one-core contract check (2026-12-06 and 2026-12-09); before, it named the first only.
  The CRC, pools, timers and Protocol Buffers comparison pages followed the same day: their list of
  where the numbers come from and their colour legends are in closed folds, and the texts below the
  table are short items. No number changes.
- <span id="log-2026-12-09-results-per-configuration"></span>**2026-12-09, A result
  only on the configuration it was measured on; rows supported, not tested.** On the ring
  buffers' comparison page a result now stands only on the configuration that produced it. In a
  view of MPSC, SPMC or MPMC the ISR stress, GenMC and one-core contract cells of a row no
  longer show the row's SPSC result: they say "tested on" and name the configurations of the row
  that were tested, with no number, or "not tested" where none was (the GenMC and contract cells
  that showed "–" before say so too). A mode in the stress test with two interrupts (MPSC and
  SPMC of pxq `RingBuffer_PackedState`, RIOT tsrb, wizard97 with the PRIMASK macros, and
  DNedic's and heapless's `mpmc::Queue`) points to its results on the results page; the table's
  groups and the "0 errors" filter follow the result of the mode shown. In a mode view the
  two-cores column says "tested on SPSC" instead of the SPSC count. A GenMC result is shown with
  the configurations it checked: ETL `queue_mpmc_mutex`'s is of MPSC and SPMC (so the default
  view says "tested on MPSC, SPMC"), and DNedic's `mpmc::Queue` result, of MPSC and SPMC, is now
  in those views. A view of a mode or of two cores also lists, after the measured rows, the
  configurations whose documentation offers that choice but that have no numbers for it
  ("Supported, not tested"), from the readings of their documentation alone, with no number and
  no verdict; they replace the list of configurations "not in this view" under the table. The
  MCP server (0.18.0) answers the same. No number changes.
- <span id="log-2026-12-09-mp-modes"></span>**2026-12-09, Four producer and
  consumer modes measured.** pxq's `Topology::CrossCore` with MPSC and with
  SPMC inside it (`OneCoreLock`: the several producers, or consumers, on one
  core), lwrb with a PRIMASK lock around every write and read, and FreeRTOS's
  stream buffer with each send and receive in a critical section were
  measured on 2026-12-08/09 as every other configuration: one image per
  configuration at eight placements, two passes, on the six boards. They are
  modes of their rows (the `Topology::CrossCore` row's MPSC and SPMC, lwrb's and
  the stream buffer's MPSC, SPMC and MPMC), shown when a mode is chosen. Each
  passed the host contract check in the modes it was checked in
  (`Topology::CrossCore`'s MPSC and SPMC, lwrb's and the stream buffer's
  MPMC); a mode not checked shows no verdict. For this series the boards'
  option registers were read right after it instead of before
  (2026-12-09T00:08:49Z to 00:08:51Z), and each of the four configurations'
  records says so (`option_registers_note`): on all six boards they were word
  for word what was read before the series of 2026-12-06, with no write or
  power cycle in between. In a mode view the two-cores column
  now says that no mode was measured on two cores and names what its count is
  of (SPSC). Every other configuration's images are unchanged, byte for byte.
  No other number changes.
- <span id="log-2026-12-08-row-texts"></span>**2026-12-08, Each fact once per row.** On the
  ring buffers' comparison page a row names each fact once: no single-context tag where the name
  says it, no list of modes before a mode line that names them, and a contract cell that says
  "not applicable" without the stress cell's reason. The two-cores cell reads like a count: the
  value first, each line at most 45 characters and never a plain "no", with records, quotes and
  long readings in the cell's own "more". Published 2026-12-09. No number changes.
- <span id="log-2026-12-08-own-rows"></span>**2026-12-08, The tools version
  of our own rows.** A row of no library (our references, controls, mutants
  and the boards' hardware units) now shows the newest tools version that
  rebuilt its records, the newest with a proof that rebuilt every record, not
  the newest tools version: a tools version tagged on its checks alone rebuilt
  no record. No number changes.
- <span id="log-2026-12-08-branches"></span>**2026-12-08, One branch per
  library.** The repository is now kept as one branch per library, a branch
  for the tools, one for the site and archives of the published series; each
  release joins them (`LAYOUT.md`; the file `RELEASE` names each part). Every
  row of the results pages names the tools version its library last passed
  its check on. Whether the published tree builds a record's images is now
  read from the record's ledger, which each check writes when it builds the
  record again, or from the proof of the tools version, which builds every
  record with those tools; no longer from the lists `EXPORTED_FROM` and
  `SAME_SOURCES` that the export wrote. The rule for additions
  ([2026-12-06](#log-2026-12-06-additions)) is no longer needed, as each record
  is built again when its library takes a new tools version; a library stays
  on the version it last passed until then. The stress tests' records and the
  records of version 1 are checked in the archive of version 1
  ([Reproduce](reproduce.md)). The export's own tools left the published
  tree; they are kept as they were in that archive. Every path that left the
  published tree or changed, and why, is listed in
  `site/gate/public-tree-changes.tsv`. No number changes.
- <span id="log-2026-12-06-contract-blocks"></span>**2026-12-06, The
  contract check judges blocks too.** Until this change the
  [contract check](#one-core-contract-check) compared a result with an
  ideal FIFO only for single-byte calls. A block call (`push_n`, `pop_n`)
  or a zero-copy call (reserve and commit) was compared only with the
  results of the calls made one after the other, so an error in the bytes
  a block call moves could pass. Now every
  call's bytes are compared with an ideal FIFO, in every order and split
  of the calls that one after the other allows. A block call moves as
  many bytes as fit, unless the library's own documentation says
  otherwise; then its row in `verify/contract/contract.cpp` cites the
  statement and the run prints it under the result. One configuration has
  such a row: pxq's MPSC reserve/commit, whose `reserve(max)` reserves up
  to `max` contiguous slots and stops at the array end (pxq `README.md`,
  lines 255 and 328). It takes the count the call returns, at most what
  fits; a first part may return 0 only when nothing fits. A zero-copy
  grant is one contiguous area, so it is taken the same way for every
  library. A sixth configuration that must fail, the mutant
  `pop_n_nocopy`, a block read that copies nothing, fails now; it passed
  the old comparison. The check is now also compiled and run in the project's
  toolchain image instead of on the lab host. The stored run (2026-12-06,
  commit `e075234`, two interrupts in one call) gives every configuration
  the verdict of the run of 2026-11-30. Two trial counts change with the
  build in the image (the comparison itself changes none): rigtorp `SPSCQueue`
  (106,246 to 107,068) and heapless `spsc::Queue` (88,906 to 93,754). The
  two new rows below are in the run.
- <span id="log-2026-12-06-new-rows"></span>**2026-12-06, Three more
  configurations.** ETL's `queue_mpmc_mutex`, ETL's `queue_lockable` (one
  producer and one consumer, as ETL documents it, so a row beside
  `queue_spsc_locked`; its lock here: interrupts off around each call) and
  pxq's `Topology::CrossCore` have rows in the benchmark now, measured as every other configuration:
  one image per configuration at eight placements, two passes, on the six
  boards. `queue_mpmc_mutex` takes ETL's own lock, a spin lock on GCC's
  `__sync` functions; the Cortex-M0+ (NUCLEO-G0B1RE, SAM D20) has no
  instruction for it, so it shows as not available there. That lock is for
  threads and cores, not for an interrupt, so the interrupt checks (the
  stress test, the host contract check) do not apply to it.
  `queue_lockable` and `Topology::CrossCore` passed the host contract check.
  Every other configuration's images are unchanged, byte for byte. No
  other number changes.
- <span id="log-2026-12-06-additions"></span>**2026-12-06, Additions that
  cannot change an image.** A record stands without a rebuild if the test
  sources of its commit differ from the published tree's only by new files
  and by lines added at the end of the tables of configurations, slots and
  library pins, each line a new configuration, image or library
  (`lab/tools/append-safe.txt`); a line changed or removed, or a change to
  any source, script or Makefile, needs the rebuild as before. The records
  that are new or changed are built again from the published tree and
  compared, byte for byte, as soon as possible, and every image of every
  record in turn. Such records' commits are in `SAME_SOURCES` and
  the kinds' lists ([Reproduce](reproduce.md)). A campaign summary, which
  counts a night's runs and holds no image, stands when every record of its
  commit that holds an image does. No number changes.
- <span id="log-2026-12-06-xcore-rebuild"></span>**2026-12-06, The rebuild
  of the two-core records.** From 2026-12-04 until this change, the ten
  stress records of pxq's two-core form on the Pico 2
  (`records/stress/2026-12-03-two-core/`) could not be rebuilt by the
  public instructions: `lab/tools/verify-build.sh` handed them to
  `run.sh`, which stops at their library 41, instead of to the two-core
  copy `run_xcore.sh` they were made with. It now uses `run_xcore.sh` for
  them, and all ten rebuild, byte for byte, to the images they were
  measured from. No number changes.
- <span id="log-2026-12-05-not-shown"></span>**2026-12-05, Another library is not
  shown at present.** Its rows are out of the tables and the counts. No
  other number changes.
- <span id="log-2026-12-05-wrap"></span>**2026-12-05, the wrap check.** Every
  configuration each shown ring-buffer library documents, driven on the lab
  host across its index and counter wraps at four fill levels, every byte
  checked against a model FIFO, on x86_64 and on i386 (a 32-bit `size_t` as
  on the boards), with a controls gate in every run and a sanitizer run of
  its own ([above](#wrap-check), [results](wrap.html)). It adds a check; no
  number of the other tests changes.

- <span id="log-2026-12-04-capabilities"></span>**2026-12-04, what each
  library offers, read the same way for all.** Two readings per
  configuration, two cores and more than one producer or consumer, from each
  library's documentation at its pin, with "another configuration" as an
  answer of its own ([above](#capabilities)). The comparison's two-core cell
  said "single-core design" for every configuration without a two-core
  statement; it now says "not stated in its documentation", "no" where the
  documentation says no, or names the other configuration: ETL's
  `queue_spsc_atomic` and Zephyr's `CONFIG_SMP` (rows of their own),
  FreeRTOS's SMP kernel (with its documentation's words), and pxq's
  `Topology::CrossCore<Topology::SPSC<>>` (its two-core result, "speed not
  measured"). A line under each name lists what else the library offers,
  not measured, and the results page's concurrency table follows the same
  readings. No number changes.
- <span id="log-2026-12-04-xcore"></span>**2026-12-04, pxq's two-core form
  on the boards.** pxq's `Topology::CrossCore<Topology::SPSC<>>` (1.7.0),
  one side on each of the Pico 2's cores, ran the ISR stress test's
  rotation, both passes, from its own image (2026-12-04, 34 runs, 0
  errors, the control caught in every run). Its rows are new: note N7 and
  pxq's cell in the concurrency table give its numbers, and its records are
  in `records/stress/2026-12-03-two-core/` and
  `records/campaign/2026-12-03-two-core/`. The images of the other
  libraries are unchanged. No other number changes.
- <span id="log-2026-12-02-rebuild-parts"></span>**2026-12-02, The rebuild
  of a record run in parts.** `lab/tools/verify-build.sh` now builds a
  record with the settings of its run when the record carries them: the
  part of a campaign in parts (only that part's libraries in the bundle,
  each at its place in it) and the two-core configuration. Before, it built
  every record as one whole bundle, so a record whose libraries were placed
  otherwise did not rebuild to its image. The 18 SAM D20 part records of
  2026-12-02 rebuild with it, byte for byte. No number changes.
- <span id="log-2026-12-02-rb-campaign"></span>**2026-12-02, ring buffers at
  updated pins.** Five libraries are pinned at newer versions:
  QuantumLeaps LFRB 4.0.2 (its `src/` unchanged since 4.0.0), rigtorp
  SPSCQueue v2.0.1, polycratia spscring at its head `2cf940c7` (no
  release), heapless 0.9.4 and bbqueue 0.7.0.
    - The benchmark configurations of rigtorp, polycratia and heapless were
      measured again on the six boards (18 records, two passes). The images
      of QuantumLeaps LFRB and bbqueue are built byte for byte the same at
      the new pins, so their records stand, as do all others.
    - GenMC at the new pins: rigtorp passes with 1136 executions (5096 at
      its earlier pin; its header now keeps a cached copy of the other
      side's index), polycratia with 6132 as before; QuantumLeaps LFRB's
      result stands, since its `src/` is unchanged.
    - The ISR and two-interrupt stress results shown are those of the
      campaign of 2026-12-01/02 at these pins and pxq 1.7.0: one pass of the
      ISR rotation per board (two on the Pico 2, the second on its two
      cores; the SAM D20 in three parts) and five hours of the two-interrupt
      test. Before, they were those of the re-run with lwrb v3.4.0
      (2026-11-21/22), whose records stay where they are; the new records
      are in `records/stress/2026-12-02/` and
      `records/campaign/2026-12-02/`. Run counts per board change with it;
      no library has errors in a mode it claims.
- <span id="log-2026-12-03-not-shown-2"></span>**2026-12-03, A further library is not
  shown at present.** Its rows are out of the tables, the comparison and the
  counts. No other number changes.
- <span id="log-2026-12-03-not-shown"></span>**2026-12-03, One more library is not
  shown at present.** Its rows are out of the tables, the comparison and the
  counts. No other number changes.
- <span id="log-2026-12-02-not-shown"></span>**2026-12-02, One library is not shown at
  present.** Its rows are out of the tables, the comparison and the counts.
  No other number changes.
- <span id="log-2026-12-01-two-cores"></span>**2026-12-01, what a library's
  documentation claims.** Two marks now follow what each library's own
  documentation says, with the place it says it
  (`site/data/libs-meta.json`), and nothing is inferred from how a library
  is built. No measured number changes.
    - *Two cores.* The mark "documented for two cores" used to follow the
      build: every configuration built on C11 or C++ atomics counted. Now
      it is *stated* only where the documentation names cores, CPUs, SMP or
      threads that run in parallel (OS threads, "at the same time", memory
      ordering between threads); *restricted* where it names one core or an
      interrupt boundary; *not stated* otherwise, also where "threads" or
      "tasks" means preemption on one core. Only *stated* gives a verdict in
      the Pico 2's two-core column and keeps a configuration under "two
      cores" in the comparison (13 rows before, 10 now); the others' runs
      are shown as observed. Moved out: QuantumLeaps LFRB (restricted),
      micoring SPSC mode and rt-spsc (not stated). Shown
      as observed instead of "single-core design": Embedded
      Artistry cbuf threadsafe, RIOT tsrb, FreeRTOS stream buffer and Zephyr
      ring_buf without CONFIG_SMP (not stated).
    - *No statement on concurrency.* A library whose documentation says
      nothing on concurrency is a class of its own: its stress and contract
      results are shown as observed, not verdicts, in a group of their own
      in the comparison. AndersKaloer moves there (its 0 errors and its
      contract pass no longer count among the verdicts), and so does
      RT-Thread `rt_ringbuffer` without a lock, which was counted among the
      variants not called interrupt-safe by their own projects (it has no
      such statement either). The contract summary reads 33 pass, 2 fail
      of 35 with a verdict, and 2 observed, instead of 34 pass, 3 fail.
    - *Licence.* Where the file we build names a licence other than the
      repository's LICENSE file, the file's is shown, with a note:
      Arduino SafeRingBufferN, LGPL-2.1-or-later (the repository's LICENSE
      is MIT).
    - *Model checking shown in full.* DNedic lockfree `spsc::RingBuf` and
      Zephyr ring_buf with CONFIG_SMP have passed GenMC since 2026-11-12
      (their block and zero-copy calls too), but the GenMC column and the
      results page did not show it; they do now (12 libraries instead of
      10; the comparison's "model-checked" filter keeps two more rows), and
      DNedic's `mpmc::Queue`, model-checked the same day, is no longer
      listed as not covered.
- <span id="log-2026-12-01-genmc-pxq"></span>**2026-12-01, pxq in the model
  check.** pxq 1.7.0 is model-checked with GenMC in its atomics build
  (Thumb-2, hosts), as two cores (`Topology::CrossCore`, the form its
  documentation gives for two threads): SPSC, the block and zero-copy calls,
  MPSC, SPMC, MPMC and reservations pass, with controls that fail. It runs in
  the library's thread-analysis read mode (two 16-bit loads), because GenMC
  cannot explore the default one-load read. GenMC takes a signal fence as a
  thread fence, so each pass is repeated on a copy without them, with the
  same result. The volatile build on M0/M0+/M23 is not model-checked. The
  contract check builds pxq for the lab host, where the default is the
  atomics build; on 2026-12-01 every pxq configuration was checked at 1.7.0
  in both builds (the volatile one with `RB_ATOMIC_INDEX=0`): pass, the same
  trial counts. No number changes; the GenMC column has a pxq entry.
- <span id="log-2026-11-29-pxq"></span>**2026-11-29, pxq 1.7.0.**
    - pxq is pinned at v1.7.0. Its benchmark configurations whose images
      changed were measured again on the boards where they changed (the
      NUCLEO-G474RE, nRF5340 DK, NUCLEO-H723ZG and Pico 2).
    - Its other rows, and every row on the Cortex-M0+ boards, rest on the
      images they were measured from, which this tree still builds.
    - On the NUCLEO-G474RE and the Pico 2 the records measured again are of
      method version 3, with the board's option registers; the board's other
      records stand under method version 2.
    - pxq's stress rows (ISR and two interrupts) were measured on v1.5.0 and
      say so.
    - The contract results were made again on 2026-11-30 at the pinned
      versions, and pxq's code size measured at 1.7.0 (SPSC 4 bytes more
      flash on the four boards above); lwrb's trial count changed with its
      v3.4.0 (405,151 to 147,161, pass both times).
    - The ISR campaign script takes a list of libraries. Without the list it
      runs as before, call for call, and it builds no image; it is listed as
      a host fix in `records/host-fixes.json`, with its control.
    - The DMA test's run script and decoder take pxq's `CacheAligned` as a
      ninth library; they build and judge no benchmark image, the earlier DMA
      runs decode to the same counts, and both are listed as host fixes in
      `records/host-fixes.json`, with that control.
- <span id="log-2026-11-29-dma-cache"></span>**2026-11-29, Cached DMA with pxq's `CacheAligned`.**
  The H723's DMA test with cache maintenance now also runs pxq's
  `Topology::CacheAligned<SPSC<>>`, the layout pxq documents for DMA in
  cacheable memory from v1.7.0, beside its default layout
  ([DMA report](../../reports/2026-11-17-dma-producer.md#pxq-170-cachealigned)).
- <span id="log-2026-11-28-scope"></span>**2026-11-28, What this repository publishes.**
  From 2026-11-28 the repository publishes what is needed to trace and
  repeat a number. The project's decision log and plans are kept in the
  working repository; earlier commits of this repository still hold them.
  Five report pages that no number on the site rests on were removed: "New
  boards: first runs (2026-11-11)", "NUCLEO-H723ZG at 520 MHz: die
  temperature under full load (2026-11-16/17)", "The next kind of library:
  comparison and recommendation", "Pools: the two checks before kind A" and
  "What carries over from ring buffers to a second kind of library". Links
  to documents that are no longer published point to this log.
- <span id="log-2026-11-27-host-file"></span>**2026-11-27, A recorded fix may add a host file.**
    - A recorded fix of a host-side script (one that runs, records or checks,
      and builds no image) may add such a script that a series' commit did
      not have. It is named with its exact contents, its reason and its
      control in `records/host-fixes.json`.
    - An image file is never added that way: any change to what is built
      still needs a rebuild that matches byte for byte.
    - First use: the concurrency series' check of a record
      ([pools method](method-pools.md#log-2026-11-27-isr)).
- <span id="log-2026-11-26-v3"></span>**2026-11-26, Method version 3** ([above](#method-version-3)).
    - The boards run at their vendor's start-up clock, with the fewest flash
      wait states the manual allows; the NUCLEO-H723ZG now runs at 520 MHz,
      VOS0, 3 wait states.
    - The option registers are read without a write and kept in every record.
    - The nRF5340's boot stub opens its debug port at every boot.
    - The nRF5340 and H723 were measured again. Their earlier records are the
      archived series "before method version 3", not comparable with the new
      ones on the H723 (clock, wait states).
    - On the other boards version 3 builds the same images byte for byte, so
      their numbers stand.
- <span id="log-2026-11-25-parallel"></span>**2026-11-25, Boards run at the same time.**
    - Each board has its own queue, and several boards run at once.
    - This started after a proof
      ([report](../../reports/2026-11-26-parallel-runs-proof.md)): boards
      running at the same time gave the same numbers as each alone, and a run
      beside a neighbour's flash write did too (the STM32 boards and the SAM
      D20).
    - The Pico 2 still writes alone, as that proof did not test it.
- <span id="log-2026-11-23-host-fixes"></span>**2026-11-23, Fixes of the runner.**
  A fix of how runs are read or recorded (not of what is built or decoded)
  does not start a new series. Each fix is listed in
  `records/host-fixes.json` with its control.
- <span id="log-2026-11-23-far-call"></span>**2026-11-23, A far call for every library.**
  Every library lies at least 4 KB from the code that calls it. On the
  Cortex-M7 a far call costs 6 to 10 cycles more than a near one, so
  version 2 is not comparable with version 1 there
  ([report](../../reports/2026-11-23-bench-v2-first-run.md)).
- <span id="log-2026-11-23-v2"></span>**2026-11-23, Version 2 published; version 1 archived.**
  Version 2's method is frozen at `v2-method-freeze`. The pages and the
  comparison show version 2; version 1's records, tag and the report of the
  differences stay linked per board.
- <span id="log-2026-11-22-same-image"></span>**2026-11-22, A record stands as long as its image does.**
  A record may be shown if the published tree builds the image it was
  measured from, byte for byte, and runs and judges it the same way.
  `records/rebuilt.json` lists the rebuilds (`VL_TREE=1` checks them). This
  applies to the CRC kind since 2026-11-24, to the pools since 2026-11-26,
  and to the concurrency series since 2026-11-27.
- <span id="log-2026-11-22-v2-bench"></span>**2026-11-22, Benchmark version 2.**
  One image per configuration, at eight placements. The bytes in flash
  decide whether an image is the same. Numbers are per placement and shown
  as ranges.
- <span id="log-2026-11-22-lwrb"></span>**2026-11-22, lwrb v3.4.0.**
  lwrb is pinned at v3.4.0; single bytes go through
  `lwrb_write_byte`/`lwrb_read_byte`; every test ran again at one commit
  ([report](../../reports/2026-11-22-lwrb-v3.4.0-rerun.md)).
- <span id="log-2026-11-19-v1"></span>**2026-11-19, Version 1 published.**
  The method of version 1 was frozen (2026-11-18) and published.
- <span id="log-2026-11-17-control"></span>**2026-11-17, The control is not made easier to catch.**
  The stress test's reach is measured and shown (coverage), not tuned.
- <span id="log-2026-11-15-new-series"></span>**2026-11-15, A changed method starts a new series.**
  Numbers of different method versions are not mixed in one table.
- <span id="log-2026-11-14-memcpy"></span>**2026-11-14, The C library's memcpy for every library.**
  Copies inside a library's calls use the same `memcpy`, so a difference is
  the library's own.
- <span id="log-2026-11-13-no-rank"></span>**2026-11-13, No ranking.**
  The comparison sorts and filters; it does not rank.

</details>
