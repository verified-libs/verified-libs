# Results: software timers

The results of one of the kinds of library ([all kinds](kinds.md)).

Whether ten software-timer libraries keep their promises when an interrupt comes at every cycle of a start or a
stop, on six boards; every row comes from a record. A point a library documents is judged; a point it says nothing
about is only observed and reported, never called failing. The same rows by board and configuration:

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

| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---:|---:|
| MultiTimer (C) | – (its expiry runs in the main loop) | [observed in 1522 of 151130 trials: an alarm never fired](../../records/timers-isr/400/nrf5340/adapter_multitimer.json) (outside its documentation) | – | 76 of 139 |
| lwIP timeouts, NO_SYS (C) | – (its expiry runs in the main loop) | [observed in 3194 of 300990 trials: an alarm never fired](../../records/timers-isr/400/nrf5340/adapter_lwip.json) (outside its documentation) | 97 / 37 | 83 of 180 |
| RIOT ztimer (C) | [passed, 74450 trials](../../records/timers-isr/400/nrf5340/adapter_riot_ztimer.json) (within its documentation) | [nothing observed in 445926 trials](../../records/timers-isr/400/nrf5340/adapter_riot_ztimer.json) (outside its documentation) | 3556 / 1297 | 32 of 338 |
| Zephyr k_timer, timeout queue DLIST (C) | [passed, 71376 trials](../../records/timers-isr/400/nrf5340/adapter_zephyr.json) (within its documentation) | [nothing observed in 435756 trials](../../records/timers-isr/400/nrf5340/adapter_zephyr.json) (outside its documentation) | 3952 / 1968 | 35 of 666 |
| Zephyr k_timer, timeout queue MINHEAP (C) | [passed, 67376 trials](../../records/timers-isr/400/nrf5340/adapter_zephyr_minheap.json) (within its documentation) | [nothing observed in 414604 trials](../../records/timers-isr/400/nrf5340/adapter_zephyr_minheap.json) (outside its documentation) | 2210 / 946 | 35 of 695 |
| NuttX watchdog timers (C) | [passed, 22023 trials](../../records/timers-isr/400/nrf5340/adapter_nuttx.json) (within its documentation) | [passed, 134280 trials](../../records/timers-isr/400/nrf5340/adapter_nuttx.json) (within its documentation) | 2953 / 1054 | 46 of 228 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | [passed, 28812 trials](../../records/timers-isr/400/nrf5340/adapter_threadx.json) (within its documentation) | [passed, 170370 trials](../../records/timers-isr/400/nrf5340/adapter_threadx.json) (within its documentation) | 226 / 73 | 25 of 381 |
| Contiki-NG ctimer (C) | – (its expiry runs in the main loop) | [observed in 25102 of 812770 trials: an alarm never fired](../../records/timers-isr/400/nrf5340/adapter_contiki.json) (outside its documentation) | – | 138 of 700 |
| embassy-time-queue-utils, generic queue (Rust) | [passed, 40821 trials](../../records/timers-isr/400/nrf5340/adapter_embassy.json) (within its documentation) | [nothing observed in 120528 trials](../../records/timers-isr/400/nrf5340/adapter_embassy.json) (outside its documentation) | 6084 / 2779 | 12 of 317 |
| rtic-time timer queue (Rust) | [passed, 34454 trials](../../records/timers-isr/400/nrf5340/adapter_rtic.json) (within its documentation) | [nothing observed in 214188 trials](../../records/timers-isr/400/nrf5340/adapter_rtic.json) (outside its documentation) | 1153 / 675 | 95 of 1420 |
| reference sorted list, interrupts off (ours; not a library) | [passed, 48126 trials](../../records/timers-isr/400/nrf5340/adapter_ref_primask.json) (ours) | [passed, 289914 trials](../../records/timers-isr/400/nrf5340/adapter_ref_primask.json) (ours) | 2484 / 1359 | 14 of 180 |
| reference sorted list, no lock (our control) | [caught in 966 of 44002 trials](../../records/timers-isr/400/nrf5340/adapter_ref.json) (our control) | [caught in 1660 of 265128 trials](../../records/timers-isr/400/nrf5340/adapter_ref.json) (our control) | – | 82 of 170 |
| broken: interrupts on one store early (our control) | [caught in 2612 of 48068 trials](../../records/timers-isr/400/nrf5340/adapter_broken_unmask.json) (our control) | – (a control of S1's path only) | 2294 / 1354 | 29 of 180 |

</details>

<details id="raspberry-pi-pico-2-h" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: the interrupt sweep</summary>

Raspberry Pi Pico 2 H (RP2350A, core 0, Cortex-M33) at 150 MHz; the sweep at 1 pending alarm only, the cache off and on; bundle 400.

On this board the sweep is at 1 pending alarm only: with the cache off its code runs from the QSPI flash, and the full sweep would take days ([method](method-timers.md)).

| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---:|---:|
| MultiTimer (C) | – (its expiry runs in the main loop) | [observed in 8678 of 150108 trials: an alarm never fired](../../records/timers-isr/400/rp2350/adapter_multitimer.json) (outside its documentation) | – | 74 of 139 |
| lwIP timeouts, NO_SYS (C) | – (its expiry runs in the main loop) | [observed in 11768 of 441636 trials: an alarm never fired](../../records/timers-isr/400/rp2350/adapter_lwip.json) (outside its documentation) | 1124 / 25 | 80 of 180 |
| RIOT ztimer (C) | [passed, 131212 trials](../../records/timers-isr/400/rp2350/adapter_riot_ztimer.json) (within its documentation) | [nothing observed in 787824 trials](../../records/timers-isr/400/rp2350/adapter_riot_ztimer.json) (outside its documentation) | 8743 / 232 | 30 of 338 |
| Zephyr k_timer, timeout queue DLIST (C) | [passed, 163466 trials](../../records/timers-isr/400/rp2350/adapter_zephyr.json) (within its documentation) | [nothing observed in 1054356 trials](../../records/timers-isr/400/rp2350/adapter_zephyr.json) (outside its documentation) | 13392 / 359 | 35 of 666 |
| Zephyr k_timer, timeout queue MINHEAP (C) | [passed, 173536 trials](../../records/timers-isr/400/rp2350/adapter_zephyr_minheap.json) (within its documentation) | [nothing observed in 1126470 trials](../../records/timers-isr/400/rp2350/adapter_zephyr_minheap.json) (outside its documentation) | 14914 / 401 | 35 of 695 |
| NuttX watchdog timers (C) | [passed, 43481 trials](../../records/timers-isr/400/rp2350/adapter_nuttx.json) (within its documentation) | [passed, 284532 trials](../../records/timers-isr/400/rp2350/adapter_nuttx.json) (within its documentation) | 5846 / 148 | 46 of 228 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | [passed, 76178 trials](../../records/timers-isr/400/rp2350/adapter_threadx.json) (within its documentation) | [passed, 459720 trials](../../records/timers-isr/400/rp2350/adapter_threadx.json) (within its documentation) | 2219 / 162 | 25 of 381 |
| Contiki-NG ctimer (C) | – (its expiry runs in the main loop) | [observed in 25110 of 436392 trials: an alarm never fired](../../records/timers-isr/400/rp2350/adapter_contiki.json) (outside its documentation) | – | 123 of 700 |
| embassy-time-queue-utils, generic queue (Rust) | [passed, 41913 trials](../../records/timers-isr/400/rp2350/adapter_embassy.json) (within its documentation) | [nothing observed in 120798 trials](../../records/timers-isr/400/rp2350/adapter_embassy.json) (outside its documentation) | 11906 / 367 | 12 of 317 |
| rtic-time timer queue (Rust) | [passed, 65404 trials](../../records/timers-isr/400/rp2350/adapter_rtic.json) (within its documentation) | [nothing observed in 420516 trials](../../records/timers-isr/400/rp2350/adapter_rtic.json) (outside its documentation) | 1150 / 30 | 95 of 1420 |
| reference sorted list, interrupts off (ours; not a library) | [passed, 65806 trials](../../records/timers-isr/400/rp2350/adapter_ref_primask.json) (ours) | [passed, 425232 trials](../../records/timers-isr/400/rp2350/adapter_ref_primask.json) (ours) | 6541 / 160 | 14 of 180 |
| reference sorted list, no lock (our control) | [caught in 5182 of 54594 trials](../../records/timers-isr/400/rp2350/adapter_ref.json) (our control) | [caught in 7718 of 357828 trials](../../records/timers-isr/400/rp2350/adapter_ref.json) (our control) | – | 77 of 170 |
| broken: interrupts on one store early (our control) | [caught in 14934 of 65226 trials](../../records/timers-isr/400/rp2350/adapter_broken_unmask.json) (our control) | – (a control of S1's path only) | 2393 / 154 | 31 of 180 |

</details>

<details id="nucleo-g474re" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: the interrupt sweep</summary>

NUCLEO-G474RE (STM32G474RET6, Cortex-M4F) at 170 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---:|---:|
| MultiTimer (C) | – (its expiry runs in the main loop) | [observed in 1436 of 144840 trials: an alarm never fired](../../records/timers-isr/400/stm32g474/adapter_multitimer.json) (outside its documentation) | – | 71 of 134 |
| lwIP timeouts, NO_SYS (C) | – (its expiry runs in the main loop) | [observed in 3420 of 288444 trials: an alarm never fired](../../records/timers-isr/400/stm32g474/adapter_lwip.json) (outside its documentation) | 69 / 44 | 87 of 181 |
| RIOT ztimer (C) | [passed, 74360 trials](../../records/timers-isr/400/stm32g474/adapter_riot_ztimer.json) (within its documentation) | [nothing observed in 441216 trials](../../records/timers-isr/400/stm32g474/adapter_riot_ztimer.json) (outside its documentation) | 3080 / 1652 | 31 of 338 |
| Zephyr k_timer, timeout queue DLIST (C) | [passed, 69714 trials](../../records/timers-isr/400/stm32g474/adapter_zephyr.json) (within its documentation) | [nothing observed in 426324 trials](../../records/timers-isr/400/stm32g474/adapter_zephyr.json) (outside its documentation) | 3912 / 2268 | 35 of 668 |
| Zephyr k_timer, timeout queue MINHEAP (C) | [passed, 64720 trials](../../records/timers-isr/400/stm32g474/adapter_zephyr_minheap.json) (within its documentation) | [nothing observed in 396648 trials](../../records/timers-isr/400/stm32g474/adapter_zephyr_minheap.json) (outside its documentation) | 1909 / 1227 | 35 of 696 |
| NuttX watchdog timers (C) | [passed, 21524 trials](../../records/timers-isr/400/stm32g474/adapter_nuttx.json) (within its documentation) | [passed, 128622 trials](../../records/timers-isr/400/stm32g474/adapter_nuttx.json) (within its documentation) | 2631 / 1301 | 46 of 228 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | [passed, 28406 trials](../../records/timers-isr/400/stm32g474/adapter_threadx.json) (within its documentation) | [passed, 157776 trials](../../records/timers-isr/400/stm32g474/adapter_threadx.json) (within its documentation) | 197 / 122 | 25 of 381 |
| Contiki-NG ctimer (C) | – (its expiry runs in the main loop) | [observed in 26242 of 727404 trials: an alarm never fired](../../records/timers-isr/400/stm32g474/adapter_contiki.json) (outside its documentation) | – | 144 of 697 |
| embassy-time-queue-utils, generic queue (Rust) | [passed, 41916 trials](../../records/timers-isr/400/stm32g474/adapter_embassy.json) (within its documentation) | [nothing observed in 123651 trials](../../records/timers-isr/400/stm32g474/adapter_embassy.json) (outside its documentation) | 6020 / 3227 | 11 of 317 |
| rtic-time timer queue (Rust) | [passed, 37210 trials](../../records/timers-isr/400/stm32g474/adapter_rtic.json) (within its documentation) | [nothing observed in 231444 trials](../../records/timers-isr/400/stm32g474/adapter_rtic.json) (outside its documentation) | 1199 / 825 | 92 of 1415 |
| reference sorted list, interrupts off (ours; not a library) | [passed, 43494 trials](../../records/timers-isr/400/stm32g474/adapter_ref_primask.json) (ours) | [passed, 259236 trials](../../records/timers-isr/400/stm32g474/adapter_ref_primask.json) (ours) | 1935 / 1377 | 17 of 179 |
| reference sorted list, no lock (our control) | [caught in 1076 of 40960 trials](../../records/timers-isr/400/stm32g474/adapter_ref.json) (our control) | [caught in 1640 of 244308 trials](../../records/timers-isr/400/stm32g474/adapter_ref.json) (our control) | – | 89 of 170 |
| broken: interrupts on one store early (our control) | [caught in 2298 of 43826 trials](../../records/timers-isr/400/stm32g474/adapter_broken_unmask.json) (our control) | – (a control of S1's path only) | 2030 / 1367 | 34 of 179 |

</details>

<details id="nucleo-h723zg" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>: the interrupt sweep</summary>

NUCLEO-H723ZG (STM32H723ZGT6, Cortex-M7) at 520 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---:|---:|
| MultiTimer (C) | – (its expiry runs in the main loop) | [observed in 1540 of 137700 trials: an alarm never fired](../../records/timers-isr/400/stm32h723/adapter_multitimer.json) (outside its documentation) | – | 61 of 139 |
| lwIP timeouts, NO_SYS (C) | – (its expiry runs in the main loop) | [observed in 4860 of 264632 trials: an alarm never fired](../../records/timers-isr/400/stm32h723/adapter_lwip.json) (outside its documentation) | 110 / 41 | 68 of 179 |
| RIOT ztimer (C) | [passed, 63922 trials](../../records/timers-isr/400/stm32h723/adapter_riot_ztimer.json) (within its documentation) | [nothing observed in 380892 trials](../../records/timers-isr/400/stm32h723/adapter_riot_ztimer.json) (outside its documentation) | 1434 / 683 | 24 of 325 |
| Zephyr k_timer, timeout queue DLIST (C) | [passed, 75306 trials](../../records/timers-isr/400/stm32h723/adapter_zephyr.json) (within its documentation) | [nothing observed in 440532 trials](../../records/timers-isr/400/stm32h723/adapter_zephyr.json) (outside its documentation) | 4210 / 1100 | 27 of 630 |
| Zephyr k_timer, timeout queue MINHEAP (C) | [passed, 74622 trials](../../records/timers-isr/400/stm32h723/adapter_zephyr_minheap.json) (within its documentation) | [nothing observed in 444996 trials](../../records/timers-isr/400/stm32h723/adapter_zephyr_minheap.json) (outside its documentation) | 2496 / 683 | 27 of 705 |
| NuttX watchdog timers (C) | [passed, 18275 trials](../../records/timers-isr/400/stm32h723/adapter_nuttx.json) (within its documentation) | [passed, 112296 trials](../../records/timers-isr/400/stm32h723/adapter_nuttx.json) (within its documentation) | 744 / 652 | 40 of 230 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | [passed, 33288 trials](../../records/timers-isr/400/stm32h723/adapter_threadx.json) (within its documentation) | [passed, 197208 trials](../../records/timers-isr/400/stm32h723/adapter_threadx.json) (within its documentation) | 298 / 76 | 19 of 384 |
| Contiki-NG ctimer (C) | – (its expiry runs in the main loop) | [observed in 11998 of 356040 trials: an alarm never fired](../../records/timers-isr/400/stm32h723/adapter_contiki.json) (outside its documentation) | – | 110 of 689 |
| embassy-time-queue-utils, generic queue (Rust) | [passed, 33678 trials](../../records/timers-isr/400/stm32h723/adapter_embassy.json) (within its documentation) | [nothing observed in 99486 trials](../../records/timers-isr/400/stm32h723/adapter_embassy.json) (outside its documentation) | 5450 / 1532 | 8 of 332 |
| rtic-time timer queue (Rust) | [passed, 40394 trials](../../records/timers-isr/400/stm32h723/adapter_rtic.json) (within its documentation) | [nothing observed in 256140 trials](../../records/timers-isr/400/stm32h723/adapter_rtic.json) (outside its documentation) | 1396 / 448 | 73 of 1434 |
| reference sorted list, interrupts off (ours; not a library) | [passed, 52486 trials](../../records/timers-isr/400/stm32h723/adapter_ref_primask.json) (ours) | [passed, 309288 trials](../../records/timers-isr/400/stm32h723/adapter_ref_primask.json) (ours) | 3195 / 860 | 12 of 182 |
| reference sorted list, no lock (our control) | [caught in 1378 of 40146 trials](../../records/timers-isr/400/stm32h723/adapter_ref.json) (our control) | [caught in 1642 of 238128 trials](../../records/timers-isr/400/stm32h723/adapter_ref.json) (our control) | – | 72 of 173 |
| broken: interrupts on one store early (our control) | [caught in 2428 of 52120 trials](../../records/timers-isr/400/stm32h723/adapter_broken_unmask.json) (our control) | – (a control of S1's path only) | 3141 / 848 | 26 of 178 |

</details>

<details id="nucleo-g0b1re" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>: the interrupt sweep</summary>

NUCLEO-G0B1RE (STM32G0B1RET6, Cortex-M0+) at 64 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---:|---:|
| MultiTimer (C) | – (its expiry runs in the main loop) | [observed in 1038 of 149424 trials: an alarm never fired](../../records/timers-isr/400/stm32g0b1/adapter_multitimer.json) (outside its documentation) | – | 94 of 167 |
| lwIP timeouts, NO_SYS (C) | – (its expiry runs in the main loop) | [observed in 3370 of 280404 trials: an alarm never fired](../../records/timers-isr/400/stm32g0b1/adapter_lwip.json) (outside its documentation) | 67 / 60 | 105 of 220 |
| RIOT ztimer (C) | [passed, 69338 trials](../../records/timers-isr/400/stm32g0b1/adapter_riot_ztimer.json) (within its documentation) | [nothing observed in 414540 trials](../../records/timers-isr/400/stm32g0b1/adapter_riot_ztimer.json) (outside its documentation) | 2351 / 1674 | 35 of 350 |
| Zephyr k_timer, timeout queue DLIST (C) | [passed, 74342 trials](../../records/timers-isr/400/stm32g0b1/adapter_zephyr.json) (within its documentation) | [nothing observed in 453144 trials](../../records/timers-isr/400/stm32g0b1/adapter_zephyr.json) (outside its documentation) | 4340 / 3569 | 49 of 930 |
| Zephyr k_timer, timeout queue MINHEAP (C) | [passed, 65586 trials](../../records/timers-isr/400/stm32g0b1/adapter_zephyr_minheap.json) (within its documentation) | [nothing observed in 403980 trials](../../records/timers-isr/400/stm32g0b1/adapter_zephyr_minheap.json) (outside its documentation) | 1935 / 1605 | 48 of 1006 |
| NuttX watchdog timers (C) | [passed, 22594 trials](../../records/timers-isr/400/stm32g0b1/adapter_nuttx.json) (within its documentation) | [passed, 138048 trials](../../records/timers-isr/400/stm32g0b1/adapter_nuttx.json) (within its documentation) | 2913 / 1896 | 62 of 305 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | [passed, 26282 trials](../../records/timers-isr/400/stm32g0b1/adapter_threadx.json) (within its documentation) | [passed, 156252 trials](../../records/timers-isr/400/stm32g0b1/adapter_threadx.json) (within its documentation) | 157 / 131 | 31 of 489 |
| Contiki-NG ctimer (C) | – (its expiry runs in the main loop) | [observed in 20330 of 670788 trials: an alarm never fired](../../records/timers-isr/400/stm32g0b1/adapter_contiki.json) (outside its documentation) | – | 162 of 807 |
| embassy-time-queue-utils, generic queue (Rust) | [passed, 54522 trials](../../records/timers-isr/400/stm32g0b1/adapter_embassy.json) (within its documentation) | [nothing observed in 161502 trials](../../records/timers-isr/400/stm32g0b1/adapter_embassy.json) (outside its documentation) | 7464 / 5753 | 12 of 370 |
| rtic-time timer queue (Rust) | [passed, 36752 trials](../../records/timers-isr/400/stm32g0b1/adapter_rtic.json) (within its documentation) | [nothing observed in 228048 trials](../../records/timers-isr/400/stm32g0b1/adapter_rtic.json) (outside its documentation) | 1350 / 945 | 104 of 1781 |
| reference sorted list, interrupts off (ours; not a library) | [passed, 45404 trials](../../records/timers-isr/400/stm32g0b1/adapter_ref_primask.json) (ours) | [passed, 272940 trials](../../records/timers-isr/400/stm32g0b1/adapter_ref_primask.json) (ours) | 2129 / 1503 | 22 of 220 |
| reference sorted list, no lock (our control) | [caught in 1032 of 42346 trials](../../records/timers-isr/400/stm32g0b1/adapter_ref.json) (our control) | [caught in 1958 of 254652 trials](../../records/timers-isr/400/stm32g0b1/adapter_ref.json) (our control) | – | 116 of 209 |
| broken: interrupts on one store early (our control) | [caught in 2508 of 45438 trials](../../records/timers-isr/400/stm32g0b1/adapter_broken_unmask.json) (our control) | – (a control of S1's path only) | 2122 / 1495 | 42 of 222 |

</details>

<details id="sam-d20-xplained-pro" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>: the interrupt sweep</summary>

SAM D20 Xplained Pro (ATSAMD20J18A, Cortex-M0+) at 48 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---:|---:|
| MultiTimer (C) | – (its expiry runs in the main loop) | [observed in 1077 of 142680 trials: an alarm never fired](../../records/timers-isr/400/samd20/adapter_multitimer.json) (outside its documentation) | – | 94 of 167 |
| lwIP timeouts, NO_SYS (C) | – (its expiry runs in the main loop) | [observed in 3462 of 261348 trials: an alarm never fired](../../records/timers-isr/400/samd20/adapter_lwip.json) (outside its documentation) | 60 / 53 | 105 of 220 |
| RIOT ztimer (C) | [passed, 64208 trials](../../records/timers-isr/400/samd20/adapter_riot_ztimer.json) (within its documentation) | [nothing observed in 383868 trials](../../records/timers-isr/400/samd20/adapter_riot_ztimer.json) (outside its documentation) | 2285 / 1643 | 35 of 350 |
| Zephyr k_timer, timeout queue DLIST (C) | [passed, 67572 trials](../../records/timers-isr/400/samd20/adapter_zephyr.json) (within its documentation) | [nothing observed in 411648 trials](../../records/timers-isr/400/samd20/adapter_zephyr.json) (outside its documentation) | 4092 / 3244 | 49 of 930 |
| Zephyr k_timer, timeout queue MINHEAP (C) | [passed, 60420 trials](../../records/timers-isr/400/samd20/adapter_zephyr_minheap.json) (within its documentation) | [nothing observed in 371928 trials](../../records/timers-isr/400/samd20/adapter_zephyr_minheap.json) (outside its documentation) | 1780 / 1550 | 48 of 1006 |
| NuttX watchdog timers (C) | [passed, 20949 trials](../../records/timers-isr/400/samd20/adapter_nuttx.json) (within its documentation) | [passed, 127854 trials](../../records/timers-isr/400/samd20/adapter_nuttx.json) (within its documentation) | 2704 / 1899 | 62 of 305 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | [passed, 23694 trials](../../records/timers-isr/400/samd20/adapter_threadx.json) (within its documentation) | [passed, 140880 trials](../../records/timers-isr/400/samd20/adapter_threadx.json) (within its documentation) | 135 / 119 | 31 of 489 |
| Contiki-NG ctimer (C) | – (its expiry runs in the main loop) | [observed in 20338 of 632364 trials: an alarm never fired](../../records/timers-isr/400/samd20/adapter_contiki.json) (outside its documentation) | – | 162 of 807 |
| embassy-time-queue-utils, generic queue (Rust) | [passed, 51453 trials](../../records/timers-isr/400/samd20/adapter_embassy.json) (within its documentation) | [nothing observed in 152367 trials](../../records/timers-isr/400/samd20/adapter_embassy.json) (outside its documentation) | 7161 / 5384 | 12 of 370 |
| rtic-time timer queue (Rust) | [passed, 34786 trials](../../records/timers-isr/400/samd20/adapter_rtic.json) (within its documentation) | [nothing observed in 214608 trials](../../records/timers-isr/400/samd20/adapter_rtic.json) (outside its documentation) | 1343 / 949 | 104 of 1781 |
| reference sorted list, interrupts off (ours; not a library) | [passed, 42668 trials](../../records/timers-isr/400/samd20/adapter_ref_primask.json) (ours) | [passed, 256560 trials](../../records/timers-isr/400/samd20/adapter_ref_primask.json) (ours) | 2015 / 1503 | 22 of 220 |
| reference sorted list, no lock (our control) | [caught in 1014 of 39906 trials](../../records/timers-isr/400/samd20/adapter_ref.json) (our control) | [caught in 2058 of 239976 trials](../../records/timers-isr/400/samd20/adapter_ref.json) (our control) | – | 116 of 209 |
| broken: interrupts on one store early (our control) | [caught in 2310 of 42796 trials](../../records/timers-isr/400/samd20/adapter_broken_unmask.json) (our control) | – (a control of S1's path only) | 2005 / 1494 | 42 of 222 |

</details>

<details id="what-each-library-documents" markdown="1">
<summary><strong>What each library documents</strong>: the point, the source, the class</summary>

Each point of the contract is judged where the library documents it, and otherwise observed and reported, never failed ([method](method-timers.md#the-contract)). The source of each row is at the pinned version ([`kinds/timers/claims.tsv`](../../kinds/timers/claims.tsv)).

| Configuration | Point | What it documents | Source | Class |
|---|---|---|---|---|
| MultiTimer (C) | C2 | nothing stated: never early is judged | MultiTimer.h at 78a829f (no statement) | judged |
| MultiTimer (C) | C2a | multiTimerYield: "Check the timer expried and call callback"; no bound on how late | MultiTimer.h:73 at 78a829f | observed |
| MultiTimer (C) | C3 | nothing stated | MultiTimer.h, README.md at 78a829f (no statement) | observed |
| MultiTimer (C) | stop's answer | multiTimerStop: "0: success, -1: fail"; not whether it was pending | MultiTimer.h:65-69 at 78a829f | not applicable (the adapter gives no answer) |
| MultiTimer (C) | S1 | the callback runs in multiTimerYield, in the main loop | README.md:48 at 78a829f | not applicable |
| MultiTimer (C) | S2 | nothing about interrupts | MultiTimer.h, README.md at 78a829f (no statement) | outside its documentation |
| lwIP timeouts, NO_SYS (C) | C2 | "callback function to call when msecs have elapsed" | src/core/timeouts.c:282 at 77dcd25 | judged |
| lwIP timeouts, NO_SYS (C) | C2a | sys_check_timeouts "Uses sys_now() to call timeout handler functions when timeouts expire"; no bound on how late | src/core/timeouts.c:345-349 at 77dcd25 | observed |
| lwIP timeouts, NO_SYS (C) | C3 | nothing stated | src/core/timeouts.c, src/include/lwip/timeouts.h at 77dcd25 (no statement) | observed |
| lwIP timeouts, NO_SYS (C) | stop's answer | sys_untimeout returns nothing | src/core/timeouts.c:317 at 77dcd25 | not applicable (no answer) |
| lwIP timeouts, NO_SYS (C) | S1 | NO_SYS: sys_check_timeouts "Must be called periodically from your main loop" | src/core/timeouts.c:349 at 77dcd25 | not applicable |
| lwIP timeouts, NO_SYS (C) | S2 | the timeout functions assert the core lock (LWIP_ASSERT_CORE_LOCKED); nothing about interrupts | src/core/timeouts.c:295,321 at 77dcd25 | outside its documentation |
| RIOT ztimer (C) | C2 | "ztimer *should* wait \"at least\" the specified timeout"; "expect +-1 clock tick systemic inaccuracy": up to one tick early | sys/include/ztimer.h:232-235 at 78acd33 | judged (one tick early allowed) |
| RIOT ztimer (C) | C2a | the same: up to one tick late | sys/include/ztimer.h:234-235 at 78acd33 | judged (one tick) |
| RIOT ztimer (C) | C3 | nothing stated | sys/include/ztimer.h at 78acd33 (no statement) | observed |
| RIOT ztimer (C) | stop's answer | ztimer_remove: true "The timer was removed", false "The timer fired previously or is not set" | sys/include/ztimer.h:482-485 at 78acd33 | judged |
| RIOT ztimer (C) | S1 | "the callback will be called in interrupt context" | sys/include/ztimer.h:46-48 at 78acd33 | within its documentation |
| RIOT ztimer (C) | S2 | nothing about calling ztimer_set or ztimer_remove from an interrupt | sys/include/ztimer.h at 78acd33 (no statement) | outside its documentation |
| Zephyr k_timer, timeout queue DLIST (C) | C2 | k_timer_start: "The timer begins counting down using the specified duration and period values" | include/zephyr/kernel.h:1999-2000 at 41d10b5 | judged |
| Zephyr k_timer, timeout queue DLIST (C) | C2a | no bound on how late stated for k_timer | include/zephyr/kernel.h at 41d10b5 (no statement) | observed |
| Zephyr k_timer, timeout queue DLIST (C) | C3 | nothing stated | include/zephyr/kernel.h at 41d10b5 (no statement) | observed |
| Zephyr k_timer, timeout queue DLIST (C) | stop's answer | the stop function is invoked "if the timer is stopped while running" | include/zephyr/kernel.h:1990 at 41d10b5 | judged |
| Zephyr k_timer, timeout queue DLIST (C) | S1 | "A timer's expiry function is executed by the system clock interrupt handler" | include/zephyr/kernel.h:1908 at 41d10b5 | within its documentation |
| Zephyr k_timer, timeout queue DLIST (C) | S2 | k_timer_stop is @isr_ok, k_timer_start is not; S2 has both | include/zephyr/kernel.h:2028 at 41d10b5 | outside its documentation |
| Zephyr k_timer, timeout queue MINHEAP (C) | C2 | k_timer_start: "The timer begins counting down using the specified duration and period values" | include/zephyr/kernel.h:1999-2000 at 41d10b5 | judged |
| Zephyr k_timer, timeout queue MINHEAP (C) | C2a | no bound on how late stated for k_timer | include/zephyr/kernel.h at 41d10b5 (no statement) | observed |
| Zephyr k_timer, timeout queue MINHEAP (C) | C3 | nothing stated | include/zephyr/kernel.h at 41d10b5 (no statement) | observed |
| Zephyr k_timer, timeout queue MINHEAP (C) | stop's answer | the stop function is invoked "if the timer is stopped while running" | include/zephyr/kernel.h:1990 at 41d10b5 | judged |
| Zephyr k_timer, timeout queue MINHEAP (C) | S1 | "A timer's expiry function is executed by the system clock interrupt handler" | include/zephyr/kernel.h:1908 at 41d10b5 | within its documentation |
| Zephyr k_timer, timeout queue MINHEAP (C) | S2 | k_timer_stop is @isr_ok, k_timer_start is not; S2 has both | include/zephyr/kernel.h:2028 at 41d10b5 | outside its documentation |
| NuttX watchdog timers (C) | C2 | wd_start: called "after the specified number of ticks has elapsed" | include/nuttx/wdog.h:151-153 at 2b5c0de | judged |
| NuttX watchdog timers (C) | C2a | no bound on how late stated | include/nuttx/wdog.h at 2b5c0de (no statement) | observed |
| NuttX watchdog timers (C) | C3 | nothing stated in the interface (wd_insert, internal: "sorted in increasing order of expiration absolute time") | include/nuttx/wdog.h at 2b5c0de (no statement); sched/wdog/wd_start.c:172 | observed |
| NuttX watchdog timers (C) | stop's answer | wd_cancel: "Zero (OK) is returned on success"; not what it returns for an idle watchdog | sched/wdog/wd_cancel.c:56 at 2b5c0de | observed |
| NuttX watchdog timers (C) | S1 | the function "will be called from the interrupt level" | include/nuttx/wdog.h:152-153 at 2b5c0de | within its documentation |
| NuttX watchdog timers (C) | S2 | "Watchdog timers may be started from the interrupt level"; "may be canceled from the interrupt level" | include/nuttx/wdog.h:154 and sched/wdog/wd_cancel.c:50 at 2b5c0de | within its documentation |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | C2 | "could be up to one tick early" | https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter3.md (Application Timers, Timer Accuracy) | judged (one tick early allowed) |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | C2a | no bound on how late stated | https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter3.md, https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (no statement) | observed |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | C3 | "The expiration routines of timers that expire at the same time are executed in the order they were activated"; across expiration times nothing stated | https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_timer_activate) | judged for the same time; observed across times |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | stop's answer | tx_timer_deactivate: "If the timer is already deactivated, this service has no effect"; TX_SUCCESS either way | https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_timer_deactivate) | not applicable (no answer) |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | S1 | TX_TIMER_PROCESS_IN_ISR: expired timers processed in the timer interrupt; activate and deactivate "Allowed From: Initialization, threads, timers, and ISRs" | common/inc/tx_timer.h at 93387b0; https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_timer_activate, tx_timer_deactivate) | within its documentation |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | S2 | activate and deactivate allowed from ISRs; tx_timer_change "Threads, timers, and ISRs" | https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_timer_activate, tx_timer_deactivate, tx_timer_change) | within its documentation |
| Contiki-NG ctimer (C) | C2 | timer_expired: (clock_time() - start) >= interval; ctimer "calls a specified C function when a ctimer expires" | os/sys/ctimer.h:49-50 at 4ccd1a3 | judged |
| Contiki-NG ctimer (C) | C2a | no bound on how late stated | os/sys/ctimer.h, os/sys/etimer.h at 4ccd1a3 (no statement) | observed |
| Contiki-NG ctimer (C) | C3 | nothing stated (etimer_process posts expired timers in its list's order, the last set first: os/sys/etimer.c:170-171) | os/sys/ctimer.h, os/sys/etimer.h at 4ccd1a3 (no statement) | observed |
| Contiki-NG ctimer (C) | stop's answer | ctimer_stop returns nothing | os/sys/ctimer.h at 4ccd1a3 | not applicable (no answer) |
| Contiki-NG ctimer (C) | S1 | the callback runs in a process, from the main loop (process_run); the clock interrupt only calls etimer_request_poll, among the "Functions called from timer interrupts" | os/sys/etimer.h:221-230 at 4ccd1a3 | not applicable |
| Contiki-NG ctimer (C) | S2 | "It is not safe to manipulate callback timers within an interrupt context" | os/sys/ctimer.h:52 at 4ccd1a3 | outside its documentation |
| embassy-time-queue-utils, generic queue (Rust) | C2 | next_expiration wakes the timers whose time is at or before now (timer.at <= now) | embassy-time-queue-utils/src/queue_generic.rs:90 at 58979ca | judged |
| embassy-time-queue-utils, generic queue (Rust) | C2a | next_expiration "Dequeues expired timers and returns the next alarm time"; no bound on how late | embassy-time-queue-utils/src/queue_generic.rs:83 at 58979ca | observed |
| embassy-time-queue-utils, generic queue (Rust) | C3 | nothing stated (expired timers are woken in the order of the queue's vector, with swap_remove) | embassy-time-queue-utils/src/queue_generic.rs at 58979ca (no statement) | observed |
| embassy-time-queue-utils, generic queue (Rust) | stop's answer | no stop: the queue has no way to remove a waker; C4 does not apply | embassy-time-queue-utils/src/queue_generic.rs at 58979ca | not applicable (no stop) |
| embassy-time-queue-utils, generic queue (Rust) | S1 | the driver's queue "protected by an appropriate mutex (e.g. critical_section::Mutex)"; schedule_wake and the alarm in it | embassy-time-driver/src/lib.rs:42-85 at 58979ca | within its documentation |
| embassy-time-queue-utils, generic queue (Rust) | S2 | nothing about calling schedule_wake from an interrupt | embassy-time-driver/src/lib.rs at 58979ca (no statement) | outside its documentation |
| rtic-time timer queue (Rust) | C2 | delay: "Delay for at least some duration of time" (one tick added) | rtic-time/src/timer_queue.rs:176-186 at fdb6fdb | judged |
| rtic-time timer queue (Rust) | C2a | no bound on how late stated (delay waits "one period longer", by its comment) | rtic-time/src/timer_queue.rs:176-186 at fdb6fdb | observed |
| rtic-time timer queue (Rust) | C3 | nothing stated about the order of the wakes ("The internal priority queue") | rtic-time/src/timer_queue.rs:48-50 at fdb6fdb | observed |
| rtic-time timer queue (Rust) | stop's answer | a stop is the drop of the future: no answer ("The links are deallocated on `drop`") | rtic-time/src/timer_queue.rs:55-57 at fdb6fdb | not applicable (no answer) |
| rtic-time timer queue (Rust) | S1 | on_monotonic_interrupt: "Call this in the interrupt handler of the hardware timer"; the queue "uses global critical sections" | rtic-time/src/timer_queue.rs:48-50,95-100 at fdb6fdb | within its documentation |
| rtic-time timer queue (Rust) | S2 | nothing about awaiting or dropping a delay in an interrupt | rtic-time/src/timer_queue.rs at fdb6fdb (no statement) | outside its documentation |

</details>

<!-- /table:timers -->

<details id="on-the-host" markdown="1">
<summary><strong>On the host</strong>: the scenario test, and what was observed of the points not documented</summary>

On the host every library also ran the scenario test (random sequences of start, stop and time passing, with
AddressSanitizer and UndefinedBehaviorSanitizer) and the concurrency check with an interrupt at every instruction.
All ten pass every judged point there. What was observed of the points they do not document is in
[`kinds/timers/README.md`](../../kinds/timers/README.md) ("The points not documented"), among it:
- how late an alarm fires where no bound is documented: Zephyr up to 2 ticks after its due time, NuttX and
  rtic-time up to 1, the others by the end of the first service at or after it;
- the order of alarms that expire together, where none is documented: Contiki-NG newest-set first, the others in
  the order of their due times;
- in S2 where the library documents nothing about calls from an interrupt: MultiTimer, lwIP and Contiki-NG lose
  alarms in some trials; RIOT, Zephyr, embassy-time and rtic-time showed nothing.

</details>
