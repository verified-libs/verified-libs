# Results: software timers

The results of one of the kinds of library ([all kinds](kinds.md)).

Whether software-timer libraries keep their promises when an interrupt comes at every cycle of a start or a
stop, on six boards; every row comes from a record. A point a library documents is judged; a point it says nothing
about is only observed and reported, never called failing. And the flash and RAM each configuration takes on each
board, read from its built images. The same rows by board and configuration:

**[Compare them →](compare-timers.html)**

Each part below opens with a click.

<details id="what-was-tested" markdown="1">
<summary><strong>What was tested</strong>: the alarms, the time, the two scenarios</summary>

A software timer here is a library that keeps many one-shot alarms on one hardware timer: `start`, `stop`, and an
expiry that calls each alarm's callback when its time has come. The time is virtual: the test's own count, the same
on the host and on the boards, so these results say nothing about how accurate a timer is on a given chip
([method](method-timers.md)).

Two scenarios, each with 1, 10 and 100 alarms pending, the cache off and on
([fewer on the Raspberry Pi Pico 2](method-timers.md#what-differs-per-board)):
- **S1:** the main context starts or stops an alarm while the timer interrupt runs the expiry;
- **S2:** the main context starts or stops an alarm while the interrupt starts or stops another.

The interrupt comes at every cycle of main's call (a SysTick one-shot armed one cycle later each trial), and every
trial is judged by the same code as the host check. Every row comes from a record under
[`records/timers-isr`](../../records/README.md) and is a fact about the pinned version, the configuration and the
board it names, not a general ranking.

</details>

<details id="how-to-read-the-tables" markdown="1">
<summary><strong>How to read the tables</strong>: the classes, the wait, the coverage, our rows</summary>

- **The class of each cell** comes from what the library documents
  ([`kinds/timers/claims.tsv`](../../kinds/timers/claims.tsv)):
  - *within its documentation:* passed, or a finding;
  - *outside its documentation:* the library documents nothing about this use; only what was observed is given;
  - *our control:* a broken build of ours that must be caught on every board; a board whose controls were not all
    caught has no records;
  - "–": the library's expiry runs in the main loop, so S1 does not apply.
- **The longest wait of an interrupt** is shown where the configuration takes interrupts off as built: the largest
  time an interrupt waited during main's call, less the smallest of our reference without a lock in the same image.
  It is for these calls, not a bound for every use.
- **Instructions reached by an interrupt** counts the configuration's own instructions that an interrupt landed on
  during main's call. For a configuration that runs its list or queue code with interrupts off, it shows where an
  interrupt could land at all.
- **Our rows:** the reference sorted list with interrupts off must pass; the reference without a lock and the
  build with interrupts on one store early are the controls.

</details>

<!-- table:timers -->

<details id="nrf5340-dk" markdown="1">
<summary><strong>nRF5340 DK</strong>: the interrupt sweep</summary>

nRF5340 DK, application core (Cortex-M33) at 64 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

The longest wait of an interrupt and the instructions reached are over all trials of the series' run on this board, the trials of a scenario not shown for that library included.

| Configuration | Tools | Timer interrupt runs the expiry (S1) | Interrupt starts or stops an alarm (S2) | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| app_timer (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 65980 trials](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-isr-2026-12-29/nrf5340.json) (within its documentation) | [<span class="v-ok">passed</span>, 490716 trials](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-isr-2026-12-29/nrf5340.json) (within its documentation) | 4407 / 1583 | 64 of 717 |
| app_timer, continuous counter (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 59800 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-isr-2026-12-29/nrf5340.json) (within its documentation) | [<span class="v-ok">passed</span>, 420594 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-isr-2026-12-29/nrf5340.json) (within its documentation) | 4259 / 1569 | 64 of 680 |
| app_timer, free-running counter (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 66374 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-isr-2026-12-29/nrf5340.json) (within its documentation) | [<span class="v-ok">passed</span>, 498420 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-isr-2026-12-29/nrf5340.json) (within its documentation) | 4412 / 1586 | 64 of 752 |
| app_timer, reconfigured without stopping (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 63848 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-isr-2026-12-29/nrf5340.json) (within its documentation) | [<span class="v-ok">passed</span>, 456276 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-isr-2026-12-29/nrf5340.json) (within its documentation) | 4407 / 1583 | 64 of 695 |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.21.48 | [<span class="v-ok">passed</span>, 40821 trials](../../records/timers-isr/400/nrf5340/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 6084 / 2779 | 12 of 317 |
| embedded-coro, hard timers (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 37116 trials](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-isr-2026-12-29/nrf5340.json) (within its documentation) | not applicable (from an interrupt only co_htimer_restart_isr, "仅限同源 ISR 回调中调用" (only in a callback of the same interrupt); start and stop are the main loop's) | 1892 / 643 | 58 of 234 |
| embedded-coro, soft timers (C) | tools v1.21.51 | not applicable ("运行在主循环调度器上下文" (they run in the main loop's scheduler)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| equeue (C) | tools v1.21.47 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 284724 trials](../../records/timers-isr/400/nrf5340/adapter_equeue.json) (within its documentation) | – | 91 of 442 |
| lwIP timeouts, NO_SYS (C) | tools v1.21.48 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| Mbed CE ticker queue (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 107680 trials](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-isr-2026-12-29/nrf5340.json) (within its documentation) | [<span class="v-ok">passed</span>, 676206 trials](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-isr-2026-12-29/nrf5340.json) (within its documentation) | 5559 / 2348 | 26 of 484 |
| MultiTimer (C) | tools v1.21.48 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| rtic-time timer queue (Rust) | tools v1.21.47 | [<span class="v-ok">passed</span>, 34454 trials](../../records/timers-isr/400/nrf5340/adapter_rtic.json) (within its documentation) | not applicable (nothing about awaiting or dropping a delay in an interrupt) | 1153 / 675 | 95 of 1420 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | tools v1.21.48 | [<span class="v-ok">passed</span>, 28812 trials](../../records/timers-isr/400/nrf5340/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 170370 trials](../../records/timers-isr/400/nrf5340/adapter_threadx.json) (within its documentation) | 226 / 73 | 25 of 381 |
| timeout.c, timing wheel (C) | tools v1.21.47 | not applicable (the expired timeouts are taken by timeouts_get, which the caller runs (the main loop)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| wheel-machines (Rust) | tools v1.21.51 | not applicable ("The wheel has no clock and fires no callbacks": the main loop drains it, here one id at a time, which costs one more tick() per alarm than a larger buffer would) | not applicable (nothing about interrupts; every call takes the wheel by `&mut self`) | not applicable | not applicable |
| broken: interrupts on one store early (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 2612 of 48068 trials](../../records/timers-isr/400/nrf5340/adapter_broken_unmask.json) (our control) | not applicable (a control of S1's path only) | 2294 / 1354 | 29 of 180 |
| reference sorted list, interrupts off (ours; not a library) | tools v1.2 | [<span class="v-ok">passed</span>, 48126 trials](../../records/timers-isr/400/nrf5340/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 289914 trials](../../records/timers-isr/400/nrf5340/adapter_ref_primask.json) (ours) | 2484 / 1359 | 14 of 180 |
| reference sorted list, no lock (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 966 of 44002 trials](../../records/timers-isr/400/nrf5340/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 1660 of 265128 trials](../../records/timers-isr/400/nrf5340/adapter_ref.json) (our control) | – | 82 of 170 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="raspberry-pi-pico-2-h" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: the interrupt sweep</summary>

Raspberry Pi Pico 2 H (RP2350A, core 0, Cortex-M33) at 150 MHz; the sweep at the pending alarms each row names; bundle 400.

“1 pending alarm”: at every cycle, the cache off and on. With “every 11th cycle”, the longest wait with the cache off is the longest over the places tried. Compare the longest waits of rows with the same alarms. [Why](method-timers.md#what-differs-per-board).

The longest wait of an interrupt and the instructions reached are over all trials of the series' run on this board, the trials of a scenario not shown for that library included.

| Configuration | Tools | Timer interrupt runs the expiry (S1) | Interrupt starts or stops an alarm (S2) | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| app_timer (C) (cache on: 1, 10 and 100 pending alarms; cache off: 1, every 11th cycle) | tools v1.21.51 | [<span class="v-ok">passed</span>, 25422 trials](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-isr-2026-12-30/rp2350.json) (within its documentation) | [<span class="v-ok">passed</span>, 206032 trials](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-isr-2026-12-30/rp2350.json) (within its documentation) | 21168 / 1534 | 64 of 717 |
| app_timer, continuous counter (C) (cache on: 1, 10 and 100 pending alarms; cache off: 1, every 11th cycle) | tools v1.21.51 | [<span class="v-ok">passed</span>, 23002 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-isr-2026-12-30/rp2350.json) (within its documentation) | [<span class="v-ok">passed</span>, 173707 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-isr-2026-12-30/rp2350.json) (within its documentation) | 15039 / 1522 | 64 of 680 |
| app_timer, free-running counter (C) (cache on: 1, 10 and 100 pending alarms; cache off: 1, every 11th cycle) | tools v1.21.51 | [<span class="v-ok">passed</span>, 25557 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-isr-2026-12-30/rp2350.json) (within its documentation) | [<span class="v-ok">passed</span>, 210051 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-isr-2026-12-30/rp2350.json) (within its documentation) | 22110 / 1534 | 64 of 752 |
| app_timer, reconfigured without stopping (C) (cache on: 1, 10 and 100 pending alarms; cache off: 1, every 11th cycle) | tools v1.21.51 | [<span class="v-ok">passed</span>, 25099 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-isr-2026-12-30/rp2350.json) (within its documentation) | [<span class="v-ok">passed</span>, 193172 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-isr-2026-12-30/rp2350.json) (within its documentation) | 17915 / 1534 | 64 of 695 |
| embassy-time-queue-utils, generic queue (Rust) (1 pending alarm) | tools v1.21.48 | [<span class="v-ok">passed</span>, 41913 trials](../../records/timers-isr/400/rp2350/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 11906 / 367 | 12 of 317 |
| embedded-coro, hard timers (C) (cache on: 1, 10 and 100 pending alarms; cache off: 1, every 11th cycle) | tools v1.21.51 | [<span class="v-ok">passed</span>, 14361 trials](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-isr-2026-12-30/rp2350.json) (within its documentation) | not applicable (from an interrupt only co_htimer_restart_isr, "仅限同源 ISR 回调中调用" (only in a callback of the same interrupt); start and stop are the main loop's) | 1491 / 636 | 59 of 234 |
| embedded-coro, soft timers (C) | tools v1.21.51 | not applicable ("运行在主循环调度器上下文" (they run in the main loop's scheduler)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| equeue (C) (1 pending alarm) | tools v1.21.47 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 528900 trials](../../records/timers-isr/400/rp2350/adapter_equeue.json) (within its documentation) | – | 91 of 442 |
| lwIP timeouts, NO_SYS (C) | tools v1.21.48 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| Mbed CE ticker queue (C) (cache on: 1, 10 and 100 pending alarms; cache off: 1, every 11th cycle) | tools v1.21.51 | [<span class="v-ok">passed</span>, 43151 trials](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-isr-2026-12-30/rp2350.json) (within its documentation) | [<span class="v-ok">passed</span>, 275815 trials](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-isr-2026-12-30/rp2350.json) (within its documentation) | 23576 / 2129 | 26 of 484 |
| MultiTimer (C) | tools v1.21.48 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| rtic-time timer queue (Rust) (1 pending alarm) | tools v1.21.47 | [<span class="v-ok">passed</span>, 65404 trials](../../records/timers-isr/400/rp2350/adapter_rtic.json) (within its documentation) | not applicable (nothing about awaiting or dropping a delay in an interrupt) | 1150 / 30 | 95 of 1420 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) (1 pending alarm) | tools v1.21.48 | [<span class="v-ok">passed</span>, 76178 trials](../../records/timers-isr/400/rp2350/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 459720 trials](../../records/timers-isr/400/rp2350/adapter_threadx.json) (within its documentation) | 2219 / 162 | 25 of 381 |
| timeout.c, timing wheel (C) | tools v1.21.47 | not applicable (the expired timeouts are taken by timeouts_get, which the caller runs (the main loop)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| wheel-machines (Rust) | tools v1.21.51 | not applicable ("The wheel has no clock and fires no callbacks": the main loop drains it, here one id at a time, which costs one more tick() per alarm than a larger buffer would) | not applicable (nothing about interrupts; every call takes the wheel by `&mut self`) | not applicable | not applicable |
| broken: interrupts on one store early (our control) (1 pending alarm) | tools v1.2 | [<span class="v-ok">caught</span> in 14934 of 65226 trials](../../records/timers-isr/400/rp2350/adapter_broken_unmask.json) (our control) | not applicable (a control of S1's path only) | 2393 / 154 | 31 of 180 |
| reference sorted list, interrupts off (ours; not a library) (1 pending alarm) | tools v1.2 | [<span class="v-ok">passed</span>, 65806 trials](../../records/timers-isr/400/rp2350/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 425232 trials](../../records/timers-isr/400/rp2350/adapter_ref_primask.json) (ours) | 6541 / 160 | 14 of 180 |
| reference sorted list, no lock (our control) (1 pending alarm) | tools v1.2 | [<span class="v-ok">caught</span> in 5182 of 54594 trials](../../records/timers-isr/400/rp2350/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 7718 of 357828 trials](../../records/timers-isr/400/rp2350/adapter_ref.json) (our control) | – | 77 of 170 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="nucleo-g474re" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: the interrupt sweep</summary>

NUCLEO-G474RE (STM32G474RET6, Cortex-M4F) at 170 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

The longest wait of an interrupt and the instructions reached are over all trials of the series' run on this board, the trials of a scenario not shown for that library included.

| Configuration | Tools | Timer interrupt runs the expiry (S1) | Interrupt starts or stops an alarm (S2) | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| app_timer (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 61960 trials](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-isr-2026-12-29/stm32g474.json) (within its documentation) | [<span class="v-ok">passed</span>, 453564 trials](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-isr-2026-12-29/stm32g474.json) (within its documentation) | 3433 / 1891 | 64 of 717 |
| app_timer, continuous counter (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 57802 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-isr-2026-12-29/stm32g474.json) (within its documentation) | [<span class="v-ok">passed</span>, 403656 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-isr-2026-12-29/stm32g474.json) (within its documentation) | 3401 / 1871 | 65 of 680 |
| app_timer, free-running counter (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 63232 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-isr-2026-12-29/stm32g474.json) (within its documentation) | [<span class="v-ok">passed</span>, 464676 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-isr-2026-12-29/stm32g474.json) (within its documentation) | 3436 / 1906 | 65 of 752 |
| app_timer, reconfigured without stopping (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 60718 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-isr-2026-12-29/stm32g474.json) (within its documentation) | [<span class="v-ok">passed</span>, 427668 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-isr-2026-12-29/stm32g474.json) (within its documentation) | 3433 / 1897 | 64 of 695 |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.21.48 | [<span class="v-ok">passed</span>, 41916 trials](../../records/timers-isr/400/stm32g474/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 6020 / 3227 | 11 of 317 |
| embedded-coro, hard timers (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 34014 trials](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-isr-2026-12-29/stm32g474.json) (within its documentation) | not applicable (from an interrupt only co_htimer_restart_isr, "仅限同源 ISR 回调中调用" (only in a callback of the same interrupt); start and stop are the main loop's) | 1204 / 673 | 57 of 227 |
| embedded-coro, soft timers (C) | tools v1.21.51 | not applicable ("运行在主循环调度器上下文" (they run in the main loop's scheduler)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| equeue (C) | tools v1.21.47 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 272664 trials](../../records/timers-isr/400/stm32g474/adapter_equeue.json) (within its documentation) | – | 90 of 443 |
| lwIP timeouts, NO_SYS (C) | tools v1.21.48 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| Mbed CE ticker queue (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 101108 trials](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-isr-2026-12-29/stm32g474.json) (within its documentation) | [<span class="v-ok">passed</span>, 627948 trials](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-isr-2026-12-29/stm32g474.json) (within its documentation) | 5168 / 2797 | 24 of 483 |
| MultiTimer (C) | tools v1.21.48 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| rtic-time timer queue (Rust) | tools v1.21.47 | [<span class="v-ok">passed</span>, 37210 trials](../../records/timers-isr/400/stm32g474/adapter_rtic.json) (within its documentation) | not applicable (nothing about awaiting or dropping a delay in an interrupt) | 1199 / 825 | 92 of 1415 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | tools v1.21.48 | [<span class="v-ok">passed</span>, 28406 trials](../../records/timers-isr/400/stm32g474/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 157776 trials](../../records/timers-isr/400/stm32g474/adapter_threadx.json) (within its documentation) | 197 / 122 | 25 of 381 |
| timeout.c, timing wheel (C) | tools v1.21.47 | not applicable (the expired timeouts are taken by timeouts_get, which the caller runs (the main loop)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| wheel-machines (Rust) | tools v1.21.51 | not applicable ("The wheel has no clock and fires no callbacks": the main loop drains it, here one id at a time, which costs one more tick() per alarm than a larger buffer would) | not applicable (nothing about interrupts; every call takes the wheel by `&mut self`) | not applicable | not applicable |
| broken: interrupts on one store early (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 2298 of 43826 trials](../../records/timers-isr/400/stm32g474/adapter_broken_unmask.json) (our control) | not applicable (a control of S1's path only) | 2030 / 1367 | 34 of 179 |
| reference sorted list, interrupts off (ours; not a library) | tools v1.2 | [<span class="v-ok">passed</span>, 43494 trials](../../records/timers-isr/400/stm32g474/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 259236 trials](../../records/timers-isr/400/stm32g474/adapter_ref_primask.json) (ours) | 1935 / 1377 | 17 of 179 |
| reference sorted list, no lock (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 1076 of 40960 trials](../../records/timers-isr/400/stm32g474/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 1640 of 244308 trials](../../records/timers-isr/400/stm32g474/adapter_ref.json) (our control) | – | 89 of 170 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="nucleo-h723zg" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>: the interrupt sweep</summary>

NUCLEO-H723ZG (STM32H723ZGT6, Cortex-M7) at 520 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

The longest wait of an interrupt and the instructions reached are over all trials of the series' run on this board, the trials of a scenario not shown for that library included.

| Configuration | Tools | Timer interrupt runs the expiry (S1) | Interrupt starts or stops an alarm (S2) | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| app_timer (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 66524 trials](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-isr-2026-12-29/stm32h723.json) (within its documentation) | [<span class="v-ok">passed</span>, 506556 trials](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-isr-2026-12-29/stm32h723.json) (within its documentation) | 3510 / 949 | 55 of 722 |
| app_timer, continuous counter (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 61221 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-isr-2026-12-29/stm32h723.json) (within its documentation) | [<span class="v-ok">passed</span>, 426588 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-isr-2026-12-29/stm32h723.json) (within its documentation) | 3846 / 938 | 52 of 683 |
| app_timer, free-running counter (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 68058 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-isr-2026-12-29/stm32h723.json) (within its documentation) | [<span class="v-ok">passed</span>, 513912 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-isr-2026-12-29/stm32h723.json) (within its documentation) | 3506 / 946 | 53 of 751 |
| app_timer, reconfigured without stopping (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 66920 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-isr-2026-12-29/stm32h723.json) (within its documentation) | [<span class="v-ok">passed</span>, 481668 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-isr-2026-12-29/stm32h723.json) (within its documentation) | 3532 / 949 | 55 of 700 |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.21.48 | [<span class="v-ok">passed</span>, 33678 trials](../../records/timers-isr/400/stm32h723/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 5450 / 1532 | 8 of 332 |
| embedded-coro, hard timers (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 28514 trials](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-isr-2026-12-29/stm32h723.json) (within its documentation) | not applicable (from an interrupt only co_htimer_restart_isr, "仅限同源 ISR 回调中调用" (only in a callback of the same interrupt); start and stop are the main loop's) | 354 / 246 | 44 of 242 |
| embedded-coro, soft timers (C) | tools v1.21.51 | not applicable ("运行在主循环调度器上下文" (they run in the main loop's scheduler)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| equeue (C) | tools v1.21.47 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 309984 trials](../../records/timers-isr/400/stm32h723/adapter_equeue.json) (within its documentation) | – | 71 of 446 |
| lwIP timeouts, NO_SYS (C) | tools v1.21.48 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| Mbed CE ticker queue (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 90076 trials](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-isr-2026-12-29/stm32h723.json) (within its documentation) | [<span class="v-ok">passed</span>, 555456 trials](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-isr-2026-12-29/stm32h723.json) (within its documentation) | 2972 / 1401 | 20 of 487 |
| MultiTimer (C) | tools v1.21.48 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| rtic-time timer queue (Rust) | tools v1.21.47 | [<span class="v-ok">passed</span>, 40394 trials](../../records/timers-isr/400/stm32h723/adapter_rtic.json) (within its documentation) | not applicable (nothing about awaiting or dropping a delay in an interrupt) | 1396 / 448 | 73 of 1434 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | tools v1.21.48 | [<span class="v-ok">passed</span>, 33288 trials](../../records/timers-isr/400/stm32h723/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 197208 trials](../../records/timers-isr/400/stm32h723/adapter_threadx.json) (within its documentation) | 298 / 76 | 19 of 384 |
| timeout.c, timing wheel (C) | tools v1.21.47 | not applicable (the expired timeouts are taken by timeouts_get, which the caller runs (the main loop)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| wheel-machines (Rust) | tools v1.21.51 | not applicable ("The wheel has no clock and fires no callbacks": the main loop drains it, here one id at a time, which costs one more tick() per alarm than a larger buffer would) | not applicable (nothing about interrupts; every call takes the wheel by `&mut self`) | not applicable | not applicable |
| broken: interrupts on one store early (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 2428 of 52120 trials](../../records/timers-isr/400/stm32h723/adapter_broken_unmask.json) (our control) | not applicable (a control of S1's path only) | 3141 / 848 | 26 of 178 |
| reference sorted list, interrupts off (ours; not a library) | tools v1.2 | [<span class="v-ok">passed</span>, 52486 trials](../../records/timers-isr/400/stm32h723/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 309288 trials](../../records/timers-isr/400/stm32h723/adapter_ref_primask.json) (ours) | 3195 / 860 | 12 of 182 |
| reference sorted list, no lock (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 1378 of 40146 trials](../../records/timers-isr/400/stm32h723/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 1642 of 238128 trials](../../records/timers-isr/400/stm32h723/adapter_ref.json) (our control) | – | 72 of 173 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="nucleo-g0b1re" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>: the interrupt sweep</summary>

NUCLEO-G0B1RE (STM32G0B1RET6, Cortex-M0+) at 64 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

The longest wait of an interrupt and the instructions reached are over all trials of the series' run on this board, the trials of a scenario not shown for that library included.

| Configuration | Tools | Timer interrupt runs the expiry (S1) | Interrupt starts or stops an alarm (S2) | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| app_timer (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 61112 trials](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-isr-2026-12-29/stm32g0b1.json) (within its documentation) | [<span class="v-ok">passed</span>, 449520 trials](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-isr-2026-12-29/stm32g0b1.json) (within its documentation) | 3121 / 2472 | 82 of 839 |
| app_timer, continuous counter (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 56726 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-isr-2026-12-29/stm32g0b1.json) (within its documentation) | [<span class="v-ok">passed</span>, 396156 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-isr-2026-12-29/stm32g0b1.json) (within its documentation) | 3081 / 2443 | 82 of 798 |
| app_timer, free-running counter (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 61522 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-isr-2026-12-29/stm32g0b1.json) (within its documentation) | [<span class="v-ok">passed</span>, 456348 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-isr-2026-12-29/stm32g0b1.json) (within its documentation) | 3119 / 2476 | 82 of 873 |
| app_timer, reconfigured without stopping (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 59816 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-isr-2026-12-29/stm32g0b1.json) (within its documentation) | [<span class="v-ok">passed</span>, 427200 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-isr-2026-12-29/stm32g0b1.json) (within its documentation) | 3121 / 2472 | 82 of 817 |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.21.48 | [<span class="v-ok">passed</span>, 54522 trials](../../records/timers-isr/400/stm32g0b1/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 7464 / 5753 | 12 of 370 |
| embedded-coro, hard timers (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 33354 trials](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-isr-2026-12-29/stm32g0b1.json) (within its documentation) | not applicable (from an interrupt only co_htimer_restart_isr, "仅限同源 ISR 回调中调用" (only in a callback of the same interrupt); start and stop are the main loop's) | 1090 / 680 | 74 of 289 |
| embedded-coro, soft timers (C) | tools v1.21.51 | not applicable ("运行在主循环调度器上下文" (they run in the main loop's scheduler)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| equeue (C) | tools v1.21.47 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 251280 trials](../../records/timers-isr/400/stm32g0b1/adapter_equeue.json) (within its documentation) | – | 117 of 535 |
| lwIP timeouts, NO_SYS (C) | tools v1.21.48 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| Mbed CE ticker queue (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 105140 trials](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-isr-2026-12-29/stm32g0b1.json) (within its documentation) | [<span class="v-ok">passed</span>, 650316 trials](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-isr-2026-12-29/stm32g0b1.json) (within its documentation) | 5274 / 3563 | 29 of 721 |
| MultiTimer (C) | tools v1.21.48 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| rtic-time timer queue (Rust) | tools v1.21.47 | [<span class="v-ok">passed</span>, 36752 trials](../../records/timers-isr/400/stm32g0b1/adapter_rtic.json) (within its documentation) | not applicable (nothing about awaiting or dropping a delay in an interrupt) | 1350 / 945 | 104 of 1781 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | tools v1.21.48 | [<span class="v-ok">passed</span>, 26282 trials](../../records/timers-isr/400/stm32g0b1/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 156252 trials](../../records/timers-isr/400/stm32g0b1/adapter_threadx.json) (within its documentation) | 157 / 131 | 31 of 489 |
| timeout.c, timing wheel (C) | tools v1.21.47 | not applicable (the expired timeouts are taken by timeouts_get, which the caller runs (the main loop)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| wheel-machines (Rust) | tools v1.21.51 | not applicable ("The wheel has no clock and fires no callbacks": the main loop drains it, here one id at a time, which costs one more tick() per alarm than a larger buffer would) | not applicable (nothing about interrupts; every call takes the wheel by `&mut self`) | not applicable | not applicable |
| broken: interrupts on one store early (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 2508 of 45438 trials](../../records/timers-isr/400/stm32g0b1/adapter_broken_unmask.json) (our control) | not applicable (a control of S1's path only) | 2122 / 1495 | 42 of 222 |
| reference sorted list, interrupts off (ours; not a library) | tools v1.2 | [<span class="v-ok">passed</span>, 45404 trials](../../records/timers-isr/400/stm32g0b1/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 272940 trials](../../records/timers-isr/400/stm32g0b1/adapter_ref_primask.json) (ours) | 2129 / 1503 | 22 of 220 |
| reference sorted list, no lock (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 1032 of 42346 trials](../../records/timers-isr/400/stm32g0b1/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 1958 of 254652 trials](../../records/timers-isr/400/stm32g0b1/adapter_ref.json) (our control) | – | 116 of 209 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="sam-d20-xplained-pro" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>: the interrupt sweep</summary>

SAM D20 Xplained Pro (ATSAMD20J18A, Cortex-M0+) at 48 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

The longest wait of an interrupt and the instructions reached are over all trials of the series' run on this board, the trials of a scenario not shown for that library included.

| Configuration | Tools | Timer interrupt runs the expiry (S1) | Interrupt starts or stops an alarm (S2) | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| app_timer (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 55354 trials](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-isr-2026-12-29/samd20.json) (within its documentation) | [<span class="v-ok">passed</span>, 403620 trials](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-isr-2026-12-29/samd20.json) (within its documentation) | 2981 / 2069 | 82 of 839 |
| app_timer, continuous counter (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 51759 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-isr-2026-12-29/samd20.json) (within its documentation) | [<span class="v-ok">passed</span>, 358932 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-isr-2026-12-29/samd20.json) (within its documentation) | 2956 / 2042 | 82 of 798 |
| app_timer, free-running counter (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 55728 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-isr-2026-12-29/samd20.json) (within its documentation) | [<span class="v-ok">passed</span>, 409656 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-isr-2026-12-29/samd20.json) (within its documentation) | 2981 / 2070 | 82 of 873 |
| app_timer, reconfigured without stopping (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 54368 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-isr-2026-12-29/samd20.json) (within its documentation) | [<span class="v-ok">passed</span>, 385128 trials](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-isr-2026-12-29/samd20.json) (within its documentation) | 2981 / 2069 | 82 of 817 |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.21.48 | [<span class="v-ok">passed</span>, 51453 trials](../../records/timers-isr/400/samd20/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 7161 / 5384 | 12 of 370 |
| embedded-coro, hard timers (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 30636 trials](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-isr-2026-12-29/samd20.json) (within its documentation) | not applicable (from an interrupt only co_htimer_restart_isr, "仅限同源 ISR 回调中调用" (only in a callback of the same interrupt); start and stop are the main loop's) | 984 / 679 | 74 of 289 |
| embedded-coro, soft timers (C) | tools v1.21.51 | not applicable ("运行在主循环调度器上下文" (they run in the main loop's scheduler)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| equeue (C) | tools v1.21.47 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 233748 trials](../../records/timers-isr/401/samd20/adapter_equeue.json) (within its documentation) | – | 117 of 535 |
| lwIP timeouts, NO_SYS (C) | tools v1.21.48 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| Mbed CE ticker queue (C) | tools v1.21.51 | [<span class="v-ok">passed</span>, 96574 trials](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-isr-2026-12-29/samd20.json) (within its documentation) | [<span class="v-ok">passed</span>, 595992 trials](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-isr-2026-12-29/samd20.json) (within its documentation) | 4852 / 3780 | 29 of 721 |
| MultiTimer (C) | tools v1.21.48 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| rtic-time timer queue (Rust) | tools v1.21.47 | [<span class="v-ok">passed</span>, 34786 trials](../../records/timers-isr/400/samd20/adapter_rtic.json) (within its documentation) | not applicable (nothing about awaiting or dropping a delay in an interrupt) | 1343 / 949 | 104 of 1781 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | tools v1.21.48 | [<span class="v-ok">passed</span>, 23694 trials](../../records/timers-isr/400/samd20/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 140880 trials](../../records/timers-isr/400/samd20/adapter_threadx.json) (within its documentation) | 135 / 119 | 31 of 489 |
| timeout.c, timing wheel (C) | tools v1.21.47 | not applicable (the expired timeouts are taken by timeouts_get, which the caller runs (the main loop)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| wheel-machines (Rust) | tools v1.21.51 | not applicable ("The wheel has no clock and fires no callbacks": the main loop drains it, here one id at a time, which costs one more tick() per alarm than a larger buffer would) | not applicable (nothing about interrupts; every call takes the wheel by `&mut self`) | not applicable | not applicable |
| broken: interrupts on one store early (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 2310 of 42796 trials](../../records/timers-isr/400/samd20/adapter_broken_unmask.json) (our control) | not applicable (a control of S1's path only) | 2005 / 1494 | 42 of 222 |
| reference sorted list, interrupts off (ours; not a library) | tools v1.2 | [<span class="v-ok">passed</span>, 42668 trials](../../records/timers-isr/400/samd20/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 256560 trials](../../records/timers-isr/400/samd20/adapter_ref_primask.json) (ours) | 2015 / 1503 | 22 of 220 |
| reference sorted list, no lock (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 1014 of 39906 trials](../../records/timers-isr/400/samd20/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 2058 of 239976 trials](../../records/timers-isr/400/samd20/adapter_ref.json) (our control) | – | 116 of 209 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="what-each-library-documents" markdown="1">
<summary><strong>What each library documents</strong>: the point, the source, the class</summary>

Each point of the contract is judged where the library documents it, and otherwise observed and reported, never failed ([method](method-timers.md#the-contract)). The source of each row is at the pinned version; the library's own words are in quotation marks, ours are not.

| Configuration | Point | What it documents | Source | Class |
|---|---|---|---|---|
| app_timer (C) | C2 | nothing stated: never early is judged. The longest period is 31/32 of the running count's range (32 bits by default) | app_timer_api.h:363-364 at 63f5dce | judged |
| app_timer (C) | C2a | no bound on lateness; by default "the time between app_timer reading the counter and the counter restarting can't be measured, and is lost", and "it makes all running timers later by that much each time (it adds up, for as long as any timers are running ...)"; "Any time between the target count being reached and app_timer_target_count_reached running (e.g. interrupt latency) is not counted, and is lost"; a handler that runs longer than max_count "may cause future timer instances to expire at unexpected times"; a repeating timer: "If a timer is more than a whole period late, the handler runs once, and the missed expiries are skipped" | README.md:47-52, 140-143, app_timer_api.h:168-172, 338-341 at 63f5dce | observed |
| app_timer (C) | C3 | nothing stated | app_timer_api.h, README.md at 63f5dce (no statement) | observed |
| app_timer (C) | stop's answer | app_timer_stop: "@return #APP_TIMER_OK if successful"; not whether it was pending. app_timer_is_active tells that; it is true inside a repeating timer's own handler | app_timer_api.h:373-378, 390-391; app_timer.c:857-860 at 63f5dce | not applicable (the adapter gives no answer) |
| app_timer (C) | S1 | app_timer_target_count_reached: "call this function inside the interrupt handler for expiration of the timer/counter" | app_timer_api.h:313-317 at 63f5dce | within its documentation |
| app_timer (C) | S2 | 'app_timer_start'/'app_timer_stop' "in higher-priority interrupt contexts", protected by set_interrupts_enabled; without a counter option such an interrupt must not come between the timer interrupt's entry and app_timer_target_count_reached (no case of S2) | app_timer_api.h:271-274, 319-323 at 63f5dce | within its documentation |
| app_timer, continuous counter (C) | C2 | nothing stated: never early is judged. The longest period is 31/32 of the running count's range (32 bits by default) | app_timer_api.h:363-364 at 63f5dce | judged |
| app_timer, continuous counter (C) | C2a | no bound on lateness; with APP_TIMER_CONTINUOUS_COUNTER, "app_timer will keep track of time without losing any counts, so timers don't get later over time"; a handler that runs longer than max_count "may cause future timer instances to expire at unexpected times"; a repeating timer: "If a timer is more than a whole period late, the handler runs once, and the missed expiries are skipped" | README.md:166-167, app_timer_api.h:168-172, 338-341 at 63f5dce | observed |
| app_timer, continuous counter (C) | C3 | nothing stated | app_timer_api.h, README.md at 63f5dce (no statement) | observed |
| app_timer, continuous counter (C) | stop's answer | app_timer_stop: "@return #APP_TIMER_OK if successful"; not whether it was pending. app_timer_is_active tells that; it is true inside a repeating timer's own handler | app_timer_api.h:373-378, 390-391; app_timer.c:857-860 at 63f5dce | not applicable (the adapter gives no answer) |
| app_timer, continuous counter (C) | S1 | app_timer_target_count_reached: "call this function inside the interrupt handler for expiration of the timer/counter" | app_timer_api.h:313-317 at 63f5dce | within its documentation |
| app_timer, continuous counter (C) | S2 | 'app_timer_start'/'app_timer_stop' "in higher-priority interrupt contexts", protected by set_interrupts_enabled | app_timer_api.h:271-274 at 63f5dce | within its documentation |
| app_timer, free-running counter (C) | C2 | nothing stated: never early is judged. The longest period is 31/32 of the running count's range (32 bits by default) | app_timer_api.h:363-364 at 63f5dce | judged |
| app_timer, free-running counter (C) | C2a | no bound on lateness; with APP_TIMER_FREERUNNING_COUNTER, app_timer "will instead read the counter when a timer expires, so that the time until app_timer_target_count_reached runs is also counted", and "the time between reading the counter and it restarting is still lost"; a handler that runs longer than max_count "may cause future timer instances to expire at unexpected times"; a repeating timer: "If a timer is more than a whole period late, the handler runs once, and the missed expiries are skipped" | README.md:145-147, 149-151, app_timer_api.h:168-172, 338-341 at 63f5dce | observed |
| app_timer, free-running counter (C) | C3 | nothing stated | app_timer_api.h, README.md at 63f5dce (no statement) | observed |
| app_timer, free-running counter (C) | stop's answer | app_timer_stop: "@return #APP_TIMER_OK if successful"; not whether it was pending. app_timer_is_active tells that; it is true inside a repeating timer's own handler | app_timer_api.h:373-378, 390-391; app_timer.c:857-860 at 63f5dce | not applicable (the adapter gives no answer) |
| app_timer, free-running counter (C) | S1 | app_timer_target_count_reached: "call this function inside the interrupt handler for expiration of the timer/counter" | app_timer_api.h:313-317 at 63f5dce | within its documentation |
| app_timer, free-running counter (C) | S2 | 'app_timer_start'/'app_timer_stop' "in higher-priority interrupt contexts", protected by set_interrupts_enabled | app_timer_api.h:271-274 at 63f5dce | within its documentation |
| app_timer, reconfigured without stopping (C) | C2 | nothing stated: never early is judged. The longest period is 31/32 of the running count's range (32 bits by default) | app_timer_api.h:363-364 at 63f5dce | judged |
| app_timer, reconfigured without stopping (C) | C2a | no bound on lateness; with APP_TIMER_RECONFIG_WITHOUT_STOPPING, the counter "will not be stopped to set a new timer period"; "by default, the hardware model is allowed to reset the counter when a new period is set, so the time between app_timer reading the counter and the counter restarting can't be measured, and is lost"; a handler that runs longer than max_count "may cause future timer instances to expire at unexpected times"; a repeating timer: "If a timer is more than a whole period late, the handler runs once, and the missed expiries are skipped" | README.md:47-49, 219, app_timer_api.h:168-172, 338-341 at 63f5dce | observed |
| app_timer, reconfigured without stopping (C) | C3 | nothing stated | app_timer_api.h, README.md at 63f5dce (no statement) | observed |
| app_timer, reconfigured without stopping (C) | stop's answer | app_timer_stop: "@return #APP_TIMER_OK if successful"; not whether it was pending. app_timer_is_active tells that; it is true inside a repeating timer's own handler | app_timer_api.h:373-378, 390-391; app_timer.c:857-860 at 63f5dce | not applicable (the adapter gives no answer) |
| app_timer, reconfigured without stopping (C) | S1 | app_timer_target_count_reached: "call this function inside the interrupt handler for expiration of the timer/counter" | app_timer_api.h:313-317 at 63f5dce | within its documentation |
| app_timer, reconfigured without stopping (C) | S2 | 'app_timer_start'/'app_timer_stop' "in higher-priority interrupt contexts", protected by set_interrupts_enabled; without a counter option such an interrupt must not come between the timer interrupt's entry and app_timer_target_count_reached (no case of S2) | app_timer_api.h:271-274, 319-323 at 63f5dce | within its documentation |
| embassy-time-queue-utils, generic queue (Rust) | C2 | next_expiration wakes the timers whose time is at or before now (timer.at <= now) | embassy-time-queue-utils/src/queue_generic.rs:90 at 58979ca | judged |
| embassy-time-queue-utils, generic queue (Rust) | C2a | next_expiration "Dequeues expired timers and returns the next alarm time"; no bound on how late | embassy-time-queue-utils/src/queue_generic.rs:83 at 58979ca | observed |
| embassy-time-queue-utils, generic queue (Rust) | C3 | nothing stated (expired timers are woken in the order of the queue's vector, with swap_remove) | embassy-time-queue-utils/src/queue_generic.rs at 58979ca (no statement) | observed |
| embassy-time-queue-utils, generic queue (Rust) | stop's answer | no stop: the queue has no way to remove a waker; C4 does not apply | embassy-time-queue-utils/src/queue_generic.rs at 58979ca | not applicable (no stop) |
| embassy-time-queue-utils, generic queue (Rust) | S1 | the driver's queue "protected by an appropriate mutex (e.g. critical_section::Mutex)"; schedule_wake and the alarm in it | embassy-time-driver/src/lib.rs:42-85 at 58979ca | within its documentation |
| embassy-time-queue-utils, generic queue (Rust) | S2 | nothing about calling schedule_wake from an interrupt | embassy-time-driver/src/lib.rs at 58979ca (no statement) | outside its documentation |
| embedded-coro, hard timers (C) | C2 | nothing stated: never early is judged | inc/co_htimer.h at d2d7b3b (no statement) | judged |
| embedded-coro, hard timers (C) | C2a | the interrupt "递增内部 tick 并遍历触发所有到期硬定时器回调" (counts the tick and calls every due timer); no bound on how late. A timer once started stays in the list until co_htimer_remove: the walk grows with every timer ever started | inc/co_htimer.h:80; src/co_htimer.c:78, 150-170, 210-234 at d2d7b3b | observed |
| embedded-coro, hard timers (C) | C3 | nothing stated | inc/co_htimer.h, README.md at d2d7b3b (no statement) | observed |
| embedded-coro, hard timers (C) | stop's answer | co_htimer_stop: CO_OK or an error of its arguments; not whether the timer was running | inc/co_htimer.h:113-116 at d2d7b3b | not applicable (the adapter gives no answer) |
| embedded-coro, hard timers (C) | S1 | "主循环对硬定时器的增删启停操作通过注入的嵌套临界区锁保护，与硬件中断零竞态" (the main loop's calls are under the injected lock) | inc/co_htimer.h:9 at d2d7b3b | within its documentation |
| embedded-coro, hard timers (C) | S2 | from an interrupt only co_htimer_restart_isr, "仅限同源 ISR 回调中调用" (only in a callback of the same interrupt); start and stop are the main loop's | inc/co_htimer.h:9, 109 at d2d7b3b | outside its documentation |
| embedded-coro, soft timers (C) | C2 | ">0 表示 offset_ms 后首次触发" (above 0: the first expiry after offset_ms) | inc/co_timer.h:77 at d2d7b3b | judged |
| embedded-coro, soft timers (C) | C2a | "0 表示立即在下一轮调度触发" (0: in the next round); no bound on how late. A timer once started stays in the list until co_timer_remove: the walk grows with every timer ever started | inc/co_timer.h:77; src/co_timer.c:39-52, 77-95 at d2d7b3b | observed |
| embedded-coro, soft timers (C) | C3 | by priority ("0 最高"), all equal here, and not by due time | inc/co_timer.h:7, 49 at d2d7b3b | observed |
| embedded-coro, soft timers (C) | stop's answer | co_timer_stop: CO_OK or an error of its arguments; not whether the timer was running | inc/co_timer.h:86-89 at d2d7b3b | not applicable (the adapter gives no answer) |
| embedded-coro, soft timers (C) | S1 | "运行在主循环调度器上下文" (they run in the main loop's scheduler) | inc/co_timer.h:6 at d2d7b3b | not applicable |
| embedded-coro, soft timers (C) | S2 | nothing about interrupts | inc/co_timer.h at d2d7b3b (no statement) | outside its documentation |
| equeue (C) | C2 | nothing stated: never early is judged | equeue.h at 3a8a8b1 (no statement) | judged |
| equeue (C) | C2a | equeue_call_in: "Post an event after a specified time in milliseconds"; no bound on how late | equeue.h:115 at 3a8a8b1 | observed |
| equeue (C) | C3 | nothing stated | equeue.h, README.md at 3a8a8b1 (no statement) | observed |
| equeue (C) | stop's answer | equeue_cancel returns nothing: "Attempts to cancel an event referenced by the unique id returned from equeue_call or equeue_post" | equeue.h:173-174, 182 at 3a8a8b1 | not applicable (the adapter gives no answer) |
| equeue (C) | S1 | "The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop) | equeue.h:111-112 at 3a8a8b1 | not applicable |
| equeue (C) | S2 | "All equeue_call functions are irq safe"; "The equeue_cancel function is irq safe"; the port's mutex "simply disabling interrupts is acceptable" | equeue.h:118, 177; equeue_platform.h:68-70 at 3a8a8b1 | within its documentation |
| lwIP timeouts, NO_SYS (C) | C2 | “callback function to call when msecs have elapsed” | src/core/timeouts.c:282 at 77dcd25 | judged |
| lwIP timeouts, NO_SYS (C) | C2a | sys_check_timeouts "Uses sys_now() to call timeout handler functions when timeouts expire"; no bound on how late | src/core/timeouts.c:345-349 at 77dcd25 | observed |
| lwIP timeouts, NO_SYS (C) | C3 | nothing stated | src/core/timeouts.c, src/include/lwip/timeouts.h at 77dcd25 (no statement) | observed |
| lwIP timeouts, NO_SYS (C) | stop's answer | sys_untimeout returns nothing | src/core/timeouts.c:317 at 77dcd25 | not applicable (no answer) |
| lwIP timeouts, NO_SYS (C) | S1 | NO_SYS: sys_check_timeouts "Must be called periodically from your main loop" | src/core/timeouts.c:349 at 77dcd25 | not applicable |
| lwIP timeouts, NO_SYS (C) | S2 | the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts | src/core/timeouts.c:295,321 at 77dcd25 | outside its documentation |
| Mbed CE ticker queue (C) | C2 | nothing stated: never early is judged | hal/include/hal/ticker_api.h at 016ad04 (no statement) | judged |
| Mbed CE ticker queue (C) | C2a | ticker_insert_event_us: "The event will be executed in timestamp - ticker_read_us() us"; no bound on how late | hal/include/hal/ticker_api.h:200 at 016ad04 | observed |
| Mbed CE ticker queue (C) | C3 | nothing stated | hal/include/hal/ticker_api.h at 016ad04 (no statement) | observed |
| Mbed CE ticker queue (C) | stop's answer | ticker_remove_event returns nothing: "Remove an event from the queue" | hal/include/hal/ticker_api.h:171-176 at 016ad04 | not applicable (the adapter gives no answer) |
| Mbed CE ticker queue (C) | S1 | "IRQ handler that goes through the events to trigger overdue events"; Timeout: "Synchronization level: Interrupt safe" | hal/include/hal/ticker_api.h:165; drivers/include/drivers/Timeout.h:34 at 016ad04 | within its documentation |
| Mbed CE ticker queue (C) | S2 | Timeout and TimerEvent, whose calls these are: "Synchronization level: Interrupt safe" | drivers/include/drivers/Timeout.h:34; drivers/include/drivers/TimerEvent.h:35 at 016ad04 | within its documentation |
| MultiTimer (C) | C2 | nothing stated: never early is judged | MultiTimer.h at 78a829f (no statement) | judged |
| MultiTimer (C) | C2a | multiTimerYield: "Check the timer expried and call callback"; no bound on how late | MultiTimer.h:73 at 78a829f | observed |
| MultiTimer (C) | C3 | nothing stated | MultiTimer.h, README.md at 78a829f (no statement) | observed |
| MultiTimer (C) | stop's answer | multiTimerStop: "0: success, -1: fail"; not whether it was pending | MultiTimer.h:65-69 at 78a829f | not applicable (the adapter gives no answer) |
| MultiTimer (C) | S1 | the callback runs in multiTimerYield, in the main loop | README.md:48 at 78a829f | not applicable |
| MultiTimer (C) | S2 | nothing about interrupts | MultiTimer.h, README.md at 78a829f (no statement) | outside its documentation |
| rtic-time timer queue (Rust) | C2 | delay: "Delay for at least some duration of time" (one tick added) | rtic-time/src/timer_queue.rs:176-186 at fdb6fdb | judged |
| rtic-time timer queue (Rust) | C2a | no bound on how late stated (delay waits "one period longer", by its comment) | rtic-time/src/timer_queue.rs:176-186 at fdb6fdb | observed |
| rtic-time timer queue (Rust) | C3 | nothing stated about the order of the wakes ("The internal priority queue") | rtic-time/src/timer_queue.rs:48-50 at fdb6fdb | observed |
| rtic-time timer queue (Rust) | stop's answer | a stop is the drop of the future: no answer ("The links are deallocated on `drop`") | rtic-time/src/timer_queue.rs:55-57 at fdb6fdb | not applicable (no answer) |
| rtic-time timer queue (Rust) | S1 | on_monotonic_interrupt: "Call this in the interrupt handler of the hardware timer"; the queue "uses global critical sections" | rtic-time/src/timer_queue.rs:48-50,95-100 at fdb6fdb | within its documentation |
| rtic-time timer queue (Rust) | S2 | nothing about awaiting or dropping a delay in an interrupt | rtic-time/src/timer_queue.rs at fdb6fdb (no statement) | outside its documentation |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | C2 | “could be up to one tick early” | https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter3.md (Application Timers, Timer Accuracy) | judged (one tick early allowed) |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | C2a | no bound on how late stated | https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter3.md, https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (no statement) | observed |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | C3 | "The expiration routines of timers that expire at the same time are executed in the order they were activated"; across expiration times nothing stated | https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_timer_activate) | judged for the same time; observed across times |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | stop's answer | tx_timer_deactivate: "If the timer is already deactivated, this service has no effect"; TX_SUCCESS either way | https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_timer_deactivate) | not applicable (no answer) |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | S1 | TX_TIMER_PROCESS_IN_ISR: expired timers processed in the timer interrupt; activate and deactivate "Allowed From: Initialization, threads, timers, and ISRs" | common/inc/tx_timer.h at b2868c3; https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_timer_activate, tx_timer_deactivate) | within its documentation |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | S2 | activate and deactivate allowed from ISRs; tx_timer_change "Threads, timers, and ISRs" | https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_timer_activate, tx_timer_deactivate, tx_timer_change) | within its documentation |
| timeout.c, timing wheel (C) | C2 | nothing stated: never early is judged | timeout.h at 671d204 (no statement) | judged |
| timeout.c, timing wheel (C) | C2a | timeouts_get: "return any expired timeout (caller should loop until NULL-return)"; no bound on how late | timeout.h:189-190 at 671d204 | observed |
| timeout.c, timing wheel (C) | C3 | nothing stated | timeout.h, timeout.c at 671d204 (no statement) | observed |
| timeout.c, timing wheel (C) | stop's answer | timeouts_del returns nothing: "remove timeout from any timing wheel or expired queue (okay if on neither)" | timeout.h:186-187 at 671d204 | not applicable (the adapter gives no answer) |
| timeout.c, timing wheel (C) | S1 | the expired timeouts are taken by timeouts_get, which the caller runs (the main loop) | timeout.h:174-175, 189-190 at 671d204 | not applicable |
| timeout.c, timing wheel (C) | S2 | nothing about interrupts | timeout.h, timeout.c at 671d204 (no statement) | outside its documentation |
| wheel-machines (Rust) | C2 | "hand back the ids that are due" | ext/wheel_machines_native/core/README.md:5-6 at 4ead3f3 | judged |
| wheel-machines (Rust) | C2a | a drain that is caught up: "Every id due at the wheel's tick has been emitted" | ext/wheel_machines_native/core/src/values.rs:28-30 at 4ead3f3 | judged |
| wheel-machines (Rust) | C3 | "`drain` writes due ids into a caller buffer in deadline order, equal deadlines in registration order" | ext/wheel_machines_native/core/README.md:18-20 at 4ead3f3 | judged |
| wheel-machines (Rust) | stop's answer | cancel: "Remove a registration that has not been emitted, returning its id", or Stale: "already cancelled, already drained, or never issued" | ext/wheel_machines_native/core/src/lib.rs:316-322 at 4ead3f3 | judged |
| wheel-machines (Rust) | S1 | "The wheel has no clock and fires no callbacks": the main loop drains it, here one id at a time, which costs one more tick() per alarm than a larger buffer would | ext/wheel_machines_native/core/README.md:17 at 4ead3f3 | not applicable |
| wheel-machines (Rust) | S2 | nothing about interrupts; every call takes the wheel by `&mut self` | ext/wheel_machines_native/core/src/lib.rs at 4ead3f3 (no statement) | outside its documentation |

</details>

<!-- /table:timers -->

**Flash and RAM.** The bytes a configuration adds to the board's own images, at `-O2`, against a
null image built the same way whose timer calls do nothing:
- *flash:* the library's code and constants, and our adapter, port and shim for it; for the Rust rows also what
  they pull in from `core` and `compiler_builtins`;
- *RAM, static:* its `.data` and `.bss`, less the alarm objects;
- *RAM per alarm:* the library's alarm objects divided by their number, with any storage per alarm it keeps
  elsewhere (a heap slot, for example); our adapter's own storage per alarm is named apart;
- *kernel stubs, counted apart:* kernel functions and variables a library names and the test stands in for; they
  are not in "flash", since a real system has the kernel. "Named, not linked": the library names stubs that the
  linker left out of the image; "–": it names none.

Every counted section is listed in the board's record, by object, section and bytes
([method](method-timers.md#one-context)).

<!-- table:timers-sizes -->

<details id="nrf5340-dk-bytes" markdown="1">
<summary><strong>nRF5340 DK</strong>: flash and RAM</summary>

nRF5340 DK, built for `cortex-m33` at `-O2`; RAM per alarm from 128 alarm objects.

| Configuration | Tools | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-sizes-2026-12-29/nrf5340.json) | tools v1.21.51 | 1868 | 72 | 28 | – |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-sizes-2026-12-29/nrf5340.json) | tools v1.21.51 | 1788 | 66 | 28 | – |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-sizes-2026-12-29/nrf5340.json) | tools v1.21.51 | 1972 | 73 | 28 | – |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-sizes-2026-12-29/nrf5340.json) | tools v1.21.51 | 1824 | 72 | 28 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/nrf5340.json) | tools v1.21.48 | 953 | 8 | 16 | – |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-sizes-2026-12-29/nrf5340.json) | tools v1.21.51 | 584 | 20 | 28 | – |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-sizes-2026-12-29/nrf5340.json) | tools v1.21.51 | 940 | 28 | 40 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/nrf5340.json) | tools v1.21.47 | 1152 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/nrf5340.json) | tools v1.21.48 | 512 | 25 | 16 | – |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-sizes-2026-12-29/nrf5340.json) | tools v1.21.51 | 2284 | 73 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/nrf5340.json) | tools v1.21.48 | 376 | 8 | 24 | – |
| [rtic-time timer queue (Rust)](../../libs/rtic-time/timers/rtic-time/configs/rtic/records/timers-sizes/nrf5340.json) | tools v1.21.47 | 4497 | 8 | 32 | – |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../libs/threadx/timers/threadx-timers/configs/threadx/records/timers-sizes/nrf5340.json) | tools v1.21.48 | 1056 | 172 | 44 | named, not linked |
| [timeout.c, timing wheel (C)](../../libs/timeout/timers/timeout/configs/timeout/records/timers-sizes/nrf5340.json) | tools v1.21.47 | 2604 | 2104 | 56 | – |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-sizes-2026-12-30/nrf5340.json) | tools v1.21.51 | 13842 | 16 | 63 + 24 (our adapter) | – |
| [reference sorted list, interrupts off (ours; not a library)](../../kinds/timers/ours/configs/ref-primask/records/timers-sizes/nrf5340.json) | tools v1.2 | 484 | 4 | 12 | – |
| [reference sorted list, no lock (ours; the baseline in every image)](../../kinds/timers/ours/configs/ref/records/timers-sizes/nrf5340.json) | tools v1.2 | 456 | 4 | 12 | – |

wheel-machines (Rust): 8,080 bytes of the flash are the empty wheel for 128 alarms, which our adapter copies into RAM at the start.

</details>

<details id="raspberry-pi-pico-2-h-bytes" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: flash and RAM</summary>

Raspberry Pi Pico 2 H, built for `cortex-m33` at `-O2`; RAM per alarm from 128 alarm objects.

| Configuration | Tools | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-sizes-2026-12-30/rp2350.json) | tools v1.21.51 | 1868 | 72 | 28 | – |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-sizes-2026-12-30/rp2350.json) | tools v1.21.51 | 1788 | 66 | 28 | – |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-sizes-2026-12-30/rp2350.json) | tools v1.21.51 | 1972 | 73 | 28 | – |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-sizes-2026-12-30/rp2350.json) | tools v1.21.51 | 1824 | 72 | 28 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/rp2350.json) | tools v1.21.48 | 953 | 8 | 16 | – |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-sizes-2026-12-30/rp2350.json) | tools v1.21.51 | 584 | 20 | 28 | – |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-sizes-2026-12-30/rp2350.json) | tools v1.21.51 | 940 | 28 | 40 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/rp2350.json) | tools v1.21.47 | 1152 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/rp2350.json) | tools v1.21.48 | 512 | 25 | 16 | – |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-sizes-2026-12-30/rp2350.json) | tools v1.21.51 | 2284 | 73 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/rp2350.json) | tools v1.21.48 | 376 | 8 | 24 | – |
| [rtic-time timer queue (Rust)](../../libs/rtic-time/timers/rtic-time/configs/rtic/records/timers-sizes/rp2350.json) | tools v1.21.47 | 4497 | 8 | 32 | – |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../libs/threadx/timers/threadx-timers/configs/threadx/records/timers-sizes/rp2350.json) | tools v1.21.48 | 1056 | 172 | 44 | named, not linked |
| [timeout.c, timing wheel (C)](../../libs/timeout/timers/timeout/configs/timeout/records/timers-sizes/rp2350.json) | tools v1.21.47 | 2604 | 2104 | 56 | – |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-sizes-2026-12-30/rp2350.json) | tools v1.21.51 | 13842 | 16 | 63 + 24 (our adapter) | – |
| [reference sorted list, interrupts off (ours; not a library)](../../kinds/timers/ours/configs/ref-primask/records/timers-sizes/rp2350.json) | tools v1.2 | 484 | 4 | 12 | – |
| [reference sorted list, no lock (ours; the baseline in every image)](../../kinds/timers/ours/configs/ref/records/timers-sizes/rp2350.json) | tools v1.2 | 456 | 4 | 12 | – |

wheel-machines (Rust): 8,080 bytes of the flash are the empty wheel for 128 alarms, which our adapter copies into RAM at the start.

</details>

<details id="nucleo-g474re-bytes" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: flash and RAM</summary>

NUCLEO-G474RE, built for `cortex-m4` at `-O2`; RAM per alarm from 128 alarm objects.

| Configuration | Tools | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-sizes-2026-12-29/stm32g474.json) | tools v1.21.51 | 1868 | 72 | 28 | – |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-sizes-2026-12-29/stm32g474.json) | tools v1.21.51 | 1768 | 66 | 28 | – |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-sizes-2026-12-29/stm32g474.json) | tools v1.21.51 | 1960 | 73 | 28 | – |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-sizes-2026-12-29/stm32g474.json) | tools v1.21.51 | 1824 | 72 | 28 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/stm32g474.json) | tools v1.21.48 | 953 | 8 | 16 | – |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-sizes-2026-12-29/stm32g474.json) | tools v1.21.51 | 544 | 20 | 28 | – |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-sizes-2026-12-29/stm32g474.json) | tools v1.21.51 | 908 | 28 | 40 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/stm32g474.json) | tools v1.21.47 | 1152 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/stm32g474.json) | tools v1.21.48 | 516 | 25 | 16 | – |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-sizes-2026-12-29/stm32g474.json) | tools v1.21.51 | 2192 | 73 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/stm32g474.json) | tools v1.21.48 | 368 | 8 | 24 | – |
| [rtic-time timer queue (Rust)](../../libs/rtic-time/timers/rtic-time/configs/rtic/records/timers-sizes/stm32g474.json) | tools v1.21.47 | 4475 | 8 | 32 | – |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../libs/threadx/timers/threadx-timers/configs/threadx/records/timers-sizes/stm32g474.json) | tools v1.21.48 | 1056 | 172 | 44 | named, not linked |
| [timeout.c, timing wheel (C)](../../libs/timeout/timers/timeout/configs/timeout/records/timers-sizes/stm32g474.json) | tools v1.21.47 | 2516 | 2104 | 56 | – |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-sizes-2026-12-30/stm32g474.json) | tools v1.21.51 | 13814 | 16 | 63 + 24 (our adapter) | – |
| [reference sorted list, interrupts off (ours; not a library)](../../kinds/timers/ours/configs/ref-primask/records/timers-sizes/stm32g474.json) | tools v1.2 | 484 | 4 | 12 | – |
| [reference sorted list, no lock (ours; the baseline in every image)](../../kinds/timers/ours/configs/ref/records/timers-sizes/stm32g474.json) | tools v1.2 | 456 | 4 | 12 | – |

wheel-machines (Rust): 8,080 bytes of the flash are the empty wheel for 128 alarms, which our adapter copies into RAM at the start.

</details>

<details id="nucleo-h723zg-bytes" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>: flash and RAM</summary>

NUCLEO-H723ZG, built for `cortex-m7` at `-O2`; RAM per alarm from 128 alarm objects.

| Configuration | Tools | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-sizes-2026-12-29/stm32h723.json) | tools v1.21.51 | 1868 | 72 | 28 | – |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-sizes-2026-12-29/stm32h723.json) | tools v1.21.51 | 1772 | 66 | 28 | – |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-sizes-2026-12-29/stm32h723.json) | tools v1.21.51 | 1956 | 73 | 28 | – |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-sizes-2026-12-29/stm32h723.json) | tools v1.21.51 | 1824 | 72 | 28 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/stm32h723.json) | tools v1.21.48 | 987 | 8 | 16 | – |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-sizes-2026-12-29/stm32h723.json) | tools v1.21.51 | 600 | 20 | 28 | – |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-sizes-2026-12-29/stm32h723.json) | tools v1.21.51 | 952 | 28 | 40 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/stm32h723.json) | tools v1.21.47 | 1164 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/stm32h723.json) | tools v1.21.48 | 512 | 25 | 16 | – |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-sizes-2026-12-29/stm32h723.json) | tools v1.21.51 | 2208 | 73 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/stm32h723.json) | tools v1.21.48 | 376 | 8 | 24 | – |
| [rtic-time timer queue (Rust)](../../libs/rtic-time/timers/rtic-time/configs/rtic/records/timers-sizes/stm32h723.json) | tools v1.21.47 | 4511 | 8 | 32 | – |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../libs/threadx/timers/threadx-timers/configs/threadx/records/timers-sizes/stm32h723.json) | tools v1.21.48 | 1060 | 172 | 44 | named, not linked |
| [timeout.c, timing wheel (C)](../../libs/timeout/timers/timeout/configs/timeout/records/timers-sizes/stm32h723.json) | tools v1.21.47 | 2544 | 2104 | 56 | – |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-sizes-2026-12-30/stm32h723.json) | tools v1.21.51 | 13914 | 16 | 63 + 24 (our adapter) | – |
| [reference sorted list, interrupts off (ours; not a library)](../../kinds/timers/ours/configs/ref-primask/records/timers-sizes/stm32h723.json) | tools v1.2 | 488 | 4 | 12 | – |
| [reference sorted list, no lock (ours; the baseline in every image)](../../kinds/timers/ours/configs/ref/records/timers-sizes/stm32h723.json) | tools v1.2 | 464 | 4 | 12 | – |

wheel-machines (Rust): 8,080 bytes of the flash are the empty wheel for 128 alarms, which our adapter copies into RAM at the start.

</details>

<details id="nucleo-g0b1re-bytes" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>: flash and RAM</summary>

NUCLEO-G0B1RE, built for `cortex-m0plus` at `-O2`; RAM per alarm from 128 alarm objects.

| Configuration | Tools | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-sizes-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1972 | 72 | 28 | – |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-sizes-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1876 | 66 | 28 | – |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-sizes-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 2060 | 73 | 28 | – |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-sizes-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1928 | 72 | 28 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/stm32g0b1.json) | tools v1.21.48 | 1319 | 8 | 16 | – |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-sizes-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 648 | 20 | 28 | – |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-sizes-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1044 | 28 | 40 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/stm32g0b1.json) | tools v1.21.47 | 1184 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/stm32g0b1.json) | tools v1.21.48 | 568 | 25 | 16 | – |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-sizes-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 2312 | 73 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/stm32g0b1.json) | tools v1.21.48 | 392 | 8 | 24 | – |
| [rtic-time timer queue (Rust)](../../libs/rtic-time/timers/rtic-time/configs/rtic/records/timers-sizes/stm32g0b1.json) | tools v1.21.47 | 4545 | 8 | 32 | – |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../libs/threadx/timers/threadx-timers/configs/threadx/records/timers-sizes/stm32g0b1.json) | tools v1.21.48 | 1188 | 172 | 44 | named, not linked |
| [timeout.c, timing wheel (C)](../../libs/timeout/timers/timeout/configs/timeout/records/timers-sizes/stm32g0b1.json) | tools v1.21.47 | 3056 | 2104 | 56 | – |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-sizes-2026-12-30/stm32g0b1.json) | tools v1.21.51 | 14212 | 16 | 63 + 24 (our adapter) | – |
| [reference sorted list, interrupts off (ours; not a library)](../../kinds/timers/ours/configs/ref-primask/records/timers-sizes/stm32g0b1.json) | tools v1.2 | 504 | 4 | 12 | – |
| [reference sorted list, no lock (ours; the baseline in every image)](../../kinds/timers/ours/configs/ref/records/timers-sizes/stm32g0b1.json) | tools v1.2 | 472 | 4 | 12 | – |

wheel-machines (Rust): 8,080 bytes of the flash are the empty wheel for 128 alarms, which our adapter copies into RAM at the start.

</details>

<details id="sam-d20-xplained-pro-bytes" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>: flash and RAM</summary>

SAM D20 Xplained Pro, built for `cortex-m0plus` at `-O2`; RAM per alarm from 128 alarm objects.

| Configuration | Tools | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-sizes-2026-12-29/samd20.json) | tools v1.21.51 | 1972 | 72 | 28 | – |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-sizes-2026-12-29/samd20.json) | tools v1.21.51 | 1876 | 66 | 28 | – |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-sizes-2026-12-29/samd20.json) | tools v1.21.51 | 2060 | 73 | 28 | – |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-sizes-2026-12-29/samd20.json) | tools v1.21.51 | 1928 | 72 | 28 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/samd20.json) | tools v1.21.48 | 1319 | 8 | 16 | – |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-sizes-2026-12-29/samd20.json) | tools v1.21.51 | 648 | 20 | 28 | – |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-sizes-2026-12-29/samd20.json) | tools v1.21.51 | 1044 | 28 | 40 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/samd20.json) | tools v1.21.47 | 1184 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/samd20.json) | tools v1.21.48 | 568 | 25 | 16 | – |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-sizes-2026-12-29/samd20.json) | tools v1.21.51 | 2312 | 73 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/samd20.json) | tools v1.21.48 | 392 | 8 | 24 | – |
| [rtic-time timer queue (Rust)](../../libs/rtic-time/timers/rtic-time/configs/rtic/records/timers-sizes/samd20.json) | tools v1.21.47 | 4545 | 8 | 32 | – |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../libs/threadx/timers/threadx-timers/configs/threadx/records/timers-sizes/samd20.json) | tools v1.21.48 | 1188 | 172 | 44 | named, not linked |
| [timeout.c, timing wheel (C)](../../libs/timeout/timers/timeout/configs/timeout/records/timers-sizes/samd20.json) | tools v1.21.47 | 3056 | 2104 | 56 | – |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-sizes-2026-12-30/samd20.json) | tools v1.21.51 | 14212 | 16 | 63 + 24 (our adapter) | – |
| [reference sorted list, interrupts off (ours; not a library)](../../kinds/timers/ours/configs/ref-primask/records/timers-sizes/samd20.json) | tools v1.2 | 504 | 4 | 12 | – |
| [reference sorted list, no lock (ours; the baseline in every image)](../../kinds/timers/ours/configs/ref/records/timers-sizes/samd20.json) | tools v1.2 | 472 | 4 | 12 | – |

wheel-machines (Rust): 8,080 bytes of the flash are the empty wheel for 128 alarms, which our adapter copies into RAM at the start.

</details>

<!-- /table:timers-sizes -->

**Cycles per call.** The cycles of one call where nothing interrupts it, on each board: start, stop, the
expiry and the poll, each at 1, 10 and 100 pending alarms, the cache on and off. A configuration has only its own
operations: a poll only where its expiry runs in the main loop, a tick with nothing due only for a periodic tick.
A timed call includes the library's calls into the test's time source, which stands where a board's timer driver
would be ([method](method-timers.md#one-context)).

<!-- table:timers-cycles -->

<details id="nrf5340-dk-cycles" markdown="1">
<summary><strong>nRF5340 DK</strong>: cycles per call</summary>

nRF5340 DK, application core (Cortex-M33) at 64 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 862–865 | 862–865 | 862–865 | 2072–2146 | 2072–2146 | 2072–2146 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 664–667 | 664–667 | 664–667 | 1552–1633 | 1552–1633 | 1552–1633 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 909–916 | 908–916 | 908–916 | 2173–2229 | 2173–2229 | 2173–2229 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 734–737 | 734–737 | 734–737 | 1769–1833 | 1769–1833 | 1769–1833 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | tools v1.21.48 | 547–552 | 750–756 | 2774–2780 | 1084–1114 | 1528–1634 | 6011–6870 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 121–123 | 175–177 | 715–717 | 294–326 | 368–497 | 908–2207 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 134–135 | 215–216 | 1025–1026 | 284–305 | 476–560 | 2186–3170 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.47 | 251–253 | 251–252 | 251–252 | 574–590 | 574–590 | 574–590 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.21.48 | 172–173 | 172–173 | 172–173 | 387–417 | 387–417 | 387–417 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 1052–1062 | 1113–1123 | 1743–1753 | 2267–2352 | 2375–2523 | 3005–4247 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.21.48 | 145 | 208 | 838 | 313–333 | 380–504 | 1010–2214 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.21.47 | 201–203 | 201–203 | 201–203 | 472–487 | 472–487 | 472–487 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.48 | 193–194 | 193–194 | 193–194 | 491–519 | 491–519 | 491–519 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.47 | 171–172 | 171–172 | 171–172 | 379–398 | 379–398 | 379–398 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/nrf5340.json) | tools v1.21.51 | 289–298 | 289–298 | 289–298 | 566–581 | 566–581 | 566–581 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 212 | 212 | 212 | 518 | 518 | 518 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 862–865 | 376–377 | 1006–1007 | 2072–2146 | 878–899 | 2429–2690 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 664–667 | 361–363 | 991–993 | 1552–1633 | 794–880 | 2324–2644 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 909–916 | 378–387 | 1008–1017 | 2173–2229 | 849–933 | 2379–2700 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 734–737 | 376–377 | 1006–1007 | 1769–1833 | 870–899 | 2428–2691 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | tools v1.21.48 | 547–552 | 750–756 | 2774–2780 | 1084–1114 | 1528–1634 | 6011–6870 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 121–123 | 175–177 | 715–717 | 294–326 | 368–497 | 908–2207 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 134–135 | 215–216 | 1025–1026 | 284–305 | 476–560 | 2186–3170 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.47 | 251–253 | 306–307 | 801–802 | 574–590 | 684–736 | 1640–2130 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.21.48 | 172–173 | 222–223 | 672–673 | 387–417 | 487–537 | 1387–1617 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 1052–1062 | 808–813 | 1888–1893 | 2267–2352 | 1687–1900 | 3352–4915 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.21.48 | 145 | 268 | 1438 | 313–333 | 530–664 | 2510–3814 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.21.47 | 201–203 | 198–200 | 493–495 | 472–487 | 430–449 | 915–975 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.48 | 193–194 | 193–194 | 193–194 | 491–519 | 468–501 | 468–501 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.47 | 171–172 | 171–172 | 171–172 | 379–398 | 379–398 | 379–398 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/nrf5340.json) | tools v1.21.51 | 289–298 | 289–298 | 279–288 | 566–581 | 566–581 | 545–557 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 212 | 165 | 750 | 518 | 336 | 1281 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 304–305 | 430–431 | 1690–1691 | 674–721 | 1025–1042 | 4087–4642 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 289–292 | 415–417 | 1675–1677 | 616–677 | 922–1028 | 3982–4596 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 307–316 | 432–442 | 1692–1702 | 671–730 | 977–1081 | 4037–4652 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 304–305 | 430–431 | 1690–1691 | 666–720 | 1017–1047 | 4086–4643 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | tools v1.21.48 | 547–552 | 750–756 | 2774–2780 | 1084–1114 | 1528–1634 | 6011–6870 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 121–123 | 175–177 | 715–717 | 294–326 | 368–497 | 908–2207 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 134–135 | 215–216 | 1025–1026 | 284–305 | 476–560 | 2186–3170 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.47 | 257–259 | 356–357 | 1346–1347 | 602–626 | 800–901 | 2696–3691 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.21.48 | 179–180 | 269–270 | 1169–1170 | 407–438 | 587–654 | 2387–2814 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 701–705 | 851–856 | 2381–2386 | 1498–1608 | 1797–2040 | 4497–6360 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.21.48 | 151 | 322 | 2032 | 333–361 | 677–820 | 4007–5410 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.21.47 | 172–174 | 226–228 | 809–811 | 396–418 | 490–506 | 1416–1541 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.48 | 193–194 | 193–194 | 193–194 | 491–519 | 468–501 | 468–501 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.47 | 171–172 | 171–172 | 171–172 | 379–398 | 379–398 | 379–398 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/nrf5340.json) | tools v1.21.51 | 289–298 | 279–288 | 279–288 | 566–581 | 545–557 | 545–557 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 108 | 225 | 1395 | 251 | 440 | 2330 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 301–303 | 735–738 | 735–738 | 699–751 | 1722–1804 | 1722–1804 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 237–240 | 551–554 | 551–554 | 550–579 | 1275–1312 | 1275–1312 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 303–305 | 780–787 | 780–787 | 706–727 | 1834–1871 | 1834–1871 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 302–305 | 608–611 | 608–611 | 703–737 | 1436–1467 | 1436–1467 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 98–102 | 98–102 | 98–102 | 238–266 | 238–266 | 238–266 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 34–35 | 34–35 | 34–35 | 79–96 | 79–96 | 79–96 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.47 | 176 | 176 | 176 | 382–414 | 385–415 | 385–415 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.21.48 | 117 | 117 | 117 | 278–311 | 278–311 | 278–311 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 447–451 | 514–522 | 514–522 | 933–974 | 1134–1174 | 1134–1174 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.21.48 | 26 | 26 | 26 | 82–96 | 82–96 | 82–96 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.21.47 | 114–117 | 114–117 | 114–117 | 235–245 | 235–245 | 235–245 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.48 | 112–113 | 112–113 | 112–113 | 276–282 | 276–282 | 276–282 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.47 | 98 | 98 | 98 | 220–227 | 220–227 | 220–227 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/nrf5340.json) | tools v1.21.51 | 240–264 | 240–264 | 240–264 | 316–334 | 316–334 | 316–334 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 70 | 173 | 173 | 151 | 403 | 403 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 301–303 | 191–192 | 191–192 | 699–751 | 395–411 | 395–411 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 237–240 | 190–193 | 190–193 | 550–579 | 396–415 | 396–415 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 303–305 | 191–194 | 191–194 | 706–727 | 389–416 | 389–416 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 302–305 | 191–194 | 191–194 | 703–737 | 391–415 | 391–415 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 98–102 | 98–102 | 98–102 | 238–266 | 238–266 | 238–266 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 34–35 | 34–35 | 34–35 | 79–96 | 79–96 | 79–96 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.47 | 176 | 176 | 176 | 382–414 | 385–415 | 385–415 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.21.48 | 117 | 175 | 715 | 278–311 | 394–417 | 1429–1767 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 447–451 | 182–184 | 497–499 | 933–974 | 386–467 | 701–1322 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.21.48 | 26 | 60 | 375 | 82–96 | 116–191 | 431–1046 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.21.47 | 114–117 | 141–143 | 347–349 | 235–245 | 288–300 | 684–797 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.48 | 112–113 | 113–114 | 113–114 | 276–282 | 254–274 | 254–274 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.47 | 98 | 98 | 74 | 220–227 | 220–227 | 147–154 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/nrf5340.json) | tools v1.21.51 | 240–264 | 240–264 | 241–264 | 316–334 | 316–334 | 304–323 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 70 | 114 | 564 | 151 | 237 | 1182 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 301–303 | 189–190 | 189–190 | 699–751 | 395–412 | 395–412 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 237–240 | 188–191 | 188–191 | 550–579 | 396–413 | 396–413 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 303–305 | 189–192 | 189–192 | 706–727 | 389–414 | 389–414 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 302–305 | 189–192 | 189–192 | 703–737 | 390–413 | 390–413 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 98–102 | 98–102 | 98–102 | 238–266 | 238–266 | 238–266 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 34–35 | 34–35 | 34–35 | 79–96 | 79–96 | 79–96 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.47 | 176 | 176 | 176 | 382–414 | 382–414 | 382–414 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.21.48 | 117 | 223 | 1303 | 278–311 | 486–537 | 2556–3237 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 447–451 | 210–212 | 840–842 | 933–974 | 414–543 | 1044–2300 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.21.48 | 26 | 88 | 718 | 82–96 | 144–267 | 774–1977 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.21.47 | 114–117 | 159–161 | 565–567 | 235–245 | 322–342 | 1092–1308 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.48 | 112–113 | 113–114 | 113–114 | 276–282 | 254–274 | 254–274 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.47 | 98 | 74 | 74 | 220–227 | 147–154 | 147–154 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/nrf5340.json) | tools v1.21.51 | 240–264 | 241–264 | 241–264 | 316–334 | 304–323 | 304–323 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 70 | 154 | 1054 | 151 | 321 | 2211 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 61–62 | 214–215 | 1744–1745 | 100–118 | 421–487 | 3481–4357 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.48 | 47 | 47 | 47 | 136–170 | 136–170 | 136–170 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 776–780 | 1218–1222 | 1218–1222 | 1892–1931 | 2922–3005 | 2922–3005 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 572–574 | 902–905 | 902–905 | 1382–1428 | 2145–2206 | 2145–2206 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 837–854 | 1329–1343 | 1329–1343 | 2044–2086 | 3216–3284 | 3216–3284 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 653–655 | 967–969 | 967–969 | 1596–1657 | 2316–2410 | 2316–2410 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | tools v1.21.48 | 319–322 | 554–557 | 1904–1907 | 626–654 | 1157–1283 | 4037–5153 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 109–111 | 262–264 | 1792–1794 | 220–242 | 548–607 | 3608–4477 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 616–622 | 776–787 | 776–787 | 1327–1359 | 1714–1768 | 1714–1768 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.21.47 | 211–221 | 211–221 | 211–221 | 500–508 | 500–508 | 500–508 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.48 | 284–286 | 284–286 | 284–286 | 752–764 | 752–764 | 752–764 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 127 | 237 | 237 | 294 | 554 | 554 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 139–141 | 607–609 | 5287–5289 | 264–269 | 1326–1520 | 11946–14030 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.47 | 144 | 144 | 144 | 345–365 | 345–365 | 345–365 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.21.48 | 86 | 86 | 86 | 190–210 | 190–210 | 190–210 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.21.48 | 66 | 66 | 66 | 158–193 | 158–193 | 158–193 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.47 | 1056–1058 | 1589–1590 | 1831–1832 | 1854–1871 | 2937–3020 | 3439–3566 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/nrf5340.json) | tools v1.21.51 | 181–186 | 182–186 | 182–186 | 376–395 | 376–395 | 376–395 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/nrf5340.json) | tools v1.21.51 | 199–201 | 668–670 | 5348–5350 | 420–429 | 1490–1671 | 12110–14181 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.47 | 291–293 | 292–294 | 292–294 | 688–732 | 677–718 | 677–718 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.21.48 | 198–199 | 206–207 | 206–207 | 482–511 | 508–534 | 508–534 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.21.48 | 117 | 122 | 122 | 302–331 | 312–348 | 312–348 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.47 | 1285–1288 | 1817–1820 | 2059–2062 | 2295–2321 | 3399–3493 | 3901–4039 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/nrf5340.json) | tools v1.21.51 | 729–744 | 594–600 | 594–600 | 1300–1341 | 1142–1183 | 1142–1183 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="raspberry-pi-pico-2-h-cycles" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: cycles per call</summary>

Raspberry Pi Pico 2 H (RP2350A, core 0, Cortex-M33) at 150 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 629–632 | 617–620 | 617–620 | 24142–24485 | 24142–24485 | 24142–24485 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 476–477 | 468–469 | 468–469 | 17709–17927 | 17709–17927 | 17709–17927 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 654–655 | 641–644 | 641–644 | 25147–25423 | 25147–25423 | 25147–25423 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 546–549 | 536–538 | 536–538 | 20948–21086 | 20948–21086 | 20948–21086 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | tools v1.21.48 | 355–358 | 553–554 | 2577 | 10950–11018 | 15554–15622 | 61696–61764 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 97 | 151 | 691 | 3394–3676 | 4753–5035 | 18343–18625 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 101–102 | 182–183 | 992–993 | 2984–3057 | 4829–4902 | 23279–23352 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.47 | 186–188 | 185–187 | 185–187 | 5972–5975 | 5972–5975 | 5972–5975 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.21.48 | 122–123 | 122 | 122 | 4656–4658 | 4656–4658 | 4656–4658 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 697–702 | 757–761 | 1387–1391 | 24720–25123 | 26322–26725 | 42342–42745 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.21.48 | 99–101 | 162–163 | 792–793 | 3262–3263 | 4864–4865 | 20884–20885 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.21.47 | 157–159 | 155 | 155 | 5387 | 5387 | 5387 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.48 | 150–151 | 150–151 | 150–151 | 5613–5752 | 5613–5752 | 5613–5752 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.47 | 126–127 | 126–127 | 126–127 | 3717–3719 | 3717–3719 | 3717–3719 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 215–259 | 215–258 | 215–257 | 5114 | 5114 | 5114 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 153–155 | 152–153 | 152–153 | 5549–5550 | 5549–5550 | 5549–5550 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 617–620 | 292–293 | 922–923 | 24142–24485 | 9405–9408 | 26640–26643 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 468–469 | 278 | 908 | 17709–17927 | 8617–8754 | 25852–25989 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 641–644 | 292–293 | 922–923 | 25147–25423 | 9406–9407 | 26641–26642 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 536–538 | 292–293 | 922–923 | 20948–21086 | 9403–9473 | 26638–26708 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | tools v1.21.48 | 350 | 553 | 2577 | 10950–11018 | 15554–15622 | 61696–61764 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 97 | 151 | 691 | 3394–3676 | 4753–5035 | 18343–18625 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 101–102 | 182–183 | 992–993 | 2984–3057 | 4829–4902 | 23279–23352 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.47 | 185–187 | 240–242 | 735–737 | 5972–5975 | 7267–7270 | 18922–18925 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.21.48 | 122 | 172 | 622 | 4656–4658 | 5681–5683 | 14906–14908 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 694–698 | 577–580 | 1657–1660 | 24720–25123 | 19636–19897 | 47311–47572 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.21.48 | 99–100 | 222–223 | 1392–1393 | 3262–3263 | 6159–6160 | 33834–33835 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.21.47 | 155 | 163 | 458 | 5387 | 4752 | 9264 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.48 | 150–151 | 150–151 | 150–151 | 5613–5752 | 5392–5531 | 5392–5531 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.47 | 126–127 | 126–127 | 126–127 | 3717–3719 | 3717–3719 | 3717–3719 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 215–258 | 215–264 | 205–248 | 5114 | 5114 | 4925 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 152–153 | 132–133 | 717–718 | 5549–5550 | 3339–3342 | 13779–13782 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 222–223 | 347–348 | 1607–1608 | 7393–7396 | 10840–10843 | 45310–45313 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 208 | 333 | 1593 | 6605–6742 | 10052–10189 | 44522–44659 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 222–223 | 347–348 | 1607–1608 | 7394–7395 | 10841–10842 | 45311–45312 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 222–223 | 347–348 | 1607–1608 | 7391–7461 | 10838–10908 | 45308–45378 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | tools v1.21.48 | 350 | 553 | 2577 | 10950–11018 | 15554–15622 | 61696–61764 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 97 | 151 | 691 | 3394–3676 | 4753–5035 | 18343–18625 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 101–102 | 182–183 | 992–993 | 2984–3057 | 4829–4902 | 23279–23352 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.47 | 191–193 | 290–292 | 1280–1282 | 6344–6347 | 8675–8678 | 31985–31988 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.21.48 | 129 | 219 | 1119 | 4861–4863 | 6706–6708 | 25156–25158 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 467–470 | 620–623 | 2150–2153 | 16917–17178 | 20850–21111 | 60180–60441 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.21.48 | 105–106 | 276–277 | 1986–1987 | 3564–3565 | 7497–7498 | 46827–46828 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.21.47 | 136–137 | 191 | 774 | 4498 | 5243 | 14046 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.48 | 150–151 | 150–151 | 150–151 | 5613–5752 | 5392–5531 | 5392–5531 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.47 | 126–127 | 126–127 | 126–127 | 3717–3719 | 3717–3719 | 3717–3719 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 215–256 | 205–250 | 205–247 | 5114 | 4925 | 4925 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 75–76 | 192–193 | 1362–1363 | 2411–2414 | 4499–4502 | 25379–25382 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 223–224 | 518–520 | 518–520 | 8173–8314 | 20154–20502 | 20154–20502 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 181 | 383–384 | 383–384 | 6370–6439 | 14511–14657 | 14511–14657 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 223–224 | 542–544 | 542–544 | 8173–8314 | 21163–21436 | 21163–21436 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 223–224 | 437–438 | 437–438 | 8173–8314 | 16964–17032 | 16964–17032 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 76–77 | 73–75 | 73–74 | 2794–3078 | 2794–3078 | 2794–3078 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 25–26 | 24 | 24 | 877–878 | 877–878 | 877–878 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.47 | 138–139 | 132–133 | 132–133 | 4516–4588 | 4543–4615 | 4543–4615 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.21.48 | 87 | 84–85 | 84–85 | 3458–3531 | 3458–3531 | 3458–3531 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 282–284 | 343–344 | 343–344 | 10540–10674 | 12724–12792 | 12724–12792 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.21.48 | 22 | 20 | 20 | 1027–1029 | 1027–1029 | 1027–1029 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.21.47 | 83–84 | 79 | 79 | 2425–2493 | 2425–2493 | 2425–2493 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.48 | 91 | 86 | 86 | 3044–3046 | 3044–3046 | 3044–3046 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.47 | 74 | 68–69 | 68–69 | 1966 | 1966 | 1966 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 531–736 | 420–567 | 409–573 | 2671 | 2671 | 2671 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 51–52 | 124–125 | 124 | 1420–1421 | 4488–4489 | 4488–4489 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 215–216 | 136 | 136 | 8173–8314 | 4097–4098 | 4097–4098 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 173 | 136 | 136 | 6370–6439 | 4097–4098 | 4097–4098 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 215–216 | 136 | 136 | 8173–8314 | 4097–4098 | 4097–4098 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 215–216 | 136 | 136 | 8173–8314 | 4097–4098 | 4097–4098 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 73–74 | 73–74 | 73–74 | 2794–3078 | 2794–3078 | 2794–3078 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 24 | 24 | 24 | 877–878 | 877–878 | 877–878 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.47 | 132–133 | 132–133 | 132–133 | 4516–4588 | 4543–4615 | 4543–4615 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.21.48 | 84–85 | 142–143 | 682–683 | 3458–3531 | 4370–4443 | 14810–14883 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 281–282 | 136–137 | 451–452 | 10540–10674 | 5106–5180 | 13116–13190 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.21.48 | 20 | 54 | 369 | 1027–1029 | 1917–1919 | 9927–9929 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.21.47 | 79 | 106 | 310 | 2425–2493 | 2900–2968 | 7563–7631 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.48 | 86 | 87 | 87 | 3044–3046 | 2904–2906 | 2904–2906 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.47 | 68–69 | 68–69 | 44–45 | 1966 | 1966 | 1205 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 526–738 | 424–573 | 436–554 | 2671 | 2671 | 2633 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 48 | 92 | 542 | 1420–1421 | 2132–2133 | 10142–10143 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 215–216 | 134 | 134 | 8173–8314 | 4097–4098 | 4097–4098 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 173 | 134 | 134 | 6370–6439 | 4097–4098 | 4097–4098 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 215–216 | 134 | 134 | 8173–8314 | 4097–4098 | 4097–4098 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 215–216 | 134 | 134 | 8173–8314 | 4097–4098 | 4097–4098 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 73–74 | 73–74 | 73–74 | 2794–3078 | 2794–3078 | 2794–3078 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 24 | 24 | 24 | 877–878 | 877–878 | 877–878 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.47 | 132–133 | 132–133 | 132–133 | 4516–4588 | 4516–4588 | 4516–4588 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.21.48 | 84–85 | 190–191 | 1270–1271 | 3458–3531 | 5298–5371 | 26178–26251 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 281–282 | 164–165 | 794–795 | 10540–10674 | 5818–5892 | 21838–21912 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.21.48 | 20 | 82 | 712 | 1027–1029 | 2629–2631 | 18649–18651 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.21.47 | 79 | 122 | 528 | 2425–2493 | 3294–3362 | 12221–12289 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.48 | 86 | 87 | 87 | 3044–3046 | 2904–2906 | 2904–2906 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.47 | 68–69 | 44–45 | 44–45 | 1966 | 1205 | 1205 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 517–733 | 433–549 | 427–550 | 2671 | 2633 | 2633 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 48 | 132 | 1032 | 1420–1421 | 2844–2845 | 18864–18865 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 46 | 199 | 1729 | 969–970 | 4173–4174 | 36213–36214 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.48 | 37–39 | 37–39 | 37–39 | 1715–1997 | 1715–1997 | 1715–1997 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 554–556 | 867–870 | 867–870 | 22095–22516 | 34254–34881 | 34254–34881 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 417–418 | 645 | 645 | 16288–16289 | 25103–25180 | 25103–25180 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 599–602 | 941–945 | 941–945 | 24185–24681 | 37821–38450 | 37821–38450 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 481 | 713 | 713 | 19110–19737 | 28078–28633 | 28078–28633 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | tools v1.21.48 | 197 | 404 | 1754 | 6596–6597 | 12605–12606 | 45635–45636 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 84 | 237 | 1767 | 2421–2422 | 5625–5626 | 37665–37666 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 405–408 | 526–531 | 526–531 | 15151–15635 | 19109–19736 | 19109–19736 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.21.47 | 150 | 150 | 150 | 5758 | 5758 | 5758 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.48 | 214–218 | 214–218 | 214–218 | 8600–8957 | 8600–8957 | 8600–8957 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 88–89 | 171–172 | 171–172 | 3362 | 6333 | 6333 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 92 | 488 | 4448 | 2442–2443 | 15555–15556 | 146685–146686 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.47 | 110 | 110 | 110 | 4022–4023 | 4022–4023 | 4022–4023 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.21.48 | 54–55 | 54–55 | 54–55 | 2009–2010 | 2009–2010 | 2009–2010 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.21.48 | 50 | 50 | 50 | 2035–2039 | 2035–2039 | 2035–2039 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.47 | 733–734 | 1157–1158 | 1351–1352 | 16530–16878 | 26460–26804 | 31144–31486 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 134 | 134 | 134 | 3572 | 3572 | 3572 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 140 | 537 | 4497 | 4293–4294 | 17406–17407 | 148536–148537 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.47 | 228 | 229 | 229 | 7965–7966 | 7798–7799 | 7798–7799 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.21.48 | 137–138 | 145–146 | 145–146 | 5591–5663 | 5839–5911 | 5839–5911 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.21.48 | 91 | 96 | 96 | 3751–3755 | 3832–3836 | 3832–3836 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.47 | 891–892 | 1318–1319 | 1512–1513 | 20679–21165 | 30760–31242 | 35444–35924 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/rp2350.json) | tools v1.21.51 | 799–942 | 716–868 | 720–863 | 13009 | 11469 | 11469 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="nucleo-g474re-cycles" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: cycles per call</summary>

NUCLEO-G474RE (STM32G474RET6, Cortex-M4F) at 170 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 1140–1198 | 1084–1155 | 1084–1155 | 1573 | 1573 | 1573 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 889–951 | 818–915 | 818–915 | 1187–1195 | 1187–1195 | 1187–1195 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 1191–1253 | 1173–1241 | 1173–1241 | 1630–1633 | 1630–1633 | 1630–1633 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 994–1023 | 920–1014 | 920–1014 | 1352–1367 | 1352–1367 | 1352–1367 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | tools v1.21.48 | 661–670 | 899–905 | 3165–3175 | 846–873 | 1303–1338 | 5892–5967 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 151–155 | 205–209 | 745–749 | 250–254 | 353–394 | 1343–1834 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 132–140 | 213–222 | 1023–1032 | 219–224 | 372–386 | 1902–2006 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.47 | 307–339 | 307–339 | 307–339 | 464–468 | 464–468 | 464–468 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.21.48 | 186–188 | 185–186 | 185–186 | 314–315 | 314–315 | 314–315 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 1119–1170 | 1167–1244 | 1887–1964 | 1715–1740 | 1868–1902 | 3398–3522 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.21.48 | 154–166 | 212–220 | 842–850 | 227–234 | 351–371 | 1521–1811 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.21.47 | 304–312 | 304–312 | 304–312 | 392–402 | 392–402 | 392–402 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.48 | 201–205 | 201–205 | 201–205 | 402–412 | 402–412 | 402–412 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.47 | 260–294 | 196–212 | 196–212 | 308–323 | 308–323 | 308–323 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g474.json) | tools v1.21.51 | 418–431 | 418–431 | 418–431 | 508–516 | 508–516 | 508–516 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 233 | 225 | 225 | 372 | 372 | 372 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 1140–1198 | 436–503 | 1156–1223 | 1573 | 698–700 | 2095–2183 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 889–951 | 404–478 | 1124–1198 | 1187–1195 | 665–666 | 2060–2151 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 1191–1253 | 472–545 | 1192–1265 | 1630–1633 | 698–700 | 2095–2183 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 994–1023 | 432–524 | 1152–1244 | 1352–1367 | 698–700 | 2095–2183 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | tools v1.21.48 | 661–670 | 899–905 | 3165–3175 | 846–873 | 1303–1338 | 5892–5967 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 151–155 | 205–209 | 745–749 | 250–254 | 353–394 | 1343–1834 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 132–140 | 213–222 | 1023–1032 | 219–224 | 372–386 | 1902–2006 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.47 | 307–339 | 365–393 | 860–888 | 464–468 | 583–584 | 1618–1664 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.21.48 | 186–188 | 235–236 | 685–686 | 314–315 | 400–424 | 1165–1414 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 1119–1170 | 850–914 | 2155–2219 | 1715–1740 | 1421–1470 | 4031–4125 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.21.48 | 154–166 | 272–280 | 1442–1450 | 227–234 | 466–481 | 2671–2911 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.21.47 | 304–312 | 281–282 | 629–636 | 392–402 | 379–386 | 855–885 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.48 | 201–205 | 199–203 | 199–203 | 402–412 | 387–396 | 387–396 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.47 | 260–294 | 196–212 | 196–212 | 308–323 | 308–323 | 308–323 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g474.json) | tools v1.21.51 | 418–431 | 418–431 | 398–411 | 508–516 | 508–516 | 491–493 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 233 | 161 | 746 | 372 | 265 | 1255 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 404–450 | 489–560 | 1929–2000 | 528–538 | 817–825 | 3607–3795 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 377–426 | 461–529 | 1901–1969 | 495–504 | 783–792 | 3573–3762 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 405–467 | 529–596 | 1969–2036 | 527–539 | 818–824 | 3608–3794 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 412–446 | 489–575 | 1929–2015 | 528–538 | 817–825 | 3607–3795 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | tools v1.21.48 | 661–670 | 899–905 | 3165–3175 | 846–873 | 1303–1338 | 5892–5967 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 151–155 | 205–209 | 745–749 | 250–254 | 353–394 | 1343–1834 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 132–140 | 213–222 | 1023–1032 | 219–224 | 372–386 | 1902–2006 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.47 | 325–362 | 424–461 | 1414–1451 | 492–493 | 700–708 | 2770–2868 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.21.48 | 193–196 | 282–283 | 1182–1183 | 331–336 | 484–534 | 2014–2514 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 740–778 | 907–970 | 2797–2860 | 1163–1203 | 1532–1572 | 5222–5262 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.21.48 | 163–174 | 327–335 | 2037–2045 | 248–255 | 579–590 | 3819–4010 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.21.47 | 252–256 | 310–317 | 1006–1013 | 347–350 | 433 | 1353–1421 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.48 | 201–205 | 199–203 | 199–203 | 402–412 | 387–396 | 387–396 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.47 | 260–294 | 196–212 | 196–212 | 308–323 | 308–323 | 308–323 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g474.json) | tools v1.21.51 | 418–431 | 398–411 | 398–411 | 508–516 | 491–493 | 491–493 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 112 | 221 | 1391 | 177 | 375 | 2355 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 428–441 | 986–1003 | 986–1003 | 519–538 | 1277–1314 | 1277–1314 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 352–366 | 759–772 | 759–772 | 416–441 | 947 | 947 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 429–440 | 1031–1058 | 1031–1058 | 518–539 | 1347–1361 | 1347–1361 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 429–440 | 837–843 | 837–843 | 518–539 | 1077–1087 | 1077–1087 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 136–137 | 136–137 | 136–137 | 185–206 | 185–206 | 185–206 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 55–56 | 55–56 | 55–56 | 58–62 | 58–62 | 58–62 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.47 | 243–285 | 244–286 | 244–286 | 332–342 | 333–343 | 333–343 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.21.48 | 162–175 | 162–175 | 162–175 | 216–239 | 216–239 | 216–239 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 538–586 | 632–670 | 632–670 | 683–710 | 853–868 | 853–868 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.21.48 | 47–51 | 48–51 | 48–51 | 60–65 | 60–65 | 60–65 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.21.47 | 155–159 | 155–159 | 155–159 | 188–190 | 188–190 | 188–190 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.48 | 148–165 | 148–162 | 148–162 | 204–215 | 204–215 | 204–215 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.47 | 130–134 | 130–134 | 130–134 | 158–166 | 158–166 | 158–166 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g474.json) | tools v1.21.51 | 237–242 | 237–242 | 237–242 | 283–300 | 283–300 | 283–300 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 91 | 229 | 229 | 110 | 308 | 308 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 428–441 | 243–252 | 243–252 | 519–538 | 301–308 | 301–308 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 352–366 | 243–259 | 243–259 | 416–441 | 298–311 | 298–311 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 429–440 | 243–259 | 243–259 | 518–539 | 298–311 | 298–311 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 429–440 | 243–252 | 243–252 | 518–539 | 298–311 | 298–311 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 136–137 | 136–137 | 136–137 | 185–206 | 185–206 | 185–206 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 55–56 | 55–56 | 55–56 | 58–62 | 58–62 | 58–62 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.47 | 243–285 | 244–286 | 244–286 | 332–342 | 333–343 | 333–343 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.21.48 | 162–175 | 234–239 | 909–914 | 216–239 | 320–339 | 1355–1419 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 538–586 | 229–256 | 589–616 | 683–710 | 341–372 | 1106–1182 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.21.48 | 47–51 | 81–91 | 396–406 | 60–65 | 130–140 | 715–860 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.21.47 | 155–159 | 194–198 | 494–502 | 188–190 | 246–249 | 741–777 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.48 | 148–165 | 155 | 155 | 204–215 | 199–206 | 199–206 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.47 | 130–134 | 130–134 | 77–85 | 158–166 | 158–166 | 84–95 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g474.json) | tools v1.21.51 | 237–242 | 237–242 | 236 | 283–300 | 283–300 | 276–286 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 91 | 129 | 579 | 110 | 177 | 897 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 428–441 | 243–252 | 243–252 | 519–538 | 301–309 | 301–309 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 352–366 | 243–259 | 243–259 | 416–441 | 298–312 | 298–312 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 429–440 | 243–259 | 243–259 | 518–539 | 298–312 | 298–312 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 429–440 | 243–252 | 243–252 | 518–539 | 298–312 | 298–312 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 136–137 | 136–137 | 136–137 | 185–206 | 185–206 | 185–206 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 55–56 | 55–56 | 55–56 | 58–62 | 58–62 | 58–62 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.47 | 243–285 | 243–285 | 243–285 | 332–342 | 332–342 | 332–342 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.21.48 | 162–175 | 294–299 | 1644–1649 | 216–239 | 412–435 | 2482–2595 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 538–586 | 261–288 | 981–1008 | 683–710 | 409–444 | 1939–2064 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.21.48 | 47–51 | 109–119 | 739–749 | 60–65 | 182–204 | 1352–1644 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.21.47 | 155–159 | 219–229 | 805–813 | 188–190 | 292 | 1263–1331 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.48 | 148–165 | 155 | 155 | 204–215 | 199–206 | 199–206 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.47 | 130–134 | 77–85 | 77–85 | 158–166 | 84–95 | 84–95 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g474.json) | tools v1.21.51 | 237–242 | 236 | 236 | 283–300 | 276–286 | 276–286 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 91 | 169 | 1069 | 110 | 241 | 1681 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 83–86 | 244–246 | 1774–1776 | 84–85 | 346–381 | 2956–3351 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.48 | 97–99 | 97–99 | 97–99 | 98–111 | 98–111 | 98–111 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 1069–1094 | 1571–1621 | 1571–1621 | 1428–1429 | 2209–2223 | 2209–2223 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 831–864 | 1203–1239 | 1203–1239 | 1060–1064 | 1621–1636 | 1621–1636 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 1167–1185 | 1717–1766 | 1717–1766 | 1541–1557 | 2390–2444 | 2390–2444 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 960–979 | 1292–1310 | 1292–1310 | 1244–1247 | 1811–1828 | 1811–1828 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | tools v1.21.48 | 406–417 | 696–710 | 2226–2240 | 468–469 | 971–979 | 4121–4219 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 136–144 | 290–297 | 1820–1827 | 169–175 | 436–465 | 3046–3435 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 781–812 | 949–985 | 949–985 | 1018–1019 | 1318–1337 | 1318–1337 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.21.47 | 229–236 | 229–236 | 229–236 | 385–397 | 385–397 | 385–397 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.48 | 386–400 | 386–400 | 386–400 | 557–559 | 557–559 | 557–559 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 184 | 328 | 328 | 216 | 404 | 404 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 117 | 621 | 5661 | 203–206 | 1169–1229 | 10799–11489 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.47 | 152–156 | 152–156 | 152–156 | 290–306 | 290–306 | 290–306 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.21.48 | 75 | 75 | 75 | 143–144 | 143–144 | 143–144 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.21.48 | 68 | 68 | 68 | 135–139 | 135–139 | 135–139 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.47 | 1008–1027 | 1608–1651 | 1828–1871 | 1719–1732 | 2658–2721 | 3086–3177 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g474.json) | tools v1.21.51 | 174 | 174 | 174 | 324–330 | 324–330 | 324–330 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g474.json) | tools v1.21.51 | 234–240 | 738–744 | 5778–5784 | 326–330 | 1293–1352 | 10923–11612 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.47 | 400–409 | 403–409 | 403–409 | 581–594 | 571–588 | 571–588 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.21.48 | 241–267 | 246–266 | 246–266 | 364–372 | 386–391 | 386–391 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.21.48 | 169–174 | 174–179 | 174–179 | 245–249 | 253–255 | 253–255 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.47 | 1313–1330 | 1874–1889 | 2094–2109 | 2076–2102 | 3025–3110 | 3453–3566 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g474.json) | tools v1.21.51 | 816–832 | 619–641 | 619–641 | 1209–1231 | 1053–1055 | 1053–1055 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="nucleo-h723zg-cycles" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>: cycles per call</summary>

NUCLEO-H723ZG (STM32H723ZGT6, Cortex-M7) at 520 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 646–662 | 616–623 | 611–623 | 2694–2802 | 2550–2692 | 2550–2692 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 480–481 | 442–473 | 442–473 | 1920–2086 | 1774–2002 | 1774–2002 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 676–680 | 640–658 | 640–658 | 2740–2818 | 2654–2824 | 2654–2824 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 558–564 | 526–542 | 526–547 | 2276–2448 | 2138–2348 | 2138–2348 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | tools v1.21.48 | 314–317 | 402–426 | 1525–1527 | 1236–1330 | 1592–1686 | 5538–6104 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 114–116 | 126–128 | 306–308 | 484–548 | 468–738 | 648–3438 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 102–104 | 135–137 | 585–587 | 362–400 | 376–638 | 826–3518 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.47 | 163–180 | 157–178 | 157–178 | 660–730 | 644–702 | 644–702 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.21.48 | 125–126 | 121–128 | 121–128 | 512–588 | 498–576 | 498–576 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 683–694 | 706–718 | 1066–1078 | 2900–3184 | 2932–3248 | 3290–5948 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.21.48 | 93–94 | 103 | 373 | 371–440 | 320–610 | 590–3310 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.21.47 | 184–185 | 179–180 | 179–180 | 694–752 | 663–738 | 663–738 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.48 | 152–153 | 157 | 157 | 618–704 | 652–724 | 652–724 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.47 | 83–84 | 89–90 | 89–90 | 360–384 | 372–402 | 372–402 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32h723.json) | tools v1.21.51 | 152–153 | 156–157 | 156–157 | 486–538 | 504–538 | 504–538 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 135 | 128 | 128 | 610 | 566 | 566 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 646–662 | 247–261 | 607–616 | 2694–2802 | 920–1016 | 2278–3176 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 480–481 | 226–227 | 586–587 | 1920–2086 | 810–994 | 2186–3154 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 676–680 | 233–243 | 593–603 | 2740–2818 | 844–988 | 2278–3148 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 558–564 | 250–279 | 610–635 | 2276–2448 | 898–1034 | 2324–3194 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | tools v1.21.48 | 314–317 | 403–427 | 1525–1528 | 1236–1330 | 1592–1686 | 5538–6104 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 114–116 | 126–128 | 306–308 | 484–548 | 468–738 | 648–3438 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 102–104 | 135–137 | 585–587 | 362–400 | 376–638 | 826–3518 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.47 | 163–180 | 182–203 | 407–428 | 660–730 | 670–846 | 896–2368 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.21.48 | 125–126 | 146–161 | 371–611 | 512–588 | 552–706 | 778–2098 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 683–694 | 537–566 | 1167–1196 | 2900–3184 | 2094–2454 | 2724–6684 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.21.48 | 93–94 | 128 | 623 | 371–440 | 358–636 | 854–3560 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.21.47 | 184–185 | 180–181 | 360–361 | 694–752 | 556–630 | 1008–1190 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.48 | 152–153 | 153–154 | 153–154 | 618–704 | 612–690 | 612–690 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.47 | 83–84 | 89–90 | 89–90 | 360–384 | 372–402 | 372–402 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32h723.json) | tools v1.21.51 | 152–153 | 156–157 | 151–152 | 486–538 | 504–538 | 466–508 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 134 | 99 | 459 | 610 | 252 | 612 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 262–264 | 276–290 | 996–1005 | 854–1038 | 1042–1176 | 3744–5496 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 237–240 | 255–256 | 975–976 | 850–890 | 964–1152 | 3664–5472 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 245–246 | 262–272 | 982–992 | 826–918 | 968–1150 | 3744–5470 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 260–270 | 279–308 | 999–1013 | 891–1010 | 1042–1192 | 3802–5512 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | tools v1.21.48 | 314–317 | 402–426 | 1525–1527 | 1236–1330 | 1592–1686 | 5538–6104 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 114–116 | 126–128 | 306–308 | 484–548 | 468–738 | 648–3438 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 102–104 | 135–137 | 585–587 | 362–400 | 376–638 | 826–3518 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.47 | 168–182 | 203–222 | 653–672 | 700–752 | 710–1038 | 1160–4098 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.21.48 | 130–132 | 168–213 | 618–1113 | 538–598 | 574–832 | 1024–3696 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 497–502 | 558–586 | 1458–1486 | 2018–2246 | 2120–2596 | 3020–8356 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.21.48 | 99 | 150 | 870 | 397–450 | 380–658 | 1100–3808 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.21.47 | 164–165 | 195–196 | 555–556 | 586–594 | 624–686 | 1420–1804 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.48 | 152–153 | 153–154 | 153–154 | 618–704 | 612–690 | 612–690 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.47 | 83–84 | 89–90 | 89–90 | 360–384 | 372–402 | 372–402 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32h723.json) | tools v1.21.51 | 152–153 | 151–152 | 151–152 | 486–538 | 466–508 | 466–508 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 81 | 135 | 855 | 286 | 288 | 1008 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 278–287 | 563–564 | 556–563 | 1020–1242 | 2314–2480 | 2314–2480 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 245–246 | 411–420 | 411–420 | 850–982 | 1552–1752 | 1552–1752 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 281–287 | 587–599 | 587–599 | 1064–1198 | 2356–2576 | 2356–2576 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 282–284 | 458–479 | 458–479 | 1064–1148 | 1816–2058 | 1816–2058 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 89–90 | 89–90 | 89–90 | 360–426 | 360–426 | 360–426 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 32 | 32 | 32 | 118–156 | 118–156 | 118–156 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.47 | 172–174 | 178–180 | 178–180 | 608–668 | 628–698 | 628–698 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.21.48 | 116–118 | 118–120 | 118–120 | 424–518 | 451–518 | 451–518 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 267–273 | 337–345 | 337–345 | 1198–1310 | 1450–1559 | 1434–1550 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.21.48 | 32 | 32 | 32 | 104–146 | 104–146 | 104–146 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.21.47 | 102–103 | 102–103 | 102–103 | 326–368 | 326–368 | 326–368 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.48 | 111 | 111 | 111 | 388–448 | 388–448 | 388–448 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.47 | 67 | 67 | 67 | 216–254 | 216–254 | 216–254 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32h723.json) | tools v1.21.51 | 100–102 | 100–102 | 100–102 | 278–336 | 278–336 | 278–336 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 61 | 130 | 130 | 184 | 524 | 524 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 278–287 | 153–157 | 151–153 | 1020–1242 | 512–552 | 512–552 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 245–246 | 149–156 | 149–156 | 850–982 | 484–614 | 484–614 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 281–287 | 149–159 | 149–159 | 1064–1198 | 496–612 | 496–612 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 282–284 | 157–159 | 157–159 | 1064–1148 | 486–620 | 486–620 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 89–90 | 89–90 | 89–90 | 360–426 | 360–426 | 360–426 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 32 | 32 | 32 | 118–156 | 118–156 | 118–156 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.47 | 172–174 | 179–181 | 178–180 | 608–668 | 628–698 | 628–698 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.21.48 | 116–118 | 158 | 473 | 424–518 | 509–632 | 823–2035 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 267–273 | 141–144 | 321–324 | 1198–1310 | 527–650 | 715–2000 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.21.48 | 32 | 58 | 193 | 104–146 | 156–276 | 292–1626 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.21.47 | 102–103 | 158–159 | 297–298 | 326–368 | 492–544 | 904–1078 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.48 | 111 | 97 | 97 | 388–448 | 350–380 | 350–380 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.47 | 67 | 67 | 44 | 216–254 | 216–254 | 140–162 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32h723.json) | tools v1.21.51 | 100–102 | 100–102 | 111–113 | 278–336 | 278–336 | 298–350 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 61 | 89 | 314 | 184 | 330 | 1680 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 278–287 | 167–171 | 165–167 | 1020–1242 | 568–634 | 568–634 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 245–246 | 163–170 | 163–170 | 850–982 | 550–680 | 550–680 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 281–287 | 163–173 | 163–173 | 1064–1198 | 552–688 | 552–688 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 282–284 | 171–173 | 171–173 | 1064–1148 | 540–672 | 540–672 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 89–90 | 89–90 | 89–90 | 360–426 | 360–426 | 360–426 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 32 | 32 | 32 | 118–156 | 118–156 | 118–156 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.47 | 172–174 | 173–175 | 173–175 | 608–668 | 608–668 | 608–668 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.21.48 | 116–118 | 186 | 816 | 424–518 | 537–752 | 1167–3603 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 267–273 | 157–160 | 517–520 | 1198–1310 | 543–770 | 911–3470 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.21.48 | 32 | 70 | 340 | 104–146 | 168–396 | 438–3096 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.21.47 | 102–103 | 174–176 | 440–441 | 326–368 | 534–590 | 1272–1642 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.48 | 111 | 97 | 97 | 388–448 | 350–380 | 350–380 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.47 | 67 | 44 | 44 | 216–254 | 140–162 | 140–162 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32h723.json) | tools v1.21.51 | 100–102 | 111–113 | 111–113 | 278–336 | 298–350 | 298–350 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 61 | 109 | 559 | 184 | 450 | 3150 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 67–68 | 157–166 | 1057–1066 | 178–222 | 296–528 | 1196–3588 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.48 | 53–54 | 53 | 53 | 206–286 | 206–286 | 206–286 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 602–615 | 865–879 | 865–871 | 2582–2668 | 3668–3900 | 3668–3900 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 457–468 | 624–637 | 624–637 | 1844–2006 | 2582–2702 | 2582–2702 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 669–680 | 936–957 | 936–957 | 2826–2934 | 4080–4188 | 4080–4188 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 527–539 | 693–695 | 693–695 | 2194–2274 | 2872–3052 | 2872–3052 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | tools v1.21.48 | 197–198 | 353 | 1155–1163 | 722–808 | 1322–1384 | 4026–4592 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 89–91 | 184–186 | 1084–1086 | 288–346 | 414–598 | 1314–3658 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 407–411 | 502–516 | 502–516 | 1770–1902 | 2177–2270 | 2186–2279 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.21.47 | 152 | 152 | 152 | 622–668 | 604–648 | 604–648 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.48 | 272–274 | 272–274 | 272–274 | 1042–1144 | 1042–1144 | 1042–1144 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 91 | 162 | 162 | 364 | 708 | 708 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 70–71 | 363–372 | 3243–3342 | 268–298 | 1640–1878 | 14780–17718 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.47 | 88–89 | 88–89 | 88–89 | 390–418 | 390–418 | 390–418 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.21.48 | 37 | 37–43 | 37–43 | 196–246 | 212–246 | 212–246 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.21.48 | 37–39 | 37 | 37 | 191–208 | 188–208 | 188–208 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.47 | 411–412 | 673–677 | 783–789 | 1470–1552 | 2430–2526 | 2854–2978 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32h723.json) | tools v1.21.51 | 91 | 91 | 91 | 360–382 | 360–382 | 360–382 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32h723.json) | tools v1.21.51 | 128–129 | 422–430 | 3302–3400 | 474–524 | 1846–2102 | 14986–17942 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.47 | 243–261 | 247–261 | 247–261 | 888–1000 | 878–990 | 878–990 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.21.48 | 151–160 | 162 | 162 | 622–734 | 626–746 | 626–746 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.21.48 | 97 | 95 | 95 | 362–420 | 356–426 | 356–426 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.47 | 579–580 | 828–837 | 938–949 | 2010–2114 | 2958–3062 | 3388–3504 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32h723.json) | tools v1.21.51 | 423 | 330 | 330 | 1456–1506 | 1186–1298 | 1186–1298 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="nucleo-g0b1re-cycles" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>: cycles per call</summary>

NUCLEO-G0B1RE (STM32G0B1RET6, Cortex-M0+) at 64 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1247–1254 | 1247–1254 | 1247–1254 | 1432–1452 | 1432–1452 | 1432–1452 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 945–955 | 945–955 | 945–955 | 1104–1114 | 1104–1114 | 1104–1114 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1289–1296 | 1289–1296 | 1289–1296 | 1480–1498 | 1480–1498 | 1480–1498 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1100–1110 | 1100–1110 | 1100–1110 | 1274–1282 | 1274–1282 | 1274–1282 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | tools v1.21.48 | 693–696 | 1132–1148 | 5543–5693 | 815–823 | 1406–1412 | 7255–7395 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 198–204 | 252–258 | 792–798 | 234–236 | 324–326 | 1224–1226 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 179–187 | 278–286 | 1268–1276 | 216–220 | 369–373 | 1899–1903 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.47 | 348–352 | 348–352 | 348–352 | 411–415 | 411–415 | 411–415 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.21.48 | 250–256 | 250–256 | 250–256 | 285–289 | 285–289 | 285–289 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1422–1452 | 1494–1524 | 2214–2244 | 1631–1639 | 1747–1757 | 2827–3017 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.21.48 | 178–185 | 250–257 | 970–977 | 215–225 | 333–341 | 1413–1601 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.21.47 | 301–304 | 301–304 | 301–304 | 351–357 | 351–357 | 351–357 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.48 | 291–297 | 293–297 | 293–297 | 332–334 | 332–334 | 332–334 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.47 | 332–343 | 332–343 | 332–343 | 389–399 | 389–399 | 389–399 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g0b1.json) | tools v1.21.51 | 606–626 | 606–626 | 606–626 | 736–766 | 736–766 | 736–766 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 320 | 320 | 320 | 374 | 374 | 374 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1247–1254 | 536–552 | 1526–1677 | 1432–1452 | 645–651 | 1905–2001 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 945–955 | 504–519 | 1494–1644 | 1104–1114 | 606–618 | 1866–1968 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1289–1296 | 539–549 | 1529–1674 | 1480–1498 | 645–651 | 1905–2001 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1100–1110 | 536–552 | 1526–1677 | 1274–1282 | 645–651 | 1905–2001 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | tools v1.21.48 | 693–696 | 1134–1151 | 5545–5696 | 815–823 | 1408–1416 | 7257–7399 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 198–204 | 252–258 | 792–798 | 234–236 | 324–326 | 1224–1226 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 179–187 | 278–286 | 1268–1276 | 216–220 | 369–373 | 1899–1903 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.47 | 348–352 | 403–408 | 898–903 | 411–415 | 496–500 | 1261–1265 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.21.48 | 250–256 | 300–306 | 750–756 | 285–289 | 365–369 | 1085–1089 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1422–1452 | 1083–1129 | 2658–2929 | 1631–1639 | 1314–1316 | 3879–3881 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.21.48 | 178–185 | 327–332 | 1722–1727 | 215–225 | 446–448 | 2563–2651 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.21.47 | 301–304 | 299–304 | 703–803 | 351–357 | 358 | 944–992 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.48 | 291–297 | 299–304 | 299–304 | 332–334 | 343 | 343 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.47 | 332–343 | 323–334 | 333–344 | 389–399 | 381–387 | 390–398 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g0b1.json) | tools v1.21.51 | 606–626 | 604–624 | 553–569 | 736–766 | 730–758 | 673–697 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 320 | 198 | 828 | 374 | 250 | 1150 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 428–429 | 626–654 | 2606–2904 | 503–509 | 761–773 | 3281–3473 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 394–399 | 594–621 | 2574–2871 | 470 | 722–740 | 3242–3440 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 426–432 | 629–651 | 2609–2901 | 503–509 | 761–773 | 3281–3473 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 428–429 | 626–654 | 2606–2904 | 503–509 | 761–773 | 3281–3473 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | tools v1.21.48 | 695–699 | 1134–1151 | 5545–5696 | 819–825 | 1408–1416 | 7257–7399 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 198–204 | 252–258 | 792–798 | 234–236 | 324–326 | 1224–1226 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 179–187 | 278–286 | 1268–1276 | 216–220 | 369–373 | 1899–1903 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.47 | 359–366 | 458–463 | 1448–1453 | 422–428 | 575–581 | 2105–2111 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.21.48 | 257–263 | 347–353 | 1247–1253 | 298–302 | 442–446 | 1882–1886 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 918–941 | 1161–1230 | 3591–4110 | 1045 | 1432–1450 | 5302–5500 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.21.48 | 187–192 | 394–399 | 2464–2469 | 228–238 | 543–553 | 3693–3703 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.21.47 | 255–260 | 341–359 | 1151–1349 | 298 | 421–425 | 1591–1685 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.48 | 291–297 | 299–304 | 299–304 | 332–334 | 343 | 343 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.47 | 332–343 | 333–344 | 333–344 | 389–399 | 390–400 | 390–398 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g0b1.json) | tools v1.21.51 | 606–626 | 551–561 | 549–567 | 736–766 | 673–693 | 669–697 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 136 | 262 | 1522 | 164 | 344 | 2144 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 423–426 | 1045–1048 | 1045–1048 | 500–508 | 1196–1218 | 1196–1218 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 360–361 | 773–781 | 773–781 | 420–430 | 909–911 | 909–911 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 423–426 | 1085–1091 | 1085–1091 | 500–508 | 1244–1264 | 1244–1264 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 421–428 | 896–904 | 896–904 | 502–506 | 1042–1044 | 1042–1044 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 165–167 | 165–167 | 165–167 | 185–195 | 185–195 | 185–195 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 44–48 | 44–48 | 44–48 | 49–55 | 49–55 | 49–55 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.47 | 260–261 | 262–263 | 262–263 | 302 | 305 | 305 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.21.48 | 194–198 | 194–198 | 194–198 | 221–229 | 221–229 | 221–229 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 612–616 | 760–769 | 760–769 | 684–694 | 870–880 | 870–880 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.21.48 | 46–48 | 46–48 | 46–48 | 55–57 | 55–57 | 55–57 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.21.47 | 148–150 | 148–150 | 148–150 | 170–172 | 170–172 | 170–172 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.48 | 153–160 | 153–160 | 153–160 | 175–185 | 175–185 | 175–185 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.47 | 125–126 | 125–126 | 125–126 | 152–154 | 152–154 | 152–154 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g0b1.json) | tools v1.21.51 | 265–271 | 265–271 | 265–271 | 326–338 | 326–338 | 326–338 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 85 | 269 | 269 | 107 | 320 | 320 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 423–426 | 238–239 | 238–239 | 500–508 | 283–287 | 283–287 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 360–361 | 238–239 | 238–239 | 420–430 | 283–287 | 283–287 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 423–426 | 238–239 | 238–239 | 500–508 | 283–287 | 283–287 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 421–428 | 238–239 | 238–239 | 502–506 | 285 | 285 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 165–167 | 165–167 | 165–167 | 185–195 | 185–195 | 185–195 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 44–48 | 44–48 | 44–48 | 49–55 | 49–55 | 49–55 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.47 | 260–261 | 262–263 | 262–263 | 302 | 305 | 305 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.21.48 | 194–198 | 264–269 | 939–944 | 221–229 | 331–335 | 1366–1370 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 612–616 | 274–276 | 634–636 | 684–694 | 321–333 | 861–963 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.21.48 | 46–48 | 86–88 | 446–448 | 55–57 | 115–127 | 655–757 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.21.47 | 148–150 | 180–182 | 496–498 | 170–172 | 221–225 | 673–723 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.48 | 153–160 | 154–155 | 154–155 | 175–185 | 178–184 | 178–184 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.47 | 125–126 | 114–118 | 69 | 152–154 | 143 | 83–85 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g0b1.json) | tools v1.21.51 | 265–271 | 263–269 | 241–246 | 326–338 | 318–332 | 296–304 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 85 | 134 | 629 | 107 | 182 | 947 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 423–426 | 243–244 | 243–244 | 500–508 | 291–293 | 291–293 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 360–361 | 243–244 | 243–244 | 420–430 | 291–293 | 291–293 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 423–426 | 243–244 | 243–244 | 500–508 | 291–293 | 291–293 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 421–428 | 243–244 | 243–244 | 502–506 | 291–293 | 291–293 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 165–167 | 165–167 | 165–167 | 185–195 | 185–195 | 185–195 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 44–48 | 44–48 | 44–48 | 49–55 | 49–55 | 49–55 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.47 | 260–261 | 260–261 | 260–261 | 302 | 302 | 302 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.21.48 | 194–198 | 324–329 | 1674–1679 | 221–229 | 423–427 | 2493–2497 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 612–616 | 306–308 | 1026–1028 | 684–694 | 369–389 | 1449–1649 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.21.48 | 46–48 | 118–120 | 838–840 | 55–57 | 163–183 | 1243–1443 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.21.47 | 148–150 | 208–210 | 838–840 | 170–172 | 261–269 | 1161–1259 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.48 | 153–160 | 154–155 | 154–155 | 175–185 | 178–184 | 178–184 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.47 | 125–126 | 69 | 69 | 152–154 | 83–85 | 83–85 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g0b1.json) | tools v1.21.51 | 265–271 | 241–246 | 241–246 | 326–338 | 296–304 | 296–304 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 85 | 178 | 1168 | 107 | 250 | 1780 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 87–88 | 240–241 | 1770–1771 | 100–102 | 325–327 | 2575–2577 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.48 | 95–101 | 95–101 | 95–101 | 107–111 | 107–111 | 107–111 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1194–1207 | 1840–1851 | 1840–1851 | 1394–1396 | 2116–2130 | 2116–2130 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 941–949 | 1380–1388 | 1380–1388 | 1113–1117 | 1616–1630 | 1616–1630 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1309–1317 | 1996–2001 | 1996–2001 | 1526–1528 | 2294–2310 | 2294–2310 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 1045–1052 | 1542–1559 | 1542–1559 | 1229–1231 | 1791–1797 | 1791–1797 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | tools v1.21.48 | 391–396 | 907–928 | 4417–4618 | 452–456 | 1106–1116 | 5696–5886 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 182 | 333–335 | 1863–1865 | 209–211 | 434–436 | 2684–2686 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 920–930 | 1186–1212 | 1186–1212 | 1039–1049 | 1356–1372 | 1356–1372 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.21.47 | 302–310 | 302–310 | 302–310 | 357–359 | 357–359 | 357–359 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.48 | 481–489 | 481–489 | 481–489 | 564–580 | 564–580 | 564–580 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 177 | 360 | 360 | 207 | 424 | 424 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 191–201 | 893–957 | 7913–8517 | 217–221 | 1027–1031 | 9127–9131 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.47 | 230–237 | 230–237 | 230–237 | 269–273 | 269–273 | 269–273 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.21.48 | 107–110 | 107–110 | 107–110 | 116–118 | 116–118 | 116–118 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.21.48 | 120–130 | 120–130 | 120–130 | 134–142 | 134–142 | 134–142 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.47 | 1805–1822 | 3043–3048 | 3591–3604 | 2274–2290 | 3754–3778 | 4402–4446 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g0b1.json) | tools v1.21.51 | 321–324 | 329–338 | 329–338 | 377–383 | 391–401 | 391–401 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/stm32g0b1.json) | tools v1.21.51 | 311–315 | 1013–1070 | 8033–8630 | 357–359 | 1167–1169 | 9267–9269 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.47 | 474–493 | 476–489 | 476–489 | 569–577 | 573–577 | 573–577 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.21.48 | 328–333 | 336–341 | 336–341 | 362–368 | 374–380 | 374–380 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.21.48 | 238–244 | 247–254 | 247–254 | 267–269 | 280–284 | 280–284 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.47 | 2164–2180 | 3411–3417 | 3959–3973 | 2715–2729 | 4199–4225 | 4847–4893 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/stm32g0b1.json) | tools v1.21.51 | 1179–1188 | 1134–1156 | 1134–1156 | 1431–1439 | 1355–1391 | 1355–1391 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="sam-d20-xplained-pro-cycles" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>: cycles per call</summary>

SAM D20 Xplained Pro (ATSAMD20J18A, Cortex-M0+) at 48 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 1132–1139 | 1132–1139 | 1132–1139 | 1240 | 1240 | 1240 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 879–887 | 879–887 | 879–887 | 966 | 966 | 966 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 1173–1181 | 1173–1181 | 1173–1181 | 1280 | 1280 | 1280 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 1008–1016 | 1008–1016 | 1008–1016 | 1103 | 1103 | 1103 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | tools v1.21.48 | 656–664 | 1078–1088 | 5263–5319 | 738 | 1314 | 7095 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 192–196 | 246–250 | 786–790 | 213 | 294 | 1104 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 175–178 | 274–277 | 1264–1267 | 199 | 343 | 1783 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.47 | 340–343 | 340–343 | 340–343 | 375 | 375 | 375 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.21.48 | 229–234 | 229–234 | 229–234 | 253 | 253 | 253 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 1304–1312 | 1376–1384 | 2096–2104 | 1429 | 1537 | 2617 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.21.48 | 174–176 | 246–248 | 966–968 | 196 | 304 | 1384 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.21.47 | 280–287 | 280–287 | 280–287 | 311 | 311 | 311 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.48 | 258–267 | 258–267 | 258–267 | 293 | 293 | 293 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.47 | 321–325 | 321–325 | 321–325 | 355 | 355 | 355 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/samd20.json) | tools v1.21.51 | 612–622 | 612–622 | 612–622 | 691 | 691 | 691 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 305 | 305 | 305 | 337 | 337 | 337 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 1132–1139 | 497–504 | 1307–1314 | 1240 | 583 | 1798 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 879–887 | 470–480 | 1280–1290 | 966 | 555 | 1770 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 1173–1181 | 496–507 | 1306–1317 | 1280 | 583 | 1798 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 1008–1016 | 497–504 | 1307–1314 | 1103 | 583 | 1798 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | tools v1.21.48 | 656–664 | 1080–1090 | 5265–5321 | 738 | 1316 | 7097 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 192–196 | 246–250 | 786–790 | 213 | 294 | 1104 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 175–178 | 274–277 | 1264–1267 | 199 | 343 | 1783 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.47 | 340–343 | 395–399 | 890–894 | 375 | 455 | 1175 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.21.48 | 229–234 | 280–285 | 730–735 | 253 | 328 | 1003 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 1304–1312 | 998–1016 | 2573–2726 | 1429 | 1156 | 3496 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.21.48 | 174–176 | 322–323 | 1717–1718 | 196 | 409 | 2434 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.21.47 | 280–287 | 289–293 | 695–698 | 311 | 325 | 912 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.48 | 258–267 | 269–274 | 269–274 | 293 | 302 | 302 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.47 | 321–325 | 315–317 | 322–325 | 355 | 348 | 357 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/samd20.json) | tools v1.21.51 | 612–622 | 606–616 | 559–563 | 691 | 683 | 629 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 305 | 196 | 826 | 337 | 234 | 1089 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 409–412 | 571–577 | 2191–2197 | 451 | 694 | 3124 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 382–388 | 544–553 | 2164–2173 | 423 | 666 | 3096 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 408–415 | 570–580 | 2190–2200 | 451 | 694 | 3124 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 409–412 | 571–577 | 2191–2197 | 451 | 694 | 3124 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | tools v1.21.48 | 659–666 | 1080–1090 | 5265–5321 | 740 | 1316 | 7097 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 192–196 | 246–250 | 786–790 | 213 | 294 | 1104 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 175–178 | 274–277 | 1264–1267 | 199 | 343 | 1783 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.47 | 347–350 | 446–449 | 1436–1439 | 384 | 528 | 1968 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.21.48 | 237–242 | 327–332 | 1227–1232 | 264 | 399 | 1749 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 830–838 | 1074–1106 | 3504–3806 | 910 | 1270 | 4870 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.21.48 | 182–183 | 389–390 | 2459–2460 | 207 | 504 | 3474 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.21.47 | 242–245 | 331–334 | 1141–1144 | 266 | 386 | 1556 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.48 | 258–267 | 269–274 | 269–274 | 293 | 302 | 302 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.47 | 321–325 | 322–326 | 322–325 | 355 | 357 | 357 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/samd20.json) | tools v1.21.51 | 612–622 | 559–561 | 557–561 | 691 | 629 | 628 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 134 | 260 | 1520 | 151 | 322 | 2032 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 395–401 | 943–954 | 943–954 | 434 | 1035 | 1035 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 333–340 | 720–724 | 720–724 | 366 | 789 | 789 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 395–399 | 984–993 | 984–993 | 434 | 1075 | 1075 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 395–399 | 821–827 | 821–827 | 434 | 898 | 898 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 149–156 | 149–156 | 149–156 | 167 | 167 | 167 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 42 | 42 | 42 | 46 | 46 | 46 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.47 | 246–250 | 248–253 | 248–253 | 273 | 276 | 276 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.21.48 | 181–183 | 181–183 | 181–183 | 197 | 197 | 197 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 546–550 | 697–701 | 697–701 | 592 | 763 | 763 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.21.48 | 46 | 46 | 46 | 49 | 49 | 49 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.21.47 | 141–144 | 141–144 | 141–144 | 154 | 154 | 154 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.48 | 145–151 | 145–151 | 145–151 | 158 | 158 | 158 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.47 | 123 | 123 | 123 | 137 | 137 | 137 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/samd20.json) | tools v1.21.51 | 270 | 270 | 270 | 303 | 303 | 303 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 87 | 258 | 258 | 97 | 284 | 284 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 395–401 | 233–237 | 233–237 | 434 | 256 | 256 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 333–340 | 233–238 | 233–238 | 366 | 256 | 256 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 395–399 | 233–235 | 233–235 | 434 | 256 | 256 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 395–399 | 233–235 | 233–235 | 434 | 256 | 256 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 149–156 | 149–156 | 149–156 | 167 | 167 | 167 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 42 | 42 | 42 | 46 | 46 | 46 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.47 | 246–250 | 248–253 | 248–253 | 273 | 276 | 276 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.21.48 | 181–183 | 253–255 | 928–930 | 197 | 302 | 1292 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 546–550 | 248–252 | 608–612 | 592 | 282 | 822 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.21.48 | 46 | 86 | 446 | 49 | 109 | 649 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.21.47 | 141–144 | 182–184 | 498–500 | 154 | 205 | 657 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.48 | 145–151 | 149–151 | 149–151 | 158 | 161 | 161 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.47 | 123 | 115–117 | 69–70 | 137 | 129 | 76 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/samd20.json) | tools v1.21.51 | 270 | 264–265 | 242–243 | 303 | 295 | 272 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 87 | 134 | 629 | 97 | 167 | 887 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 395–401 | 237–240 | 237–240 | 434 | 261 | 261 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 333–340 | 238–241 | 238–241 | 366 | 261 | 261 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 395–399 | 238–239 | 238–239 | 434 | 261 | 261 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 395–399 | 238–239 | 238–239 | 434 | 261 | 261 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 149–156 | 149–156 | 149–156 | 167 | 167 | 167 |
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 42 | 42 | 42 | 46 | 46 | 46 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.47 | 246–250 | 246–250 | 246–250 | 273 | 273 | 273 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.21.48 | 181–183 | 313–315 | 1663–1665 | 197 | 390 | 2370 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 546–550 | 280–284 | 1000–1004 | 592 | 330 | 1410 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.21.48 | 46 | 118 | 838 | 49 | 157 | 1237 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.21.47 | 141–144 | 210–212 | 840–842 | 154 | 245 | 1145 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.48 | 145–151 | 149–151 | 149–151 | 158 | 161 | 161 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.47 | 123 | 69–70 | 69–70 | 137 | 76 | 76 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/samd20.json) | tools v1.21.51 | 270 | 242–243 | 242–243 | 303 | 272 | 272 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 87 | 178 | 1168 | 97 | 231 | 1671 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 84–86 | 237–239 | 1767–1769 | 93 | 309 | 2469 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.48 | 85–89 | 85–89 | 85–89 | 93 | 93 | 93 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 1100–1108 | 1673–1680 | 1673–1680 | 1205 | 1827 | 1827 |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 887–890 | 1290–1295 | 1290–1295 | 976 | 1417 | 1417 |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 1203–1209 | 1813–1824 | 1813–1824 | 1318 | 1980 | 1980 |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 973–983 | 1417–1434 | 1417–1434 | 1067 | 1552 | 1552 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | tools v1.21.48 | 370–372 | 862–865 | 4192–4195 | 398 | 1026 | 5616 |
| [embedded-coro, hard timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-htimer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 175 | 330 | 1860 | 188 | 404 | 2564 |
| [Mbed CE ticker queue (C)](../../libs/mbed-ticker/timers/mbed-ticker/configs/mbed-ticker/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 832–837 | 1089–1097 | 1089–1097 | 903 | 1191 | 1191 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.21.47 | 287–288 | 287–288 | 287–288 | 314 | 314 | 314 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.48 | 457–470 | 457–470 | 457–470 | 505 | 505 | 505 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 167 | 342 | 342 | 181 | 377 | 377 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 178–183 | 772–840 | 6712–7410 | 199 | 919 | 8119 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.47 | 217–222 | 217–222 | 217–222 | 243 | 243 | 243 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.21.48 | 91–94 | 91–94 | 91–94 | 101 | 101 | 101 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.21.48 | 108–112 | 108–112 | 108–112 | 120 | 120 | 120 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.47 | 1908–1930 | 3150–3160 | 3700–3704 | 2187 | 3566 | 4174 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/samd20.json) | tools v1.21.51 | 301–305 | 311–316 | 311–316 | 338 | 351 | 351 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [embedded-coro, soft timers (C)](../../libs/embedded-coro/timers/embedded-coro/configs/coro-timer/records/timers-2026-12-29/samd20.json) | tools v1.21.51 | 295–298 | 892–956 | 6832–7526 | 322 | 1042 | 8242 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.47 | 464–471 | 467–473 | 467–473 | 519 | 523 | 523 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.21.48 | 293–295 | 300–303 | 300–303 | 317 | 327 | 327 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.21.48 | 213–215 | 224–226 | 224–226 | 230 | 244 | 244 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.47 | 2277–2296 | 3522–3530 | 4072–4074 | 2598 | 3981 | 4589 |
| [wheel-machines (Rust)](../../libs/wheel-machines/timers/wheel-machines/configs/wheel-machines/records/timers-2026-12-30/samd20.json) | tools v1.21.51 | 1128–1133 | 1090–1104 | 1090–1104 | 1261 | 1224 | 1224 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<!-- /table:timers-cycles -->

<details id="on-the-host" markdown="1">
<summary><strong>On the host</strong>: the scenario test, and what was observed of the points not documented</summary>

On the host every library also ran the scenario test (random sequences of start, stop and time passing, with
AddressSanitizer and UndefinedBehaviorSanitizer) and the concurrency check with an interrupt at every instruction.
Every library passes every judged point there. What was observed of the points they do not document, for most of them
also in [`kinds/timers/README.md`](../../kinds/timers/README.md) ("The points not documented"):
- how late an alarm fires where no bound is documented: rtic-time up to 1 tick after it; app_timer up to
  12,283 ticks, up to 33,289 with a free-running counter (in sequences of 20,000 steps, over which the time it loses adds
  up; [its documentation names the loss](../../verify/findings/app-timer-lost-time/README.md)), and with a continuous
  counter by the end of the first service at or after it, as the others;
- the order of alarms that expire together, where none is documented: not always that of their due times with timeout.c,
  with embedded-coro's soft timers (which document an order by priority) and with app_timer except with its continuous
  counter; the others in that order;
- in S2 where the library documents nothing about calls from an interrupt: MultiTimer, lwIP, timeout.c
  and embedded-coro's soft timers lose alarms in some trials; with wheel-machines, whose calls take the wheel by
  `&mut self` (in Rust an interrupt may share it only behind a lock, and our test has none), an alarm is lost, a call
  does not return or the library panics in some; embassy-time, rtic-time and embedded-coro's hard timers showed nothing.

</details>
