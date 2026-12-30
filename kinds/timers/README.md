# Software timers on one hardware timer

A kind of its own: libraries that keep many one-shot alarms on one hardware
timer. They are checked on the host (this directory: the scenario test and the
concurrency check) and on six boards (`bench/`: the interrupt sweep, an
interrupt at every cycle of a start or a stop). Decided by the owner on
2026-11-28 (DECISIONS.md):
- one-shot alarms only;
- virtual time: the test's own count, no board timer, so nothing here says how
  accurate a timer is;
- each point of the contract judged where the library documents it, otherwise
  observed (below);
- the sweep at 1, 10 and 100 pending alarms with an interrupt at every cycle, but on the
  Raspberry Pi Pico 2 with the cache off at 1 alone and at every 11th cycle
  (its code then runs from the QSPI flash; up to tools-v1.21.50: at 1 alone, every
  cycle, the cache off and on).

## What is here

- **The interface** (`timer.h`): one library's one-shot timers, `TIMER_N` = 128
  timer objects per adapter, bound to the test's controlled time source
  (`vt_now`, `vt_set_alarm`, `vt_pend`). No hardware timer is used for time.
- **The reference** (`adapter_ref.c`), ours, not a library: a sorted singly
  linked list, a 32-bit modular time, and the expiry in the timer interrupt.
  - With interrupts off around start and stop: our row that must pass.
  - Five broken builds, the controls:
    1. a due test that is not modular;
    2. one tick early;
    3. a stop that only marks the first alarm;
    4. a compare written in the past is missed;
    5. interrupts on one store early.
- **The libraries so far** (no kernel stubs needed):

| Configuration | Licence | Pin (libs.lock) | The expiry runs | Width of its time |
|---|---|---|---|---|
| MultiTimer | MIT | `78a829f` (the head; no tag) | in the main loop (`multiTimerYield`) | 64 bits |
| lwIP timeouts, `NO_SYS` | BSD-3-Clause | STABLE-2_2_1_RELEASE, `77dcd25` (the pools kind's pin) | in the main loop (`sys_check_timeouts`) | 32 bits (`sys_now`) |
| app_timer, its default and its three counter options | MIT | v1.0.1, `63f5dce` | in the timer interrupt (`app_timer_target_count_reached`) | 32 bits (counts) |
| embedded-coro, hard timers (`co_htimer`) | MIT | 1.0.0, `d2d7b3b` | in the periodic timer interrupt (`co_htimer_tick_isr`) | 32 bits (ticks) |
| embedded-coro, soft timers (`co_timer`) | MIT | 1.0.0, `d2d7b3b` | in the main loop (`co_sched_run`) | 32 bits (ms) |
| Mbed CE ticker queue (`mbed_ticker_api.c`) | Apache-2.0 | `016ad04` (no release tag) | in the timer interrupt (`ticker_irq_handler`) | 32 bits (the hardware count; 16 and 24 bits on the host too) |
| wheel-machines (Rust) | MIT | 0.8.0, `4ead3f3` | in the main loop (`drain`) | 64 bits: no wrap tested |
| ThreadX application timers, `TX_TIMER_PROCESS_IN_ISR` | MIT | v6.5.2.202603_rel, `93387b0` (the pools kind's pin) | in the periodic timer interrupt (`_tx_timer_interrupt`) | 32 bits (ticks) |
| embassy-time-queue-utils, generic queue (128), in a driver of ours (Rust) | MIT OR Apache-2.0 | 0.3.2, `58979ca` | in the alarm interrupt of the driver (`next_expiration`) | 64 bits: no wrap tested |
| rtic-time timer queue (Rust) | MIT OR Apache-2.0 | 3.1.0, `fdb6fdb` | in the timer interrupt (`on_monotonic_interrupt`) | 32 bits (`u32` ticks) |

- **The scenario test** (`test_timers.c`), in one context: random sequences of
  start, stop and advance at the start of each width and just before its wrap,
  with and without time passing inside a call. It is judged after every step
  on C1 (exactly once), C2 (never early), C2a (not late), C3 (in order), C4 (a
  stopped alarm never fires) and C5 (across the wrap), stop's answer, and
  interrupts on again. It is built plain and with ASan and UBSan.
- **Each point is classed per library from its documentation**
  (`claims.tsv`, with the source at the pin of each row; the adapter's fields
  `early`, `late_doc`, `order_doc` and `stop_doc` in `timer.h` say the same,
  and `check_claims.py` checks that they agree):
  - a point the library documents is judged against what it documents;
  - a point it says nothing about is observed and reported, never failed,
    also where the library happens to pass;
  - C1 and C4 are judged for all (no library here documents otherwise). An
    alarm still pending 4096 ticks after its due time at the end of a
    sequence never fired (C1).

  Found at the pins: ThreadX ("could be up to one tick early") documents one
  tick early, so C2 allows it that; no library here states a bound on
  lateness; ThreadX documents that timers expiring at the same time run in the order
  they were activated, which is judged; no library states an order across
  due times. Decided by the owner on 2026-11-28.
- **The concurrency check** (`contract.c`): main's start or stop under the x86
  trap flag, with the interrupt at every instruction, at 1, 10 and 100 pending
  alarms. It has two scenarios:
  - S1: the interrupt runs the expiry;
  - S2: the interrupt starts or stops an alarm.

  For MultiTimer and lwIP only S2 applies, as *outside their documentation*:
  their expiry runs in the main loop, and they document nothing about
  interrupts.

## Running it

    bash kinds/timers/run.sh        # fetch.sh (git, host), then make test in the toolchain image

The libraries are fetched into `~/vl-scratch/kind-timers-libs` (`LIBS`). Their
code is compiled and run only in the container.

## First run (2026-11-28, at cc64101, in the toolchain image)

Every verdict was as its class expects. The log is kept outside the tree
(`~/vl-scratch/timers-cc64101/test.log`).

- **Scenario test**, plain and with ASan and UBSan (the same results):
  - the reference and the reference with interrupts off pass (768 sequences
    each, up to 93 alarms pending);
  - MultiTimer passes (256 sequences: no wrap at 64 bits);
  - lwIP passes (768);
  - the four broken builds of the one-context test are caught:
    - not modular: C2, C2a, C3;
    - one tick early: C2;
    - stop that only marks: C4;
    - compare in the past: C2a;
  - "interrupts on one store early" shows nothing here, as expected: it is
    the concurrency check's control.
- **Concurrency check:**
  - the reference without a lock is caught in S1 and S2;
  - the reference with interrupts off passes S1 and S2;
  - "interrupts on one store early" is caught in S1;
  - MultiTimer and lwIP in S2, outside their documentation: observed (an
    alarm lost when an interrupt starts one inside main's start). This is
    for the record of the method only, not a result about either library.

## Three corrections of the check itself (2026-11-28)

S1 first reported "fired early" where nothing had. Each time the cause was
ours, found by a dump of the first failed trial (`VL_DUMP=1`):

1. **Our backend left a pending interrupt standing after a new target.**
   A library may fire its first timer without reading the time. So a backend
   must call it only when the target set last is reached, and ours now does
   (`vt_cancel` on every set).
2. **The injected interrupt came regardless of the compare.** S1 now moves the
   count by one tick at instruction k, and the interrupt comes only if the
   compare as it then stands is reached. A pending bit cleared meanwhile means
   it does not come. The timer interrupt is one line: taking it clears its
   pending bit, in both tests.
3. **Our compare write was not one write.** A tick between "armed" and "the new
   value" met the old compare. `vt_set_alarm` now writes the value before it
   arms.

The controls are caught as before, after each correction.

## ThreadX added (2026-11-28)

**How it is built** (its adapter and host port come with ThreadX's branch). ThreadX's
timer files (`common/src/tx_timer_*.c`) are built alone, compiled unchanged
inside the adapter:
- `TX_TIMER_PROCESS_IN_ISR`: expired timers are processed in the timer
  interrupt, not in ThreadX's timer thread (there are no threads here);
- `TX_DISABLE_ERROR_CHECKING`: the services without ThreadX's
  error-checking layer, an option ThreadX documents;
- the port header is ours, the pools kind's host port, with the test's
  interrupts off;
- the tick is the release's own C handler of its Linux port
  (`ports/linux/gnu/src/tx_timer_interrupt.c`), with its Linux mutex and debug
  log as nothing.

ThreadX takes a periodic tick, so the interface has `periodic`: the test calls
the interrupt once per tick and moves the count only by ticks. That is with no
time passing inside a call, and with delays up to 4096 ticks (the test's
limit, not ThreadX's). ThreadX takes no delay of 0, so the interface has
`min_delay` (1 here).

**The results.** It passes:
- the scenario test, 384 sequences, plain and with ASan and UBSan;
- S1 and S2, both within its documentation: `tx_timer_activate` and
  `tx_timer_deactivate` are "Allowed From: Initialization, threads, timers,
  and ISRs", `tx_timer_change` "Threads, timers, and ISRs" (rtos-docs,
  `rtos-docs/threadx/chapter4.md`).

**A correction of ours.** The first adapter turned a delay of 0 into 1 itself,
so S1 judged an alarm due at the current tick as out of order. The test now
gives such a library no delay below its `min_delay`.

## embassy-time and rtic-time added (2026-11-28)

**How they are built** (`rust/`; the two adapters come with embassy's and rtic-time's branches). One
static library with a C interface, built with cargo `--offline` in the
toolchain image; every crate comes by path from a pin of `libs.lock` (heapless
and its dependencies at the pools kind's pins; critical-section and
portable-atomic at the firmware's). A dependency that no feature or target
here enables (critical-section's `cfg(loom)`) is a placeholder that fails to
compile if it is ever used (`rust/stubs`), as in `firmware/rust-adapters`. The
versions of rtic-time and rtic-common are their crates' own commit
(`.cargo_vcs_info.json`): both at `fdb6fdb`.

**embassy-time-queue-utils** (`rust/src/lib.rs`). Its generic queue
(`generic-queue-128`) in a time driver of ours, written as
embassy-time-driver's documentation describes one ("Implementing the timer
queue"):
- the queue is protected by a critical section, here the test's interrupts
  off;
- a start is `schedule_wake(now + delay, waker)`; if that changed the queue,
  the alarm is set to the next expiration, dequeuing again while its time has
  passed; the alarm interrupt does the same;
- each of the test's timers is a waker of its own, whose `wake` is the
  expiry.

The queue has no way to remove a waker (an embassy timer whose future is
dropped is still woken at its time), so this configuration has no stop: the
test makes no stop for it, and C4 and stop's answer do not apply. A delay of 0
is woken inside the start itself; the test now counts an alarm as pending
from the start of the call, for every configuration.

**rtic-time** (`rust/src/rtic.rs`). Its `TimerQueue` with a backend of ours on
the test's time, 32-bit ticks (the queue compares with wrapping, so the wrap
is tested):
- the queue's critical sections (critical-section 1, `set_impl!`) are the
  test's interrupts off, as a single-core implementation does;
- a timer is the future of `TimerQueue::delay`, polled once with a waker of
  its own; the expiry is the wake, done by `on_monotonic_interrupt` in the
  timer interrupt;
- a stop drops the future, which takes it out of the queue;
- `delay` adds one tick ("by definition timers have an uncertainty of one
  period"), so it is never early, and observed up to one tick later.

**The results.** Both pass the scenario test, plain and with ASan and UBSan
(embassy 256 sequences, 64 bits; rtic-time 768, across the wrap), and S1,
within their documentation (embassy: the driver's queue "protected by an
appropriate mutex (e.g. critical_section::Mutex)"; rtic-time:
`on_monotonic_interrupt` "in the interrupt handler of the hardware timer", the
queue in "global critical sections"). S2 is outside the documentation of both
(nothing about scheduling or dropping a timer from an interrupt); nothing was
observed. The other configurations give the same lines as before these two
were added.

## The points not documented: what was observed (2026-11-28; equeue and timeout.c 2026-12-23)

From the run with the classes above (`make test`, exit codes 0 0 0; the plain
and the sanitized runs give the same lines). C2a is counted at the start of a
service (or a periodic tick): an alarm counts as not fired in time when a
service that began at or after its due time ended without it.

| Configuration | C2a (no bound stated) | C3 (no order stated) | Other |
|---|---|---|---|
| MultiTimer | every alarm fired by the end of the first service at or after its due time | in order | |
| lwIP | the same | in order | |
| ThreadX | every alarm fired by the end of the first service (tick) at or after its due time | across due times: in order; at the same time: judged, pass | C2: one tick early allowed; none fired early |
| embassy-time-queue-utils | every alarm by the end of the first service at or after its due time | in order | no stop (C4 and stop's answer do not apply) |
| app_timer | up to 12,283 ticks after its due time, over sequences of 20,000 steps (the time it documents as lost adds up): 594,262 alarms | out of order: 68,189 fires | |
| app_timer, continuous counter | every alarm by the end of the first service at or after its due time | in order | |
| app_timer, free-running counter | up to 33,289 ticks after its due time, over sequences of 20,000 steps (the time it documents as lost adds up): 690,846 alarms | out of order: 66,848 fires | |
| app_timer, reconfigured without stopping | up to 12,283 ticks after its due time, over sequences of 20,000 steps (the time it documents as lost adds up): 594,262 alarms | out of order: 68,189 fires | |
| embedded-coro, hard timers | every alarm by the end of the first service at or after its due time | in order | |
| embedded-coro, soft timers | every alarm by the end of the first service at or after its due time | out of order: 584,732 fires (it documents an order by priority) | |
| Mbed CE ticker queue | every alarm by the end of the first service at or after its due time | in order | the same with a count of 16 and of 24 bits |
| wheel-machines | judged, pass | judged, pass | stop's answer: judged, pass |
| rtic-time | 455,638 alarms fired later, in a service that began at most 1 tick after the due time (its `delay` adds one tick) | in order | |
| equeue | every alarm by the end of the first service at or after its due time | in order | |
| timeout.c | every alarm by the end of the first service at or after its due time | out of order: 54,133 fires | |

app_timer's four configurations in S1 and S2, both within its documentation: pass. With the free-running
option: in this test the interrupt comes exactly at the target count; the library then sets the counter
once more after most starts, which adds to the counts it loses. With an interrupt that comes a few
counts later it does not.
embedded-coro's hard timers in S1, within its documentation: pass; in S2 (the interrupt starts or stops
an alarm), outside its documentation: nothing observed. Its soft timers in S2, outside its
documentation: in 216 of 37,692 trials an alarm never fired.
Mbed CE's ticker queue in S1 and S2, both within its documentation: pass, with a count of 16, 24 and
32 bits.
wheel-machines in S2 (the interrupt starts or stops an alarm), outside its documentation (its calls take
the wheel by `&mut self`: in Rust an interrupt may share it only behind a lock, and our test has none): in
670 of 12,258 trials an alarm never fired, a call did not return or the library panicked.
The empty wheel for 128 alarms (8,080 bytes) stands in flash as well as in RAM, because building it at run
time needs more stack than the smallest board has.
timeout.c in S2 (the interrupt starts or stops an alarm), outside its documentation: in 68 of 8,118
trials an alarm never fired.
equeue in S2 (the interrupt starts or stops an alarm), within its documentation: pass.
