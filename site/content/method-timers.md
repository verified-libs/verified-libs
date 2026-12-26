# Method: how software timers are checked

<!-- written by site/kinds_page.py: opening -->
The method of one of the six kinds of library so far ([all kinds](kinds.md));
the other kinds': [embedded ring buffers](method.md), [CRC
calculation](method-crc.md), [fixed-block memory pools](method-pools.md),
[Protocol Buffers encoders and decoders](method-protobuf.md) and [the
cryptographic primitives](method-crypto.md).
<!-- end of opening -->

The results are on the [results page](results-timers.md) and the
[comparison page](compare-timers.html). The details, the host tests' output and
the corrections made on the way are in
[`kinds/timers/README.md`](../../kinds/timers/README.md). This page says what
they add up to.

## What a software timer is here

A library that keeps many alarms on one hardware timer: `start` (an alarm due a
delay from now), `stop`, and an expiry that calls each alarm's callback when its
time has come. Each configuration is one library's one-shot alarms behind one
small interface ([`kinds/timers/timer.h`](../../kinds/timers/timer.h)): `init`,
`start`, `stop`, the timer interrupt's handler (`expire`) or the main loop's work
(`poll`), the width of the time the library reads, and what the library
documents about the points of the contract (below). 128 timer objects per
configuration; periodic alarms are not tested.

**The time is virtual.** It is the test's own count, the same on the host and on
the boards: `now` reads it, a compare register is written to ask for the
interrupt, and the interrupt comes when the count reaches the compare. No board
timer is used for time. So these results say nothing about how accurate a timer
is on a given chip. They say whether a library keeps its promises, and what it
does where it promises nothing. A compare written at or behind the count is
missed until the count comes round again, as an equality comparator's is; a
library that writes a compare in the past and does not check the time again
loses that alarm, which one of our controls does on purpose.

## The contract

After every step of a test, every alarm is judged against a model of ours:
- **C1, exactly once:** an alarm started and not stopped fires exactly once.
- **C2, never early:** not before its due time, less the ticks the library
  documents it may be early.
- **C2a, not late:** fired by the end of the first service (interrupt or poll)
  that began at or after its due time, plus the library's documented bound.
- **C3, in order:** alarms due at different times fire in the order of their due
  times.
- **C4, a stopped alarm never fires:** once `stop` has returned, its callback
  does not run.
- **C5, across the wrap:** C1 to C4 hold with the count started just before the
  top of the library's time width.
- **stop's answer,** where the library gives one: "it was pending" exactly when
  it was; and interrupts are on again after every call.

**Each point is classed per library from its documentation**
([`kinds/timers/claims.tsv`](../../kinds/timers/claims.tsv), with the source of
each row at the pinned version):
- a point the library documents is **judged** against what it documents: pass,
  or a finding;
- a point it says nothing about is **observed** and reported, never failed, also
  where the library happens to keep it;
- C1 and C4 are judged for every library: none documents otherwise.

What that gives, at the pinned versions:
- **C2:** RIOT ("expect +-1 clock tick systemic inaccuracy") and ThreadX ("could
  be up to one tick early") document one tick early, so for them C2 allows one
  tick. The others document no early margin.
- **C2a:** only RIOT states a bound on lateness (the same tick). For every other
  library how late an alarm fires is observed.
- **C3:** no library states an order across due times, so it is observed for all.
  ThreadX documents that timers expiring at the same time run in the order they
  were activated, and that is judged.
- **stop's answer:** judged for RIOT (`ztimer_remove`); observed for NuttX, whose documentation says only "Zero (OK) is
  returned on success". The others give no answer. embassy-time's queue has no
  way to remove an alarm, so it has no stop, and C4 does not apply to it.

## Checked on the host

In the toolchain image, from the pinned sources
([`kinds/timers/libs.lock`](../../kinds/timers/libs.lock)), each library
compiled unchanged:
- **The scenario test** (`test_timers.c`): 64 random sequences of 20,000 steps
  (start, stop, time passing) for each start of the count (0 and, below 64 bits,
  just before the top of the width), with and without time passing inside a
  call. Built plain and with AddressSanitizer and UndefinedBehaviorSanitizer.
- **The concurrency check** (`contract.c`): main's start or stop runs with the x86
  trap flag, so the CPU stops after every instruction, and at every instruction
  an interrupt runs:
  - **S1:** the timer interrupt runs the expiry, a tick before or at the first
    alarm's due time;
  - **S2:** the interrupt starts or stops another alarm.

  With 1, 10 and 100 alarms pending, main's call and the interrupt's at the
  first, the middle and the last place.

Every library passes every judged point on the host. What was observed of the
points they do not document, for most of them also in the README's table "The
points not documented":
- NuttX's alarms fire up to 1 tick after their due time, rtic-time's up to
  1 tick (its `delay` adds one on purpose); app_timer's up to 12,283 ticks, up
  to 15,045 with a free-running counter (added up over sequences of 20,000
  steps), and none so late with its option for a continuous counter;
- Contiki-NG fires timers that expire together newest-set first; timeout.c, and
  app_timer but for its continuous counter, do not always fire them in the
  order of their due times;
- in S2, where the library documents nothing about calls from an interrupt,
  MultiTimer, lwIP, Contiki-NG and timeout.c lose alarms in some trials.

## The interrupt sweep on the boards

One image per configuration on each of six boards
([`kinds/timers/bench/main.c`](../../kinds/timers/bench/main.c)), in one bundle
per board. Every trial is judged by the same code as the host check
([`kinds/timers/trial.h`](../../kinds/timers/trial.h)): the same start states,
the same calls, the same services afterwards, the same verdict.
- **How:** SysTick is a one-shot interrupt, armed d cycles before main's call,
  for d = 1, 2, 3 … until the interrupt has come after the call 16 times in a
  row: so the interrupt comes at every cycle of the call. For S1 it is the timer
  interrupt (the count moves on by one tick, and the expiry runs if the compare
  is reached); for S2 it starts or stops an alarm. "Interrupts off" is the
  core's PRIMASK. The cache off and on.
- **How many pending:** 1, 10 and 100 alarms on five boards. On the Raspberry Pi
  Pico 2, **1 pending alarm only**: its code runs from the QSPI flash when the
  cache is off, and the full sweep would take days there (decided 2026-11-28).
- **A trial that faults is a failed trial,** as a signal is on the host: the
  image's fault handler ends the trial and the next one starts clean. A NULL
  pointer does not fault on a Cortex-M (address 0 is the vector table), so a
  broken list faults a step or two later than on the host.
- **Each library's class per scenario** is the host check's (from its
  documentation): S1 is within the documentation of RIOT, NuttX,
  ThreadX, embassy-time (its driver's queue "protected by an appropriate mutex")
  and rtic-time; S2 is within the documentation of NuttX and ThreadX only. The
  expiry of MultiTimer, lwIP and Contiki-NG runs in the main loop, so they have
  no S1. A library is tested only in the use its documentation covers: a
  scenario outside it was run all the same, but its results are not shown,
  and its cell says "not applicable" with the reason
  ([change log](#log-2026-12-12-not-applicable)).
- **Controls.** On every board two builds of ours must be caught: the reference
  without a lock (S1 and S2), and the reference with interrupts on again one
  store too early (S1). A board whose controls were not all caught has no
  records. The reference with interrupts off must pass.
- **The interrupts-off time.** As for the pools: the interrupt reads how many
  cycles ago SysTick ran out. The largest such latency of a configuration, less
  the smallest of the reference without a lock in the same image, is the longest
  an interrupt waited because the configuration had interrupts off: for this
  shape of calls, cache off and on, not a bound for every use.
- **Coverage.** The record lists, per function of the configuration's own code,
  the instructions an interrupt landed on during main's call and those it did
  not. For a configuration that runs its list or queue code with interrupts off
  (our reference with interrupts off, embassy-time behind its critical section),
  the count shows where an interrupt could land at all, not a gap of the sweep.

## One context

What a configuration costs where nothing interrupts it: the bytes it takes, read from
the images built for each board, and the cycles of its calls, from the same images
run on the boards (the results and comparison pages call it the cost per call).

- **The images:** one per configuration and placement, eight placements, built
  for each board at `-O2` with the same harness, start-up code and C library.
  Every library is built with the pins, ports and shims of the interrupt sweep
  (bundle 400). Our reference without a lock is in the fixed part of every image,
  so it has no image of its own.
- **The null image:** the same harness and reference with an adapter whose start,
  stop, expiry and poll do nothing, built once per board and never written to a
  board.
- **What is counted:** the input sections, by object and section, that a
  configuration's image has and the null image has not:
    - *flash:* code and constants: the library's, and our adapter, port, driver
      and shim for it; for the Rust rows also what the crate pulls in from `core`
      and `compiler_builtins`;
    - *static RAM:* `.data` and `.bss`, less the alarm objects;
    - *RAM per alarm:* the library's alarm objects divided by their number in the
      image, with any storage per alarm the library keeps elsewhere; our
      adapter's own storage per alarm is given apart.
- **Not counted:** the harness, the timing code, the reference beside the
  configuration, the start-up code, the C library functions the null image
  already has, and the placement padding.
- **Counted apart, not in flash:** the kernel functions and variables a library
  names and the test stands in for (in RIOT and ThreadX): a real system
  has the kernel. A stub the linker leaves out is listed in the record as not
  linked.

Every counted section is in the configuration's size record for the board (`timers-sizes/` under its
own records), with the sha256 of each image and of the null image, so each number can be traced and the
images built again.

**The cycles.** Each image runs on its board with no interrupt enabled. The board's
`time_call()` counts the cycles of every call, less the board's counter-read
overhead, as in the [pools kind](method-pools.md#what-is-measured). Ten
operations, each where the configuration has it:

- *start:* the new alarm due first, in the middle, last;
- *stop:* of the first, the middle, the last alarm;
- *the expiry:* with nothing due (a periodic tick only) and with one due (the
  timer interrupt's handler, called with the interrupt not taken);
- *the poll:* with nothing due and with one due (the configurations whose expiry
  runs in the main loop).

Each is timed 256 times at 1, 10 and 100 pending alarms, with the cache off, then
on, each call from a new start state (alarm *i* due at 10 (*i* + 1)). Every call is
judged by the verdict of the interrupt sweep
([`kinds/timers/trial.h`](../../kinds/timers/trial.h)), and a record has no call
whose verdict was not as the contract says. A number on the pages is the mean of a
case's calls, as the range over **eight placements** (the adapter's code moved by
0, 4 ... 28 bytes), first pass of two. Our reference without a lock is timed in the
same images. The cycle records are under
[`records/timers`](../../records/README.md), one per board and configuration.

**What a timed call includes.** The cycles of a call (with the runs on the boards)
include the library's calls into the test's time source: `vt_now`, `vt_set_alarm`,
`vt_pend` and `vt_cancel` in [`kinds/timers/trial.h`](../../kinds/timers/trial.h).
That code is the same in the fixed part of every image and stands where a board's
timer driver would be. So a library that sets a compare pays for that call (our
reference, RIOT, NuttX, embassy-time and rtic-time), and a library that
only polls does not (MultiTimer and lwIP). The time is still virtual: nothing here
says how accurate a timer is.

**The host's wait is not in the numbers.** The runner starts an image, sleeps, and
then reads the image's result block. The image runs to its end on its own; a read
before it is done is thrown away and the start repeated with a longer wait. The
wait appears in a run file only as the logged `wait_s`, `attempt` and `seconds`.
On the Pico 2 with the cache off, Contiki-NG needs more than the 400 s the ring
buffers' runner waits at most (`MAX_WAIT` in
[`firmware/nrf5340-rb-bench/run-one.py`](../../firmware/nrf5340-rb-bench/run-one.py)),
so the runner's default there is 1200 s (`MAX_WAIT_BOARD` in
[`kinds/timers/bench/run-cost.py`](../../kinds/timers/bench/run-cost.py), option
`--max-wait`): the run can be repeated with the same command.

## The libraries and their versions

| Configuration | Licence | Version (commit) | The expiry runs | Time width |
|---|---|---|---|---|
| MultiTimer | MIT | `78a829f` (the head; no tag) | in the main loop | 64 bits |
| lwIP timeouts, `NO_SYS` | BSD-3-Clause | 2.2.1 (`77dcd25`) | in the main loop | 32 bits |
| RIOT `ztimer` | LGPL-2.1 | 2026.10 (`78acd33`) | in the timer interrupt | 32 bits |
| NuttX watchdog | Apache-2.0 | 13.1.1 (`4268617`) | in the timer interrupt | 64 bits |
| ThreadX timers, `TX_TIMER_PROCESS_IN_ISR` | MIT | 6.5.2.202603b (`b2868c3`) | in the periodic tick interrupt | 32 bits |
| Contiki-NG `ctimer` | BSD-3-Clause | 5.2 (`4ccd1a3`) | in the main loop, on a periodic tick | 32 bits |
| embassy-time-queue-utils, generic queue (Rust) | MIT OR Apache-2.0 | 0.3.2 (`58979ca`) | in our driver's alarm interrupt | 64 bits |
| rtic-time (Rust) | MIT OR Apache-2.0 | 3.1.0 (`fdb6fdb`) | in the timer interrupt | 32 bits |
| app_timer | MIT | v1.0.0 (`56f1c98`) | in the timer interrupt | 64 bits |
| equeue | MIT | 1.1.0 (`3a8a8b1`) | in the main loop | 32 bits |
| timeout.c, timing wheel | MIT | `671d204` (TIMEOUT_VERSION 0x20160226; no tag named) | in the main loop | 64 bits |

Every library is compiled unchanged. What is ours is named on its row in the
README: the ports and drivers on the test's time and interrupts off, the
configuration header of NuttX (built alone, not with its own build
system), the time driver of embassy-time (as embassy-time-driver documents one)
and the backend of rtic-time.

## What is not measured

- **No timer accuracy:** the time is virtual.
- **One interrupt per trial:** no nesting, no two interrupts in one call, one
  core.
- **Only the configurations as built:** our ports, drivers and shims are part of
  each row.
- FreeRTOS is not in this first series: its timers need its scheduler and timer
  task.

It is not a proof: a trial covers the states it tried.

## Change log

<details id="change-log" markdown="1">
<summary><strong>Change log</strong>: what changed in the software timers' method, newest first; the changes that concern every kind are on the <a href="method.html#change-log">ring buffers' method page</a></summary>

- <span id="log-2026-12-23-versions"></span>**2026-12-23, The versions of NuttX and ThreadX corrected.** The table named 13.1.0
  and 6.5.2.202603; the versions measured are 13.1.1 and 6.5.2.202603b. No number moved.
- <span id="log-2026-12-22-halves"></span>**2026-12-22, A value exactly halfway between two shown numbers is rounded up.**
  Both pages rounded it to the even digit, where the other kinds' comparison pages round up. Now every page rounds up:
  two cells, on the results page and on the comparison page, change by one in the last digit. No measurement changed.
- <span id="log-2026-12-20-app-timer"></span>**2026-12-20, app_timer updated from v0.9.0 to
  v1.0.0, in four configurations.**
    - v1.0.0 documents that, by default, the time from its reading of the counter to the counter's restart is
      lost, and adds build options for counters that keep counting. We now measure four configurations, one
      per documented counter option: the default, `APP_TIMER_CONTINUOUS_COUNTER`,
      `APP_TIMER_FREERUNNING_COUNTER` and `APP_TIMER_RECONFIG_WITHOUT_STOPPING`, each with a hardware model
      written to the README's words for it. Its licence is now MIT (Apache-2.0 up to v0.9.0).
    - For the default configuration this moves, on every board: the flash (nRF5340 DK and Pico 2: 1972 → 2020
      bytes; SAM D20 and G0B1: 2012 → 2024; G474: 1952 → 2008; H723: 1964 → 1996) and the static RAM (75 → 76
      bytes; 40 bytes per alarm, as before); the cycles of every operation; and in the interrupt test, where S1 and
      S2 passed on every board as before, the trials, the longest wait of an interrupt (cache off / on, cycles) and
      the instructions reached: nRF5340 DK S1 69,466 → 70,578 trials, S2 488,268 → 517,380, wait 4851 / 2207 →
      4779 / 2198, 65 of 682 → 65 of 696 instructions; Pico 2 S1 118,734 → 122,898, S2 1,042,740 → 1,145,820,
      wait 18712 / 475 → 22165 / 580, 65 of 682 → 65 of 696; SAM D20 S1 67,632 → 68,532, S2 466,872 → 485,328,
      wait 4982 / 3566 → 4992 / 3576, 89 of 884 → 84 of 867; G0B1 S1 73,976 → 74,968, S2 514,488 → 535,176, wait
      5420 / 3879 → 5428 / 3893, 89 of 884 → 84 of 867; G474 S1 67,910 → 68,512, S2 473,808 → 496,140, wait
      4934 / 2599 → 4452 / 2607, 63 of 681 → 64 of 698; H723 S1 67,248 → 75,330, S2 463,152 → 547,968, wait
      3878 / 1240 → 5480 / 1238, 54 of 686 → 56 of 697. The three new configurations are new rows.
    - Why: the new version and its documented options; see [the finding](../../verify/findings/app-timer-lost-time/README.md).
- <span id="log-2026-12-17-late-at-the-end"></span>**2026-12-17, An alarm still late at the end of a sequence.**
    - At the end of each host sequence, for a library that documents no bound
      on how late an alarm may fire, time now runs on while alarms are still
      pending, up to 2^20 ticks past the last due time. An alarm that fires
      there is counted as observed lateness (C2a); one still pending at that
      limit is a C1 fault (never fired), as before.
    - Why: a late alarm and a lost alarm are different results, and the test
      ended too early to tell them apart.
    - No shown result changes: every configuration shown gives the same
      verdicts and counts as before.
- <span id="log-2026-12-12-not-applicable"></span>**2026-12-12, Each library only in the use its documentation covers.**
    - S2's results of the six libraries whose documentation does not cover
      starting or stopping from an interrupt (MultiTimer, lwIP, RIOT ztimer,
      Contiki-NG, embassy-time-queue-utils, rtic-time) are no longer shown:
      their cells say "not applicable", with the reason from what each
      library documents. Where neither scenario is shown (MultiTimer, lwIP,
      Contiki-NG), neither are the longest wait and the coverage. Their
      records stay in the tree.
    - Each configuration's documented points, its results and their sources
      are now read from its own files on its library's branch, by the same
      rule as the ring buffers'; the library's own words are in quotation
      marks, ours are not.
    - No number changes.
- <span id="log-2026-12-04-not-shown"></span>**2026-12-04, One library is not shown at
  present.** Its rows are out of the tables, the comparison and the counts.
  No other number changes.
- <span id="log-2026-11-29-cost"></span>**2026-11-29, One context: the bytes and the cycles.**
    - A second series, of the cost where nothing interrupts: the flash and RAM
      each configuration adds to the board's own images, against a null image,
      and the cycles of start, stop, the expiry and the poll in the same images
      on the six boards ([above](#one-context)).
    - The kernel stubs are counted apart, not in flash; the alarm objects are
      given per alarm, not in static RAM.
    - No number of the interrupt sweep changes.
- <span id="log-2026-11-28-pico2"></span>**2026-11-28, The Raspberry Pi Pico 2 at one pending alarm.**
    - On the Pico 2 the sweep is at 1 pending alarm only, every other part as on
      the other boards: with the cache off its code runs from the QSPI flash,
      and the full sweep (1, 10 and 100 pending) would take days there
      ([above](#the-interrupt-sweep-on-the-boards)).
    - Decided by the owner, after a measured rate run on another board.
- <span id="log-2026-11-28-classes"></span>**2026-11-28, Each point classed from the library's documentation.**
    - A point of the contract a library documents is judged against what it
      documents; a point it says nothing about is observed and reported,
      never failed ([above](#the-contract)).
    - C1 (exactly once) and C4 (a stopped alarm never fires) are judged for
      every library; the source of every class is in
      [`kinds/timers/claims.tsv`](../../kinds/timers/claims.tsv).
- <span id="log-2026-11-28-virtual-time"></span>**2026-11-28, Virtual time.**
    - The time every library sees is the test's own count, on the host and on
      the boards; no board timer is used for time, so the pages say nothing
      about timer accuracy ([above](#what-a-software-timer-is-here)).
    - A compare written at or behind the count is missed until the count
      comes round, as an equality comparator's is.
- <span id="log-2026-11-28-first"></span>**2026-11-28, First series: the interrupt sweep.**
    - Ten configurations on six boards, one-shot alarms only, bundle 400
      (records under [`records/timers-isr`](../../records/README.md)).
    - S1 and S2 with an interrupt at every cycle of a start or a stop, the
      cache off and on; two controls of ours caught on every board.
    - The cost of the calls in one context is not measured yet.
    - Its records are held by the same-image rule, with a check of a record
      added after the series ([every kind](method.md#log-2026-11-27-host-file);
      what this repository publishes: [every kind](method.md#log-2026-11-28-scope)).

</details>
