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
| Contiki-NG ctimer (C) | tools v1.20.0 | not applicable (the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts") | not applicable (“It is not safe to manipulate callback timers within an interrupt context”) | not applicable | not applicable |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.21.45 | [<span class="v-ok">passed</span>, 40821 trials](../../records/timers-isr/400/nrf5340/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 6084 / 2779 | 12 of 317 |
| equeue (C) | tools v1.21.7 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 284724 trials](../../records/timers-isr/400/nrf5340/adapter_equeue.json) (within its documentation) | – | 91 of 442 |
| lwIP timeouts, NO_SYS (C) | tools v1.19.0 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| MultiTimer (C) | tools v1.19.0 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| NuttX watchdog timers (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 22023 trials](../../records/timers-isr/400/nrf5340/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 134280 trials](../../records/timers-isr/400/nrf5340/adapter_nuttx.json) (within its documentation) | 2953 / 1054 | 46 of 228 |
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
| Contiki-NG ctimer (C) | tools v1.20.0 | not applicable (the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts") | not applicable (“It is not safe to manipulate callback timers within an interrupt context”) | not applicable | not applicable |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.21.45 | [<span class="v-ok">passed</span>, 41913 trials](../../records/timers-isr/400/rp2350/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 11906 / 367 | 12 of 317 |
| equeue (C) | tools v1.21.7 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 528900 trials](../../records/timers-isr/400/rp2350/adapter_equeue.json) (within its documentation) | – | 91 of 442 |
| lwIP timeouts, NO_SYS (C) | tools v1.19.0 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| MultiTimer (C) | tools v1.19.0 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| NuttX watchdog timers (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 43481 trials](../../records/timers-isr/400/rp2350/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 284532 trials](../../records/timers-isr/400/rp2350/adapter_nuttx.json) (within its documentation) | 5846 / 148 | 46 of 228 |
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
| Contiki-NG ctimer (C) | tools v1.20.0 | not applicable (the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts") | not applicable (“It is not safe to manipulate callback timers within an interrupt context”) | not applicable | not applicable |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.21.45 | [<span class="v-ok">passed</span>, 41916 trials](../../records/timers-isr/400/stm32g474/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 6020 / 3227 | 11 of 317 |
| equeue (C) | tools v1.21.7 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 272664 trials](../../records/timers-isr/400/stm32g474/adapter_equeue.json) (within its documentation) | – | 90 of 443 |
| lwIP timeouts, NO_SYS (C) | tools v1.19.0 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| MultiTimer (C) | tools v1.19.0 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| NuttX watchdog timers (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 21524 trials](../../records/timers-isr/400/stm32g474/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 128622 trials](../../records/timers-isr/400/stm32g474/adapter_nuttx.json) (within its documentation) | 2631 / 1301 | 46 of 228 |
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
| Contiki-NG ctimer (C) | tools v1.20.0 | not applicable (the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts") | not applicable (“It is not safe to manipulate callback timers within an interrupt context”) | not applicable | not applicable |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.21.45 | [<span class="v-ok">passed</span>, 33678 trials](../../records/timers-isr/400/stm32h723/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 5450 / 1532 | 8 of 332 |
| equeue (C) | tools v1.21.7 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 309984 trials](../../records/timers-isr/400/stm32h723/adapter_equeue.json) (within its documentation) | – | 71 of 446 |
| lwIP timeouts, NO_SYS (C) | tools v1.19.0 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| MultiTimer (C) | tools v1.19.0 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| NuttX watchdog timers (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 18275 trials](../../records/timers-isr/400/stm32h723/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 112296 trials](../../records/timers-isr/400/stm32h723/adapter_nuttx.json) (within its documentation) | 744 / 652 | 40 of 230 |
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
| Contiki-NG ctimer (C) | tools v1.20.0 | not applicable (the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts") | not applicable (“It is not safe to manipulate callback timers within an interrupt context”) | not applicable | not applicable |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.21.45 | [<span class="v-ok">passed</span>, 54522 trials](../../records/timers-isr/400/stm32g0b1/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 7464 / 5753 | 12 of 370 |
| equeue (C) | tools v1.21.7 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 251280 trials](../../records/timers-isr/400/stm32g0b1/adapter_equeue.json) (within its documentation) | – | 117 of 535 |
| lwIP timeouts, NO_SYS (C) | tools v1.19.0 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| MultiTimer (C) | tools v1.19.0 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| NuttX watchdog timers (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 22594 trials](../../records/timers-isr/400/stm32g0b1/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 138048 trials](../../records/timers-isr/400/stm32g0b1/adapter_nuttx.json) (within its documentation) | 2913 / 1896 | 62 of 305 |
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
| Contiki-NG ctimer (C) | tools v1.20.0 | not applicable (the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts") | not applicable (“It is not safe to manipulate callback timers within an interrupt context”) | not applicable | not applicable |
| embassy-time-queue-utils, generic queue (Rust) | tools v1.21.45 | [<span class="v-ok">passed</span>, 51453 trials](../../records/timers-isr/400/samd20/adapter_embassy.json) (within its documentation) | not applicable (nothing about calling schedule_wake from an interrupt) | 7161 / 5384 | 12 of 370 |
| equeue (C) | tools v1.21.7 | not applicable ("The specified callback will be executed in the context of the event queue's dispatch loop" (the main loop)) | [<span class="v-ok">passed</span>, 233748 trials](../../records/timers-isr/401/samd20/adapter_equeue.json) (within its documentation) | – | 117 of 535 |
| lwIP timeouts, NO_SYS (C) | tools v1.19.0 | not applicable (NO_SYS: sys_check_timeouts "Must be called periodically from your main loop") | not applicable (the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts) | not applicable | not applicable |
| MultiTimer (C) | tools v1.19.0 | not applicable (the callback runs in multiTimerYield, in the main loop) | not applicable (nothing about interrupts) | not applicable | not applicable |
| NuttX watchdog timers (C) | tools v1.21.7 | [<span class="v-ok">passed</span>, 20949 trials](../../records/timers-isr/400/samd20/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 127854 trials](../../records/timers-isr/400/samd20/adapter_nuttx.json) (within its documentation) | 2704 / 1899 | 62 of 305 |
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
| [Contiki-NG ctimer (C)](../../libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/nrf5340.json) | tools v1.20.0 | 1804 | 441 | 32 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/nrf5340.json) | tools v1.21.45 | 953 | 8 | 16 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/nrf5340.json) | tools v1.21.7 | 1152 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/nrf5340.json) | tools v1.19.0 | 512 | 25 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/nrf5340.json) | tools v1.19.0 | 376 | 8 | 24 | – |
| [NuttX watchdog timers (C)](../../libs/nuttx/timers/nuttx-wdog/configs/nuttx/records/timers-sizes/nrf5340.json) | tools v1.21.7 | 652 | 17 | 24 | – |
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
| [Contiki-NG ctimer (C)](../../libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/rp2350.json) | tools v1.20.0 | 1804 | 441 | 32 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/rp2350.json) | tools v1.21.45 | 953 | 8 | 16 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/rp2350.json) | tools v1.21.7 | 1152 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/rp2350.json) | tools v1.19.0 | 512 | 25 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/rp2350.json) | tools v1.19.0 | 376 | 8 | 24 | – |
| [NuttX watchdog timers (C)](../../libs/nuttx/timers/nuttx-wdog/configs/nuttx/records/timers-sizes/rp2350.json) | tools v1.21.7 | 652 | 17 | 24 | – |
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
| [Contiki-NG ctimer (C)](../../libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/stm32g474.json) | tools v1.20.0 | 1800 | 441 | 32 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/stm32g474.json) | tools v1.21.45 | 953 | 8 | 16 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/stm32g474.json) | tools v1.21.7 | 1152 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/stm32g474.json) | tools v1.19.0 | 516 | 25 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/stm32g474.json) | tools v1.19.0 | 368 | 8 | 24 | – |
| [NuttX watchdog timers (C)](../../libs/nuttx/timers/nuttx-wdog/configs/nuttx/records/timers-sizes/stm32g474.json) | tools v1.21.7 | 656 | 17 | 24 | – |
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
| [Contiki-NG ctimer (C)](../../libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/stm32h723.json) | tools v1.20.0 | 1784 | 441 | 32 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/stm32h723.json) | tools v1.21.45 | 987 | 8 | 16 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/stm32h723.json) | tools v1.21.7 | 1164 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/stm32h723.json) | tools v1.19.0 | 512 | 25 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/stm32h723.json) | tools v1.19.0 | 376 | 8 | 24 | – |
| [NuttX watchdog timers (C)](../../libs/nuttx/timers/nuttx-wdog/configs/nuttx/records/timers-sizes/stm32h723.json) | tools v1.21.7 | 664 | 17 | 24 | – |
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
| [Contiki-NG ctimer (C)](../../libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/stm32g0b1.json) | tools v1.20.0 | 1876 | 441 | 32 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/stm32g0b1.json) | tools v1.21.45 | 1319 | 8 | 16 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/stm32g0b1.json) | tools v1.21.7 | 1184 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/stm32g0b1.json) | tools v1.19.0 | 568 | 25 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/stm32g0b1.json) | tools v1.19.0 | 392 | 8 | 24 | – |
| [NuttX watchdog timers (C)](../../libs/nuttx/timers/nuttx-wdog/configs/nuttx/records/timers-sizes/stm32g0b1.json) | tools v1.21.7 | 720 | 17 | 24 | – |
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
| [Contiki-NG ctimer (C)](../../libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/samd20.json) | tools v1.20.0 | 1876 | 441 | 32 | – |
| [embassy-time-queue-utils, generic queue (Rust)](../../libs/embassy/timers/embassy-time-queue/configs/embassy/records/timers-sizes/samd20.json) | tools v1.21.45 | 1319 | 8 | 16 | – |
| [equeue (C)](../../libs/equeue/timers/equeue/configs/equeue/records/timers-sizes/samd20.json) | tools v1.21.7 | 1184 | 60 | 44 + 4 (our adapter) | – |
| [lwIP timeouts, NO_SYS (C)](../../libs/lwip/timers/lwip-timeouts/configs/lwip/records/timers-sizes/samd20.json) | tools v1.19.0 | 568 | 25 | 16 | – |
| [MultiTimer (C)](../../libs/multitimer/timers/multitimer/configs/multitimer/records/timers-sizes/samd20.json) | tools v1.19.0 | 392 | 8 | 24 | – |
| [NuttX watchdog timers (C)](../../libs/nuttx/timers/nuttx-wdog/configs/nuttx/records/timers-sizes/samd20.json) | tools v1.21.7 | 720 | 17 | 24 | – |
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
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 200–201 | 425–426 | 2675–2676 | 498–514 | 1054–1138 | 6454–7528 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | tools v1.21.45 | 547–552 | 750–756 | 2774–2780 | 1084–1114 | 1528–1634 | 6011–6870 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 251–253 | 251–252 | 251–252 | 574–590 | 574–590 | 574–590 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 172–173 | 172–173 | 172–173 | 387–417 | 387–417 | 387–417 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 145 | 208 | 838 | 313–333 | 380–504 | 1010–2214 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 311 | 311 | 311 | 715–725 | 715–725 | 715–725 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.19.1 | 201–203 | 201–203 | 201–203 | 472–487 | 472–487 | 472–487 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 193–194 | 193–194 | 193–194 | 491–519 | 491–519 | 491–519 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 171–172 | 171–172 | 171–172 | 379–398 | 379–398 | 379–398 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 212 | 212 | 212 | 518 | 518 | 518 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 200–201 | 425–426 | 2675–2676 | 498–514 | 1054–1138 | 6454–7528 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | tools v1.21.45 | 547–552 | 750–756 | 2774–2780 | 1084–1114 | 1528–1634 | 6011–6870 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 251–253 | 306–307 | 801–802 | 574–590 | 684–736 | 1640–2130 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 172–173 | 222–223 | 672–673 | 387–417 | 487–537 | 1387–1617 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 145 | 268 | 1438 | 313–333 | 530–664 | 2510–3814 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 311 | 226 | 676 | 715–725 | 493–529 | 1483–1879 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.19.1 | 201–203 | 198–200 | 493–495 | 472–487 | 430–449 | 915–975 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 193–194 | 193–194 | 193–194 | 491–519 | 468–501 | 468–501 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 171–172 | 171–172 | 171–172 | 379–398 | 379–398 | 379–398 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 212 | 165 | 750 | 518 | 336 | 1281 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 200–201 | 425–426 | 2675–2676 | 498–514 | 1054–1138 | 6454–7528 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | tools v1.21.45 | 547–552 | 750–756 | 2774–2780 | 1084–1114 | 1528–1634 | 6011–6870 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 257–259 | 356–357 | 1346–1347 | 602–626 | 800–901 | 2696–3691 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 179–180 | 269–270 | 1169–1170 | 407–438 | 587–654 | 2387–2814 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 151 | 322 | 2032 | 333–361 | 677–820 | 4007–5410 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 183 | 273 | 1173 | 399–412 | 602–676 | 2582–3376 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.19.1 | 172–174 | 226–228 | 809–811 | 396–418 | 490–506 | 1416–1541 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 193–194 | 193–194 | 193–194 | 491–519 | 468–501 | 468–501 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 171–172 | 171–172 | 171–172 | 379–398 | 379–398 | 379–398 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 108 | 225 | 1395 | 251 | 440 | 2330 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 81–83 | 278–282 | 1988–1992 | 225–234 | 567–744 | 3177–5334 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 176 | 176 | 176 | 382–414 | 385–415 | 385–415 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 117 | 117 | 117 | 278–311 | 278–311 | 278–311 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 26 | 26 | 26 | 82–96 | 82–96 | 82–96 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 153 | 233–234 | 233–234 | 396–435 | 561–598 | 561–598 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.19.1 | 114–117 | 114–117 | 114–117 | 235–245 | 235–245 | 235–245 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 112–113 | 112–113 | 112–113 | 276–282 | 276–282 | 276–282 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 98 | 98 | 98 | 220–227 | 220–227 | 220–227 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 70 | 173 | 173 | 151 | 403 | 403 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 81–83 | 274–279 | 1984–1989 | 225–234 | 620–719 | 3860–5309 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 176 | 176 | 176 | 382–414 | 385–415 | 385–415 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 117 | 175 | 715 | 278–311 | 394–417 | 1429–1767 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 26 | 60 | 375 | 82–96 | 116–191 | 431–1046 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 153 | 91–92 | 91–92 | 396–435 | 204–233 | 204–233 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | tools v1.19.1 | 114–117 | 141–143 | 347–349 | 235–245 | 288–300 | 684–797 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | tools v1.21.7 | 112–113 | 113–114 | 113–114 | 276–282 | 254–274 | 254–274 |
| [timeout.c, timing wheel (C)](../../records/timers/nrf5340/adapter_timeout.json) | tools v1.21.6 | 98 | 98 | 74 | 220–227 | 220–227 | 147–154 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 70 | 114 | 564 | 151 | 237 | 1182 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 81–83 | 281–284 | 1991–1994 | 225–234 | 688–744 | 4558–5334 |
| [equeue (C)](../../records/timers/nrf5340/adapter_equeue.json) | tools v1.21.7 | 176 | 176 | 176 | 382–414 | 382–414 | 382–414 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | tools v1.19.0 | 117 | 223 | 1303 | 278–311 | 486–537 | 2556–3237 |
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | tools v1.19.0 | 26 | 88 | 718 | 82–96 | 144–267 | 774–1977 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 153 | 91–92 | 91–92 | 396–435 | 204–233 | 204–233 |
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
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | tools v1.20.0 | 14–15 | 14–15 | 14–15 | 53–61 | 53–61 | 53–61 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | tools v1.21.45 | 319–322 | 554–557 | 1904–1907 | 626–654 | 1157–1283 | 4037–5153 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | tools v1.21.7 | 266–269 | 266–269 | 266–269 | 597–634 | 597–634 | 597–634 |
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
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 150 | 373–374 | 2623–2624 | 5560–5701 | 11338–11479 | 69118–69259 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | tools v1.21.45 | 355–358 | 553–554 | 2577 | 10950–11018 | 15554–15622 | 61696–61764 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 186–188 | 185–187 | 185–187 | 5972–5975 | 5972–5975 | 5972–5975 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 122–123 | 122 | 122 | 4656–4658 | 4656–4658 | 4656–4658 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 99–101 | 162–163 | 792–793 | 3262–3263 | 4864–4865 | 20884–20885 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 222–223 | 220–221 | 220–221 | 7917–8055 | 7917–8055 | 7917–8055 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.19.1 | 157–159 | 155 | 155 | 5387 | 5387 | 5387 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 150–151 | 150–151 | 150–151 | 5613–5752 | 5613–5752 | 5613–5752 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 126–127 | 126–127 | 126–127 | 3717–3719 | 3717–3719 | 3717–3719 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 155 | 153 | 153 | 5550 | 5550 | 5550 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 148–149 | 373–374 | 2623–2624 | 5560–5701 | 11338–11479 | 69118–69259 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | tools v1.21.45 | 350 | 553 | 2577 | 10950–11018 | 15554–15622 | 61696–61764 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 185–187 | 240–242 | 735–737 | 5972–5975 | 7267–7270 | 18922–18925 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 122 | 172 | 622 | 4656–4658 | 5681–5683 | 14906–14908 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 99–100 | 222–223 | 1392–1393 | 3262–3263 | 6159–6160 | 33834–33835 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 220–221 | 172–173 | 622–623 | 7917–8055 | 5156–5294 | 16811–16949 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.19.1 | 155 | 163 | 458 | 5387 | 4752 | 9264 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 150–151 | 150–151 | 150–151 | 5613–5752 | 5392–5531 | 5392–5531 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 126–127 | 126–127 | 126–127 | 3717–3719 | 3717–3719 | 3717–3719 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 153 | 133 | 718 | 5550 | 3342 | 13782 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 148–149 | 373–374 | 2623–2624 | 5560–5701 | 11338–11479 | 69118–69259 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | tools v1.21.45 | 350 | 553 | 2577 | 10950–11018 | 15554–15622 | 61696–61764 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 191–193 | 290–292 | 1280–1282 | 6344–6347 | 8675–8678 | 31985–31988 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 129 | 219 | 1119 | 4861–4863 | 6706–6708 | 25156–25158 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 105–106 | 276–277 | 1986–1987 | 3564–3565 | 7497–7498 | 46827–46828 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 129–130 | 219–220 | 1119–1120 | 4163–4301 | 6494–6632 | 29804–29942 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.19.1 | 136–137 | 191 | 774 | 4498 | 5243 | 14046 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 150–151 | 150–151 | 150–151 | 5613–5752 | 5392–5531 | 5392–5531 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 126–127 | 126–127 | 126–127 | 3717–3719 | 3717–3719 | 3717–3719 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 76 | 193 | 1363 | 2414 | 4502 | 25382 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 69–71 | 249–250 | 1958–1959 | 2626–2828 | 7315–7521 | 46645–46851 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 138–139 | 132–133 | 132–133 | 4516–4588 | 4543–4615 | 4543–4615 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 87 | 84–85 | 84–85 | 3458–3531 | 3458–3531 | 3458–3531 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 22 | 20 | 20 | 1027–1029 | 1027–1029 | 1027–1029 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 118–119 | 168 | 167 | 4892–4964 | 6562–6634 | 6562–6634 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.19.1 | 83–84 | 79 | 79 | 2425–2493 | 2425–2493 | 2425–2493 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 91 | 86 | 86 | 3044–3046 | 3044–3046 | 3044–3046 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 74 | 68–69 | 68–69 | 1966 | 1966 | 1966 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 51 | 125 | 124 | 1421 | 4489 | 4489 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 63–64 | 245–246 | 1955–1956 | 2626–2828 | 7202–7408 | 47747–47953 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 132–133 | 132–133 | 132–133 | 4516–4588 | 4543–4615 | 4543–4615 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 84–85 | 142–143 | 682–683 | 3458–3531 | 4370–4443 | 14810–14883 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 20 | 54 | 369 | 1027–1029 | 1917–1919 | 9927–9929 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 113 | 62 | 62 | 4892–4964 | 2303–2373 | 2303–2373 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | tools v1.19.1 | 79 | 106 | 310 | 2425–2493 | 2900–2968 | 7563–7631 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | tools v1.21.7 | 86 | 87 | 87 | 3044–3046 | 2904–2906 | 2904–2906 |
| [timeout.c, timing wheel (C)](../../records/timers/rp2350/adapter_timeout.json) | tools v1.21.6 | 68–69 | 68–69 | 44–45 | 1966 | 1966 | 1205 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 48 | 92 | 542 | 1421 | 2133 | 10143 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 63–64 | 250–251 | 1960–1961 | 2626–2828 | 7558–7764 | 49318–49524 |
| [equeue (C)](../../records/timers/rp2350/adapter_equeue.json) | tools v1.21.7 | 132–133 | 132–133 | 132–133 | 4516–4588 | 4516–4588 | 4516–4588 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | tools v1.19.0 | 84–85 | 190–191 | 1270–1271 | 3458–3531 | 5298–5371 | 26178–26251 |
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | tools v1.19.0 | 20 | 82 | 712 | 1027–1029 | 2629–2631 | 18649–18651 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 113 | 62 | 62 | 4892–4964 | 2303–2373 | 2303–2373 |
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
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | tools v1.20.0 | 13 | 13 | 13 | 715 | 715 | 715 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | tools v1.21.45 | 197 | 404 | 1754 | 6596–6597 | 12605–12606 | 45635–45636 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | tools v1.21.7 | 178–179 | 178–179 | 178–179 | 6798–6937 | 6798–6937 | 6798–6937 |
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
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 274–297 | 523–553 | 3043–3073 | 360–371 | 866–918 | 5816–6498 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | tools v1.21.45 | 661–670 | 899–905 | 3165–3175 | 846–873 | 1303–1338 | 5892–5967 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 307–339 | 307–339 | 307–339 | 464–468 | 464–468 | 464–468 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 186–188 | 185–186 | 185–186 | 314–315 | 314–315 | 314–315 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 154–166 | 212–220 | 842–850 | 227–234 | 351–371 | 1521–1811 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 358–371 | 348–365 | 348–365 | 554–561 | 554–561 | 554–561 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.19.1 | 304–312 | 304–312 | 304–312 | 392–402 | 392–402 | 392–402 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 201–205 | 201–205 | 201–205 | 402–412 | 402–412 | 402–412 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 260–294 | 196–212 | 196–212 | 308–323 | 308–323 | 308–323 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 233 | 225 | 225 | 372 | 372 | 372 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 274–297 | 523–553 | 3043–3073 | 360–371 | 866–918 | 5816–6498 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | tools v1.21.45 | 661–670 | 899–905 | 3165–3175 | 846–873 | 1303–1338 | 5892–5967 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 307–339 | 365–393 | 860–888 | 464–468 | 583–584 | 1618–1664 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 186–188 | 235–236 | 685–686 | 314–315 | 400–424 | 1165–1414 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 154–166 | 272–280 | 1442–1450 | 227–234 | 466–481 | 2671–2911 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 358–371 | 250–259 | 790–799 | 554–561 | 421–435 | 1501–1560 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.19.1 | 304–312 | 281–282 | 629–636 | 392–402 | 379–386 | 855–885 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 201–205 | 199–203 | 199–203 | 402–412 | 387–396 | 387–396 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 260–294 | 196–212 | 196–212 | 308–323 | 308–323 | 308–323 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 233 | 161 | 746 | 372 | 265 | 1255 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 274–297 | 523–553 | 3043–3073 | 360–371 | 866–918 | 5816–6498 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | tools v1.21.45 | 661–670 | 899–905 | 3165–3175 | 846–873 | 1303–1338 | 5892–5967 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 325–362 | 424–461 | 1414–1451 | 492–493 | 700–708 | 2770–2868 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 193–196 | 282–283 | 1182–1183 | 331–336 | 484–534 | 2014–2514 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 163–174 | 327–335 | 2037–2045 | 248–255 | 579–590 | 3819–4010 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 208–214 | 306–315 | 1386–1395 | 322–333 | 538–558 | 2698–2808 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.19.1 | 252–256 | 310–317 | 1006–1013 | 347–350 | 433 | 1353–1421 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 201–205 | 199–203 | 199–203 | 402–412 | 387–396 | 387–396 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 260–294 | 196–212 | 196–212 | 308–323 | 308–323 | 308–323 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 112 | 221 | 1391 | 177 | 375 | 2355 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 156 | 384–414 | 2274–2304 | 173–190 | 591–595 | 4191–4375 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 243–285 | 244–286 | 244–286 | 332–342 | 333–343 | 333–343 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 162–175 | 162–175 | 162–175 | 216–239 | 216–239 | 216–239 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 47–51 | 48–51 | 48–51 | 60–65 | 60–65 | 60–65 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 237–251 | 361–386 | 361–386 | 298–313 | 427–436 | 427–436 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.19.1 | 155–159 | 155–159 | 155–159 | 188–190 | 188–190 | 188–190 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 148–165 | 148–162 | 148–162 | 204–215 | 204–215 | 204–215 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 130–134 | 130–134 | 130–134 | 158–166 | 158–166 | 158–166 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 91 | 229 | 229 | 110 | 308 | 308 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 156 | 382–407 | 2317–2342 | 173–190 | 585–594 | 4275–4554 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 243–285 | 244–286 | 244–286 | 332–342 | 333–343 | 333–343 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 162–175 | 234–239 | 909–914 | 216–239 | 320–339 | 1355–1419 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 47–51 | 81–91 | 396–406 | 60–65 | 130–140 | 715–860 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 237–251 | 144–146 | 144–146 | 298–313 | 161–163 | 161–163 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | tools v1.19.1 | 155–159 | 194–198 | 494–502 | 188–190 | 246–249 | 741–777 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | tools v1.21.7 | 148–165 | 155 | 155 | 204–215 | 199–206 | 199–206 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g474/adapter_timeout.json) | tools v1.21.6 | 130–134 | 130–134 | 77–85 | 158–166 | 158–166 | 84–95 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 91 | 129 | 579 | 110 | 177 | 897 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 156 | 388–418 | 2368–2398 | 173–190 | 614–632 | 4394–4772 |
| [equeue (C)](../../records/timers/stm32g474/adapter_equeue.json) | tools v1.21.7 | 243–285 | 243–285 | 243–285 | 332–342 | 332–342 | 332–342 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | tools v1.19.0 | 162–175 | 294–299 | 1644–1649 | 216–239 | 412–435 | 2482–2595 |
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | tools v1.19.0 | 47–51 | 109–119 | 739–749 | 60–65 | 182–204 | 1352–1644 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 237–251 | 144–146 | 144–146 | 298–313 | 161–163 | 161–163 |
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
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | tools v1.20.0 | 23–26 | 23–26 | 23–26 | 34–43 | 34–43 | 34–43 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | tools v1.21.45 | 406–417 | 696–710 | 2226–2240 | 468–469 | 971–979 | 4121–4219 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | tools v1.21.7 | 352–396 | 362–388 | 362–388 | 444–451 | 444–451 | 444–451 |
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
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 128–130 | 226–237 | 1261–1272 | 546–602 | 628–1122 | 1662–7062 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | tools v1.21.45 | 314–317 | 402–426 | 1525–1527 | 1236–1330 | 1592–1686 | 5538–6104 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 163–180 | 157–178 | 157–178 | 660–730 | 644–702 | 644–702 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 125–126 | 121–128 | 121–128 | 512–588 | 498–576 | 498–576 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 93–94 | 103 | 373 | 371–440 | 320–610 | 590–3310 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 177–178 | 172–173 | 172–173 | 750–812 | 726–778 | 726–778 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.19.1 | 184–185 | 179–180 | 179–180 | 694–752 | 663–738 | 663–738 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 152–153 | 157 | 157 | 618–704 | 652–724 | 652–724 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 83–84 | 89–90 | 89–90 | 360–384 | 372–402 | 372–402 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 135 | 128 | 128 | 610 | 566 | 566 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 128–130 | 226–237 | 1261–1272 | 546–602 | 628–1122 | 1662–7062 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | tools v1.21.45 | 314–317 | 403–427 | 1525–1528 | 1236–1330 | 1592–1686 | 5538–6104 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 163–180 | 182–203 | 407–428 | 660–730 | 670–846 | 896–2368 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 125–126 | 146–161 | 371–611 | 512–588 | 552–706 | 778–2098 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 93–94 | 128 | 623 | 371–440 | 358–636 | 854–3560 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 177–178 | 132 | 402 | 750–812 | 404–552 | 674–1970 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.19.1 | 184–185 | 180–181 | 360–361 | 694–752 | 556–630 | 1008–1190 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 152–153 | 153–154 | 153–154 | 618–704 | 612–690 | 612–690 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 83–84 | 89–90 | 89–90 | 360–384 | 372–402 | 372–402 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 134 | 99 | 459 | 610 | 252 | 612 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 128–130 | 226–237 | 1261–1272 | 546–602 | 628–1122 | 1662–7062 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | tools v1.21.45 | 314–317 | 402–426 | 1525–1527 | 1236–1330 | 1592–1686 | 5538–6104 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 168–182 | 203–222 | 653–672 | 700–752 | 710–1038 | 1160–4098 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 130–132 | 168–213 | 618–1113 | 538–598 | 574–832 | 1024–3696 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 99 | 150 | 870 | 397–450 | 380–658 | 1100–3808 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 126–127 | 159 | 699 | 426–482 | 432–686 | 972–3566 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.19.1 | 164–165 | 195–196 | 555–556 | 586–594 | 624–686 | 1420–1804 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 152–153 | 153–154 | 153–154 | 618–704 | 612–690 | 612–690 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 83–84 | 89–90 | 89–90 | 360–384 | 372–402 | 372–402 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 81 | 135 | 855 | 286 | 288 | 1008 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 86–90 | 214–217 | 1114–1117 | 304–352 | 602–934 | 1502–6334 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 172–174 | 178–180 | 178–180 | 608–668 | 628–698 | 628–698 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 116–118 | 118–120 | 118–120 | 424–518 | 451–518 | 451–518 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 32 | 32 | 32 | 104–146 | 104–146 | 104–146 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 145–146 | 179–182 | 179–182 | 648–724 | 787–883 | 787–883 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.19.1 | 102–103 | 102–103 | 102–103 | 326–368 | 326–368 | 326–368 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 111 | 111 | 111 | 388–448 | 388–448 | 388–448 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 67 | 67 | 67 | 216–254 | 216–254 | 216–254 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 61 | 130 | 130 | 184 | 524 | 524 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 86–90 | 209–211 | 1092–1094 | 304–352 | 598–878 | 1474–5380 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 172–174 | 179–181 | 178–180 | 608–668 | 628–698 | 628–698 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 116–118 | 158 | 473 | 424–518 | 509–632 | 823–2035 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 32 | 58 | 193 | 104–146 | 156–276 | 292–1626 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 145–146 | 80–81 | 80–81 | 648–724 | 292–350 | 292–350 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | tools v1.19.1 | 102–103 | 158–159 | 297–298 | 326–368 | 492–544 | 904–1078 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | tools v1.21.7 | 111 | 97 | 97 | 388–448 | 350–380 | 350–380 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32h723/adapter_timeout.json) | tools v1.21.6 | 67 | 67 | 44 | 216–254 | 216–254 | 140–162 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 61 | 89 | 314 | 184 | 330 | 1680 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 86–90 | 206–208 | 1061–1063 | 304–352 | 564–992 | 1420–6752 |
| [equeue (C)](../../records/timers/stm32h723/adapter_equeue.json) | tools v1.21.7 | 172–174 | 173–175 | 173–175 | 608–668 | 608–668 | 608–668 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | tools v1.19.0 | 116–118 | 186 | 816 | 424–518 | 537–752 | 1167–3603 |
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | tools v1.19.0 | 32 | 70 | 340 | 104–146 | 168–396 | 438–3096 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 145–146 | 80–81 | 80–81 | 648–724 | 292–350 | 292–350 |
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
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | tools v1.20.0 | 19 | 19 | 19 | 78–90 | 78–90 | 78–90 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | tools v1.21.45 | 197–198 | 353 | 1155–1163 | 722–808 | 1322–1384 | 4026–4592 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | tools v1.21.7 | 179–180 | 179–183 | 179–183 | 784–840 | 791–839 | 791–839 |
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
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 291–298 | 552–559 | 3162–3169 | 337–343 | 742–748 | 4792–4798 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | tools v1.21.45 | 693–696 | 1132–1148 | 5543–5693 | 815–823 | 1406–1412 | 7255–7395 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 348–352 | 348–352 | 348–352 | 411–415 | 411–415 | 411–415 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 250–256 | 250–256 | 250–256 | 285–289 | 285–289 | 285–289 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 178–185 | 250–257 | 970–977 | 215–225 | 333–341 | 1413–1601 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 481–499 | 481–499 | 481–499 | 570–574 | 570–574 | 570–574 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.19.1 | 301–304 | 301–304 | 301–304 | 351–357 | 351–357 | 351–357 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 291–297 | 293–297 | 293–297 | 332–334 | 332–334 | 332–334 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 332–343 | 332–343 | 332–343 | 389–399 | 389–399 | 389–399 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 320 | 320 | 320 | 374 | 374 | 374 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 291–298 | 552–559 | 3162–3169 | 337–343 | 742–748 | 4792–4798 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | tools v1.21.45 | 693–696 | 1134–1151 | 5545–5696 | 815–823 | 1408–1416 | 7257–7399 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 348–352 | 403–408 | 898–903 | 411–415 | 496–500 | 1261–1265 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 250–256 | 300–306 | 750–756 | 285–289 | 365–369 | 1085–1089 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 178–185 | 327–332 | 1722–1727 | 215–225 | 446–448 | 2563–2651 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 481–499 | 340–368 | 1150–1268 | 570–574 | 440–456 | 1700–1806 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.19.1 | 301–304 | 299–304 | 703–803 | 351–357 | 358 | 944–992 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 291–297 | 299–304 | 299–304 | 332–334 | 343 | 343 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 332–343 | 323–334 | 333–344 | 389–399 | 381–387 | 390–398 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 320 | 198 | 828 | 374 | 250 | 1150 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 291–298 | 552–559 | 3162–3169 | 337–343 | 742–748 | 4792–4798 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | tools v1.21.45 | 695–699 | 1134–1151 | 5545–5696 | 819–825 | 1408–1416 | 7257–7399 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 359–366 | 458–463 | 1448–1453 | 422–428 | 575–581 | 2105–2111 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 257–263 | 347–353 | 1247–1253 | 298–302 | 442–446 | 1882–1886 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 187–192 | 394–399 | 2464–2469 | 228–238 | 543–553 | 3693–3703 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 254–268 | 416–451 | 2036–2251 | 307–315 | 559–585 | 3079–3285 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.19.1 | 255–260 | 341–359 | 1151–1349 | 298 | 421–425 | 1591–1685 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 291–297 | 299–304 | 299–304 | 332–334 | 343 | 343 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 332–343 | 333–344 | 333–344 | 389–399 | 390–400 | 390–398 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 136 | 262 | 1522 | 164 | 344 | 2144 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 137–140 | 380–389 | 2360–2369 | 152–154 | 502–506 | 3562–3566 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 260–261 | 262–263 | 262–263 | 302 | 305 | 305 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 194–198 | 194–198 | 194–198 | 221–229 | 221–229 | 221–229 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 46–48 | 46–48 | 46–48 | 55–57 | 55–57 | 55–57 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 226–233 | 356–359 | 356–359 | 260–268 | 414–424 | 414–424 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.19.1 | 148–150 | 148–150 | 148–150 | 170–172 | 170–172 | 170–172 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 153–160 | 153–160 | 153–160 | 175–185 | 175–185 | 175–185 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 125–126 | 125–126 | 125–126 | 152–154 | 152–154 | 152–154 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 85 | 269 | 269 | 107 | 320 | 320 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 137–140 | 376–384 | 2401–2409 | 152–154 | 494–508 | 3509–3703 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 260–261 | 262–263 | 262–263 | 302 | 305 | 305 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 194–198 | 264–269 | 939–944 | 221–229 | 331–335 | 1366–1370 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 46–48 | 86–88 | 446–448 | 55–57 | 115–127 | 655–757 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 226–233 | 119–121 | 119–121 | 260–268 | 134–140 | 134–140 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | tools v1.19.1 | 148–150 | 180–182 | 496–498 | 170–172 | 221–225 | 673–723 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | tools v1.21.7 | 153–160 | 154–155 | 154–155 | 175–185 | 178–184 | 178–184 |
| [timeout.c, timing wheel (C)](../../records/timers/stm32g0b1/adapter_timeout.json) | tools v1.21.6 | 125–126 | 114–118 | 69 | 152–154 | 143 | 83–85 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 85 | 134 | 629 | 107 | 182 | 947 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 137–140 | 385–393 | 2455–2463 | 152–154 | 492–524 | 3462–3854 |
| [equeue (C)](../../records/timers/stm32g0b1/adapter_equeue.json) | tools v1.21.7 | 260–261 | 260–261 | 260–261 | 302 | 302 | 302 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | tools v1.19.0 | 194–198 | 324–329 | 1674–1679 | 221–229 | 423–427 | 2493–2497 |
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | tools v1.19.0 | 46–48 | 118–120 | 838–840 | 55–57 | 163–183 | 1243–1443 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 226–233 | 119–121 | 119–121 | 260–268 | 134–140 | 134–140 |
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
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | tools v1.20.0 | 28–30 | 28–30 | 28–30 | 30–32 | 30–32 | 30–32 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | tools v1.21.45 | 391–396 | 907–928 | 4417–4618 | 452–456 | 1106–1116 | 5696–5886 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | tools v1.21.7 | 413–426 | 413–426 | 413–426 | 482–484 | 482–484 | 482–484 |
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
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 263–273 | 526–534 | 3136–3144 | 296 | 683 | 4553 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | tools v1.21.45 | 656–664 | 1078–1088 | 5263–5319 | 738 | 1314 | 7095 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 340–343 | 340–343 | 340–343 | 375 | 375 | 375 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 229–234 | 229–234 | 229–234 | 253 | 253 | 253 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 174–176 | 246–248 | 966–968 | 196 | 304 | 1384 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 458–462 | 458–462 | 458–462 | 503 | 503 | 503 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.19.1 | 280–287 | 280–287 | 280–287 | 311 | 311 | 311 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 258–267 | 258–267 | 258–267 | 293 | 293 | 293 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 321–325 | 321–325 | 321–325 | 355 | 355 | 355 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 305 | 305 | 305 | 337 | 337 | 337 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 263–273 | 526–534 | 3136–3144 | 296 | 678 | 4503 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | tools v1.21.45 | 656–664 | 1080–1090 | 5265–5321 | 738 | 1316 | 7097 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 340–343 | 395–399 | 890–894 | 375 | 455 | 1175 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 229–234 | 280–285 | 730–735 | 253 | 328 | 1003 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 174–176 | 322–323 | 1717–1718 | 196 | 409 | 2434 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 458–462 | 336–340 | 1146–1150 | 503 | 403 | 1573 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.19.1 | 280–287 | 289–293 | 695–698 | 311 | 325 | 912 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 258–267 | 269–274 | 269–274 | 293 | 302 | 302 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 321–325 | 315–317 | 322–325 | 355 | 348 | 357 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 305 | 196 | 826 | 337 | 234 | 1089 |

**start: the new alarm due last** (`start_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 263–273 | 526–534 | 3136–3144 | 295 | 673 | 4453 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | tools v1.21.45 | 659–666 | 1080–1090 | 5265–5321 | 740 | 1316 | 7097 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 347–350 | 446–449 | 1436–1439 | 384 | 528 | 1968 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 237–242 | 327–332 | 1227–1232 | 264 | 399 | 1749 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 182–183 | 389–390 | 2459–2460 | 207 | 504 | 3474 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 251–255 | 413–417 | 2033–2037 | 281 | 515 | 2855 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.19.1 | 242–245 | 331–334 | 1141–1144 | 266 | 386 | 1556 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 258–267 | 269–274 | 269–274 | 293 | 302 | 302 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 321–325 | 322–326 | 322–325 | 355 | 357 | 357 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 134 | 260 | 1520 | 151 | 322 | 2032 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 120–123 | 362–364 | 2342–2344 | 131 | 456 | 3336 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 246–250 | 248–253 | 248–253 | 273 | 276 | 276 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 181–183 | 181–183 | 181–183 | 197 | 197 | 197 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 46 | 46 | 46 | 49 | 49 | 49 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 204–209 | 331–338 | 331–338 | 222 | 363 | 363 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.19.1 | 141–144 | 141–144 | 141–144 | 154 | 154 | 154 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 145–151 | 145–151 | 145–151 | 158 | 158 | 158 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 123 | 123 | 123 | 137 | 137 | 137 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 87 | 258 | 258 | 97 | 284 | 284 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 120–123 | 363–364 | 2388–2389 | 131 | 455 | 3380 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 246–250 | 248–253 | 248–253 | 273 | 276 | 276 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 181–183 | 253–255 | 928–930 | 197 | 302 | 1292 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 46 | 86 | 446 | 49 | 109 | 649 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 204–209 | 110–116 | 110–116 | 222 | 121 | 121 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | tools v1.19.1 | 141–144 | 182–184 | 498–500 | 154 | 205 | 657 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | tools v1.21.7 | 145–151 | 149–151 | 149–151 | 158 | 161 | 161 |
| [timeout.c, timing wheel (C)](../../records/timers/samd20/adapter_timeout.json) | tools v1.21.6 | 123 | 115–117 | 69–70 | 137 | 129 | 76 |
| reference sorted list, no lock (ours; timed in the same images) | tools v1.2 | 87 | 134 | 629 | 97 | 167 | 887 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | Tools | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---|---:|---:|---:|---:|---:|---:|
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 120–123 | 367–369 | 2437–2439 | 131 | 462 | 3432 |
| [equeue (C)](../../records/timers/samd20/adapter_equeue.json) | tools v1.21.7 | 246–250 | 246–250 | 246–250 | 273 | 273 | 273 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | tools v1.19.0 | 181–183 | 313–315 | 1663–1665 | 197 | 390 | 2370 |
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | tools v1.19.0 | 46 | 118 | 838 | 49 | 157 | 1237 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 204–209 | 110–116 | 110–116 | 222 | 121 | 121 |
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
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | tools v1.20.0 | 24 | 24 | 24 | 26 | 26 | 26 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | tools v1.21.45 | 370–372 | 862–865 | 4192–4195 | 398 | 1026 | 5616 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | tools v1.21.7 | 381–388 | 381–388 | 381–388 | 419 | 419 | 419 |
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
- how late an alarm fires where no bound is documented: NuttX and rtic-time up to 1 tick after it; the others by the end
  of the first service at or after it;
- the order of alarms that expire together, where none is documented: Contiki-NG newest-set first; timeout.c not
  always in the order of their due times; the others in that order;
- in S2 where the library documents nothing about calls from an interrupt: MultiTimer, lwIP, Contiki-NG and timeout.c
  lose alarms in some trials; embassy-time and rtic-time showed nothing.

</details>
