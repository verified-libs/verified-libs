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
- the sweep at 1, 10 and 100 pending alarms on five boards, and at 1 only on the
  Raspberry Pi Pico 2, where the full sweep from its QSPI flash with the cache
  off would take days.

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
| RIOT `ztimer` core | LGPL-2.1 | 2026.10, `78acd33` | in the timer interrupt (`ztimer_handler`) | 32 bits (no `MODULE_ZTIMER_EXTEND`) |
| Zephyr `k_timer`, timeout queue DLIST (the default) | Apache-2.0 | v4.5.0, `41d10b5` (the pools kind's pin) | in the system clock interrupt (`sys_clock_announce`) | 32-bit counter of our driver; Zephyr's ticks 64-bit |
| Zephyr `k_timer`, timeout queue MINHEAP ("[EXPERIMENTAL]", `TIMEOUT_HEAP_MAX_ENTRIES` 128) | Apache-2.0 | the same | the same | the same |
| NuttX watchdog timers (`wd_start`, `wd_cancel`), tickless with an alarm | Apache-2.0 | nuttx-13.1.0, `2b5c0de` | in the timer interrupt (`wd_timer`) | 64 bits (`clock_t` is `int64_t`): no wrap tested |
| ThreadX application timers, `TX_TIMER_PROCESS_IN_ISR` | MIT | v6.5.2.202603_rel, `93387b0` (the pools kind's pin) | in the periodic timer interrupt (`_tx_timer_interrupt`) | 32 bits (ticks) |
| Contiki-NG `ctimer` | BSD-3-Clause | release/v5.2, `4ccd1a3` (the pools kind's pin) | in the main loop (`ctimer_process`, run by `process_run`) | 32 bits (`clock_time_t`, our configuration) |
| embassy-time-queue-utils, generic queue (128), in a driver of ours (Rust) | MIT OR Apache-2.0 | 0.3.2, `58979ca` | in the alarm interrupt of the driver (`next_expiration`) | 64 bits: no wrap tested |
| rtic-time timer queue (Rust) | MIT OR Apache-2.0 | 3.1.0, `fdb6fdb` | in the timer interrupt (`on_monotonic_interrupt`) | 32 bits (`u32` ticks) |

RIOT's clock backend (`ztimer_ops_t`) is ours, on the test's time source, in
place of RIOT's hardware backends. It does what a backend must:
- a new target replaces the earlier one, and clears an interrupt it left
  pending;
- a target already reached makes the interrupt pending;
- cancel clears both.

`shims/riot` supplies what a RIOT CPU would supply: three stack sizes, the
word size, an empty `thread_arch.h`. The adapter supplies `irq_*`, and two
kernel names that stop the program if reached (`_assert_panic`,
`thread_yield_higher`).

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

  Found at the pins: RIOT ("expect +-1 clock tick systemic inaccuracy") and
  ThreadX ("could be up to one tick early") document one tick early, so C2
  allows them that; only RIOT states a bound on lateness (the same tick);
  ThreadX documents that timers expiring at the same time run in the order
  they were activated, which is judged; no library states an order across
  due times. Decided by the owner on 2026-11-28.
- **The concurrency check** (`contract.c`): main's start or stop under the x86
  trap flag, with the interrupt at every instruction, at 1, 10 and 100 pending
  alarms. It has two scenarios:
  - S1: the interrupt runs the expiry;
  - S2: the interrupt starts or stops an alarm.

  For MultiTimer and lwIP only S2 applies, as *outside their documentation*:
  their expiry runs in the main loop, and they document nothing about
  interrupts. RIOT's S1 is *within its documentation* (callbacks "in
  interrupt context", `ztimer.h` 48). Its S2 is *outside*: `ztimer.h` says
  nothing about calling `ztimer_set` or `ztimer_remove` from an interrupt.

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

## RIOT added (2026-11-28), and three corrections of the check itself

Every verdict is as its class expects, with RIOT ztimer passing:
- the scenario test (768 sequences);
- S1 of the concurrency check (13,094 trials);
- S2, where nothing was observed (77,784 trials).

On the way, S1 first reported "fired early" for RIOT. Each time the cause was
ours, found by a dump of the first failed trial (`VL_DUMP=1`). Each was
corrected in the check, not in the library:

1. **Our backend left a pending interrupt standing after a new target.**
   Without `MODULE_ZTIMER_EXTEND`, `ztimer_handler` fires the first timer
   without reading the time. So the backend must call it only when the target
   set last is reached, and ours now does (`vt_cancel` on every set).
2. **The injected interrupt came regardless of the compare.** S1 now moves the
   count by one tick at instruction k, and the interrupt comes only if the
   compare as it then stands is reached. A pending bit cleared meanwhile means
   it does not come. The timer interrupt is one line: taking it clears its
   pending bit, in both tests.
3. **Our compare write was not one write.** A tick between "armed" and "the new
   value" met the old compare. `vt_set_alarm` now writes the value before it
   arms.

The controls are caught as before, after each correction.

## Zephyr added (2026-11-28): built alone, and one more correction of the check

**How Zephyr is built alone** (`adapter_zephyr.c`, `zgen.sh`, `shims/zephyr`):
- the configuration header is ours (`vl_autoconf.h`), with `kernel/Kconfig`'s
  defaults where the code reads an option;
- the generated headers are made by Zephyr's own scripts (`parse_syscalls.py`,
  `gen_syscalls.py`, `gen_kobject_list.py`, the last with stand-ins for two
  Python imports it does not use on this path);
- on the host it uses the POSIX architecture's headers, with our interrupt
  lock;
- the system clock driver is ours, on the test's time source;
- there are no threads: a k_timer's wait queue is empty, and the other
  scheduler names stop the program if reached.

The two kernel files are compiled unchanged inside the adapter, one object per
backend. Each object's names but its adapter are made local, so the backends
link into one test.

**The results.** DLIST and MINHEAP pass:
- the scenario test, 768 sequences each, plain and with ASan and UBSan;
- S1, within their documentation ("A timer's expiry function is executed by
  the system clock interrupt handler").

Their S2 is outside (k_timer_start is not `@isr_ok`), and nothing was
observed. Zephyr's code adds one tick: a relative timeout of n ticks expires
on the announcement of tick n + 1 when started between ticks (timeout.c).
`kernel.h` states no bound on lateness, so C2a is observed (see the results
below).

**Corrections, both ours:**
- **The scenario test let time jump past a programmed compare** and then took
  one interrupt for the whole jump. A real timer interrupts when its compare is
  reached, and Zephyr's driver contract asks for the announcement by the
  requested time. Time now passes in both tests with the interrupt taken at
  each compare on the way (`advance_to`). The earlier results stand as they
  were, and the controls are caught as before.
- **Zephyr's stop answer used one flag shared by all stops**, so a stop in the
  interrupt inside main's stop cleared it. It is now a count per timer of the
  stop function's calls.

## NuttX added (2026-11-28)

**How it is built** (`adapter_nuttx.c`, `shims/nuttx`). NuttX's watchdog
(`sched/wdog`: `wd_start.c`, `wd_cancel.c`, `wd_initialize.c`) is built alone,
compiled unchanged inside the adapter:
- the configuration is ours, tickless with an alarm, plus a few options that
  only the headers read;
- on the host the headers are NuttX's own (its C library's too, with
  `-nostdinc`) and the sim architecture's;
- the port is ours:
  - `up_irq_save`/`up_irq_restore` are the test's interrupts off;
  - `clock_systime_ticks` is the test's time;
  - `up_alarm_tick_start` and `up_alarm_cancel` work on the test's compare;
- the timer interrupt calls `wd_timer(now)`, the watchdog's part of what
  NuttX's scheduler does on an alarm.

**The results.** It passes:
- the scenario test, 256 sequences (64 bits: no wrap), plain and with ASan
  and UBSan;
- S1 and S2, both within its documentation: the function is called "from the
  interrupt level"; watchdogs "may be started" and "may be canceled from the
  interrupt level".

Its code adds one tick: `wd_start` sets now + delay + 1
(`clock_delay2abstick`). The documentation states no bound on lateness, so
C2a is observed. Nor does it say what `wd_cancel` returns for a watchdog that
is not active (only "Zero (OK) is returned on success"), so stop's answer is
observed too.

## ThreadX added (2026-11-28)

**How it is built** (`adapter_threadx.c`, `ports/host/tx_port.h`). ThreadX's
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

## Contiki-NG added (2026-11-28)

**How it is built** (`adapter_contiki.c`, `shims/contiki`). Contiki-NG's
callback timers (`os/sys/ctimer.c`) are built alone, with what they run on:
its event timers (`etimer.c`), its timers (`timer.c`), its process loop
(`process.c`) and its list (`lib/list.c`). All are compiled unchanged inside
the adapter. The platform part is ours:
- `clock_time()` is the test's time, 32 bits (`shims/contiki/contiki-conf.h`);
- a periodic clock interrupt calls `etimer_request_poll()` at every tick
  ("Typically, this function would be called from the timer interrupt
  handler when the clock has ticked", `etimer.h`);
- the main loop runs the processes until none has an event (`process_run`);
- `rtimer-arch.h` and the log are ours, only for the headers.

**What it documents.** A ctimer's callback runs in a process. "It is not safe
to manipulate callback timers within an interrupt context" (`ctimer.h`), so S1
does not apply and S2 is *outside its documentation*. Nothing is said about
the order of timers that expire together. `etimer_process` posts them in the
order of its list, the last one set first (`etimer.c`, `add_timer`). So C3 is
observed for it, not judged, as for every library that states no order.

**A correction of ours.** The first adapter asked etimer to look at its timers
only in the main loop, and only when `etimer_next_expiration_time()` had
passed. That is not what a platform does: its clock interrupt asks at the
tick itself, before the main loop runs again. That adapter had 39,223 alarms
late (C2a), all of them ours. The adapter now asks at every tick, as `etimer.h`
describes.

**The results.** It passes the scenario test, 384 sequences, plain and with
ASan and UBSan (C1, C2 and C4 judged). Observed, not judged:
- C2a: every alarm fired by the end of the first service at or after its due
  time;
- C3: out of order, 609,022 fires after an alarm due later in the same
  service (the last one set first, as above);
- S2: in 6,118 of 150,708 trials an alarm never fired.

## embassy-time and rtic-time added (2026-11-28)

**How they are built** (`rust/`, `adapter_embassy.c`, `adapter_rtic.c`). One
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

## The points not documented: what was observed (2026-11-28, all configurations)

From the run with the classes above (`make test`, exit codes 0 0 0; the plain
and the sanitized runs give the same lines). C2a is counted at the start of a
service (or a periodic tick): an alarm counts as not fired in time when a
service that began at or after its due time ended without it.

| Configuration | C2a (no bound stated, except RIOT) | C3 (no order stated) | Other |
|---|---|---|---|
| MultiTimer | every alarm fired by the end of the first service at or after its due time | in order | |
| lwIP | the same | in order | |
| RIOT `ztimer` | judged: one tick (documented); pass | in order | C2: one tick early allowed; none fired early |
| Zephyr DLIST | 864,161 alarms fired later, in a service that began at most 2 ticks after the due time | in order | |
| Zephyr MINHEAP | 864,167, at most 2 ticks | in order | |
| NuttX | 244,399, at most 1 tick | in order | stop's answer: 0 of 767,551 answers not as pending |
| ThreadX | every alarm fired by the end of the first service (tick) at or after its due time | across due times: in order; at the same time: judged, pass | C2: one tick early allowed; none fired early |
| Contiki-NG | every alarm by the end of the first service at or after its due time | out of order: 609,022 fires | |
| embassy-time-queue-utils | every alarm by the end of the first service at or after its due time | in order | no stop (C4 and stop's answer do not apply) |
| rtic-time | 455,638 alarms fired later, in a service that began at most 1 tick after the due time (its `delay` adds one tick) | in order | |

