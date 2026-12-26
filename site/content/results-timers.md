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

Two scenarios, each with 1, 10 and 100 alarms pending (on the Raspberry Pi Pico 2, 1 only), the cache off and on:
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
| app_timer (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 70578 trials](../../records/timers-isr/400/nrf5340/adapter_app_timer.json) (within its documentation) | [<span class="v-ok">passed</span>, 517380 trials](../../records/timers-isr/400/nrf5340/adapter_app_timer.json) (within its documentation) | 4779 / 2198 | 65 of 696 |
| app_timer, continuous counter (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 64297 trials](../../records/timers-isr/400/nrf5340/adapter_app_timer_cc.json) (within its documentation) | [<span class="v-ok">passed</span>, 444642 trials](../../records/timers-isr/400/nrf5340/adapter_app_timer_cc.json) (within its documentation) | 4720 / 2185 | 65 of 648 |
| app_timer, free-running counter (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 70856 trials](../../records/timers-isr/400/nrf5340/adapter_app_timer_fr.json) (within its documentation) | [<span class="v-ok">passed</span>, 518580 trials](../../records/timers-isr/400/nrf5340/adapter_app_timer_fr.json) (within its documentation) | 4779 / 2198 | 65 of 719 |
| app_timer, reconfigured without stopping (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 68880 trials](../../records/timers-isr/400/nrf5340/adapter_app_timer_rw.json) (within its documentation) | [<span class="v-ok">passed</span>, 487758 trials](../../records/timers-isr/400/nrf5340/adapter_app_timer_rw.json) (within its documentation) | 4770 / 2198 | 65 of 675 |
| Contiki-NG ctimer (C) | tools v1.20.0 | not applicable (the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts") | not applicable (“It is not safe to manipulate callback timers within an interrupt context”) | not applicable | not applicable |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.20.0 | [<span class="v-ok">passed</span>, 40821 trials](../../records/timers-isr/400/nrf5340/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 6084 / 2779 | 12 of 317 |
| equeue (C) | tools v1.21.7 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 284724 trials](../../records/timers-isr/400/nrf5340/adapter_equeue.json) (within its documentation) | – | 91 of 442 |
| lwIP timeouts, NO_SYS (C) | tools v1.19.0 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| MultiTimer (C) | tools v1.19.0 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| NuttX watchdog timers (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 22023 trials](../../records/timers-isr/400/nrf5340/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 134280 trials](../../records/timers-isr/400/nrf5340/adapter_nuttx.json) (within its documentation) | 2953 / 1054 | 46 of 228 |
| RIOT ztimer (C) | tools v1.21.42 | [<span class="v-ok">passed</span>, 74450 trials](../../records/timers-isr/400/nrf5340/adapter_riot_ztimer.json) (within its documentation) | not applicable (nothing about calling ztimer_set or ztimer_remove from an interrupt) | 3556 / 1297 | 32 of 338 |
| rtic-time timer queue (Rust) | tools v1.19.1 | [<span class="v-ok">passed</span>, 34454 trials](../../records/timers-isr/400/nrf5340/adapter_rtic.json) (within its documentation) | not applicable (nothing about awaiting or dropping a delay in an interrupt) | 1153 / 675 | 95 of 1420 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 28812 trials](../../records/timers-isr/400/nrf5340/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 170370 trials](../../records/timers-isr/400/nrf5340/adapter_threadx.json) (within its documentation) | 226 / 73 | 25 of 381 |
| timeout.c, timing wheel (C) | tools v1.21.6 | not applicable (the expired timeouts are taken by timeouts_get, which the caller runs (the main loop)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| broken: interrupts on one store early (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 2612 of 48068 trials](../../records/timers-isr/400/nrf5340/adapter_broken_unmask.json) (our control) | not applicable (a control of S1's path only) | 2294 / 1354 | 29 of 180 |
| reference sorted list, interrupts off (ours; not a library) | tools v1.2 | [<span class="v-ok">passed</span>, 48126 trials](../../records/timers-isr/400/nrf5340/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 289914 trials](../../records/timers-isr/400/nrf5340/adapter_ref_primask.json) (ours) | 2484 / 1359 | 14 of 180 |
| reference sorted list, no lock (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 966 of 44002 trials](../../records/timers-isr/400/nrf5340/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 1660 of 265128 trials](../../records/timers-isr/400/nrf5340/adapter_ref.json) (our control) | – | 82 of 170 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="raspberry-pi-pico-2-h" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: the interrupt sweep</summary>

Raspberry Pi Pico 2 H (RP2350A, core 0, Cortex-M33) at 150 MHz; the sweep at 1 pending alarm only, the cache off and on; bundle 400.

On this board the sweep is at 1 pending alarm only: with the cache off its code runs from the QSPI flash, and the full sweep would take days ([method](method-timers.md)).

The longest wait of an interrupt and the instructions reached are over all trials of the series' run on this board, the trials of a scenario not shown for that library included.

| Configuration | Tools | Timer interrupt runs the expiry (S1) | Interrupt starts or stops an alarm (S2) | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| app_timer (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 122898 trials](../../records/timers-isr/400/rp2350/adapter_app_timer.json) (within its documentation) | [<span class="v-ok">passed</span>, 1145820 trials](../../records/timers-isr/400/rp2350/adapter_app_timer.json) (within its documentation) | 22165 / 580 | 65 of 696 |
| app_timer, continuous counter (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 106602 trials](../../records/timers-isr/400/rp2350/adapter_app_timer_cc.json) (within its documentation) | [<span class="v-ok">passed</span>, 899748 trials](../../records/timers-isr/400/rp2350/adapter_app_timer_cc.json) (within its documentation) | 15256 / 407 | 65 of 648 |
| app_timer, free-running counter (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 122904 trials](../../records/timers-isr/400/rp2350/adapter_app_timer_fr.json) (within its documentation) | [<span class="v-ok">passed</span>, 1145856 trials](../../records/timers-isr/400/rp2350/adapter_app_timer_fr.json) (within its documentation) | 22165 / 580 | 65 of 719 |
| app_timer, reconfigured without stopping (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 122898 trials](../../records/timers-isr/400/rp2350/adapter_app_timer_rw.json) (within its documentation) | [<span class="v-ok">passed</span>, 1077084 trials](../../records/timers-isr/400/rp2350/adapter_app_timer_rw.json) (within its documentation) | 19450 / 493 | 65 of 675 |
| Contiki-NG ctimer (C) | tools v1.20.0 | not applicable (the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts") | not applicable (“It is not safe to manipulate callback timers within an interrupt context”) | not applicable | not applicable |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.20.0 | [<span class="v-ok">passed</span>, 41913 trials](../../records/timers-isr/400/rp2350/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 11906 / 367 | 12 of 317 |
| equeue (C) | tools v1.21.7 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 528900 trials](../../records/timers-isr/400/rp2350/adapter_equeue.json) (within its documentation) | – | 91 of 442 |
| lwIP timeouts, NO_SYS (C) | tools v1.19.0 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| MultiTimer (C) | tools v1.19.0 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| NuttX watchdog timers (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 43481 trials](../../records/timers-isr/400/rp2350/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 284532 trials](../../records/timers-isr/400/rp2350/adapter_nuttx.json) (within its documentation) | 5846 / 148 | 46 of 228 |
| RIOT ztimer (C) | tools v1.21.42 | [<span class="v-ok">passed</span>, 131212 trials](../../records/timers-isr/400/rp2350/adapter_riot_ztimer.json) (within its documentation) | not applicable (nothing about calling ztimer_set or ztimer_remove from an interrupt) | 8743 / 232 | 30 of 338 |
| rtic-time timer queue (Rust) | tools v1.19.1 | [<span class="v-ok">passed</span>, 65404 trials](../../records/timers-isr/400/rp2350/adapter_rtic.json) (within its documentation) | not applicable (nothing about awaiting or dropping a delay in an interrupt) | 1150 / 30 | 95 of 1420 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 76178 trials](../../records/timers-isr/400/rp2350/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 459720 trials](../../records/timers-isr/400/rp2350/adapter_threadx.json) (within its documentation) | 2219 / 162 | 25 of 381 |
| timeout.c, timing wheel (C) | tools v1.21.6 | not applicable (the expired timeouts are taken by timeouts_get, which the caller runs (the main loop)) | not applicable (nothing about interrupts) | not applicable | not applicable |
| broken: interrupts on one store early (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 14934 of 65226 trials](../../records/timers-isr/400/rp2350/adapter_broken_unmask.json) (our control) | not applicable (a control of S1's path only) | 2393 / 154 | 31 of 180 |
| reference sorted list, interrupts off (ours; not a library) | tools v1.2 | [<span class="v-ok">passed</span>, 65806 trials](../../records/timers-isr/400/rp2350/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 425232 trials](../../records/timers-isr/400/rp2350/adapter_ref_primask.json) (ours) | 6541 / 160 | 14 of 180 |
| reference sorted list, no lock (our control) | tools v1.2 | [<span class="v-ok">caught</span> in 5182 of 54594 trials](../../records/timers-isr/400/rp2350/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 7718 of 357828 trials](../../records/timers-isr/400/rp2350/adapter_ref.json) (our control) | – | 77 of 170 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="nucleo-g474re" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: the interrupt sweep</summary>

NUCLEO-G474RE (STM32G474RET6, Cortex-M4F) at 170 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

The longest wait of an interrupt and the instructions reached are over all trials of the series' run on this board, the trials of a scenario not shown for that library included.

| Configuration | Tools | Timer interrupt runs the expiry (S1) | Interrupt starts or stops an alarm (S2) | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| app_timer (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 68512 trials](../../records/timers-isr/400/stm32g474/adapter_app_timer.json) (within its documentation) | [<span class="v-ok">passed</span>, 496140 trials](../../records/timers-isr/400/stm32g474/adapter_app_timer.json) (within its documentation) | 4452 / 2607 | 64 of 698 |
| app_timer, continuous counter (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 63896 trials](../../records/timers-isr/400/stm32g474/adapter_app_timer_cc.json) (within its documentation) | [<span class="v-ok">passed</span>, 439572 trials](../../records/timers-isr/400/stm32g474/adapter_app_timer_cc.json) (within its documentation) | 4420 / 2579 | 64 of 649 |
| app_timer, free-running counter (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 68708 trials](../../records/timers-isr/400/stm32g474/adapter_app_timer_fr.json) (within its documentation) | [<span class="v-ok">passed</span>, 497316 trials](../../records/timers-isr/400/stm32g474/adapter_app_timer_fr.json) (within its documentation) | 4452 / 2607 | 64 of 719 |
| app_timer, reconfigured without stopping (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 67698 trials](../../records/timers-isr/400/stm32g474/adapter_app_timer_rw.json) (within its documentation) | [<span class="v-ok">passed</span>, 473580 trials](../../records/timers-isr/400/stm32g474/adapter_app_timer_rw.json) (within its documentation) | 4452 / 2607 | 64 of 677 |
| Contiki-NG ctimer (C) | tools v1.20.0 | not applicable (the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts") | not applicable (“It is not safe to manipulate callback timers within an interrupt context”) | not applicable | not applicable |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.20.0 | [<span class="v-ok">passed</span>, 41916 trials](../../records/timers-isr/400/stm32g474/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 6020 / 3227 | 11 of 317 |
| equeue (C) | tools v1.21.7 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 272664 trials](../../records/timers-isr/400/stm32g474/adapter_equeue.json) (within its documentation) | – | 90 of 443 |
| lwIP timeouts, NO_SYS (C) | tools v1.19.0 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| MultiTimer (C) | tools v1.19.0 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| NuttX watchdog timers (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 21524 trials](../../records/timers-isr/400/stm32g474/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 128622 trials](../../records/timers-isr/400/stm32g474/adapter_nuttx.json) (within its documentation) | 2631 / 1301 | 46 of 228 |
| RIOT ztimer (C) | tools v1.21.42 | [<span class="v-ok">passed</span>, 74360 trials](../../records/timers-isr/400/stm32g474/adapter_riot_ztimer.json) (within its documentation) | not applicable (nothing about calling ztimer_set or ztimer_remove from an interrupt) | 3080 / 1652 | 31 of 338 |
| rtic-time timer queue (Rust) | tools v1.19.1 | [<span class="v-ok">passed</span>, 37210 trials](../../records/timers-isr/400/stm32g474/adapter_rtic.json) (within its documentation) | not applicable (nothing about awaiting or dropping a delay in an interrupt) | 1199 / 825 | 92 of 1415 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 28406 trials](../../records/timers-isr/400/stm32g474/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 157776 trials](../../records/timers-isr/400/stm32g474/adapter_threadx.json) (within its documentation) | 197 / 122 | 25 of 381 |
| timeout.c, timing wheel (C) | tools v1.21.6 | not applicable (the expired timeouts are taken by timeouts_get, which the caller runs (the main loop)) | not applicable (nothing about interrupts) | not applicable | not applicable |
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
| app_timer (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 75330 trials](../../records/timers-isr/400/stm32h723/adapter_app_timer.json) (within its documentation) | [<span class="v-ok">passed</span>, 547968 trials](../../records/timers-isr/400/stm32h723/adapter_app_timer.json) (within its documentation) | 5480 / 1238 | 56 of 697 |
| app_timer, continuous counter (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 67488 trials](../../records/timers-isr/400/stm32h723/adapter_app_timer_cc.json) (within its documentation) | [<span class="v-ok">passed</span>, 474888 trials](../../records/timers-isr/400/stm32h723/adapter_app_timer_cc.json) (within its documentation) | 5414 / 1226 | 58 of 645 |
| app_timer, free-running counter (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 74458 trials](../../records/timers-isr/400/stm32h723/adapter_app_timer_fr.json) (within its documentation) | [<span class="v-ok">passed</span>, 542760 trials](../../records/timers-isr/400/stm32h723/adapter_app_timer_fr.json) (within its documentation) | 5480 / 1238 | 56 of 717 |
| app_timer, reconfigured without stopping (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 70788 trials](../../records/timers-isr/400/stm32h723/adapter_app_timer_rw.json) (within its documentation) | [<span class="v-ok">passed</span>, 498888 trials](../../records/timers-isr/400/stm32h723/adapter_app_timer_rw.json) (within its documentation) | 5476 / 1248 | 56 of 677 |
| Contiki-NG ctimer (C) | tools v1.20.0 | not applicable (the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts") | not applicable (“It is not safe to manipulate callback timers within an interrupt context”) | not applicable | not applicable |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.20.0 | [<span class="v-ok">passed</span>, 33678 trials](../../records/timers-isr/400/stm32h723/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 5450 / 1532 | 8 of 332 |
| equeue (C) | tools v1.21.7 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 309984 trials](../../records/timers-isr/400/stm32h723/adapter_equeue.json) (within its documentation) | – | 71 of 446 |
| lwIP timeouts, NO_SYS (C) | tools v1.19.0 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| MultiTimer (C) | tools v1.19.0 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| NuttX watchdog timers (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 18275 trials](../../records/timers-isr/400/stm32h723/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 112296 trials](../../records/timers-isr/400/stm32h723/adapter_nuttx.json) (within its documentation) | 744 / 652 | 40 of 230 |
| RIOT ztimer (C) | tools v1.21.42 | [<span class="v-ok">passed</span>, 63922 trials](../../records/timers-isr/400/stm32h723/adapter_riot_ztimer.json) (within its documentation) | not applicable (nothing about calling ztimer_set or ztimer_remove from an interrupt) | 1434 / 683 | 24 of 325 |
| rtic-time timer queue (Rust) | tools v1.19.1 | [<span class="v-ok">passed</span>, 40394 trials](../../records/timers-isr/400/stm32h723/adapter_rtic.json) (within its documentation) | not applicable (nothing about awaiting or dropping a delay in an interrupt) | 1396 / 448 | 73 of 1434 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 33288 trials](../../records/timers-isr/400/stm32h723/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 197208 trials](../../records/timers-isr/400/stm32h723/adapter_threadx.json) (within its documentation) | 298 / 76 | 19 of 384 |
| timeout.c, timing wheel (C) | tools v1.21.6 | not applicable (the expired timeouts are taken by timeouts_get, which the caller runs (the main loop)) | not applicable (nothing about interrupts) | not applicable | not applicable |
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
| app_timer (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 74968 trials](../../records/timers-isr/400/stm32g0b1/adapter_app_timer.json) (within its documentation) | [<span class="v-ok">passed</span>, 535176 trials](../../records/timers-isr/400/stm32g0b1/adapter_app_timer.json) (within its documentation) | 5428 / 3893 | 84 of 867 |
| app_timer, continuous counter (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 70347 trials](../../records/timers-isr/400/stm32g0b1/adapter_app_timer_cc.json) (within its documentation) | [<span class="v-ok">passed</span>, 475884 trials](../../records/timers-isr/400/stm32g0b1/adapter_app_timer_cc.json) (within its documentation) | 5404 / 3857 | 84 of 806 |
| app_timer, free-running counter (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 74972 trials](../../records/timers-isr/400/stm32g0b1/adapter_app_timer_fr.json) (within its documentation) | [<span class="v-ok">passed</span>, 535200 trials](../../records/timers-isr/400/stm32g0b1/adapter_app_timer_fr.json) (within its documentation) | 5428 / 3893 | 84 of 893 |
| app_timer, reconfigured without stopping (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 73576 trials](../../records/timers-isr/400/stm32g0b1/adapter_app_timer_rw.json) (within its documentation) | [<span class="v-ok">passed</span>, 511704 trials](../../records/timers-isr/400/stm32g0b1/adapter_app_timer_rw.json) (within its documentation) | 5426 / 3888 | 84 of 847 |
| Contiki-NG ctimer (C) | tools v1.20.0 | not applicable (the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts") | not applicable (“It is not safe to manipulate callback timers within an interrupt context”) | not applicable | not applicable |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.20.0 | [<span class="v-ok">passed</span>, 54522 trials](../../records/timers-isr/400/stm32g0b1/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 7464 / 5753 | 12 of 370 |
| equeue (C) | tools v1.21.7 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 251280 trials](../../records/timers-isr/400/stm32g0b1/adapter_equeue.json) (within its documentation) | – | 117 of 535 |
| lwIP timeouts, NO_SYS (C) | tools v1.19.0 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| MultiTimer (C) | tools v1.19.0 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| NuttX watchdog timers (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 22594 trials](../../records/timers-isr/400/stm32g0b1/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 138048 trials](../../records/timers-isr/400/stm32g0b1/adapter_nuttx.json) (within its documentation) | 2913 / 1896 | 62 of 305 |
| RIOT ztimer (C) | tools v1.21.42 | [<span class="v-ok">passed</span>, 69338 trials](../../records/timers-isr/400/stm32g0b1/adapter_riot_ztimer.json) (within its documentation) | not applicable (nothing about calling ztimer_set or ztimer_remove from an interrupt) | 2351 / 1674 | 35 of 350 |
| rtic-time timer queue (Rust) | tools v1.19.1 | [<span class="v-ok">passed</span>, 36752 trials](../../records/timers-isr/400/stm32g0b1/adapter_rtic.json) (within its documentation) | not applicable (nothing about awaiting or dropping a delay in an interrupt) | 1350 / 945 | 104 of 1781 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 26282 trials](../../records/timers-isr/400/stm32g0b1/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 156252 trials](../../records/timers-isr/400/stm32g0b1/adapter_threadx.json) (within its documentation) | 157 / 131 | 31 of 489 |
| timeout.c, timing wheel (C) | tools v1.21.6 | not applicable (the expired timeouts are taken by timeouts_get, which the caller runs (the main loop)) | not applicable (nothing about interrupts) | not applicable | not applicable |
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
| app_timer (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 68532 trials](../../records/timers-isr/400/samd20/adapter_app_timer.json) (within its documentation) | [<span class="v-ok">passed</span>, 485328 trials](../../records/timers-isr/400/samd20/adapter_app_timer.json) (within its documentation) | 4992 / 3576 | 84 of 867 |
| app_timer, continuous counter (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 64797 trials](../../records/timers-isr/401/samd20/adapter_app_timer_cc.json) (within its documentation) | [<span class="v-ok">passed</span>, 434820 trials](../../records/timers-isr/401/samd20/adapter_app_timer_cc.json) (within its documentation) | 4976 / 3560 | 84 of 806 |
| app_timer, free-running counter (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 68496 trials](../../records/timers-isr/401/samd20/adapter_app_timer_fr.json) (within its documentation) | [<span class="v-ok">passed</span>, 485112 trials](../../records/timers-isr/401/samd20/adapter_app_timer_fr.json) (within its documentation) | 4992 / 3576 | 84 of 893 |
| app_timer, reconfigured without stopping (C) | tools v1.21.18 | [<span class="v-ok">passed</span>, 67394 trials](../../records/timers-isr/401/samd20/adapter_app_timer_rw.json) (within its documentation) | [<span class="v-ok">passed</span>, 465540 trials](../../records/timers-isr/401/samd20/adapter_app_timer_rw.json) (within its documentation) | 4992 / 3576 | 84 of 847 |
| Contiki-NG ctimer (C) | tools v1.20.0 | not applicable (the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts") | not applicable (“It is not safe to manipulate callback timers within an interrupt context”) | not applicable | not applicable |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.20.0 | [<span class="v-ok">passed</span>, 51453 trials](../../records/timers-isr/400/samd20/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 7161 / 5384 | 12 of 370 |
| equeue (C) | tools v1.21.7 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 233748 trials](../../records/timers-isr/401/samd20/adapter_equeue.json) (within its documentation) | – | 117 of 535 |
| lwIP timeouts, NO_SYS (C) | tools v1.19.0 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| MultiTimer (C) | tools v1.19.0 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| NuttX watchdog timers (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 20949 trials](../../records/timers-isr/400/samd20/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 127854 trials](../../records/timers-isr/400/samd20/adapter_nuttx.json) (within its documentation) | 2704 / 1899 | 62 of 305 |
| RIOT ztimer (C) | tools v1.21.42 | [<span class="v-ok">passed</span>, 64208 trials](../../records/timers-isr/400/samd20/adapter_riot_ztimer.json) (within its documentation) | not applicable (nothing about calling ztimer_set or ztimer_remove from an interrupt) | 2285 / 1643 | 35 of 350 |
| rtic-time timer queue (Rust) | tools v1.19.1 | [<span class="v-ok">passed</span>, 34786 trials](../../records/timers-isr/400/samd20/adapter_rtic.json) (within its documentation) | not applicable (nothing about awaiting or dropping a delay in an interrupt) | 1343 / 949 | 104 of 1781 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 23694 trials](../../records/timers-isr/400/samd20/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 140880 trials](../../records/timers-isr/400/samd20/adapter_threadx.json) (within its documentation) | 135 / 119 | 31 of 489 |
| timeout.c, timing wheel (C) | tools v1.21.6 | not applicable (the expired timeouts are taken by timeouts_get, which the caller runs (the main loop)) | not applicable (nothing about interrupts) | not applicable | not applicable |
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
| app_timer (C) | C2 | nothing stated: never early is judged | app_timer_api.h at 56f1c98 (no statement) | judged |
| app_timer (C) | C2a | no bound on lateness; by default "the time between app_timer reading the counter and the counter restarting can't be measured, and is lost", and "it makes all running timers later by that much each time (it adds up, for as long as any timers are running ...)"; "Any time between the target count being reached and app_timer_target_count_reached running (e.g. interrupt latency) is not counted, and is lost"; a handler that runs longer than max_count "may cause future timer instances to expire at unexpected times" | README.rst:49-54, 112-115, app_timer_api.h:311-315 at 56f1c98 | observed |
| app_timer (C) | C3 | nothing stated | app_timer_api.h, README.rst at 56f1c98 (no statement) | observed |
| app_timer (C) | stop's answer | app_timer_stop: "@return #APP_TIMER_OK if successful"; not whether it was pending | app_timer_api.h:345-350 at 56f1c98 | not applicable (the adapter gives no answer) |
| app_timer (C) | S1 | app_timer_target_count_reached: "call this function inside the interrupt handler for expiration of the timer/counter" | app_timer_api.h:297-301 at 56f1c98 | within its documentation |
| app_timer (C) | S2 | 'app_timer_start'/'app_timer_stop' "in higher-priority interrupt contexts", protected by set_interrupts_enabled | app_timer_api.h:260-263 at 56f1c98 | within its documentation |
| app_timer, continuous counter (C) | C2 | nothing stated: never early is judged | app_timer_api.h at 56f1c98 (no statement) | judged |
| app_timer, continuous counter (C) | C2a | no bound on lateness; with APP_TIMER_CONTINUOUS_COUNTER, "app_timer will keep track of time without losing any counts, so timers don't get later over time"; a handler that runs longer than max_count "may cause future timer instances to expire at unexpected times" | README.rst:141-142, app_timer_api.h:311-315 at 56f1c98 | observed |
| app_timer, continuous counter (C) | C3 | nothing stated | app_timer_api.h, README.rst at 56f1c98 (no statement) | observed |
| app_timer, continuous counter (C) | stop's answer | app_timer_stop: "@return #APP_TIMER_OK if successful"; not whether it was pending | app_timer_api.h:345-350 at 56f1c98 | not applicable (the adapter gives no answer) |
| app_timer, continuous counter (C) | S1 | app_timer_target_count_reached: "call this function inside the interrupt handler for expiration of the timer/counter" | app_timer_api.h:297-301 at 56f1c98 | within its documentation |
| app_timer, continuous counter (C) | S2 | 'app_timer_start'/'app_timer_stop' "in higher-priority interrupt contexts", protected by set_interrupts_enabled | app_timer_api.h:260-263 at 56f1c98 | within its documentation |
| app_timer, free-running counter (C) | C2 | nothing stated: never early is judged | app_timer_api.h at 56f1c98 (no statement) | judged |
| app_timer, free-running counter (C) | C2a | no bound on lateness; with APP_TIMER_FREERUNNING_COUNTER, app_timer "will instead read the counter when a timer expires, so that the time until app_timer_target_count_reached runs is also counted", and "the time between reading the counter and it restarting is still lost"; a handler that runs longer than max_count "may cause future timer instances to expire at unexpected times" | README.rst:117-119, 121-123, app_timer_api.h:311-315 at 56f1c98 | observed |
| app_timer, free-running counter (C) | C3 | nothing stated | app_timer_api.h, README.rst at 56f1c98 (no statement) | observed |
| app_timer, free-running counter (C) | stop's answer | app_timer_stop: "@return #APP_TIMER_OK if successful"; not whether it was pending | app_timer_api.h:345-350 at 56f1c98 | not applicable (the adapter gives no answer) |
| app_timer, free-running counter (C) | S1 | app_timer_target_count_reached: "call this function inside the interrupt handler for expiration of the timer/counter" | app_timer_api.h:297-301 at 56f1c98 | within its documentation |
| app_timer, free-running counter (C) | S2 | 'app_timer_start'/'app_timer_stop' "in higher-priority interrupt contexts", protected by set_interrupts_enabled | app_timer_api.h:260-263 at 56f1c98 | within its documentation |
| app_timer, reconfigured without stopping (C) | C2 | nothing stated: never early is judged | app_timer_api.h at 56f1c98 (no statement) | judged |
| app_timer, reconfigured without stopping (C) | C2a | no bound on lateness; with APP_TIMER_RECONFIG_WITHOUT_STOPPING, the counter "will not be stopped to set a new timer period"; "by default, the hardware model is allowed to reset the counter when a new period is set, so the time between app_timer reading the counter and the counter restarting can't be measured, and is lost"; a handler that runs longer than max_count "may cause future timer instances to expire at unexpected times" | README.rst:49-51, 200, app_timer_api.h:311-315 at 56f1c98 | observed |
| app_timer, reconfigured without stopping (C) | C3 | nothing stated | app_timer_api.h, README.rst at 56f1c98 (no statement) | observed |
| app_timer, reconfigured without stopping (C) | stop's answer | app_timer_stop: "@return #APP_TIMER_OK if successful"; not whether it was pending | app_timer_api.h:345-350 at 56f1c98 | not applicable (the adapter gives no answer) |
| app_timer, reconfigured without stopping (C) | S1 | app_timer_target_count_reached: "call this function inside the interrupt handler for expiration of the timer/counter" | app_timer_api.h:297-301 at 56f1c98 | within its documentation |
| app_timer, reconfigured without stopping (C) | S2 | 'app_timer_start'/'app_timer_stop' "in higher-priority interrupt contexts", protected by set_interrupts_enabled | app_timer_api.h:260-263 at 56f1c98 | within its documentation |
| Contiki-NG ctimer (C) | C2 | timer_expired: (clock_time() - start) >= interval; ctimer "calls a specified C function when a ctimer expires" | os/sys/ctimer.h:49-50 at 4ccd1a3 | judged |
| Contiki-NG ctimer (C) | C2a | no bound on how late stated | os/sys/ctimer.h, os/sys/etimer.h at 4ccd1a3 (no statement) | observed |
| Contiki-NG ctimer (C) | C3 | nothing stated (etimer_process posts expired timers in its list's order, the last set first: os/sys/etimer.c:170-171) | os/sys/ctimer.h, os/sys/etimer.h at 4ccd1a3 (no statement) | observed |
| Contiki-NG ctimer (C) | stop's answer | ctimer_stop returns nothing | os/sys/ctimer.h at 4ccd1a3 | not applicable (no answer) |
| Contiki-NG ctimer (C) | S1 | the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts" | os/sys/etimer.h:221-230 at 4ccd1a3 | not applicable |
| Contiki-NG ctimer (C) | S2 | “It is not safe to manipulate callback timers within an interrupt context” | os/sys/ctimer.h:52 at 4ccd1a3 | outside its documentation |
| embassy-time-queue-utils, generic queue (Rust) | C2 | next_expiration wakes the timers whose time is at or before now (timer.at <= now) | embassy-time-queue-utils/src/queue_generic.rs:90 at 58979ca | judged |
| embassy-time-queue-utils, generic queue (Rust) | C2a | next_expiration "Dequeues expired timers and returns the next alarm time"; no bound on how late | embassy-time-queue-utils/src/queue_generic.rs:83 at 58979ca | observed |
| embassy-time-queue-utils, generic queue (Rust) | C3 | nothing stated (expired timers are woken in the order of the queue's vector, with swap_remove) | embassy-time-queue-utils/src/queue_generic.rs at 58979ca (no statement) | observed |
| embassy-time-queue-utils, generic queue (Rust) | stop's answer | no stop: the queue has no way to remove a waker; C4 does not apply | embassy-time-queue-utils/src/queue_generic.rs at 58979ca | not applicable (no stop) |
| embassy-time-queue-utils, generic queue (Rust) | S1 | the driver's queue "protected by an appropriate mutex (e.g. critical_section::Mutex)"; schedule_wake and the alarm in it | embassy-time-driver/src/lib.rs:42-85 at 58979ca | within its documentation |
| embassy-time-queue-utils, generic queue (Rust) | S2 | nothing about calling schedule_wake from an interrupt | embassy-time-driver/src/lib.rs at 58979ca (no statement) | outside its documentation |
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
| MultiTimer (C) | C2 | nothing stated: never early is judged | MultiTimer.h at 78a829f (no statement) | judged |
| MultiTimer (C) | C2a | multiTimerYield: "Check the timer expried and call callback"; no bound on how late | MultiTimer.h:73 at 78a829f | observed |
| MultiTimer (C) | C3 | nothing stated | MultiTimer.h, README.md at 78a829f (no statement) | observed |
| MultiTimer (C) | stop's answer | multiTimerStop: "0: success, -1: fail"; not whether it was pending | MultiTimer.h:65-69 at 78a829f | not applicable (the adapter gives no answer) |
| MultiTimer (C) | S1 | the callback runs in multiTimerYield, in the main loop | README.md:48 at 78a829f | not applicable |
| MultiTimer (C) | S2 | nothing about interrupts | MultiTimer.h, README.md at 78a829f (no statement) | outside its documentation |
| NuttX watchdog timers (C) | C2 | wd_start: called "after the specified number of ticks has elapsed" | include/nuttx/wdog.h:151-153 at 4268617 | judged |
| NuttX watchdog timers (C) | C2a | no bound on how late stated | include/nuttx/wdog.h at 4268617 (no statement) | observed |
| NuttX watchdog timers (C) | C3 | nothing stated in the interface (wd_insert, internal: "sorted in increasing order of expiration absolute time") | include/nuttx/wdog.h at 4268617 (no statement); sched/wdog/wd_start.c:172 | observed |
| NuttX watchdog timers (C) | stop's answer | wd_cancel: "Zero (OK) is returned on success"; not what it returns for an idle watchdog | sched/wdog/wd_cancel.c:56 at 4268617 | observed |
| NuttX watchdog timers (C) | S1 | the function "will be called from the interrupt level" | include/nuttx/wdog.h:152-153 at 4268617 | within its documentation |
| NuttX watchdog timers (C) | S2 | “Watchdog timers may be started from the interrupt level ... may be canceled from the interrupt level” | include/nuttx/wdog.h:154 and sched/wdog/wd_cancel.c:50 at 4268617 | within its documentation |
| RIOT ztimer (C) | C2 | "ztimer *should* wait \"at least\" the specified timeout"; "expect +-1 clock tick systemic inaccuracy": up to one tick early | sys/include/ztimer.h:232-235 at 78acd33 | judged (one tick early allowed) |
| RIOT ztimer (C) | C2a | the same: up to one tick late | sys/include/ztimer.h:234-235 at 78acd33 | judged (one tick) |
| RIOT ztimer (C) | C3 | nothing stated | sys/include/ztimer.h at 78acd33 (no statement) | observed |
| RIOT ztimer (C) | stop's answer | ztimer_remove: true "The timer was removed", false "The timer fired previously or is not set" | sys/include/ztimer.h:482-485 at 78acd33 | judged |
| RIOT ztimer (C) | S1 | “the callback will be called in interrupt context” | sys/include/ztimer.h:46-48 at 78acd33 | within its documentation |
| RIOT ztimer (C) | S2 | nothing about calling ztimer_set or ztimer_remove from an interrupt | sys/include/ztimer.h at 78acd33 (no statement) | outside its documentation |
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
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-sizes/nrf5340.json) | tools v1.21.18 | 2020 | 76 | 40 | – |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-sizes/nrf5340.json) | tools v1.21.18 | 1884 | 69 | 40 | – |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-sizes/nrf5340.json) | tools v1.21.18 | 2068 | 76 | 40 | – |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-sizes/nrf5340.json) | tools v1.21.18 | 1988 | 76 | 40 | – |
| [Contiki-NG ctimer (C)](../../libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/nrf5340.json) | tools v1.20.0 | 1804 | 441 | 32 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/nrf5340.json) | tools v1.20.0 | 953 | 8 | 16 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/nrf5340.json) | tools v1.21.7 | 1152 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/nrf5340.json) | tools v1.19.0 | 512 | 25 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/nrf5340.json) | tools v1.19.0 | 376 | 8 | 24 | – |
| [NuttX watchdog timers (C)](../../libs/nuttx/timers/nuttx-wdog/configs/nuttx/records/timers-sizes/nrf5340.json) | tools v1.21.7 | 652 | 17 | 24 | – |
| [RIOT ztimer (C)](../../libs/riot/timers/riot-ztimer/configs/riot-ztimer/records/timers-sizes/nrf5340.json) | tools v1.21.42 | 844 | 24 | 16 | 12 code |
| [rtic-time timer queue (Rust)](../../libs/rtic-time/timers/rtic-time/configs/rtic/records/timers-sizes/nrf5340.json) | tools v1.19.1 | 4497 | 8 | 32 | – |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../libs/threadx/timers/threadx-timers/configs/threadx/records/timers-sizes/nrf5340.json) | tools v1.21.7 | 1056 | 172 | 44 | named, not linked |
| [timeout.c, timing wheel (C)](../../libs/timeout/timers/timeout/configs/timeout/records/timers-sizes/nrf5340.json) | tools v1.21.6 | 2604 | 2104 | 56 | – |
| [reference sorted list, interrupts off (ours; not a library)](../../kinds/timers/ours/configs/ref-primask/records/timers-sizes/nrf5340.json) | tools v1.2 | 484 | 4 | 12 | – |
| [reference sorted list, no lock (ours; the baseline in every image)](../../kinds/timers/ours/configs/ref/records/timers-sizes/nrf5340.json) | tools v1.2 | 456 | 4 | 12 | – |

</details>

<details id="raspberry-pi-pico-2-h-bytes" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: flash and RAM</summary>

Raspberry Pi Pico 2 H, built for `cortex-m33` at `-O2`; RAM per alarm from 128 alarm objects.

| Configuration | Tools | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-sizes/rp2350.json) | tools v1.21.18 | 2020 | 76 | 40 | – |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-sizes/rp2350.json) | tools v1.21.18 | 1884 | 69 | 40 | – |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-sizes/rp2350.json) | tools v1.21.18 | 2068 | 76 | 40 | – |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-sizes/rp2350.json) | tools v1.21.18 | 1988 | 76 | 40 | – |
| [Contiki-NG ctimer (C)](../../libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/rp2350.json) | tools v1.20.0 | 1804 | 441 | 32 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/rp2350.json) | tools v1.20.0 | 953 | 8 | 16 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/rp2350.json) | tools v1.21.7 | 1152 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/rp2350.json) | tools v1.19.0 | 512 | 25 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/rp2350.json) | tools v1.19.0 | 376 | 8 | 24 | – |
| [NuttX watchdog timers (C)](../../libs/nuttx/timers/nuttx-wdog/configs/nuttx/records/timers-sizes/rp2350.json) | tools v1.21.7 | 652 | 17 | 24 | – |
| [RIOT ztimer (C)](../../libs/riot/timers/riot-ztimer/configs/riot-ztimer/records/timers-sizes/rp2350.json) | tools v1.21.42 | 844 | 24 | 16 | 12 code |
| [rtic-time timer queue (Rust)](../../libs/rtic-time/timers/rtic-time/configs/rtic/records/timers-sizes/rp2350.json) | tools v1.19.1 | 4497 | 8 | 32 | – |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../libs/threadx/timers/threadx-timers/configs/threadx/records/timers-sizes/rp2350.json) | tools v1.21.7 | 1056 | 172 | 44 | named, not linked |
| [timeout.c, timing wheel (C)](../../libs/timeout/timers/timeout/configs/timeout/records/timers-sizes/rp2350.json) | tools v1.21.6 | 2604 | 2104 | 56 | – |
| [reference sorted list, interrupts off (ours; not a library)](../../kinds/timers/ours/configs/ref-primask/records/timers-sizes/rp2350.json) | tools v1.2 | 484 | 4 | 12 | – |
| [reference sorted list, no lock (ours; the baseline in every image)](../../kinds/timers/ours/configs/ref/records/timers-sizes/rp2350.json) | tools v1.2 | 456 | 4 | 12 | – |

</details>

<details id="nucleo-g474re-bytes" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: flash and RAM</summary>

NUCLEO-G474RE, built for `cortex-m4` at `-O2`; RAM per alarm from 128 alarm objects.

| Configuration | Tools | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-sizes/stm32g474.json) | tools v1.21.18 | 2008 | 76 | 40 | – |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-sizes/stm32g474.json) | tools v1.21.18 | 1860 | 69 | 40 | – |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-sizes/stm32g474.json) | tools v1.21.18 | 2048 | 76 | 40 | – |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-sizes/stm32g474.json) | tools v1.21.18 | 1980 | 76 | 40 | – |
| [Contiki-NG ctimer (C)](../../libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/stm32g474.json) | tools v1.20.0 | 1800 | 441 | 32 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/stm32g474.json) | tools v1.20.0 | 953 | 8 | 16 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/stm32g474.json) | tools v1.21.7 | 1152 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/stm32g474.json) | tools v1.19.0 | 516 | 25 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/stm32g474.json) | tools v1.19.0 | 368 | 8 | 24 | – |
| [NuttX watchdog timers (C)](../../libs/nuttx/timers/nuttx-wdog/configs/nuttx/records/timers-sizes/stm32g474.json) | tools v1.21.7 | 656 | 17 | 24 | – |
| [RIOT ztimer (C)](../../libs/riot/timers/riot-ztimer/configs/riot-ztimer/records/timers-sizes/stm32g474.json) | tools v1.21.42 | 844 | 24 | 16 | 12 code |
| [rtic-time timer queue (Rust)](../../libs/rtic-time/timers/rtic-time/configs/rtic/records/timers-sizes/stm32g474.json) | tools v1.19.1 | 4475 | 8 | 32 | – |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../libs/threadx/timers/threadx-timers/configs/threadx/records/timers-sizes/stm32g474.json) | tools v1.21.7 | 1056 | 172 | 44 | named, not linked |
| [timeout.c, timing wheel (C)](../../libs/timeout/timers/timeout/configs/timeout/records/timers-sizes/stm32g474.json) | tools v1.21.6 | 2516 | 2104 | 56 | – |
| [reference sorted list, interrupts off (ours; not a library)](../../kinds/timers/ours/configs/ref-primask/records/timers-sizes/stm32g474.json) | tools v1.2 | 484 | 4 | 12 | – |
| [reference sorted list, no lock (ours; the baseline in every image)](../../kinds/timers/ours/configs/ref/records/timers-sizes/stm32g474.json) | tools v1.2 | 456 | 4 | 12 | – |

</details>

<details id="nucleo-h723zg-bytes" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>: flash and RAM</summary>

NUCLEO-H723ZG, built for `cortex-m7` at `-O2`; RAM per alarm from 128 alarm objects.

| Configuration | Tools | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-sizes/stm32h723.json) | tools v1.21.18 | 1996 | 76 | 40 | – |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-sizes/stm32h723.json) | tools v1.21.18 | 1848 | 69 | 40 | – |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-sizes/stm32h723.json) | tools v1.21.18 | 2036 | 76 | 40 | – |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-sizes/stm32h723.json) | tools v1.21.18 | 1968 | 76 | 40 | – |
| [Contiki-NG ctimer (C)](../../libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/stm32h723.json) | tools v1.20.0 | 1784 | 441 | 32 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/stm32h723.json) | tools v1.20.0 | 987 | 8 | 16 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/stm32h723.json) | tools v1.21.7 | 1164 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/stm32h723.json) | tools v1.19.0 | 512 | 25 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/stm32h723.json) | tools v1.19.0 | 376 | 8 | 24 | – |
| [NuttX watchdog timers (C)](../../libs/nuttx/timers/nuttx-wdog/configs/nuttx/records/timers-sizes/stm32h723.json) | tools v1.21.7 | 664 | 17 | 24 | – |
| [RIOT ztimer (C)](../../libs/riot/timers/riot-ztimer/configs/riot-ztimer/records/timers-sizes/stm32h723.json) | tools v1.21.42 | 812 | 24 | 16 | 12 code |
| [rtic-time timer queue (Rust)](../../libs/rtic-time/timers/rtic-time/configs/rtic/records/timers-sizes/stm32h723.json) | tools v1.19.1 | 4511 | 8 | 32 | – |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../libs/threadx/timers/threadx-timers/configs/threadx/records/timers-sizes/stm32h723.json) | tools v1.21.7 | 1060 | 172 | 44 | named, not linked |
| [timeout.c, timing wheel (C)](../../libs/timeout/timers/timeout/configs/timeout/records/timers-sizes/stm32h723.json) | tools v1.21.6 | 2544 | 2104 | 56 | – |
| [reference sorted list, interrupts off (ours; not a library)](../../kinds/timers/ours/configs/ref-primask/records/timers-sizes/stm32h723.json) | tools v1.2 | 488 | 4 | 12 | – |
| [reference sorted list, no lock (ours; the baseline in every image)](../../kinds/timers/ours/configs/ref/records/timers-sizes/stm32h723.json) | tools v1.2 | 464 | 4 | 12 | – |

</details>

<details id="nucleo-g0b1re-bytes" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>: flash and RAM</summary>

NUCLEO-G0B1RE, built for `cortex-m0plus` at `-O2`; RAM per alarm from 128 alarm objects.

| Configuration | Tools | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-sizes/stm32g0b1.json) | tools v1.21.18 | 2024 | 76 | 40 | – |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-sizes/stm32g0b1.json) | tools v1.21.18 | 1868 | 69 | 40 | – |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-sizes/stm32g0b1.json) | tools v1.21.18 | 2076 | 76 | 40 | – |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-sizes/stm32g0b1.json) | tools v1.21.18 | 1984 | 76 | 40 | – |
| [Contiki-NG ctimer (C)](../../libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/stm32g0b1.json) | tools v1.20.0 | 1876 | 441 | 32 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/stm32g0b1.json) | tools v1.20.0 | 1319 | 8 | 16 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/stm32g0b1.json) | tools v1.21.7 | 1184 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/stm32g0b1.json) | tools v1.19.0 | 568 | 25 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/stm32g0b1.json) | tools v1.19.0 | 392 | 8 | 24 | – |
| [NuttX watchdog timers (C)](../../libs/nuttx/timers/nuttx-wdog/configs/nuttx/records/timers-sizes/stm32g0b1.json) | tools v1.21.7 | 720 | 17 | 24 | – |
| [RIOT ztimer (C)](../../libs/riot/timers/riot-ztimer/configs/riot-ztimer/records/timers-sizes/stm32g0b1.json) | tools v1.21.42 | 804 | 24 | 16 | 12 code |
| [rtic-time timer queue (Rust)](../../libs/rtic-time/timers/rtic-time/configs/rtic/records/timers-sizes/stm32g0b1.json) | tools v1.19.1 | 4545 | 8 | 32 | – |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../libs/threadx/timers/threadx-timers/configs/threadx/records/timers-sizes/stm32g0b1.json) | tools v1.21.7 | 1188 | 172 | 44 | named, not linked |
| [timeout.c, timing wheel (C)](../../libs/timeout/timers/timeout/configs/timeout/records/timers-sizes/stm32g0b1.json) | tools v1.21.6 | 3056 | 2104 | 56 | – |
| [reference sorted list, interrupts off (ours; not a library)](../../kinds/timers/ours/configs/ref-primask/records/timers-sizes/stm32g0b1.json) | tools v1.2 | 504 | 4 | 12 | – |
| [reference sorted list, no lock (ours; the baseline in every image)](../../kinds/timers/ours/configs/ref/records/timers-sizes/stm32g0b1.json) | tools v1.2 | 472 | 4 | 12 | – |

</details>

<details id="sam-d20-xplained-pro-bytes" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>: flash and RAM</summary>

SAM D20 Xplained Pro, built for `cortex-m0plus` at `-O2`; RAM per alarm from 128 alarm objects.

| Configuration | Tools | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---|---:|---:|---:|---:|
| [app_timer (C)](../../libs/app-timer/timers/app-timer/configs/app-timer/records/timers-sizes/samd20.json) | tools v1.21.18 | 2024 | 76 | 40 | – |
| [app_timer, continuous counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-cc/records/timers-sizes/samd20.json) | tools v1.21.18 | 1868 | 69 | 40 | – |
| [app_timer, free-running counter (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-fr/records/timers-sizes/samd20.json) | tools v1.21.18 | 2076 | 76 | 40 | – |
| [app_timer, reconfigured without stopping (C)](../../libs/app-timer/timers/app-timer/configs/app-timer-rw/records/timers-sizes/samd20.json) | tools v1.21.18 | 1984 | 76 | 40 | – |
| [Contiki-NG ctimer (C)](../../libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/samd20.json) | tools v1.20.0 | 1876 | 441 | 32 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/samd20.json) | tools v1.20.0 | 1319 | 8 | 16 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/samd20.json) | tools v1.21.7 | 1184 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/samd20.json) | tools v1.19.0 | 568 | 25 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/samd20.json) | tools v1.19.0 | 392 | 8 | 24 | – |
| [NuttX watchdog timers (C)](../../libs/nuttx/timers/nuttx-wdog/configs/nuttx/records/timers-sizes/samd20.json) | tools v1.21.7 | 720 | 17 | 24 | – |
| [RIOT ztimer (C)](../../libs/riot/timers/riot-ztimer/configs/riot-ztimer/records/timers-sizes/samd20.json) | tools v1.21.42 | 804 | 24 | 16 | 12 code |
| [rtic-time timer queue (Rust)](../../libs/rtic-time/timers/rtic-time/configs/rtic/records/timers-sizes/samd20.json) | tools v1.19.1 | 4545 | 8 | 32 | – |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../libs/threadx/timers/threadx-timers/configs/threadx/records/timers-sizes/samd20.json) | tools v1.21.7 | 1188 | 172 | 44 | named, not linked |
| [timeout.c, timing wheel (C)](../../libs/timeout/timers/timeout/configs/timeout/records/timers-sizes/samd20.json) | tools v1.21.6 | 3056 | 2104 | 56 | – |
| [reference sorted list, interrupts off (ours; not a library)](../../kinds/timers/ours/configs/ref-primask/records/timers-sizes/samd20.json) | tools v1.2 | 504 | 4 | 12 | – |
| [reference sorted list, no lock (ours; the baseline in every image)](../../kinds/timers/ours/configs/ref/records/timers-sizes/samd20.json) | tools v1.2 | 472 | 4 | 12 | – |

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
| [app_timer (C)](../../records/timers/nrf5340/adapter_app_timer.json) | tools v1.21.18 | 922–929 | 922–929 | 922–929 | 2171–2234 | 2171–2234 | 2171–2234 |
| [app_timer, continuous counter (C)](../../records/timers/nrf5340/adapter_app_timer_cc.json) | tools v1.21.18 | 686–687 | 685–686 | 685–686 | 1579–1655 | 1579–1655 | 1579–1655 |
| [app_timer, free-running counter (C)](../../records/timers/nrf5340/adapter_app_timer_fr.json) | tools v1.21.18 | 927–933 | 922–925 | 922–925 | 2171–2234 | 2171–2234 | 2171–2234 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/nrf5340/adapter_app_timer_rw.json) | tools v1.21.18 | 782–789 | 782–788 | 782–788 | 1870–1921 | 1870–1921 | 1870–1921 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 200–201 | 425–426 | 2675–2676 | 498–514 | 1054–1138 | 6454–7528 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | tools v1.20.0 | 547–552 | 750–756 | 2774–2780 | 1084–1114 | 1528–1634 | 6011–6870 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 251–253 | 251–252 | 251–252 | 574–590 | 574–590 | 574–590 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 172–173 | 172–173 | 172–173 | 387–417 | 387–417 | 387–417 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 145 | 208 | 838 | 313–333 | 380–504 | 1010–2214 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 311 | 311 | 311 | 715–725 | 715–725 | 715–725 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | tools v1.21.42 | 402–406 | 402–406 | 402–406 | 895–927 | 895–927 | 895–927 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.19.1 | 201–203 | 201–203 | 201–203 | 472–487 | 472–487 | 472–487 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 193–194 | 193–194 | 193–194 | 491–519 | 491–519 | 491–519 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 171–172 | 171–172 | 171–172 | 379–398 | 379–398 | 379–398 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 212 | 212 | 212 | 518 | 518 | 518 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/nrf5340/adapter_app_timer.json) | tools v1.21.18 | 922–929 | 429–435 | 1329–1335 | 2171–2234 | 938–979 | 2896–3004 |
| [app_timer, continuous counter (C)](../../records/timers/nrf5340/adapter_app_timer_cc.json) | tools v1.21.18 | 686–687 | 415 | 1315 | 1579–1655 | 880–935 | 2815–2960 |
| [app_timer, free-running counter (C)](../../records/timers/nrf5340/adapter_app_timer_fr.json) | tools v1.21.18 | 927–933 | 429–430 | 1329–1330 | 2171–2234 | 938–979 | 2896–3004 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/nrf5340/adapter_app_timer_rw.json) | tools v1.21.18 | 782–789 | 429–435 | 1329–1335 | 1870–1921 | 934–990 | 2889–3015 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 200–201 | 425–426 | 2675–2676 | 498–514 | 1054–1138 | 6454–7528 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | tools v1.20.0 | 547–552 | 750–756 | 2774–2780 | 1084–1114 | 1528–1634 | 6011–6870 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 251–253 | 306–307 | 801–802 | 574–590 | 684–736 | 1640–2130 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 172–173 | 222–223 | 672–673 | 387–417 | 487–537 | 1387–1617 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 145 | 268 | 1438 | 313–333 | 530–664 | 2510–3814 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 311 | 226 | 676 | 715–725 | 493–529 | 1483–1879 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | tools v1.21.42 | 402–406 | 452–456 | 902–906 | 895–927 | 1005–1067 | 1995–2327 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.19.1 | 201–203 | 198–200 | 493–495 | 472–487 | 430–449 | 915–975 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 193–194 | 193–194 | 193–194 | 491–519 | 468–501 | 468–501 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 171–172 | 171–172 | 171–172 | 379–398 | 379–398 | 379–398 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 212 | 165 | 750 | 518 | 336 | 1281 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/nrf5340/adapter_app_timer.json) | tools v1.21.18 | 332–338 | 511–517 | 2311–2317 | 735–776 | 1140–1179 | 5033–5229 |
| [app_timer, continuous counter (C)](../../records/timers/nrf5340/adapter_app_timer_cc.json) | tools v1.21.18 | 317–318 | 497 | 2297 | 690–738 | 1082–1137 | 4952–5187 |
| [app_timer, free-running counter (C)](../../records/timers/nrf5340/adapter_app_timer_fr.json) | tools v1.21.18 | 337–342 | 511–512 | 2311–2312 | 735–776 | 1140–1179 | 5033–5229 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/nrf5340/adapter_app_timer_rw.json) | tools v1.21.18 | 332–338 | 511–517 | 2311–2317 | 740–785 | 1136–1190 | 5026–5240 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 200–201 | 425–426 | 2675–2676 | 498–514 | 1054–1138 | 6454–7528 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | tools v1.20.0 | 547–552 | 750–756 | 2774–2780 | 1084–1114 | 1528–1634 | 6011–6870 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 257–259 | 356–357 | 1346–1347 | 602–626 | 800–901 | 2696–3691 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 179–180 | 269–270 | 1169–1170 | 407–438 | 587–654 | 2387–2814 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 151 | 322 | 2032 | 333–361 | 677–820 | 4007–5410 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 183 | 273 | 1173 | 399–412 | 602–676 | 2582–3376 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | tools v1.21.42 | 400–405 | 490–495 | 1390–1395 | 894–927 | 1092–1179 | 3072–3699 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.19.1 | 172–174 | 226–228 | 809–811 | 396–418 | 490–506 | 1416–1541 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 193–194 | 193–194 | 193–194 | 491–519 | 468–501 | 468–501 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 171–172 | 171–172 | 171–172 | 379–398 | 379–398 | 379–398 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 108 | 225 | 1395 | 251 | 440 | 2330 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/nrf5340/adapter_app_timer.json) | tools v1.21.18 | 301–306 | 768–773 | 768–773 | 693–763 | 1772–1857 | 1772–1857 |
| [app_timer, continuous counter (C)](../../records/timers/nrf5340/adapter_app_timer_cc.json) | tools v1.21.18 | 237–240 | 544–549 | 544–549 | 540–598 | 1243–1310 | 1243–1310 |
| [app_timer, free-running counter (C)](../../records/timers/nrf5340/adapter_app_timer_fr.json) | tools v1.21.18 | 299–302 | 768–773 | 768–773 | 693–763 | 1772–1857 | 1772–1857 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/nrf5340/adapter_app_timer_rw.json) | tools v1.21.18 | 302–306 | 627–632 | 627–632 | 693–763 | 1466–1538 | 1466–1538 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 81–83 | 278–282 | 1988–1992 | 225–234 | 567–744 | 3177–5334 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 176 | 176 | 176 | 382–414 | 385–415 | 385–415 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 117 | 117 | 117 | 278–311 | 278–311 | 278–311 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 26 | 26 | 26 | 82–96 | 82–96 | 82–96 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 153 | 233–234 | 233–234 | 396–435 | 561–598 | 561–598 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | tools v1.21.42 | 272–277 | 395–398 | 395–398 | 656–673 | 875–894 | 875–894 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.19.1 | 114–117 | 114–117 | 114–117 | 235–245 | 235–245 | 235–245 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 112–113 | 112–113 | 112–113 | 276–282 | 276–282 | 276–282 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 98 | 98 | 98 | 220–227 | 220–227 | 220–227 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 70 | 173 | 173 | 151 | 403 | 403 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/nrf5340/adapter_app_timer.json) | tools v1.21.18 | 301–306 | 188–191 | 188–191 | 693–763 | 370–417 | 370–417 |
| [app_timer, continuous counter (C)](../../records/timers/nrf5340/adapter_app_timer_cc.json) | tools v1.21.18 | 237–240 | 186–188 | 186–188 | 540–598 | 376–418 | 376–418 |
| [app_timer, free-running counter (C)](../../records/timers/nrf5340/adapter_app_timer_fr.json) | tools v1.21.18 | 299–302 | 188–191 | 188–191 | 693–763 | 370–417 | 370–417 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/nrf5340/adapter_app_timer_rw.json) | tools v1.21.18 | 302–306 | 187–191 | 187–191 | 693–763 | 370–417 | 370–417 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 81–83 | 274–279 | 1984–1989 | 225–234 | 620–719 | 3860–5309 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 176 | 176 | 176 | 382–414 | 385–415 | 385–415 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 117 | 175 | 715 | 278–311 | 394–417 | 1429–1767 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 26 | 60 | 375 | 82–96 | 116–191 | 431–1046 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 153 | 91–92 | 91–92 | 396–435 | 204–233 | 204–233 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | tools v1.21.42 | 272–277 | 430–434 | 745–749 | 656–673 | 975–999 | 1830–1944 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.19.1 | 114–117 | 141–143 | 347–349 | 235–245 | 288–300 | 684–797 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 112–113 | 113–114 | 113–114 | 276–282 | 254–274 | 254–274 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 98 | 98 | 74 | 220–227 | 220–227 | 147–154 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 70 | 114 | 564 | 151 | 237 | 1182 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/nrf5340/adapter_app_timer.json) | tools v1.21.18 | 301–306 | 186–189 | 186–189 | 693–763 | 370–417 | 370–417 |
| [app_timer, continuous counter (C)](../../records/timers/nrf5340/adapter_app_timer_cc.json) | tools v1.21.18 | 237–240 | 184–186 | 184–186 | 540–598 | 376–418 | 376–418 |
| [app_timer, free-running counter (C)](../../records/timers/nrf5340/adapter_app_timer_fr.json) | tools v1.21.18 | 299–302 | 186–189 | 186–189 | 693–763 | 370–417 | 370–417 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/nrf5340/adapter_app_timer_rw.json) | tools v1.21.18 | 302–306 | 185–189 | 185–189 | 693–763 | 370–417 | 370–417 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 81–83 | 281–284 | 1991–1994 | 225–234 | 688–744 | 4558–5334 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 176 | 176 | 176 | 382–414 | 382–414 | 382–414 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 117 | 223 | 1303 | 278–311 | 486–537 | 2556–3237 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 26 | 88 | 718 | 82–96 | 144–267 | 774–1977 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 153 | 91–92 | 91–92 | 396–435 | 204–233 | 204–233 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | tools v1.21.42 | 272–277 | 475–481 | 1105–1111 | 656–673 | 1139–1160 | 2857–3050 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.19.1 | 114–117 | 159–161 | 565–567 | 235–245 | 322–342 | 1092–1308 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 112–113 | 113–114 | 113–114 | 276–282 | 254–274 | 254–274 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 98 | 74 | 74 | 220–227 | 147–154 | 147–154 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 70 | 154 | 1054 | 151 | 321 | 2211 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 14 | 14 | 14 | 53–61 | 53–61 | 53–61 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 47 | 47 | 47 | 136–170 | 136–170 | 136–170 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/nrf5340/adapter_app_timer.json) | tools v1.21.18 | 787–791 | 1263–1267 | 1263–1267 | 1922–1963 | 3004–3080 | 3004–3080 |
| [app_timer, continuous counter (C)](../../records/timers/nrf5340/adapter_app_timer_cc.json) | tools v1.21.18 | 602–604 | 919–922 | 919–922 | 1461–1470 | 2159–2210 | 2159–2210 |
| [app_timer, free-running counter (C)](../../records/timers/nrf5340/adapter_app_timer_fr.json) | tools v1.21.18 | 858–864 | 1333–1340 | 1333–1340 | 2092–2172 | 3160–3278 | 3160–3278 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/nrf5340/adapter_app_timer_rw.json) | tools v1.21.18 | 672–676 | 1007–1011 | 1007–1011 | 1636–1702 | 2407–2496 | 2407–2496 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 14–15 | 14–15 | 14–15 | 53–61 | 53–61 | 53–61 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | tools v1.20.0 | 319–322 | 554–557 | 1904–1907 | 626–654 | 1157–1283 | 4037–5153 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 266–269 | 266–269 | 266–269 | 597–634 | 597–634 | 597–634 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | tools v1.21.42 | 232–235 | 389–391 | 389–391 | 571–584 | 906–924 | 906–924 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.19.1 | 211–221 | 211–221 | 211–221 | 500–508 | 500–508 | 500–508 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 284–286 | 284–286 | 284–286 | 752–764 | 752–764 | 752–764 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 127 | 237 | 237 | 294 | 554 | 554 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 88 | 88 | 88 | 159–165 | 159–165 | 159–165 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 144 | 144 | 144 | 345–365 | 345–365 | 345–365 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 86 | 86 | 86 | 190–210 | 190–210 | 190–210 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 66 | 66 | 66 | 158–193 | 158–193 | 158–193 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 1056–1058 | 1589–1590 | 1831–1832 | 1854–1871 | 2937–3020 | 3439–3566 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 466–470 | 1014–1018 | 6234–6238 | 1082–1093 | 2618–2746 | 17288–18676 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 291–293 | 292–294 | 292–294 | 688–732 | 677–718 | 677–718 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 198–199 | 206–207 | 206–207 | 482–511 | 508–534 | 508–534 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 117 | 122 | 122 | 302–331 | 312–348 | 312–348 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 1285–1288 | 1817–1820 | 2059–2062 | 2295–2321 | 3399–3493 | 3901–4039 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="raspberry-pi-pico-2-h-cycles" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: cycles per call</summary>

Raspberry Pi Pico 2 H (RP2350A, core 0, Cortex-M33) at 150 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/rp2350/adapter_app_timer.json) | tools v1.21.18 | 667–670 | 652–655 | 652–655 | 24495–24916 | 24495–24916 | 24495–24916 |
| [app_timer, continuous counter (C)](../../records/timers/rp2350/adapter_app_timer_cc.json) | tools v1.21.18 | 492–494 | 482 | 482 | 17589–17657 | 17589–17657 | 17589–17657 |
| [app_timer, free-running counter (C)](../../records/timers/rp2350/adapter_app_timer_fr.json) | tools v1.21.18 | 667–670 | 652–655 | 652–655 | 24495–24916 | 24495–24916 | 24495–24916 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/rp2350/adapter_app_timer_rw.json) | tools v1.21.18 | 578–582 | 564–568 | 564–568 | 21575–21720 | 21575–21720 | 21575–21720 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 150 | 373–374 | 2623–2624 | 5560–5701 | 11338–11479 | 69118–69259 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | tools v1.20.0 | 355–358 | 553–554 | 2577 | 10950–11018 | 15554–15622 | 61696–61764 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 186–188 | 185–187 | 185–187 | 5972–5975 | 5972–5975 | 5972–5975 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 122–123 | 122 | 122 | 4656–4658 | 4656–4658 | 4656–4658 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 99–101 | 162–163 | 792–793 | 3262–3263 | 4864–4865 | 20884–20885 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 222–223 | 220–221 | 220–221 | 7917–8055 | 7917–8055 | 7917–8055 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | tools v1.21.42 | 280–286 | 274–275 | 274–275 | 9926–10069 | 9926–10069 | 9926–10069 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.19.1 | 157–159 | 155 | 155 | 5387 | 5387 | 5387 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 150–151 | 150–151 | 150–151 | 5613–5752 | 5613–5752 | 5613–5752 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 126–127 | 126–127 | 126–127 | 3717–3719 | 3717–3719 | 3717–3719 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 155 | 153 | 153 | 5550 | 5550 | 5550 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/rp2350/adapter_app_timer.json) | tools v1.21.18 | 652–655 | 335–337 | 1235–1237 | 24495–24916 | 9779–9780 | 28724–28725 |
| [app_timer, continuous counter (C)](../../records/timers/rp2350/adapter_app_timer_cc.json) | tools v1.21.18 | 482 | 321–322 | 1221–1222 | 17589–17657 | 9059–9131 | 28004–28076 |
| [app_timer, free-running counter (C)](../../records/timers/rp2350/adapter_app_timer_fr.json) | tools v1.21.18 | 652–655 | 335–337 | 1235–1237 | 24495–24916 | 9779–9780 | 28724–28725 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/rp2350/adapter_app_timer_rw.json) | tools v1.21.18 | 564–568 | 335–337 | 1235–1237 | 21575–21720 | 9777–9780 | 28722–28725 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 148–149 | 373–374 | 2623–2624 | 5560–5701 | 11338–11479 | 69118–69259 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | tools v1.20.0 | 350 | 553 | 2577 | 10950–11018 | 15554–15622 | 61696–61764 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 185–187 | 240–242 | 735–737 | 5972–5975 | 7267–7270 | 18922–18925 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 122 | 172 | 622 | 4656–4658 | 5681–5683 | 14906–14908 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 99–100 | 222–223 | 1392–1393 | 3262–3263 | 6159–6160 | 33834–33835 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 220–221 | 172–173 | 622–623 | 7917–8055 | 5156–5294 | 16811–16949 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | tools v1.21.42 | 274–275 | 324–325 | 774–775 | 9926–10069 | 11086–11229 | 21526–21669 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.19.1 | 155 | 163 | 458 | 5387 | 4752 | 9264 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 150–151 | 150–151 | 150–151 | 5613–5752 | 5392–5531 | 5392–5531 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 126–127 | 126–127 | 126–127 | 3717–3719 | 3717–3719 | 3717–3719 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 153 | 133 | 718 | 5550 | 3342 | 13782 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/rp2350/adapter_app_timer.json) | tools v1.21.18 | 238–240 | 417–419 | 2217–2219 | 7922–7923 | 11711–11712 | 49601–49602 |
| [app_timer, continuous counter (C)](../../records/timers/rp2350/adapter_app_timer_cc.json) | tools v1.21.18 | 224–225 | 403–404 | 2203–2204 | 7202–7274 | 10991–11063 | 48881–48953 |
| [app_timer, free-running counter (C)](../../records/timers/rp2350/adapter_app_timer_fr.json) | tools v1.21.18 | 238–240 | 417–419 | 2217–2219 | 7922–7923 | 11711–11712 | 49601–49602 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/rp2350/adapter_app_timer_rw.json) | tools v1.21.18 | 238–240 | 417–419 | 2217–2219 | 7920–7923 | 11709–11712 | 49599–49602 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 148–149 | 373–374 | 2623–2624 | 5560–5701 | 11338–11479 | 69118–69259 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | tools v1.20.0 | 350 | 553 | 2577 | 10950–11018 | 15554–15622 | 61696–61764 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 191–193 | 290–292 | 1280–1282 | 6344–6347 | 8675–8678 | 31985–31988 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 129 | 219 | 1119 | 4861–4863 | 6706–6708 | 25156–25158 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 105–106 | 276–277 | 1986–1987 | 3564–3565 | 7497–7498 | 46827–46828 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 129–130 | 219–220 | 1119–1120 | 4163–4301 | 6494–6632 | 29804–29942 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | tools v1.21.42 | 274–275 | 364–365 | 1264–1265 | 9860–10068 | 11948–12156 | 32828–33036 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.19.1 | 136–137 | 191 | 774 | 4498 | 5243 | 14046 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 150–151 | 150–151 | 150–151 | 5613–5752 | 5392–5531 | 5392–5531 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 126–127 | 126–127 | 126–127 | 3717–3719 | 3717–3719 | 3717–3719 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 76 | 193 | 1363 | 2414 | 4502 | 25382 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/rp2350/adapter_app_timer.json) | tools v1.21.18 | 226–227 | 539–540 | 539–540 | 8224–8438 | 20279–20774 | 20279–20774 |
| [app_timer, continuous counter (C)](../../records/timers/rp2350/adapter_app_timer_cc.json) | tools v1.21.18 | 184 | 382–383 | 382–383 | 6422–6495 | 14090–14101 | 14090–14101 |
| [app_timer, free-running counter (C)](../../records/timers/rp2350/adapter_app_timer_fr.json) | tools v1.21.18 | 226–227 | 539–540 | 539–540 | 8225–8438 | 20282–20706 | 20282–20706 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/rp2350/adapter_app_timer_rw.json) | tools v1.21.18 | 226–227 | 451–453 | 451–453 | 8221–8370 | 17368–17504 | 17368–17504 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 69–71 | 249–250 | 1958–1959 | 2626–2828 | 7315–7521 | 46645–46851 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 138–139 | 132–133 | 132–133 | 4516–4588 | 4543–4615 | 4543–4615 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 87 | 84–85 | 84–85 | 3458–3531 | 3458–3531 | 3458–3531 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 22 | 20 | 20 | 1027–1029 | 1027–1029 | 1027–1029 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 118–119 | 168 | 167 | 4892–4964 | 6562–6634 | 6562–6634 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | tools v1.21.42 | 206–214 | 272–273 | 272 | 7445–7446 | 9727–9795 | 9727–9795 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.19.1 | 83–84 | 79 | 79 | 2425–2493 | 2425–2493 | 2425–2493 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 91 | 86 | 86 | 3044–3046 | 3044–3046 | 3044–3046 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 74 | 68–69 | 68–69 | 1966 | 1966 | 1966 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 51 | 125 | 124 | 1421 | 4489 | 4489 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/rp2350/adapter_app_timer.json) | tools v1.21.18 | 218–219 | 135 | 135 | 8224–8438 | 4122–4194 | 4122–4194 |
| [app_timer, continuous counter (C)](../../records/timers/rp2350/adapter_app_timer_cc.json) | tools v1.21.18 | 176 | 135 | 135 | 6422–6495 | 4123–4126 | 4123–4126 |
| [app_timer, free-running counter (C)](../../records/timers/rp2350/adapter_app_timer_fr.json) | tools v1.21.18 | 218–219 | 135 | 135 | 8225–8438 | 4121–4194 | 4121–4194 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/rp2350/adapter_app_timer_rw.json) | tools v1.21.18 | 218–219 | 135 | 135 | 8221–8370 | 4119–4126 | 4119–4126 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 63–64 | 245–246 | 1955–1956 | 2626–2828 | 7202–7408 | 47747–47953 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 132–133 | 132–133 | 132–133 | 4516–4588 | 4543–4615 | 4543–4615 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 84–85 | 142–143 | 682–683 | 3458–3531 | 4370–4443 | 14810–14883 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 20 | 54 | 369 | 1027–1029 | 1917–1919 | 9927–9929 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 113 | 62 | 62 | 4892–4964 | 2303–2373 | 2303–2373 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | tools v1.21.42 | 197 | 307–308 | 622 | 7445–7446 | 10752–10820 | 19977–20045 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.19.1 | 79 | 106 | 310 | 2425–2493 | 2900–2968 | 7563–7631 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 86 | 87 | 87 | 3044–3046 | 2904–2906 | 2904–2906 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 68–69 | 68–69 | 44–45 | 1966 | 1966 | 1205 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 48 | 92 | 542 | 1421 | 2133 | 10143 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/rp2350/adapter_app_timer.json) | tools v1.21.18 | 218–219 | 133 | 133 | 8224–8438 | 4219–4291 | 4219–4291 |
| [app_timer, continuous counter (C)](../../records/timers/rp2350/adapter_app_timer_cc.json) | tools v1.21.18 | 176 | 133 | 133 | 6422–6495 | 4220–4223 | 4220–4223 |
| [app_timer, free-running counter (C)](../../records/timers/rp2350/adapter_app_timer_fr.json) | tools v1.21.18 | 218–219 | 133 | 133 | 8225–8438 | 4218–4291 | 4218–4291 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/rp2350/adapter_app_timer_rw.json) | tools v1.21.18 | 218–219 | 133 | 133 | 8221–8370 | 4216–4223 | 4216–4223 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 63–64 | 250–251 | 1960–1961 | 2626–2828 | 7558–7764 | 49318–49524 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 132–133 | 132–133 | 132–133 | 4516–4588 | 4516–4588 | 4516–4588 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 84–85 | 190–191 | 1270–1271 | 3458–3531 | 5298–5371 | 26178–26251 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 20 | 82 | 712 | 1027–1029 | 2629–2631 | 18649–18651 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 113 | 62 | 62 | 4892–4964 | 2303–2373 | 2303–2373 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | tools v1.21.42 | 197 | 352 | 982 | 7445–7446 | 12424–12492 | 30874–30942 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.19.1 | 79 | 122 | 528 | 2425–2493 | 3294–3362 | 12221–12289 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 86 | 87 | 87 | 3044–3046 | 2904–2906 | 2904–2906 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 68–69 | 44–45 | 44–45 | 1966 | 1205 | 1205 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 48 | 132 | 1032 | 1421 | 2845 | 18865 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 13 | 13 | 13 | 715 | 715 | 715 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 37–39 | 37–39 | 37–39 | 1715–1997 | 1715–1997 | 1715–1997 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/rp2350/adapter_app_timer.json) | tools v1.21.18 | 561–563 | 892–894 | 892–894 | 22503–22932 | 34897–35608 | 34897–35608 |
| [app_timer, continuous counter (C)](../../records/timers/rp2350/adapter_app_timer_cc.json) | tools v1.21.18 | 430–431 | 646–648 | 646–648 | 16935–17005 | 24915–24924 | 24915–24924 |
| [app_timer, free-running counter (C)](../../records/timers/rp2350/adapter_app_timer_fr.json) | tools v1.21.18 | 615–618 | 945–948 | 945–948 | 24665–25092 | 37021–37730 | 37021–37730 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/rp2350/adapter_app_timer_rw.json) | tools v1.21.18 | 490–491 | 733–735 | 733–735 | 19661–19865 | 29203–29279 | 29203–29279 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 13 | 13 | 13 | 715 | 715 | 715 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | tools v1.20.0 | 197 | 404 | 1754 | 6596–6597 | 12605–12606 | 45635–45636 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 178–179 | 178–179 | 178–179 | 6798–6937 | 6798–6937 | 6798–6937 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | tools v1.21.42 | 165 | 276 | 276 | 6689–6831 | 10277–10348 | 10277–10348 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.19.1 | 150 | 150 | 150 | 5758 | 5758 | 5758 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 214–218 | 214–218 | 214–218 | 8600–8957 | 8600–8957 | 8600–8957 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 88 | 171 | 171 | 3362 | 6333 | 6333 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 47 | 47 | 47 | 1220 | 1220 | 1220 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 110 | 110 | 110 | 4022–4023 | 4022–4023 | 4022–4023 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 54–55 | 54–55 | 54–55 | 2009–2010 | 2009–2010 | 2009–2010 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 50 | 50 | 50 | 2035–2039 | 2035–2039 | 2035–2039 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 733–734 | 1157–1158 | 1351–1352 | 16530–16878 | 26460–26804 | 31144–31486 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 325 | 865 | 6085 | 10996–11271 | 30807–31082 | 220257–220532 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 228 | 229 | 229 | 7965–7966 | 7798–7799 | 7798–7799 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 137–138 | 145–146 | 145–146 | 5591–5663 | 5839–5911 | 5839–5911 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 91 | 96 | 96 | 3751–3755 | 3832–3836 | 3832–3836 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 891–892 | 1318–1319 | 1512–1513 | 20679–21165 | 30760–31242 | 35444–35924 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="nucleo-g474re-cycles" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: cycles per call</summary>

NUCLEO-G474RE (STM32G474RET6, Cortex-M4F) at 170 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g474/adapter_app_timer.json) | tools v1.21.18 | 1184–1218 | 1203–1224 | 1203–1224 | 1630–1641 | 1630–1641 | 1630–1641 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g474/adapter_app_timer_cc.json) | tools v1.21.18 | 904–930 | 891–938 | 891–938 | 1208–1210 | 1208–1210 | 1208–1210 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g474/adapter_app_timer_fr.json) | tools v1.21.18 | 1184–1218 | 1203–1224 | 1203–1224 | 1630–1641 | 1630–1641 | 1630–1641 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g474/adapter_app_timer_rw.json) | tools v1.21.18 | 1043–1064 | 1040–1088 | 1040–1088 | 1420–1447 | 1420–1447 | 1420–1447 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 274–297 | 523–553 | 3043–3073 | 360–371 | 866–918 | 5816–6498 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | tools v1.20.0 | 661–670 | 899–905 | 3165–3175 | 846–873 | 1303–1338 | 5892–5967 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 307–339 | 307–339 | 307–339 | 464–468 | 464–468 | 464–468 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 186–188 | 185–186 | 185–186 | 314–315 | 314–315 | 314–315 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 154–166 | 212–220 | 842–850 | 227–234 | 351–371 | 1521–1811 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 358–371 | 348–365 | 348–365 | 554–561 | 554–561 | 554–561 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | tools v1.21.42 | 497–524 | 489–518 | 489–518 | 693–699 | 693–699 | 693–699 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.19.1 | 304–312 | 304–312 | 304–312 | 392–402 | 392–402 | 392–402 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 201–205 | 201–205 | 201–205 | 402–412 | 402–412 | 402–412 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 260–294 | 196–212 | 196–212 | 308–323 | 308–323 | 308–323 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 233 | 225 | 225 | 372 | 372 | 372 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g474/adapter_app_timer.json) | tools v1.21.18 | 1184–1218 | 541–569 | 1576–1604 | 1630–1641 | 760–795 | 2605–2865 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g474/adapter_app_timer_cc.json) | tools v1.21.18 | 904–930 | 497–536 | 1532–1571 | 1208–1210 | 728–760 | 2573–2830 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g474/adapter_app_timer_fr.json) | tools v1.21.18 | 1184–1218 | 541–569 | 1576–1604 | 1630–1641 | 760–795 | 2605–2865 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g474/adapter_app_timer_rw.json) | tools v1.21.18 | 1043–1064 | 534–570 | 1569–1605 | 1420–1447 | 760–795 | 2605–2865 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 274–297 | 523–553 | 3043–3073 | 360–371 | 866–918 | 5816–6498 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | tools v1.20.0 | 661–670 | 899–905 | 3165–3175 | 846–873 | 1303–1338 | 5892–5967 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 307–339 | 365–393 | 860–888 | 464–468 | 583–584 | 1618–1664 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 186–188 | 235–236 | 685–686 | 314–315 | 400–424 | 1165–1414 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 154–166 | 272–280 | 1442–1450 | 227–234 | 466–481 | 2671–2911 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 358–371 | 250–259 | 790–799 | 554–561 | 421–435 | 1501–1560 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | tools v1.21.42 | 497–524 | 550–579 | 1090–1119 | 693–699 | 809–818 | 1799–1943 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.19.1 | 304–312 | 281–282 | 629–636 | 392–402 | 379–386 | 855–885 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 201–205 | 199–203 | 199–203 | 402–412 | 387–396 | 387–396 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 260–294 | 196–212 | 196–212 | 308–323 | 308–323 | 308–323 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 233 | 161 | 746 | 372 | 265 | 1255 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g474/adapter_app_timer.json) | tools v1.21.18 | 434–457 | 649–672 | 2719–2742 | 573–589 | 942–1003 | 4632–5143 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g474/adapter_app_timer_cc.json) | tools v1.21.18 | 411–437 | 605–639 | 2675–2709 | 541–554 | 910–968 | 4600–5108 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g474/adapter_app_timer_fr.json) | tools v1.21.18 | 434–457 | 649–672 | 2719–2742 | 573–589 | 942–1003 | 4632–5143 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g474/adapter_app_timer_rw.json) | tools v1.21.18 | 429–458 | 642–673 | 2712–2743 | 573–589 | 942–1003 | 4632–5143 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 274–297 | 523–553 | 3043–3073 | 360–371 | 866–918 | 5816–6498 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | tools v1.20.0 | 661–670 | 899–905 | 3165–3175 | 846–873 | 1303–1338 | 5892–5967 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 325–362 | 424–461 | 1414–1451 | 492–493 | 700–708 | 2770–2868 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 193–196 | 282–283 | 1182–1183 | 331–336 | 484–534 | 2014–2514 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 163–174 | 327–335 | 2037–2045 | 248–255 | 579–590 | 3819–4010 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 208–214 | 306–315 | 1386–1395 | 322–333 | 538–558 | 2698–2808 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | tools v1.21.42 | 492–523 | 592–625 | 1672–1705 | 699 | 897–924 | 2877–3174 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.19.1 | 252–256 | 310–317 | 1006–1013 | 347–350 | 433 | 1353–1421 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 201–205 | 199–203 | 199–203 | 402–412 | 387–396 | 387–396 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 260–294 | 196–212 | 196–212 | 308–323 | 308–323 | 308–323 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 112 | 221 | 1391 | 177 | 375 | 2355 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g474/adapter_app_timer.json) | tools v1.21.18 | 426–444 | 1011–1042 | 1011–1042 | 532–543 | 1339–1351 | 1339–1351 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g474/adapter_app_timer_cc.json) | tools v1.21.18 | 355–369 | 757–770 | 757–770 | 435–440 | 951–953 | 951–953 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g474/adapter_app_timer_fr.json) | tools v1.21.18 | 426–444 | 1011–1042 | 1011–1042 | 532–543 | 1339–1351 | 1339–1351 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g474/adapter_app_timer_rw.json) | tools v1.21.18 | 432–444 | 882–893 | 882–893 | 533–542 | 1131–1155 | 1131–1155 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 156 | 384–414 | 2274–2304 | 173–190 | 591–595 | 4191–4375 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 243–285 | 244–286 | 244–286 | 332–342 | 333–343 | 333–343 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 162–175 | 162–175 | 162–175 | 216–239 | 216–239 | 216–239 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 47–51 | 48–51 | 48–51 | 60–65 | 60–65 | 60–65 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 237–251 | 361–386 | 361–386 | 298–313 | 427–436 | 427–436 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | tools v1.21.42 | 397–416 | 494–510 | 494–510 | 519–532 | 672–689 | 672–689 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.19.1 | 155–159 | 155–159 | 155–159 | 188–190 | 188–190 | 188–190 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 148–165 | 148–162 | 148–162 | 204–215 | 204–215 | 204–215 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 130–134 | 130–134 | 130–134 | 158–166 | 158–166 | 158–166 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 91 | 229 | 229 | 110 | 308 | 308 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g474/adapter_app_timer.json) | tools v1.21.18 | 426–444 | 243–254 | 243–254 | 532–543 | 300–314 | 300–314 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g474/adapter_app_timer_cc.json) | tools v1.21.18 | 355–369 | 243–250 | 243–250 | 435–440 | 303–311 | 303–311 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g474/adapter_app_timer_fr.json) | tools v1.21.18 | 426–444 | 243–254 | 243–254 | 532–543 | 300–314 | 300–314 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g474/adapter_app_timer_rw.json) | tools v1.21.18 | 432–444 | 243–250 | 243–250 | 533–542 | 303–311 | 303–311 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 156 | 382–407 | 2317–2342 | 173–190 | 585–594 | 4275–4554 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 243–285 | 244–286 | 244–286 | 332–342 | 333–343 | 333–343 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 162–175 | 234–239 | 909–914 | 216–239 | 320–339 | 1355–1419 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 47–51 | 81–91 | 396–406 | 60–65 | 130–140 | 715–860 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 237–251 | 144–146 | 144–146 | 298–313 | 161–163 | 161–163 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | tools v1.21.42 | 397–416 | 541–562 | 946–967 | 519–532 | 757–799 | 1522–1789 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.19.1 | 155–159 | 194–198 | 494–502 | 188–190 | 246–249 | 741–777 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 148–165 | 155 | 155 | 204–215 | 199–206 | 199–206 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 130–134 | 130–134 | 77–85 | 158–166 | 158–166 | 84–95 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 91 | 129 | 579 | 110 | 177 | 897 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g474/adapter_app_timer.json) | tools v1.21.18 | 426–444 | 243–254 | 243–254 | 532–543 | 300–315 | 300–315 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g474/adapter_app_timer_cc.json) | tools v1.21.18 | 355–369 | 243–250 | 243–250 | 435–440 | 303–312 | 303–312 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g474/adapter_app_timer_fr.json) | tools v1.21.18 | 426–444 | 243–254 | 243–254 | 532–543 | 300–315 | 300–315 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g474/adapter_app_timer_rw.json) | tools v1.21.18 | 432–444 | 243–250 | 243–250 | 533–542 | 303–312 | 303–312 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 156 | 388–418 | 2368–2398 | 173–190 | 614–632 | 4394–4772 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 243–285 | 243–285 | 243–285 | 332–342 | 332–342 | 332–342 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 162–175 | 294–299 | 1644–1649 | 216–239 | 412–435 | 2482–2595 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 47–51 | 109–119 | 739–749 | 60–65 | 182–204 | 1352–1644 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 237–251 | 144–146 | 144–146 | 298–313 | 161–163 | 161–163 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | tools v1.21.42 | 397–416 | 615–631 | 1425–1441 | 519–532 | 897–947 | 2427–2927 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.19.1 | 155–159 | 219–229 | 805–813 | 188–190 | 292 | 1263–1331 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 148–165 | 155 | 155 | 204–215 | 199–206 | 199–206 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 130–134 | 77–85 | 77–85 | 158–166 | 84–95 | 84–95 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 91 | 169 | 1069 | 110 | 241 | 1681 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 33–43 | 33–43 | 33–43 | 34–43 | 34–43 | 34–43 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 97–99 | 97–99 | 97–99 | 98–111 | 98–111 | 98–111 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g474/adapter_app_timer.json) | tools v1.21.18 | 1095–1126 | 1663–1680 | 1663–1680 | 1461–1481 | 2277–2316 | 2277–2316 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g474/adapter_app_timer_cc.json) | tools v1.21.18 | 887–910 | 1232–1277 | 1232–1277 | 1117–1131 | 1656–1657 | 1656–1657 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g474/adapter_app_timer_fr.json) | tools v1.21.18 | 1187–1220 | 1729–1784 | 1729–1784 | 1609–1616 | 2421–2451 | 2421–2451 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g474/adapter_app_timer_rw.json) | tools v1.21.18 | 988–1026 | 1365–1410 | 1365–1410 | 1295–1300 | 1906–1938 | 1906–1938 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 23–26 | 23–26 | 23–26 | 34–43 | 34–43 | 34–43 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | tools v1.20.0 | 406–417 | 696–710 | 2226–2240 | 468–469 | 971–979 | 4121–4219 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 352–396 | 362–388 | 362–388 | 444–451 | 444–451 | 444–451 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | tools v1.21.42 | 389–395 | 552–574 | 552–574 | 430–437 | 688–700 | 688–700 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.19.1 | 229–236 | 229–236 | 229–236 | 385–397 | 385–397 | 385–397 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 386–400 | 386–400 | 386–400 | 557–559 | 557–559 | 557–559 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 184 | 328 | 328 | 216 | 404 | 404 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 63–71 | 63–71 | 63–71 | 89–91 | 89–91 | 89–91 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 152–156 | 152–156 | 152–156 | 290–306 | 290–306 | 290–306 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 75 | 75 | 75 | 143–144 | 143–144 | 143–144 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 68 | 68 | 68 | 135–139 | 135–139 | 135–139 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 1008–1027 | 1608–1651 | 1828–1871 | 1719–1732 | 2658–2721 | 3086–3177 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 592–635 | 1233–1280 | 7443–7490 | 812–824 | 2188–2258 | 15328–16208 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 400–409 | 403–409 | 403–409 | 581–594 | 571–588 | 571–588 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 241–267 | 246–266 | 246–266 | 364–372 | 386–391 | 386–391 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 169–174 | 174–179 | 174–179 | 245–249 | 253–255 | 253–255 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 1313–1330 | 1874–1889 | 2094–2109 | 2076–2102 | 3025–3110 | 3453–3566 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="nucleo-h723zg-cycles" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>: cycles per call</summary>

NUCLEO-H723ZG (STM32H723ZGT6, Cortex-M7) at 520 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32h723/adapter_app_timer.json) | tools v1.21.18 | 660–697 | 601–649 | 601–649 | 2710–2904 | 2514–2712 | 2514–2712 |
| [app_timer, continuous counter (C)](../../records/timers/stm32h723/adapter_app_timer_cc.json) | tools v1.21.18 | 495–519 | 449–464 | 449–464 | 2050–2152 | 1864–1982 | 1864–1982 |
| [app_timer, free-running counter (C)](../../records/timers/stm32h723/adapter_app_timer_fr.json) | tools v1.21.18 | 660–697 | 616–649 | 616–649 | 2710–2904 | 2556–2712 | 2556–2712 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32h723/adapter_app_timer_rw.json) | tools v1.21.18 | 574–605 | 541–547 | 541–547 | 2332–2616 | 2188–2358 | 2188–2358 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 128–130 | 226–237 | 1261–1272 | 546–602 | 628–1122 | 1662–7062 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | tools v1.20.0 | 314–317 | 402–426 | 1525–1527 | 1236–1330 | 1592–1686 | 5538–6104 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 163–180 | 157–178 | 157–178 | 660–730 | 644–702 | 644–702 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 125–126 | 121–128 | 121–128 | 512–588 | 498–576 | 498–576 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 93–94 | 103 | 373 | 371–440 | 320–610 | 590–3310 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 177–178 | 172–173 | 172–173 | 750–812 | 726–778 | 726–778 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | tools v1.21.42 | 276–278 | 243–253 | 243–253 | 1174–1266 | 1084–1182 | 1084–1182 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.19.1 | 184–185 | 179–180 | 179–180 | 694–752 | 663–738 | 663–738 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 152–153 | 157 | 157 | 618–704 | 652–724 | 652–724 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 83–84 | 89–90 | 89–90 | 360–384 | 372–402 | 372–402 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 135 | 128 | 128 | 610 | 566 | 566 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32h723/adapter_app_timer.json) | tools v1.21.18 | 660–697 | 247–263 | 742–758 | 2710–2904 | 890–988 | 2330–3194 |
| [app_timer, continuous counter (C)](../../records/timers/stm32h723/adapter_app_timer_cc.json) | tools v1.21.18 | 495–519 | 242–254 | 737–749 | 2050–2152 | 872–964 | 2332–3214 |
| [app_timer, free-running counter (C)](../../records/timers/stm32h723/adapter_app_timer_fr.json) | tools v1.21.18 | 660–697 | 247–264 | 742–759 | 2710–2904 | 918–992 | 2365–3194 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32h723/adapter_app_timer_rw.json) | tools v1.21.18 | 574–605 | 262–278 | 757–773 | 2332–2616 | 958–1048 | 2398–3244 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 128–130 | 226–237 | 1261–1272 | 546–602 | 628–1122 | 1662–7062 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | tools v1.20.0 | 314–317 | 403–427 | 1525–1528 | 1236–1330 | 1592–1686 | 5538–6104 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 163–180 | 182–203 | 407–428 | 660–730 | 670–846 | 896–2368 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 125–126 | 146–161 | 371–611 | 512–588 | 552–706 | 778–2098 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 93–94 | 128 | 623 | 371–440 | 358–636 | 854–3560 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 177–178 | 132 | 402 | 750–812 | 404–552 | 674–1970 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | tools v1.21.42 | 276–278 | 262–272 | 487–497 | 1174–1266 | 1110–1334 | 1334–2774 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.19.1 | 184–185 | 180–181 | 360–361 | 694–752 | 556–630 | 1008–1190 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 152–153 | 153–154 | 153–154 | 618–704 | 612–690 | 612–690 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 83–84 | 89–90 | 89–90 | 360–384 | 372–402 | 372–402 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 134 | 99 | 459 | 610 | 252 | 612 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32h723/adapter_app_timer.json) | tools v1.21.18 | 252–269 | 287–302 | 1277–1292 | 922–1004 | 1030–1184 | 3910–5684 |
| [app_timer, continuous counter (C)](../../records/timers/stm32h723/adapter_app_timer_cc.json) | tools v1.21.18 | 244–256 | 281–283 | 1271–1273 | 888–1042 | 980–1184 | 3912–5684 |
| [app_timer, free-running counter (C)](../../records/timers/stm32h723/adapter_app_timer_fr.json) | tools v1.21.18 | 252–269 | 287–303 | 1277–1293 | 922–1004 | 1056–1184 | 3945–5684 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32h723/adapter_app_timer_rw.json) | tools v1.21.18 | 255–262 | 301–314 | 1291–1304 | 924–1064 | 1098–1230 | 3978–5730 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 128–130 | 226–237 | 1261–1272 | 546–602 | 628–1122 | 1662–7062 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | tools v1.20.0 | 314–317 | 402–426 | 1525–1527 | 1236–1330 | 1592–1686 | 5538–6104 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 168–182 | 203–222 | 653–672 | 700–752 | 710–1038 | 1160–4098 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 130–132 | 168–213 | 618–1113 | 538–598 | 574–832 | 1024–3696 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 99 | 150 | 870 | 397–450 | 380–658 | 1100–3808 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 126–127 | 159 | 699 | 426–482 | 432–686 | 972–3566 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | tools v1.21.42 | 267–268 | 278–293 | 728–743 | 1166–1262 | 1122–1426 | 1572–4306 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.19.1 | 164–165 | 195–196 | 555–556 | 586–594 | 624–686 | 1420–1804 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 152–153 | 153–154 | 153–154 | 618–704 | 612–690 | 612–690 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 83–84 | 89–90 | 89–90 | 360–384 | 372–402 | 372–402 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 81 | 135 | 855 | 286 | 288 | 1008 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32h723/adapter_app_timer.json) | tools v1.21.18 | 278–287 | 554–590 | 554–590 | 1058–1204 | 2272–2452 | 2272–2452 |
| [app_timer, continuous counter (C)](../../records/timers/stm32h723/adapter_app_timer_cc.json) | tools v1.21.18 | 242–245 | 402–405 | 402–405 | 864–1062 | 1596–1704 | 1596–1704 |
| [app_timer, free-running counter (C)](../../records/timers/stm32h723/adapter_app_timer_fr.json) | tools v1.21.18 | 278–287 | 554–590 | 554–590 | 1076–1192 | 2262–2460 | 2262–2460 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32h723/adapter_app_timer_rw.json) | tools v1.21.18 | 281–286 | 473–475 | 473–475 | 1094–1176 | 1848–2062 | 1848–2062 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 86–90 | 214–217 | 1114–1117 | 304–352 | 602–934 | 1502–6334 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 172–174 | 178–180 | 178–180 | 608–668 | 628–698 | 628–698 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 116–118 | 118–120 | 118–120 | 424–518 | 451–518 | 451–518 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 32 | 32 | 32 | 104–146 | 104–146 | 104–146 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 145–146 | 179–182 | 179–182 | 648–724 | 787–883 | 787–883 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | tools v1.21.42 | 241–245 | 251–261 | 251–261 | 956–1092 | 1096–1184 | 1096–1184 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.19.1 | 102–103 | 102–103 | 102–103 | 326–368 | 326–368 | 326–368 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 111 | 111 | 111 | 388–448 | 388–448 | 388–448 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 67 | 67 | 67 | 216–254 | 216–254 | 216–254 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 61 | 130 | 130 | 184 | 524 | 524 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32h723/adapter_app_timer.json) | tools v1.21.18 | 278–287 | 153–157 | 153–157 | 1058–1204 | 492–600 | 492–600 |
| [app_timer, continuous counter (C)](../../records/timers/stm32h723/adapter_app_timer_cc.json) | tools v1.21.18 | 242–245 | 153–157 | 153–157 | 864–1062 | 484–628 | 484–628 |
| [app_timer, free-running counter (C)](../../records/timers/stm32h723/adapter_app_timer_fr.json) | tools v1.21.18 | 278–287 | 153–157 | 153–157 | 1076–1192 | 486–616 | 486–616 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32h723/adapter_app_timer_rw.json) | tools v1.21.18 | 281–286 | 153–154 | 153–154 | 1094–1176 | 486–602 | 486–602 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 86–90 | 209–211 | 1092–1094 | 304–352 | 598–878 | 1474–5380 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 172–174 | 179–181 | 178–180 | 608–668 | 628–698 | 628–698 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 116–118 | 158 | 473 | 424–518 | 509–632 | 823–2035 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 32 | 58 | 193 | 104–146 | 156–276 | 292–1626 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 145–146 | 80–81 | 80–81 | 648–724 | 292–350 | 292–350 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | tools v1.21.42 | 241–245 | 291–292 | 471–472 | 956–1092 | 1110–1306 | 1290–2746 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.19.1 | 102–103 | 158–159 | 297–298 | 326–368 | 492–544 | 904–1078 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 111 | 97 | 97 | 388–448 | 350–380 | 350–380 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 67 | 67 | 44 | 216–254 | 216–254 | 140–162 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 61 | 89 | 314 | 184 | 330 | 1680 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32h723/adapter_app_timer.json) | tools v1.21.18 | 278–287 | 167–171 | 167–171 | 1058–1204 | 560–640 | 560–640 |
| [app_timer, continuous counter (C)](../../records/timers/stm32h723/adapter_app_timer_cc.json) | tools v1.21.18 | 242–245 | 167–171 | 167–171 | 864–1062 | 560–668 | 560–668 |
| [app_timer, free-running counter (C)](../../records/timers/stm32h723/adapter_app_timer_fr.json) | tools v1.21.18 | 278–287 | 167–171 | 167–171 | 1076–1192 | 566–658 | 566–658 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32h723/adapter_app_timer_rw.json) | tools v1.21.18 | 281–286 | 167–168 | 167–168 | 1094–1176 | 566–650 | 566–650 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 86–90 | 206–208 | 1061–1063 | 304–352 | 564–992 | 1420–6752 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 172–174 | 173–175 | 173–175 | 608–668 | 608–668 | 608–668 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 116–118 | 186 | 816 | 424–518 | 537–752 | 1167–3603 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 32 | 70 | 340 | 104–146 | 168–396 | 438–3096 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 145–146 | 80–81 | 80–81 | 648–724 | 292–350 | 292–350 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | tools v1.21.42 | 241–245 | 342–344 | 702–704 | 956–1092 | 1268–1558 | 1628–4404 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.19.1 | 102–103 | 174–176 | 440–441 | 326–368 | 534–590 | 1272–1642 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 111 | 97 | 97 | 388–448 | 350–380 | 350–380 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 67 | 44 | 44 | 216–254 | 140–162 | 140–162 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 61 | 109 | 559 | 184 | 450 | 3150 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 19–20 | 19–20 | 19–20 | 74–88 | 74–88 | 74–88 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 53–54 | 53 | 53 | 206–286 | 206–286 | 206–286 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32h723/adapter_app_timer.json) | tools v1.21.18 | 602–624 | 872–878 | 872–878 | 2554–2746 | 3638–3872 | 3638–3872 |
| [app_timer, continuous counter (C)](../../records/timers/stm32h723/adapter_app_timer_cc.json) | tools v1.21.18 | 457–461 | 604–619 | 604–619 | 1824–2016 | 2528–2642 | 2528–2642 |
| [app_timer, free-running counter (C)](../../records/timers/stm32h723/adapter_app_timer_fr.json) | tools v1.21.18 | 639–666 | 915–928 | 915–928 | 2708–2954 | 3888–4088 | 3888–4088 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32h723/adapter_app_timer_rw.json) | tools v1.21.18 | 530–551 | 688–697 | 688–697 | 2198–2344 | 2884–3042 | 2884–3042 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 19 | 19 | 19 | 78–90 | 78–90 | 78–90 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | tools v1.20.0 | 197–198 | 353 | 1155–1163 | 722–808 | 1322–1384 | 4026–4592 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 179–180 | 179–183 | 179–183 | 784–840 | 791–839 | 791–839 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | tools v1.21.42 | 185–190 | 246–258 | 246–258 | 814–906 | 1080–1144 | 1080–1144 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.19.1 | 152 | 152 | 152 | 622–668 | 604–648 | 604–648 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 272–274 | 272–274 | 272–274 | 1042–1144 | 1042–1144 | 1042–1144 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 91 | 162 | 162 | 364 | 708 | 708 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 44–46 | 37–44 | 37–44 | 160–187 | 130–170 | 130–170 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 88–89 | 88–89 | 88–89 | 390–418 | 390–418 | 390–418 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 37 | 37–43 | 37–43 | 196–246 | 212–246 | 212–246 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 37–39 | 37 | 37 | 191–208 | 188–208 | 188–208 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 411–412 | 673–677 | 783–789 | 1470–1552 | 2430–2526 | 2854–2978 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 311–317 | 615–616 | 3320–3323 | 1149–1274 | 2497–3250 | 14570–21992 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 243–261 | 247–261 | 247–261 | 888–1000 | 878–990 | 878–990 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 151–160 | 162 | 162 | 622–734 | 626–746 | 626–746 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 97 | 95 | 95 | 362–420 | 356–426 | 356–426 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 579–580 | 828–837 | 938–949 | 2010–2114 | 2958–3062 | 3388–3504 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="nucleo-g0b1re-cycles" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>: cycles per call</summary>

NUCLEO-G0B1RE (STM32G0B1RET6, Cortex-M0+) at 64 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g0b1/adapter_app_timer.json) | tools v1.21.18 | 1322–1325 | 1322–1325 | 1322–1325 | 1522–1536 | 1522–1536 | 1522–1536 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_cc.json) | tools v1.21.18 | 975–984 | 975–984 | 975–984 | 1136–1148 | 1136–1148 | 1136–1148 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_fr.json) | tools v1.21.18 | 1322–1325 | 1322–1325 | 1322–1325 | 1522–1536 | 1522–1536 | 1522–1536 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g0b1/adapter_app_timer_rw.json) | tools v1.21.18 | 1168–1183 | 1168–1183 | 1168–1183 | 1349–1371 | 1349–1371 | 1349–1371 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 291–298 | 552–559 | 3162–3169 | 337–343 | 742–748 | 4792–4798 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | tools v1.20.0 | 693–696 | 1132–1148 | 5543–5693 | 815–823 | 1406–1412 | 7255–7395 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 348–352 | 348–352 | 348–352 | 411–415 | 411–415 | 411–415 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 250–256 | 250–256 | 250–256 | 285–289 | 285–289 | 285–289 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 178–185 | 250–257 | 970–977 | 215–225 | 333–341 | 1413–1601 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 481–499 | 481–499 | 481–499 | 570–574 | 570–574 | 570–574 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | tools v1.21.42 | 568–582 | 568–582 | 568–582 | 660–666 | 660–666 | 660–666 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.19.1 | 301–304 | 301–304 | 301–304 | 351–357 | 351–357 | 351–357 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 291–297 | 293–297 | 293–297 | 332–334 | 332–334 | 332–334 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 332–343 | 332–343 | 332–343 | 389–399 | 389–399 | 389–399 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 320 | 320 | 320 | 374 | 374 | 374 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g0b1/adapter_app_timer.json) | tools v1.21.18 | 1322–1325 | 628–650 | 2248–2450 | 1522–1536 | 775–785 | 2980–3080 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_cc.json) | tools v1.21.18 | 975–984 | 600–617 | 2220–2417 | 1136–1148 | 736–752 | 2941–3047 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_fr.json) | tools v1.21.18 | 1322–1325 | 628–650 | 2248–2450 | 1522–1536 | 775–785 | 2980–3080 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g0b1/adapter_app_timer_rw.json) | tools v1.21.18 | 1168–1183 | 624–654 | 2244–2454 | 1349–1371 | 779–781 | 2984–3076 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 291–298 | 552–559 | 3162–3169 | 337–343 | 742–748 | 4792–4798 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | tools v1.20.0 | 693–696 | 1134–1151 | 5545–5696 | 815–823 | 1408–1416 | 7257–7399 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 348–352 | 403–408 | 898–903 | 411–415 | 496–500 | 1261–1265 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 250–256 | 300–306 | 750–756 | 285–289 | 365–369 | 1085–1089 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 178–185 | 327–332 | 1722–1727 | 215–225 | 446–448 | 2563–2651 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 481–499 | 340–368 | 1150–1268 | 570–574 | 440–456 | 1700–1806 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | tools v1.21.42 | 568–582 | 628–642 | 1168–1182 | 660–666 | 750–766 | 1560–1666 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.19.1 | 301–304 | 299–304 | 703–803 | 351–357 | 358 | 944–992 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 291–297 | 299–304 | 299–304 | 332–334 | 343 | 343 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 332–343 | 323–334 | 333–344 | 389–399 | 381–387 | 390–398 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 320 | 198 | 828 | 374 | 250 | 1150 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g0b1/adapter_app_timer.json) | tools v1.21.18 | 459–467 | 783–827 | 4023–4427 | 544–546 | 987–1003 | 5397–5593 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_cc.json) | tools v1.21.18 | 427–434 | 755–794 | 3995–4394 | 507–511 | 948–970 | 5358–5560 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_fr.json) | tools v1.21.18 | 459–467 | 783–827 | 4023–4427 | 544–546 | 987–1003 | 5397–5593 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g0b1/adapter_app_timer_rw.json) | tools v1.21.18 | 455–471 | 779–831 | 4019–4431 | 540–550 | 991–999 | 5401–5589 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 291–298 | 552–559 | 3162–3169 | 337–343 | 742–748 | 4792–4798 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | tools v1.20.0 | 695–699 | 1134–1151 | 5545–5696 | 819–825 | 1408–1416 | 7257–7399 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 359–366 | 458–463 | 1448–1453 | 422–428 | 575–581 | 2105–2111 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 257–263 | 347–353 | 1247–1253 | 298–302 | 442–446 | 1882–1886 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 187–192 | 394–399 | 2464–2469 | 228–238 | 543–553 | 3693–3703 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 254–268 | 416–451 | 2036–2251 | 307–315 | 559–585 | 3079–3285 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | tools v1.21.42 | 561–576 | 669–684 | 1749–1764 | 656–664 | 818–844 | 2438–2644 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.19.1 | 255–260 | 341–359 | 1151–1349 | 298 | 421–425 | 1591–1685 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 291–297 | 299–304 | 299–304 | 332–334 | 343 | 343 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 332–343 | 333–344 | 333–344 | 389–399 | 390–400 | 390–398 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 136 | 262 | 1522 | 164 | 344 | 2144 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g0b1/adapter_app_timer.json) | tools v1.21.18 | 427–435 | 1094–1098 | 1094–1098 | 512 | 1257–1273 | 1257–1273 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_cc.json) | tools v1.21.18 | 365–369 | 780–786 | 780–786 | 432–434 | 912–916 | 912–916 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_fr.json) | tools v1.21.18 | 429–433 | 1094–1100 | 1094–1100 | 510–514 | 1259–1271 | 1259–1271 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g0b1/adapter_app_timer_rw.json) | tools v1.21.18 | 427–435 | 946–949 | 946–949 | 512 | 1088–1104 | 1088–1104 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 137–140 | 380–389 | 2360–2369 | 152–154 | 502–506 | 3562–3566 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 260–261 | 262–263 | 262–263 | 302 | 305 | 305 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 194–198 | 194–198 | 194–198 | 221–229 | 221–229 | 221–229 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 46–48 | 46–48 | 46–48 | 55–57 | 55–57 | 55–57 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 226–233 | 356–359 | 356–359 | 260–268 | 414–424 | 414–424 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | tools v1.21.42 | 414–420 | 569–583 | 569–583 | 475–479 | 667–669 | 667–669 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.19.1 | 148–150 | 148–150 | 148–150 | 170–172 | 170–172 | 170–172 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 153–160 | 153–160 | 153–160 | 175–185 | 175–185 | 175–185 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 125–126 | 125–126 | 125–126 | 152–154 | 152–154 | 152–154 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 85 | 269 | 269 | 107 | 320 | 320 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g0b1/adapter_app_timer.json) | tools v1.21.18 | 427–435 | 241 | 241 | 512 | 285–291 | 285–291 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_cc.json) | tools v1.21.18 | 365–369 | 241 | 241 | 432–434 | 285–291 | 285–291 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_fr.json) | tools v1.21.18 | 429–433 | 241 | 241 | 510–514 | 287–289 | 287–289 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g0b1/adapter_app_timer_rw.json) | tools v1.21.18 | 427–435 | 241 | 241 | 512 | 285–291 | 285–291 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 137–140 | 376–384 | 2401–2409 | 152–154 | 494–508 | 3509–3703 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 260–261 | 262–263 | 262–263 | 302 | 305 | 305 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 194–198 | 264–269 | 939–944 | 221–229 | 331–335 | 1366–1370 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 46–48 | 86–88 | 446–448 | 55–57 | 115–127 | 655–757 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 226–233 | 119–121 | 119–121 | 260–268 | 134–140 | 134–140 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | tools v1.21.42 | 414–420 | 612–627 | 1017–1032 | 475–479 | 742–744 | 1417–1419 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.19.1 | 148–150 | 180–182 | 496–498 | 170–172 | 221–225 | 673–723 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 153–160 | 154–155 | 154–155 | 175–185 | 178–184 | 178–184 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 125–126 | 114–118 | 69 | 152–154 | 143 | 83–85 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 85 | 134 | 629 | 107 | 182 | 947 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g0b1/adapter_app_timer.json) | tools v1.21.18 | 427–435 | 245–247 | 245–247 | 512 | 291–299 | 291–299 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_cc.json) | tools v1.21.18 | 365–369 | 245–247 | 245–247 | 432–434 | 291–299 | 291–299 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_fr.json) | tools v1.21.18 | 429–433 | 245–247 | 245–247 | 510–514 | 293–297 | 293–297 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g0b1/adapter_app_timer_rw.json) | tools v1.21.18 | 427–435 | 245–247 | 245–247 | 512 | 291–299 | 291–299 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 137–140 | 385–393 | 2455–2463 | 152–154 | 492–524 | 3462–3854 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 260–261 | 260–261 | 260–261 | 302 | 302 | 302 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 194–198 | 324–329 | 1674–1679 | 221–229 | 423–427 | 2493–2497 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 46–48 | 118–120 | 838–840 | 55–57 | 163–183 | 1243–1443 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 226–233 | 119–121 | 119–121 | 260–268 | 134–140 | 134–140 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | tools v1.21.42 | 414–420 | 672–686 | 1482–1496 | 475–479 | 830–836 | 2180–2186 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.19.1 | 148–150 | 208–210 | 838–840 | 170–172 | 261–269 | 1161–1259 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 153–160 | 154–155 | 154–155 | 175–185 | 178–184 | 178–184 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 125–126 | 69 | 69 | 152–154 | 83–85 | 83–85 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 85 | 178 | 1168 | 107 | 250 | 1780 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 28–30 | 28–30 | 28–30 | 30–32 | 30–32 | 30–32 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 95–101 | 95–101 | 95–101 | 107–111 | 107–111 | 107–111 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/stm32g0b1/adapter_app_timer.json) | tools v1.21.18 | 1245–1249 | 1929–1933 | 1929–1933 | 1444–1454 | 2219–2239 | 2219–2239 |
| [app_timer, continuous counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_cc.json) | tools v1.21.18 | 967–972 | 1396–1415 | 1396–1415 | 1133 | 1636–1646 | 1636–1646 |
| [app_timer, free-running counter (C)](../../records/timers/stm32g0b1/adapter_app_timer_fr.json) | tools v1.21.18 | 1348–1359 | 2029–2046 | 2029–2046 | 1563–1577 | 2335–2365 | 2335–2365 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/stm32g0b1/adapter_app_timer_rw.json) | tools v1.21.18 | 1093–1099 | 1629–1637 | 1629–1637 | 1283–1285 | 1889–1901 | 1889–1901 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 28–30 | 28–30 | 28–30 | 30–32 | 30–32 | 30–32 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | tools v1.20.0 | 391–396 | 907–928 | 4417–4618 | 452–456 | 1106–1116 | 5696–5886 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 413–426 | 413–426 | 413–426 | 482–484 | 482–484 | 482–484 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | tools v1.21.42 | 366–377 | 570–580 | 570–580 | 409–421 | 659–661 | 659–661 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.19.1 | 302–310 | 302–310 | 302–310 | 357–359 | 357–359 | 357–359 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 481–489 | 481–489 | 481–489 | 564–580 | 564–580 | 564–580 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 177 | 360 | 360 | 207 | 424 | 424 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 73–81 | 73–81 | 73–81 | 82–88 | 82–88 | 82–88 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 230–237 | 230–237 | 230–237 | 269–273 | 269–273 | 269–273 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 107–110 | 107–110 | 107–110 | 116–118 | 116–118 | 116–118 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 120–130 | 120–130 | 120–130 | 134–142 | 134–142 | 134–142 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 1805–1822 | 3043–3048 | 3591–3604 | 2274–2290 | 3754–3778 | 4402–4446 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 659–665 | 1704–1787 | 11604–12407 | 781–785 | 1994–2080 | 13514–14500 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 474–493 | 476–489 | 476–489 | 569–577 | 573–577 | 573–577 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 328–333 | 336–341 | 336–341 | 362–368 | 374–380 | 374–380 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 238–244 | 247–254 | 247–254 | 267–269 | 280–284 | 280–284 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 2164–2180 | 3411–3417 | 3959–3973 | 2715–2729 | 4199–4225 | 4847–4893 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="sam-d20-xplained-pro-cycles" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>: cycles per call</summary>

SAM D20 Xplained Pro (ATSAMD20J18A, Cortex-M0+) at 48 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/samd20/adapter_app_timer.json) | tools v1.21.18 | 1203–1218 | 1203–1218 | 1203–1218 | 1321 | 1321 | 1321 |
| [app_timer, continuous counter (C)](../../records/timers/samd20/adapter_app_timer_cc.json) | tools v1.21.18 | 908–912 | 908–912 | 908–912 | 1000 | 1000 | 1000 |
| [app_timer, free-running counter (C)](../../records/timers/samd20/adapter_app_timer_fr.json) | tools v1.21.18 | 1203–1218 | 1203–1218 | 1203–1218 | 1321 | 1321 | 1321 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/samd20/adapter_app_timer_rw.json) | tools v1.21.18 | 1074–1088 | 1074–1088 | 1074–1088 | 1180 | 1180 | 1180 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 263–273 | 526–534 | 3136–3144 | 296 | 683 | 4553 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | tools v1.20.0 | 656–664 | 1078–1088 | 5263–5319 | 738 | 1314 | 7095 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 340–343 | 340–343 | 340–343 | 375 | 375 | 375 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 229–234 | 229–234 | 229–234 | 253 | 253 | 253 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 174–176 | 246–248 | 966–968 | 196 | 304 | 1384 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 458–462 | 458–462 | 458–462 | 503 | 503 | 503 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | tools v1.21.42 | 530–535 | 530–535 | 530–535 | 580 | 580 | 580 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.19.1 | 280–287 | 280–287 | 280–287 | 311 | 311 | 311 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 258–267 | 258–267 | 258–267 | 293 | 293 | 293 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 321–325 | 321–325 | 321–325 | 355 | 355 | 355 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 305 | 305 | 305 | 337 | 337 | 337 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/samd20/adapter_app_timer.json) | tools v1.21.18 | 1203–1218 | 594–599 | 2079–2084 | 1321 | 709 | 2824 |
| [app_timer, continuous counter (C)](../../records/timers/samd20/adapter_app_timer_cc.json) | tools v1.21.18 | 908–912 | 567–572 | 2052–2057 | 1000 | 681 | 2796 |
| [app_timer, free-running counter (C)](../../records/timers/samd20/adapter_app_timer_fr.json) | tools v1.21.18 | 1203–1218 | 594–599 | 2079–2084 | 1321 | 709 | 2824 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/samd20/adapter_app_timer_rw.json) | tools v1.21.18 | 1074–1088 | 594–598 | 2079–2083 | 1180 | 709 | 2824 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 263–273 | 526–534 | 3136–3144 | 296 | 678 | 4503 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | tools v1.20.0 | 656–664 | 1080–1090 | 5265–5321 | 738 | 1316 | 7097 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 340–343 | 395–399 | 890–894 | 375 | 455 | 1175 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 229–234 | 280–285 | 730–735 | 253 | 328 | 1003 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 174–176 | 322–323 | 1717–1718 | 196 | 409 | 2434 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 458–462 | 336–340 | 1146–1150 | 503 | 403 | 1573 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | tools v1.21.42 | 530–535 | 590–595 | 1130–1135 | 580 | 670 | 1480 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.19.1 | 280–287 | 289–293 | 695–698 | 311 | 325 | 912 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 258–267 | 269–274 | 269–274 | 293 | 302 | 302 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 321–325 | 315–317 | 322–325 | 355 | 348 | 357 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 305 | 196 | 826 | 337 | 234 | 1089 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/samd20/adapter_app_timer.json) | tools v1.21.18 | 437–445 | 734–742 | 3704–3712 | 486 | 909 | 5139 |
| [app_timer, continuous counter (C)](../../records/timers/samd20/adapter_app_timer_cc.json) | tools v1.21.18 | 410–418 | 707–715 | 3677–3685 | 458 | 881 | 5111 |
| [app_timer, free-running counter (C)](../../records/timers/samd20/adapter_app_timer_fr.json) | tools v1.21.18 | 437–445 | 734–742 | 3704–3712 | 486 | 909 | 5139 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/samd20/adapter_app_timer_rw.json) | tools v1.21.18 | 437–444 | 734–741 | 3704–3711 | 486 | 909 | 5139 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 263–273 | 526–534 | 3136–3144 | 295 | 673 | 4453 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | tools v1.20.0 | 659–666 | 1080–1090 | 5265–5321 | 740 | 1316 | 7097 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 347–350 | 446–449 | 1436–1439 | 384 | 528 | 1968 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 237–242 | 327–332 | 1227–1232 | 264 | 399 | 1749 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 182–183 | 389–390 | 2459–2460 | 207 | 504 | 3474 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 251–255 | 413–417 | 2033–2037 | 281 | 515 | 2855 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | tools v1.21.42 | 526–531 | 634–639 | 1714–1719 | 579 | 741 | 2361 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.19.1 | 242–245 | 331–334 | 1141–1144 | 266 | 386 | 1556 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 258–267 | 269–274 | 269–274 | 293 | 302 | 302 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 321–325 | 322–326 | 322–325 | 355 | 357 | 357 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 134 | 260 | 1520 | 151 | 322 | 2032 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/samd20/adapter_app_timer.json) | tools v1.21.18 | 400–403 | 989–1003 | 989–1003 | 440 | 1087 | 1087 |
| [app_timer, continuous counter (C)](../../records/timers/samd20/adapter_app_timer_cc.json) | tools v1.21.18 | 340–342 | 721–725 | 721–725 | 372 | 794 | 794 |
| [app_timer, free-running counter (C)](../../records/timers/samd20/adapter_app_timer_fr.json) | tools v1.21.18 | 401–404 | 988–1002 | 988–1002 | 440 | 1087 | 1087 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/samd20/adapter_app_timer_rw.json) | tools v1.21.18 | 401–403 | 861–874 | 861–874 | 440 | 946 | 946 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 120–123 | 362–364 | 2342–2344 | 131 | 456 | 3336 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 246–250 | 248–253 | 248–253 | 273 | 276 | 276 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 181–183 | 181–183 | 181–183 | 197 | 197 | 197 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 46 | 46 | 46 | 49 | 49 | 49 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 204–209 | 331–338 | 331–338 | 222 | 363 | 363 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | tools v1.21.42 | 378–380 | 533–537 | 533–537 | 413 | 585 | 585 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.19.1 | 141–144 | 141–144 | 141–144 | 154 | 154 | 154 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 145–151 | 145–151 | 145–151 | 158 | 158 | 158 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 123 | 123 | 123 | 137 | 137 | 137 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 87 | 258 | 258 | 97 | 284 | 284 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/samd20/adapter_app_timer.json) | tools v1.21.18 | 400–403 | 234–239 | 234–239 | 440 | 259 | 259 |
| [app_timer, continuous counter (C)](../../records/timers/samd20/adapter_app_timer_cc.json) | tools v1.21.18 | 340–342 | 233–238 | 233–238 | 372 | 259 | 259 |
| [app_timer, free-running counter (C)](../../records/timers/samd20/adapter_app_timer_fr.json) | tools v1.21.18 | 401–404 | 235–239 | 235–239 | 440 | 259 | 259 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/samd20/adapter_app_timer_rw.json) | tools v1.21.18 | 401–403 | 234–238 | 234–238 | 440 | 259 | 259 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 120–123 | 363–364 | 2388–2389 | 131 | 455 | 3380 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 246–250 | 248–253 | 248–253 | 273 | 276 | 276 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 181–183 | 253–255 | 928–930 | 197 | 302 | 1292 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 46 | 86 | 446 | 49 | 109 | 649 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 204–209 | 110–116 | 110–116 | 222 | 121 | 121 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | tools v1.21.42 | 378–380 | 579–583 | 984–988 | 413 | 655 | 1285 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.19.1 | 141–144 | 182–184 | 498–500 | 154 | 205 | 657 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 145–151 | 149–151 | 149–151 | 158 | 161 | 161 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 123 | 115–117 | 69–70 | 137 | 129 | 76 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 87 | 134 | 629 | 97 | 167 | 887 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/samd20/adapter_app_timer.json) | tools v1.21.18 | 400–403 | 237–243 | 237–243 | 440 | 263 | 263 |
| [app_timer, continuous counter (C)](../../records/timers/samd20/adapter_app_timer_cc.json) | tools v1.21.18 | 340–342 | 236–242 | 236–242 | 372 | 263 | 263 |
| [app_timer, free-running counter (C)](../../records/timers/samd20/adapter_app_timer_fr.json) | tools v1.21.18 | 401–404 | 238–243 | 238–243 | 440 | 263 | 263 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/samd20/adapter_app_timer_rw.json) | tools v1.21.18 | 401–403 | 237–242 | 237–242 | 440 | 263 | 263 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 120–123 | 367–369 | 2437–2439 | 131 | 462 | 3432 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 246–250 | 246–250 | 246–250 | 273 | 273 | 273 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 181–183 | 313–315 | 1663–1665 | 197 | 390 | 2370 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 46 | 118 | 838 | 49 | 157 | 1237 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 204–209 | 110–116 | 110–116 | 222 | 121 | 121 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | tools v1.21.42 | 378–380 | 636–640 | 1446–1450 | 413 | 736 | 1996 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.19.1 | 141–144 | 210–212 | 840–842 | 154 | 245 | 1145 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 145–151 | 149–151 | 149–151 | 158 | 161 | 161 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 123 | 69–70 | 69–70 | 137 | 76 | 76 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 87 | 178 | 1168 | 97 | 231 | 1671 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 24 | 24 | 24 | 26 | 26 | 26 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 85–89 | 85–89 | 85–89 | 93 | 93 | 93 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [app_timer (C)](../../records/timers/samd20/adapter_app_timer.json) | tools v1.21.18 | 1138–1148 | 1749–1770 | 1749–1770 | 1252 | 1924 | 1924 |
| [app_timer, continuous counter (C)](../../records/timers/samd20/adapter_app_timer_cc.json) | tools v1.21.18 | 902–908 | 1309–1312 | 1309–1312 | 990 | 1436 | 1436 |
| [app_timer, free-running counter (C)](../../records/timers/samd20/adapter_app_timer_fr.json) | tools v1.21.18 | 1235–1249 | 1849–1871 | 1849–1871 | 1357 | 2028 | 2028 |
| [app_timer, reconfigured without stopping (C)](../../records/timers/samd20/adapter_app_timer_rw.json) | tools v1.21.18 | 1016–1025 | 1498–1516 | 1498–1516 | 1114 | 1645 | 1645 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 24 | 24 | 24 | 26 | 26 | 26 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | tools v1.20.0 | 370–372 | 862–865 | 4192–4195 | 398 | 1026 | 5616 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 381–388 | 381–388 | 381–388 | 419 | 419 | 419 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | tools v1.21.42 | 327–332 | 527–529 | 527–529 | 352 | 573 | 573 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.19.1 | 287–288 | 287–288 | 287–288 | 314 | 314 | 314 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 457–470 | 457–470 | 457–470 | 505 | 505 | 505 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 167 | 342 | 342 | 181 | 377 | 377 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 71 | 71 | 71 | 76 | 76 | 76 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 217–222 | 217–222 | 217–222 | 243 | 243 | 243 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 91–94 | 91–94 | 91–94 | 101 | 101 | 101 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 108–112 | 108–112 | 108–112 | 120 | 120 | 120 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 1908–1930 | 3150–3160 | 3700–3704 | 2187 | 3566 | 4174 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 640–643 | 1473–1615 | 9213–10795 | 700 | 1813 | 12433 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 464–471 | 467–473 | 467–473 | 519 | 523 | 523 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 293–295 | 300–303 | 300–303 | 317 | 327 | 327 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 213–215 | 224–226 | 224–226 | 230 | 244 | 244 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 2277–2296 | 3522–3530 | 4072–4074 | 2598 | 3981 | 4589 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<!-- /table:timers-cycles -->

<details id="on-the-host" markdown="1">
<summary><strong>On the host</strong>: the scenario test, and what was observed of the points not documented</summary>

On the host every library also ran the scenario test (random sequences of start, stop and time passing, with
AddressSanitizer and UndefinedBehaviorSanitizer) and the concurrency check with an interrupt at every instruction.
Every library passes every judged point there. What was observed of the points they do not document, for most of them
also in [`kinds/timers/README.md`](../../kinds/timers/README.md) ("The points not documented"):
- how late an alarm fires where no bound is documented: app_timer up to 12,283 ticks after its due time, up to 15,045
  with a free-running counter (in sequences of 20,000 steps, over which the time it loses adds up; its documentation
  names the loss: [the finding](../../verify/findings/app-timer-lost-time/README.md)), and with its option for a
  continuous counter by the end of the first service at or after it; NuttX and rtic-time up to 1 tick after it; the
  others by the end of the first service at or after it;
- the order of alarms that expire together, where none is documented: Contiki-NG newest-set first; timeout.c, and
  app_timer but for its continuous counter, not always in the order of their due times; the others in that order;
- in S2 where the library documents nothing about calls from an interrupt: MultiTimer, lwIP, Contiki-NG and timeout.c
  lose alarms in some trials; RIOT, embassy-time and rtic-time showed nothing.

</details>
