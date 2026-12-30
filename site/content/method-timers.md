# Method: how software timers are checked

Software timer libraries in C and Rust, tested on six Cortex-M microcontroller boards with an interrupt at
every cycle of a start or a stop, and benchmarked: cycles per call, flash, and RAM per alarm. Each library
is judged by what its own documentation promises.

<!-- written by site/kinds_page.py: opening -->
The method of one of the six kinds of library so far ([all kinds](kinds.md));
the other kinds': [embedded ring buffers](method.md), [CRC
calculation](method-crc.md), [fixed-block memory pools](method-pools.md),
[Protocol Buffers encoders and decoders](method-protobuf.md) and [the
cryptographic primitives](method-crypto.md).
<!-- end of opening -->

Numbers: [results](results-timers.md), [comparison](compare-timers.html). Details and output:
[`kinds/timers/README.md`](../../kinds/timers/README.md).

## <span id="what-a-software-timer-is-here"></span>What is measured

A software timer keeps many alarms on one hardware timer: `start` (an alarm due a delay from now), `stop`,
and an expiry that calls each alarm's callback when its time has come. Each configuration is one library's
one-shot alarms, 128 of them, behind the same small interface
([`timer.h`](../../kinds/timers/timer.h)).

The time is virtual: it is the test's own count, the same on the host and on the boards. So nothing here says how
accurate a timer is on a chip. A compare written at or behind the count is missed until the count comes round.

<span id="the-libraries-and-their-versions"></span>Every library is compiled unchanged. Ours are the ports and
drivers on the test's time, embassy-time's time driver, rtic-time's backend and the ticker interface of Mbed
CE's queue.

| Configuration | Licence | Version (commit) | The expiry runs | Time width |
|---|---|---|---|---|
| MultiTimer | MIT | `78a829f` (the head; no tag) | in the main loop | 64 bits |
| lwIP timeouts, `NO_SYS` | BSD-3-Clause | 2.2.1 (`77dcd25`) | in the main loop | 32 bits |
| ThreadX timers, `TX_TIMER_PROCESS_IN_ISR` | MIT | 6.5.2.202603b (`b2868c3`) | in the periodic tick interrupt | 32 bits |
| embassy-time-queue-utils, generic queue (Rust) | MIT OR Apache-2.0 | 0.3.2 (`58979ca`) | in our driver's alarm interrupt | 64 bits |
| rtic-time (Rust) | MIT OR Apache-2.0 | 3.1.0 (`fdb6fdb`) | in the timer interrupt | 32 bits |
| equeue | MIT | 1.1.0 (`3a8a8b1`) | in the main loop | 32 bits |
| app_timer, its default and its three counter options | MIT | 1.0.1 (`63f5dce`) | in the timer interrupt | 32 bits |
| timeout.c, timing wheel | MIT | `671d204` (TIMEOUT_VERSION 0x20160226; no tag named) | in the main loop | 64 bits |
| Mbed CE's ticker queue, behind `Timeout` and `Ticker` | Apache-2.0 | `016ad04` (no release tag) | in the timer interrupt | 32 bits |
| wheel-machines, hierarchical timing wheel (Rust) | MIT | 0.8.0 (`4ead3f3`) | in the main loop | 64 bits |
| embedded-coro, hard timers | MIT | 1.0.0 (`d2d7b3b`) | in the periodic tick interrupt | 32 bits |
| embedded-coro, soft timers | MIT | 1.0.0 (`d2d7b3b`) | in the main loop | 32 bits |

## <span id="one-context"></span>Cycles

What a call costs where nothing interrupts it. Each configuration has firmware images of its own, at eight
placements: the adapter's code moved by 0, 4 ... 28 bytes
([as for the ring buffers](method.md#benchmark)). Each image runs in two passes.

| Call | Timed for |
|---|---|
| start | the new alarm due first, in the middle, last |
| stop | the first, the middle, the last alarm |
| the expiry | nothing due (a periodic tick only); one alarm due |
| the poll, where the expiry runs in the main loop | nothing due; one alarm due |

Each is timed 256 times at 1, 10 and 100 pending alarms, with the cache off, then on, each call from a new
start state. A number on the pages is the mean, less the cost of reading the cycle counter, as the range
over the placements, first pass. Our reference without a lock is timed in the same images. On the Raspberry Pi
Pico 2 the rows measured since tools-v1.21.51 have 16 calls with the cache off, not 256: in every row measured
before, all 256 took the same number of cycles there.

A timed call includes the library's calls into the test's time source, which stands where a board's timer
driver would be. A library that sets a compare pays for that call (embassy-time, rtic-time, app_timer, Mbed
CE's ticker queue, our reference); one that only polls does not (MultiTimer, lwIP, wheel-machines, embedded-coro's
soft timers).

## Bytes

Read from the same images at `-O2`, against a null image: the same program with an adapter that does
nothing.

- Flash: code and constants of the library and of our adapter, port and shim; for Rust also what the crate
  pulls in from `core` and `compiler_builtins`.
- Static RAM: `.data` and `.bss`, less the alarm objects.
- RAM per alarm: the library's alarm objects divided by their number, with any storage per alarm it keeps
  elsewhere. Our adapter's own is given apart.
- Counted apart, not in flash: kernel functions and variables that the test stands in for (ThreadX).
- Not counted: the test program, our reference, the start-up code, C library functions the null image
  already has, and the padding of the placement.

Every counted section is in the configuration's size record.

## <span id="the-contract"></span><span id="checked-on-the-host"></span>What is checked, and what a pass means

After every step each alarm is compared with a model of ours:

| Point | What must hold |
|---|---|
| C1, exactly once | an alarm started and not stopped fires exactly once |
| C2, never early | not before its due time, less the ticks the library documents |
| C2a, not late | by the end of the first service (interrupt or poll) that began at or after its due time, plus the library's documented bound |
| C3, in order | alarms fire in the order of their due times |
| C4, stopped | once `stop` has returned, the callback does not run |
| C5, across the wrap | C1 to C4 with the count started just before the top of its width |
| stop's answer | "it was pending" exactly when it was; interrupts are on again after every call |

**What a pass means.** A point the library documents is judged: a pass, or a finding. A point it says nothing
about is observed and reported, never failed; C1 and C4 are judged for every library
([what each documents](results-timers.md#what-each-library-documents)). ThreadX documents one tick early,
so C2 allows it one tick. Only wheel-machines states a bound on lateness: once it
is caught up, every alarm due has fired. A pass is not a proof: a trial covers the states it tried.

**On the host** the scenario test runs 64 random sequences of 20,000 steps for each start of the count (0 and,
below 64 bits, just before the top), with and without time passing inside a call, plain and with ASan and UBSan.
Then an interrupt comes at every instruction of main's call (x86 trap flag). Every library passes every judged
point there; what was observed of the points not documented is in the
[README](../../kinds/timers/README.md).

## <span id="the-interrupt-sweep-on-the-boards"></span>Use from interrupts

| Scenario | Main context | The interrupt |
|---|---|---|
| S1 | starts or stops an alarm | the timer interrupt runs the expiry |
| S2 | starts or stops an alarm | starts or stops another alarm |

An interrupt comes at every cycle of main's call, one delay at a time
([how](method-pools.md#use-from-interrupts)), with the cache off and on, at 1, 10 and 100 pending alarms (fewer on
[the Pico 2](#what-differs-per-board)). Every trial is judged by the same code as on the host. A trial that faults is
a failed trial. A NULL pointer does not fault on a Cortex-M, so a broken list faults a step or two later than on the
host.

**Which results are shown.** A library is tested only in the use its documentation covers. Any other cell says "not
applicable", with the reason.

**The controls.** Two builds of ours must be caught on every board: the reference without a lock (S1 and S2), and
one with interrupts on again one store too early (S1). A board that missed one has no records. The reference with
interrupts off must pass.

**The longest wait** of an interrupt is the largest delay seen for a configuration, less the smallest for the
reference without a lock in the same image: for these calls, not a bound for every use. **Instructions reached**
counts the configuration's own instructions that an interrupt landed on during main's call. Where a library runs
its queue with interrupts off, it shows where an interrupt could land at all, not a gap of the sweep. Both are over
all trials of the series' run on that board, those of a scenario not shown for the library included.

## What differs per board

- On the Raspberry Pi Pico 2 the full sweep is with the cache on. With it off there is 1 pending alarm and an
  interrupt at every 11th cycle, so the longest wait is the longest over the places tried. The cache is on there from
  reset, and with it off the code runs many times slower, from the QSPI flash. Rows measured before tools-v1.21.51
  have 1 pending alarm at every cycle, the cache off and on. The tables say which rows are which.
- What the cache switch covers and the flash wait states: [the CRC method](method-crc.md#what-differs-per-board).

## What is not measured

- The accuracy of a timer, as the time is virtual, and periodic alarms.
- Nested interrupts, two interrupts in one call, more than one core.
- Other configurations than those built: our ports, drivers and shims are part of each row.

## The comparison page's score

For each value with a weight, a row gets the smallest value shown divided by its own; the score is the weighted
mean of these, times 100, to one decimal. The cycles are ranges, so the score is one too: its low end uses the
row's upper ends, its high end the row's lower ends, both against the smallest lower end shown. Bytes are exact.
The rows are ordered by the high end, ties in list order. "Overlaps above" marks a score not told apart from the
one above it, judged before rounding.

It is given in the view "bytes and cycles per call", for one board. The values are flash, the static RAM plus the
pending alarms chosen times the RAM per alarm (with our adapter's own), and three groups: start, stop, and expiry and
poll. A group counts the plain mean over the operations a configuration has; one it does not have by design is left
out, not counted 0. A row with none of a group timed counts 0 for it (our reference with interrupts off, which is
scored like any row). The reference without a lock has no score. The sweep's verdicts, what a library documents, the
kernel stubs, language, licence and the API are not in it, nor how accurate a timer is.

## Change log

<details id="change-log" markdown="1">
<summary><strong>Change log</strong>: what changed in the software timers' method, newest first; the changes that concern every kind are in the <a href="changes.html">change log</a></summary>

- <span id="log-2026-12-30-app-timer"></span>**2026-12-30**: app_timer 1.0.1, in four configurations. Three reported bugs are fixed in it
  ([the finding](../../verify/findings/app-timer-counter-turn/README.md)).
- <span id="log-2026-12-30-new-rows"></span>**2026-12-30**: four new rows: Mbed CE's ticker queue, wheel-machines, and embedded-coro's hard timers and soft
  timers.
- <span id="log-2026-12-30-pico2"></span>**2026-12-30**: from tools-v1.21.51 the Pico 2 is swept at 1, 10 and 100 pending alarms with the cache on, and at 1
  and every 11th cycle with it off, where a call is timed 16 times ([above](#what-differs-per-board)). Rows measured
  before keep what they were measured with, and no library's number changes. The range of our reference without a lock is up
  to 3 cycles wider on the Pico 2, since it is timed in the new rows' images too.
- <span id="log-2026-12-29-not-shown"></span>**2026-12-29**: fewer rows in the tables, the comparison and the counts. No other number changes.
- <span id="log-2026-12-28-not-shown"></span>**2026-12-28**: fewer rows in the tables, the comparison and the counts. No other number changes.
- <span id="log-2026-12-27-not-shown"></span>**2026-12-27**: fewer rows in the tables, the comparison and the counts. No other number changes.
- <span id="log-2026-12-23-versions"></span>**2026-12-23**: the table's version of ThreadX corrected: 6.5.2.202603b (not
  6.5.2.202603). No number moved.
- <span id="log-2026-12-22-halves"></span>**2026-12-22**: a value exactly halfway between two shown numbers is rounded up on every page: two cells change
  by one in the last digit. No measurement changed.
- <span id="log-2026-12-17-late-at-the-end"></span>**2026-12-17**: where no bound on lateness is documented, a host sequence now runs on up to 2^20 ticks past the
  last due time: an alarm that fires there is late (C2a), one that does not is a C1 fault. No shown result changes.
- <span id="log-2026-12-12-not-applicable"></span>**2026-12-12**: S2's results of the libraries whose documentation does not cover it (MultiTimer, lwIP,
  embassy-time-queue-utils, rtic-time) are no longer shown. No number changes.
- <span id="log-2026-12-04-not-shown"></span>**2026-12-04**: fewer rows in the tables, the comparison and the counts. No other number changes.
- <span id="log-2026-11-29-cost"></span>**2026-11-29**: a second series: flash, RAM and cycles where nothing interrupts ([above](#one-context)). No number of
  the interrupt sweep changes.
- <span id="log-2026-11-28-pico2"></span>**2026-11-28**: the Pico 2 at 1 pending alarm only ([above](#what-differs-per-board)).
- <span id="log-2026-11-28-classes"></span>**2026-11-28**: a point is judged where the library documents it, else observed ([above](#the-contract); sources in
  [`claims.tsv`](../../kinds/timers/claims.tsv)).
- <span id="log-2026-11-28-virtual-time"></span>**2026-11-28**: virtual time ([above](#what-a-software-timer-is-here)).
- <span id="log-2026-11-28-first"></span>**2026-11-28**: first series, the interrupt sweep: ten configurations on six boards, one-shot alarms (bundle 400). A
  check of a record was added after it ([every kind](changes.md#log-2026-11-27-host-file)).

</details>
