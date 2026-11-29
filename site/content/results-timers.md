# Results: software timers

The results of one of the kinds of library ([all kinds](kinds.md)).

Whether ten software-timer libraries keep their promises when an interrupt comes at every cycle of a start or a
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

| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---:|---:|
| MultiTimer (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 1522 of 151130 trials: an alarm never fired](../../records/timers-isr/400/nrf5340/adapter_multitimer.json) (outside its documentation) | – | 76 of 139 |
| lwIP timeouts, NO_SYS (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 3194 of 300990 trials: an alarm never fired](../../records/timers-isr/400/nrf5340/adapter_lwip.json) (outside its documentation) | 97 / 37 | 83 of 180 |
| RIOT ztimer (C) | [<span class="v-ok">passed</span>, 74450 trials](../../records/timers-isr/400/nrf5340/adapter_riot_ztimer.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 445926 trials](../../records/timers-isr/400/nrf5340/adapter_riot_ztimer.json) (outside its documentation) | 3556 / 1297 | 32 of 338 |
| Zephyr k_timer, timeout queue DLIST (C) | [<span class="v-ok">passed</span>, 71376 trials](../../records/timers-isr/400/nrf5340/adapter_zephyr.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 435756 trials](../../records/timers-isr/400/nrf5340/adapter_zephyr.json) (outside its documentation) | 3952 / 1968 | 35 of 666 |
| Zephyr k_timer, timeout queue MINHEAP (C) | [<span class="v-ok">passed</span>, 67376 trials](../../records/timers-isr/400/nrf5340/adapter_zephyr_minheap.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 414604 trials](../../records/timers-isr/400/nrf5340/adapter_zephyr_minheap.json) (outside its documentation) | 2210 / 946 | 35 of 695 |
| NuttX watchdog timers (C) | [<span class="v-ok">passed</span>, 22023 trials](../../records/timers-isr/400/nrf5340/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 134280 trials](../../records/timers-isr/400/nrf5340/adapter_nuttx.json) (within its documentation) | 2953 / 1054 | 46 of 228 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | [<span class="v-ok">passed</span>, 28812 trials](../../records/timers-isr/400/nrf5340/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 170370 trials](../../records/timers-isr/400/nrf5340/adapter_threadx.json) (within its documentation) | 226 / 73 | 25 of 381 |
| Contiki-NG ctimer (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 25102 of 812770 trials: an alarm never fired](../../records/timers-isr/400/nrf5340/adapter_contiki.json) (outside its documentation) | – | 138 of 700 |
| embassy-time-queue-utils, generic queue (Rust) | [<span class="v-ok">passed</span>, 40821 trials](../../records/timers-isr/400/nrf5340/adapter_embassy.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 120528 trials](../../records/timers-isr/400/nrf5340/adapter_embassy.json) (outside its documentation) | 6084 / 2779 | 12 of 317 |
| rtic-time timer queue (Rust) | [<span class="v-ok">passed</span>, 34454 trials](../../records/timers-isr/400/nrf5340/adapter_rtic.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 214188 trials](../../records/timers-isr/400/nrf5340/adapter_rtic.json) (outside its documentation) | 1153 / 675 | 95 of 1420 |
| reference sorted list, interrupts off (ours; not a library) | [<span class="v-ok">passed</span>, 48126 trials](../../records/timers-isr/400/nrf5340/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 289914 trials](../../records/timers-isr/400/nrf5340/adapter_ref_primask.json) (ours) | 2484 / 1359 | 14 of 180 |
| reference sorted list, no lock (our control) | [<span class="v-ok">caught</span> in 966 of 44002 trials](../../records/timers-isr/400/nrf5340/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 1660 of 265128 trials](../../records/timers-isr/400/nrf5340/adapter_ref.json) (our control) | – | 82 of 170 |
| broken: interrupts on one store early (our control) | [<span class="v-ok">caught</span> in 2612 of 48068 trials](../../records/timers-isr/400/nrf5340/adapter_broken_unmask.json) (our control) | – (a control of S1's path only) | 2294 / 1354 | 29 of 180 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="raspberry-pi-pico-2-h" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: the interrupt sweep</summary>

Raspberry Pi Pico 2 H (RP2350A, core 0, Cortex-M33) at 150 MHz; the sweep at 1 pending alarm only, the cache off and on; bundle 400.

On this board the sweep is at 1 pending alarm only: with the cache off its code runs from the QSPI flash, and the full sweep would take days ([method](method-timers.md)).

| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---:|---:|
| MultiTimer (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 8678 of 150108 trials: an alarm never fired](../../records/timers-isr/400/rp2350/adapter_multitimer.json) (outside its documentation) | – | 74 of 139 |
| lwIP timeouts, NO_SYS (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 11768 of 441636 trials: an alarm never fired](../../records/timers-isr/400/rp2350/adapter_lwip.json) (outside its documentation) | 1124 / 25 | 80 of 180 |
| RIOT ztimer (C) | [<span class="v-ok">passed</span>, 131212 trials](../../records/timers-isr/400/rp2350/adapter_riot_ztimer.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 787824 trials](../../records/timers-isr/400/rp2350/adapter_riot_ztimer.json) (outside its documentation) | 8743 / 232 | 30 of 338 |
| Zephyr k_timer, timeout queue DLIST (C) | [<span class="v-ok">passed</span>, 163466 trials](../../records/timers-isr/400/rp2350/adapter_zephyr.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 1054356 trials](../../records/timers-isr/400/rp2350/adapter_zephyr.json) (outside its documentation) | 13392 / 359 | 35 of 666 |
| Zephyr k_timer, timeout queue MINHEAP (C) | [<span class="v-ok">passed</span>, 173536 trials](../../records/timers-isr/400/rp2350/adapter_zephyr_minheap.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 1126470 trials](../../records/timers-isr/400/rp2350/adapter_zephyr_minheap.json) (outside its documentation) | 14914 / 401 | 35 of 695 |
| NuttX watchdog timers (C) | [<span class="v-ok">passed</span>, 43481 trials](../../records/timers-isr/400/rp2350/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 284532 trials](../../records/timers-isr/400/rp2350/adapter_nuttx.json) (within its documentation) | 5846 / 148 | 46 of 228 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | [<span class="v-ok">passed</span>, 76178 trials](../../records/timers-isr/400/rp2350/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 459720 trials](../../records/timers-isr/400/rp2350/adapter_threadx.json) (within its documentation) | 2219 / 162 | 25 of 381 |
| Contiki-NG ctimer (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 25110 of 436392 trials: an alarm never fired](../../records/timers-isr/400/rp2350/adapter_contiki.json) (outside its documentation) | – | 123 of 700 |
| embassy-time-queue-utils, generic queue (Rust) | [<span class="v-ok">passed</span>, 41913 trials](../../records/timers-isr/400/rp2350/adapter_embassy.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 120798 trials](../../records/timers-isr/400/rp2350/adapter_embassy.json) (outside its documentation) | 11906 / 367 | 12 of 317 |
| rtic-time timer queue (Rust) | [<span class="v-ok">passed</span>, 65404 trials](../../records/timers-isr/400/rp2350/adapter_rtic.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 420516 trials](../../records/timers-isr/400/rp2350/adapter_rtic.json) (outside its documentation) | 1150 / 30 | 95 of 1420 |
| reference sorted list, interrupts off (ours; not a library) | [<span class="v-ok">passed</span>, 65806 trials](../../records/timers-isr/400/rp2350/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 425232 trials](../../records/timers-isr/400/rp2350/adapter_ref_primask.json) (ours) | 6541 / 160 | 14 of 180 |
| reference sorted list, no lock (our control) | [<span class="v-ok">caught</span> in 5182 of 54594 trials](../../records/timers-isr/400/rp2350/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 7718 of 357828 trials](../../records/timers-isr/400/rp2350/adapter_ref.json) (our control) | – | 77 of 170 |
| broken: interrupts on one store early (our control) | [<span class="v-ok">caught</span> in 14934 of 65226 trials](../../records/timers-isr/400/rp2350/adapter_broken_unmask.json) (our control) | – (a control of S1's path only) | 2393 / 154 | 31 of 180 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="nucleo-g474re" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: the interrupt sweep</summary>

NUCLEO-G474RE (STM32G474RET6, Cortex-M4F) at 170 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---:|---:|
| MultiTimer (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 1436 of 144840 trials: an alarm never fired](../../records/timers-isr/400/stm32g474/adapter_multitimer.json) (outside its documentation) | – | 71 of 134 |
| lwIP timeouts, NO_SYS (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 3420 of 288444 trials: an alarm never fired](../../records/timers-isr/400/stm32g474/adapter_lwip.json) (outside its documentation) | 69 / 44 | 87 of 181 |
| RIOT ztimer (C) | [<span class="v-ok">passed</span>, 74360 trials](../../records/timers-isr/400/stm32g474/adapter_riot_ztimer.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 441216 trials](../../records/timers-isr/400/stm32g474/adapter_riot_ztimer.json) (outside its documentation) | 3080 / 1652 | 31 of 338 |
| Zephyr k_timer, timeout queue DLIST (C) | [<span class="v-ok">passed</span>, 69714 trials](../../records/timers-isr/400/stm32g474/adapter_zephyr.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 426324 trials](../../records/timers-isr/400/stm32g474/adapter_zephyr.json) (outside its documentation) | 3912 / 2268 | 35 of 668 |
| Zephyr k_timer, timeout queue MINHEAP (C) | [<span class="v-ok">passed</span>, 64720 trials](../../records/timers-isr/400/stm32g474/adapter_zephyr_minheap.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 396648 trials](../../records/timers-isr/400/stm32g474/adapter_zephyr_minheap.json) (outside its documentation) | 1909 / 1227 | 35 of 696 |
| NuttX watchdog timers (C) | [<span class="v-ok">passed</span>, 21524 trials](../../records/timers-isr/400/stm32g474/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 128622 trials](../../records/timers-isr/400/stm32g474/adapter_nuttx.json) (within its documentation) | 2631 / 1301 | 46 of 228 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | [<span class="v-ok">passed</span>, 28406 trials](../../records/timers-isr/400/stm32g474/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 157776 trials](../../records/timers-isr/400/stm32g474/adapter_threadx.json) (within its documentation) | 197 / 122 | 25 of 381 |
| Contiki-NG ctimer (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 26242 of 727404 trials: an alarm never fired](../../records/timers-isr/400/stm32g474/adapter_contiki.json) (outside its documentation) | – | 144 of 697 |
| embassy-time-queue-utils, generic queue (Rust) | [<span class="v-ok">passed</span>, 41916 trials](../../records/timers-isr/400/stm32g474/adapter_embassy.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 123651 trials](../../records/timers-isr/400/stm32g474/adapter_embassy.json) (outside its documentation) | 6020 / 3227 | 11 of 317 |
| rtic-time timer queue (Rust) | [<span class="v-ok">passed</span>, 37210 trials](../../records/timers-isr/400/stm32g474/adapter_rtic.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 231444 trials](../../records/timers-isr/400/stm32g474/adapter_rtic.json) (outside its documentation) | 1199 / 825 | 92 of 1415 |
| reference sorted list, interrupts off (ours; not a library) | [<span class="v-ok">passed</span>, 43494 trials](../../records/timers-isr/400/stm32g474/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 259236 trials](../../records/timers-isr/400/stm32g474/adapter_ref_primask.json) (ours) | 1935 / 1377 | 17 of 179 |
| reference sorted list, no lock (our control) | [<span class="v-ok">caught</span> in 1076 of 40960 trials](../../records/timers-isr/400/stm32g474/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 1640 of 244308 trials](../../records/timers-isr/400/stm32g474/adapter_ref.json) (our control) | – | 89 of 170 |
| broken: interrupts on one store early (our control) | [<span class="v-ok">caught</span> in 2298 of 43826 trials](../../records/timers-isr/400/stm32g474/adapter_broken_unmask.json) (our control) | – (a control of S1's path only) | 2030 / 1367 | 34 of 179 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="nucleo-h723zg" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>: the interrupt sweep</summary>

NUCLEO-H723ZG (STM32H723ZGT6, Cortex-M7) at 520 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---:|---:|
| MultiTimer (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 1540 of 137700 trials: an alarm never fired](../../records/timers-isr/400/stm32h723/adapter_multitimer.json) (outside its documentation) | – | 61 of 139 |
| lwIP timeouts, NO_SYS (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 4860 of 264632 trials: an alarm never fired](../../records/timers-isr/400/stm32h723/adapter_lwip.json) (outside its documentation) | 110 / 41 | 68 of 179 |
| RIOT ztimer (C) | [<span class="v-ok">passed</span>, 63922 trials](../../records/timers-isr/400/stm32h723/adapter_riot_ztimer.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 380892 trials](../../records/timers-isr/400/stm32h723/adapter_riot_ztimer.json) (outside its documentation) | 1434 / 683 | 24 of 325 |
| Zephyr k_timer, timeout queue DLIST (C) | [<span class="v-ok">passed</span>, 75306 trials](../../records/timers-isr/400/stm32h723/adapter_zephyr.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 440532 trials](../../records/timers-isr/400/stm32h723/adapter_zephyr.json) (outside its documentation) | 4210 / 1100 | 27 of 630 |
| Zephyr k_timer, timeout queue MINHEAP (C) | [<span class="v-ok">passed</span>, 74622 trials](../../records/timers-isr/400/stm32h723/adapter_zephyr_minheap.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 444996 trials](../../records/timers-isr/400/stm32h723/adapter_zephyr_minheap.json) (outside its documentation) | 2496 / 683 | 27 of 705 |
| NuttX watchdog timers (C) | [<span class="v-ok">passed</span>, 18275 trials](../../records/timers-isr/400/stm32h723/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 112296 trials](../../records/timers-isr/400/stm32h723/adapter_nuttx.json) (within its documentation) | 744 / 652 | 40 of 230 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | [<span class="v-ok">passed</span>, 33288 trials](../../records/timers-isr/400/stm32h723/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 197208 trials](../../records/timers-isr/400/stm32h723/adapter_threadx.json) (within its documentation) | 298 / 76 | 19 of 384 |
| Contiki-NG ctimer (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 11998 of 356040 trials: an alarm never fired](../../records/timers-isr/400/stm32h723/adapter_contiki.json) (outside its documentation) | – | 110 of 689 |
| embassy-time-queue-utils, generic queue (Rust) | [<span class="v-ok">passed</span>, 33678 trials](../../records/timers-isr/400/stm32h723/adapter_embassy.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 99486 trials](../../records/timers-isr/400/stm32h723/adapter_embassy.json) (outside its documentation) | 5450 / 1532 | 8 of 332 |
| rtic-time timer queue (Rust) | [<span class="v-ok">passed</span>, 40394 trials](../../records/timers-isr/400/stm32h723/adapter_rtic.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 256140 trials](../../records/timers-isr/400/stm32h723/adapter_rtic.json) (outside its documentation) | 1396 / 448 | 73 of 1434 |
| reference sorted list, interrupts off (ours; not a library) | [<span class="v-ok">passed</span>, 52486 trials](../../records/timers-isr/400/stm32h723/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 309288 trials](../../records/timers-isr/400/stm32h723/adapter_ref_primask.json) (ours) | 3195 / 860 | 12 of 182 |
| reference sorted list, no lock (our control) | [<span class="v-ok">caught</span> in 1378 of 40146 trials](../../records/timers-isr/400/stm32h723/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 1642 of 238128 trials](../../records/timers-isr/400/stm32h723/adapter_ref.json) (our control) | – | 72 of 173 |
| broken: interrupts on one store early (our control) | [<span class="v-ok">caught</span> in 2428 of 52120 trials](../../records/timers-isr/400/stm32h723/adapter_broken_unmask.json) (our control) | – (a control of S1's path only) | 3141 / 848 | 26 of 178 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="nucleo-g0b1re" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>: the interrupt sweep</summary>

NUCLEO-G0B1RE (STM32G0B1RET6, Cortex-M0+) at 64 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---:|---:|
| MultiTimer (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 1038 of 149424 trials: an alarm never fired](../../records/timers-isr/400/stm32g0b1/adapter_multitimer.json) (outside its documentation) | – | 94 of 167 |
| lwIP timeouts, NO_SYS (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 3370 of 280404 trials: an alarm never fired](../../records/timers-isr/400/stm32g0b1/adapter_lwip.json) (outside its documentation) | 67 / 60 | 105 of 220 |
| RIOT ztimer (C) | [<span class="v-ok">passed</span>, 69338 trials](../../records/timers-isr/400/stm32g0b1/adapter_riot_ztimer.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 414540 trials](../../records/timers-isr/400/stm32g0b1/adapter_riot_ztimer.json) (outside its documentation) | 2351 / 1674 | 35 of 350 |
| Zephyr k_timer, timeout queue DLIST (C) | [<span class="v-ok">passed</span>, 74342 trials](../../records/timers-isr/400/stm32g0b1/adapter_zephyr.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 453144 trials](../../records/timers-isr/400/stm32g0b1/adapter_zephyr.json) (outside its documentation) | 4340 / 3569 | 49 of 930 |
| Zephyr k_timer, timeout queue MINHEAP (C) | [<span class="v-ok">passed</span>, 65586 trials](../../records/timers-isr/400/stm32g0b1/adapter_zephyr_minheap.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 403980 trials](../../records/timers-isr/400/stm32g0b1/adapter_zephyr_minheap.json) (outside its documentation) | 1935 / 1605 | 48 of 1006 |
| NuttX watchdog timers (C) | [<span class="v-ok">passed</span>, 22594 trials](../../records/timers-isr/400/stm32g0b1/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 138048 trials](../../records/timers-isr/400/stm32g0b1/adapter_nuttx.json) (within its documentation) | 2913 / 1896 | 62 of 305 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | [<span class="v-ok">passed</span>, 26282 trials](../../records/timers-isr/400/stm32g0b1/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 156252 trials](../../records/timers-isr/400/stm32g0b1/adapter_threadx.json) (within its documentation) | 157 / 131 | 31 of 489 |
| Contiki-NG ctimer (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 20330 of 670788 trials: an alarm never fired](../../records/timers-isr/400/stm32g0b1/adapter_contiki.json) (outside its documentation) | – | 162 of 807 |
| embassy-time-queue-utils, generic queue (Rust) | [<span class="v-ok">passed</span>, 54522 trials](../../records/timers-isr/400/stm32g0b1/adapter_embassy.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 161502 trials](../../records/timers-isr/400/stm32g0b1/adapter_embassy.json) (outside its documentation) | 7464 / 5753 | 12 of 370 |
| rtic-time timer queue (Rust) | [<span class="v-ok">passed</span>, 36752 trials](../../records/timers-isr/400/stm32g0b1/adapter_rtic.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 228048 trials](../../records/timers-isr/400/stm32g0b1/adapter_rtic.json) (outside its documentation) | 1350 / 945 | 104 of 1781 |
| reference sorted list, interrupts off (ours; not a library) | [<span class="v-ok">passed</span>, 45404 trials](../../records/timers-isr/400/stm32g0b1/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 272940 trials](../../records/timers-isr/400/stm32g0b1/adapter_ref_primask.json) (ours) | 2129 / 1503 | 22 of 220 |
| reference sorted list, no lock (our control) | [<span class="v-ok">caught</span> in 1032 of 42346 trials](../../records/timers-isr/400/stm32g0b1/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 1958 of 254652 trials](../../records/timers-isr/400/stm32g0b1/adapter_ref.json) (our control) | – | 116 of 209 |
| broken: interrupts on one store early (our control) | [<span class="v-ok">caught</span> in 2508 of 45438 trials](../../records/timers-isr/400/stm32g0b1/adapter_broken_unmask.json) (our control) | – (a control of S1's path only) | 2122 / 1495 | 42 of 222 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="sam-d20-xplained-pro" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>: the interrupt sweep</summary>

SAM D20 Xplained Pro (ATSAMD20J18A, Cortex-M0+) at 48 MHz; the sweep at 1, 10 and 100 pending alarms, the cache off and on; bundle 400.

| Configuration | S1: the timer interrupt runs the expiry | S2: the interrupt starts or stops | Longest wait of an interrupt, cache off / on (cycles) | Instructions reached by an interrupt |
|---|---|---|---:|---:|
| MultiTimer (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 1077 of 142680 trials: an alarm never fired](../../records/timers-isr/400/samd20/adapter_multitimer.json) (outside its documentation) | – | 94 of 167 |
| lwIP timeouts, NO_SYS (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 3462 of 261348 trials: an alarm never fired](../../records/timers-isr/400/samd20/adapter_lwip.json) (outside its documentation) | 60 / 53 | 105 of 220 |
| RIOT ztimer (C) | [<span class="v-ok">passed</span>, 64208 trials](../../records/timers-isr/400/samd20/adapter_riot_ztimer.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 383868 trials](../../records/timers-isr/400/samd20/adapter_riot_ztimer.json) (outside its documentation) | 2285 / 1643 | 35 of 350 |
| Zephyr k_timer, timeout queue DLIST (C) | [<span class="v-ok">passed</span>, 67572 trials](../../records/timers-isr/400/samd20/adapter_zephyr.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 411648 trials](../../records/timers-isr/400/samd20/adapter_zephyr.json) (outside its documentation) | 4092 / 3244 | 49 of 930 |
| Zephyr k_timer, timeout queue MINHEAP (C) | [<span class="v-ok">passed</span>, 60420 trials](../../records/timers-isr/400/samd20/adapter_zephyr_minheap.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 371928 trials](../../records/timers-isr/400/samd20/adapter_zephyr_minheap.json) (outside its documentation) | 1780 / 1550 | 48 of 1006 |
| NuttX watchdog timers (C) | [<span class="v-ok">passed</span>, 20949 trials](../../records/timers-isr/400/samd20/adapter_nuttx.json) (within its documentation) | [<span class="v-ok">passed</span>, 127854 trials](../../records/timers-isr/400/samd20/adapter_nuttx.json) (within its documentation) | 2704 / 1899 | 62 of 305 |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | [<span class="v-ok">passed</span>, 23694 trials](../../records/timers-isr/400/samd20/adapter_threadx.json) (within its documentation) | [<span class="v-ok">passed</span>, 140880 trials](../../records/timers-isr/400/samd20/adapter_threadx.json) (within its documentation) | 135 / 119 | 31 of 489 |
| Contiki-NG ctimer (C) | – (its expiry runs in the main loop) | [<span class="v-note">observed</span> in 20338 of 632364 trials: an alarm never fired](../../records/timers-isr/400/samd20/adapter_contiki.json) (outside its documentation) | – | 162 of 807 |
| embassy-time-queue-utils, generic queue (Rust) | [<span class="v-ok">passed</span>, 51453 trials](../../records/timers-isr/400/samd20/adapter_embassy.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 152367 trials](../../records/timers-isr/400/samd20/adapter_embassy.json) (outside its documentation) | 7161 / 5384 | 12 of 370 |
| rtic-time timer queue (Rust) | [<span class="v-ok">passed</span>, 34786 trials](../../records/timers-isr/400/samd20/adapter_rtic.json) (within its documentation) | [<span class="v-ok">nothing observed</span> in 214608 trials](../../records/timers-isr/400/samd20/adapter_rtic.json) (outside its documentation) | 1343 / 949 | 104 of 1781 |
| reference sorted list, interrupts off (ours; not a library) | [<span class="v-ok">passed</span>, 42668 trials](../../records/timers-isr/400/samd20/adapter_ref_primask.json) (ours) | [<span class="v-ok">passed</span>, 256560 trials](../../records/timers-isr/400/samd20/adapter_ref_primask.json) (ours) | 2015 / 1503 | 22 of 220 |
| reference sorted list, no lock (our control) | [<span class="v-ok">caught</span> in 1014 of 39906 trials](../../records/timers-isr/400/samd20/adapter_ref.json) (our control) | [<span class="v-ok">caught</span> in 2058 of 239976 trials](../../records/timers-isr/400/samd20/adapter_ref.json) (our control) | – | 116 of 209 |
| broken: interrupts on one store early (our control) | [<span class="v-ok">caught</span> in 2310 of 42796 trials](../../records/timers-isr/400/samd20/adapter_broken_unmask.json) (our control) | – (a control of S1's path only) | 2005 / 1494 | 42 of 222 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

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

**Flash and RAM, in one context.** The bytes a configuration adds to the board's own images, at `-O2`, against a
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

nRF5340 DK, built for `cortex-m33` at `-O2`; RAM per alarm from 128 alarm objects; [`records/timers/sizes/nrf5340.json`](../../records/timers/sizes/nrf5340.json).

| Configuration | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---:|---:|---:|---:|
| MultiTimer (C) | 376 | 8 | 24 | – |
| lwIP timeouts, NO_SYS (C) | 512 | 25 | 16 | – |
| RIOT ztimer (C) | 844 | 24 | 16 | 12 code |
| Zephyr k_timer, timeout queue DLIST (C) | 1928 | 32 | 56 + 4 (our adapter) | named, not linked |
| Zephyr k_timer, timeout queue MINHEAP (C) | 2072 | 40 | 52 + 4 (our adapter) | named, not linked |
| NuttX watchdog timers (C) | 652 | 17 | 24 | – |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | 1056 | 172 | 44 | named, not linked |
| Contiki-NG ctimer (C) | 1804 | 441 | 32 | – |
| embassy-time-queue-utils, generic queue (Rust) | 953 | 8 | 16 | – |
| rtic-time timer queue (Rust) | 4497 | 8 | 32 | – |
| reference sorted list, interrupts off (ours; not a library) | 484 | 4 | 12 | – |
| reference sorted list, no lock (ours; the baseline in every image) | 456 | 4 | 12 | – |

</details>

<details id="raspberry-pi-pico-2-h-bytes" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: flash and RAM</summary>

Raspberry Pi Pico 2 H, built for `cortex-m33` at `-O2`; RAM per alarm from 128 alarm objects; [`records/timers/sizes/rp2350.json`](../../records/timers/sizes/rp2350.json).

| Configuration | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---:|---:|---:|---:|
| MultiTimer (C) | 376 | 8 | 24 | – |
| lwIP timeouts, NO_SYS (C) | 512 | 25 | 16 | – |
| RIOT ztimer (C) | 844 | 24 | 16 | 12 code |
| Zephyr k_timer, timeout queue DLIST (C) | 1928 | 32 | 56 + 4 (our adapter) | named, not linked |
| Zephyr k_timer, timeout queue MINHEAP (C) | 2072 | 40 | 52 + 4 (our adapter) | named, not linked |
| NuttX watchdog timers (C) | 652 | 17 | 24 | – |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | 1056 | 172 | 44 | named, not linked |
| Contiki-NG ctimer (C) | 1804 | 441 | 32 | – |
| embassy-time-queue-utils, generic queue (Rust) | 953 | 8 | 16 | – |
| rtic-time timer queue (Rust) | 4497 | 8 | 32 | – |
| reference sorted list, interrupts off (ours; not a library) | 484 | 4 | 12 | – |
| reference sorted list, no lock (ours; the baseline in every image) | 456 | 4 | 12 | – |

</details>

<details id="nucleo-g474re-bytes" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: flash and RAM</summary>

NUCLEO-G474RE, built for `cortex-m4` at `-O2`; RAM per alarm from 128 alarm objects; [`records/timers/sizes/stm32g474.json`](../../records/timers/sizes/stm32g474.json).

| Configuration | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---:|---:|---:|---:|
| MultiTimer (C) | 368 | 8 | 24 | – |
| lwIP timeouts, NO_SYS (C) | 516 | 25 | 16 | – |
| RIOT ztimer (C) | 844 | 24 | 16 | 12 code |
| Zephyr k_timer, timeout queue DLIST (C) | 1924 | 32 | 56 + 4 (our adapter) | named, not linked |
| Zephyr k_timer, timeout queue MINHEAP (C) | 2068 | 40 | 52 + 4 (our adapter) | named, not linked |
| NuttX watchdog timers (C) | 656 | 17 | 24 | – |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | 1056 | 172 | 44 | named, not linked |
| Contiki-NG ctimer (C) | 1800 | 441 | 32 | – |
| embassy-time-queue-utils, generic queue (Rust) | 953 | 8 | 16 | – |
| rtic-time timer queue (Rust) | 4475 | 8 | 32 | – |
| reference sorted list, interrupts off (ours; not a library) | 484 | 4 | 12 | – |
| reference sorted list, no lock (ours; the baseline in every image) | 456 | 4 | 12 | – |

</details>

<details id="nucleo-h723zg-bytes" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>: flash and RAM</summary>

NUCLEO-H723ZG, built for `cortex-m7` at `-O2`; RAM per alarm from 128 alarm objects; [`records/timers/sizes/stm32h723.json`](../../records/timers/sizes/stm32h723.json).

| Configuration | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---:|---:|---:|---:|
| MultiTimer (C) | 376 | 8 | 24 | – |
| lwIP timeouts, NO_SYS (C) | 512 | 25 | 16 | – |
| RIOT ztimer (C) | 812 | 24 | 16 | 12 code |
| Zephyr k_timer, timeout queue DLIST (C) | 1824 | 32 | 56 + 4 (our adapter) | named, not linked |
| Zephyr k_timer, timeout queue MINHEAP (C) | 2092 | 40 | 52 + 4 (our adapter) | named, not linked |
| NuttX watchdog timers (C) | 664 | 17 | 24 | – |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | 1060 | 172 | 44 | named, not linked |
| Contiki-NG ctimer (C) | 1784 | 441 | 32 | – |
| embassy-time-queue-utils, generic queue (Rust) | 987 | 8 | 16 | – |
| rtic-time timer queue (Rust) | 4511 | 8 | 32 | – |
| reference sorted list, interrupts off (ours; not a library) | 488 | 4 | 12 | – |
| reference sorted list, no lock (ours; the baseline in every image) | 464 | 4 | 12 | – |

</details>

<details id="nucleo-g0b1re-bytes" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>: flash and RAM</summary>

NUCLEO-G0B1RE, built for `cortex-m0plus` at `-O2`; RAM per alarm from 128 alarm objects; [`records/timers/sizes/stm32g0b1.json`](../../records/timers/sizes/stm32g0b1.json).

| Configuration | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---:|---:|---:|---:|
| MultiTimer (C) | 392 | 8 | 24 | – |
| lwIP timeouts, NO_SYS (C) | 568 | 25 | 16 | – |
| RIOT ztimer (C) | 804 | 24 | 16 | 12 code |
| Zephyr k_timer, timeout queue DLIST (C) | 2140 | 32 | 56 + 4 (our adapter) | named, not linked |
| Zephyr k_timer, timeout queue MINHEAP (C) | 2304 | 40 | 52 + 4 (our adapter) | named, not linked |
| NuttX watchdog timers (C) | 720 | 17 | 24 | – |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | 1188 | 172 | 44 | named, not linked |
| Contiki-NG ctimer (C) | 1876 | 441 | 32 | – |
| embassy-time-queue-utils, generic queue (Rust) | 1319 | 8 | 16 | – |
| rtic-time timer queue (Rust) | 4545 | 8 | 32 | – |
| reference sorted list, interrupts off (ours; not a library) | 504 | 4 | 12 | – |
| reference sorted list, no lock (ours; the baseline in every image) | 472 | 4 | 12 | – |

</details>

<details id="sam-d20-xplained-pro-bytes" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>: flash and RAM</summary>

SAM D20 Xplained Pro, built for `cortex-m0plus` at `-O2`; RAM per alarm from 128 alarm objects; [`records/timers/sizes/samd20.json`](../../records/timers/sizes/samd20.json).

| Configuration | Flash (bytes) | RAM, static (bytes) | RAM per alarm (bytes) | Kernel stubs, counted apart (bytes) |
|---|---:|---:|---:|---:|
| MultiTimer (C) | 392 | 8 | 24 | – |
| lwIP timeouts, NO_SYS (C) | 568 | 25 | 16 | – |
| RIOT ztimer (C) | 804 | 24 | 16 | 12 code |
| Zephyr k_timer, timeout queue DLIST (C) | 2140 | 32 | 56 + 4 (our adapter) | named, not linked |
| Zephyr k_timer, timeout queue MINHEAP (C) | 2304 | 40 | 52 + 4 (our adapter) | named, not linked |
| NuttX watchdog timers (C) | 720 | 17 | 24 | – |
| ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C) | 1188 | 172 | 44 | named, not linked |
| Contiki-NG ctimer (C) | 1876 | 441 | 32 | – |
| embassy-time-queue-utils, generic queue (Rust) | 1319 | 8 | 16 | – |
| rtic-time timer queue (Rust) | 4545 | 8 | 32 | – |
| reference sorted list, interrupts off (ours; not a library) | 504 | 4 | 12 | – |
| reference sorted list, no lock (ours; the baseline in every image) | 472 | 4 | 12 | – |

</details>

<!-- /table:timers-sizes -->

**Cycles, in one context.** The cycles of one call where nothing interrupts it, on each board: start, stop, the
expiry and the poll, each at 1, 10 and 100 pending alarms, the cache on and off. A configuration has only its own
operations: a poll only where its expiry runs in the main loop, a tick with nothing due only for a periodic tick.
A timed call includes the library's calls into the test's time source, which stands where a board's timer driver
would be ([method](method-timers.md#one-context)).

<!-- table:timers-cycles -->

<details id="nrf5340-dk-cycles" markdown="1">
<summary><strong>nRF5340 DK</strong>: cycles in one context</summary>

nRF5340 DK, application core (Cortex-M33) at 64 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | 145 | 208 | 838 | 313–333 | 380–504 | 1010–2214 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | 172–173 | 172–173 | 172–173 | 387–417 | 387–417 | 387–417 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | 402–406 | 402–406 | 402–406 | 895–927 | 895–927 | 895–927 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/nrf5340/adapter_zephyr.json) | 541–546 | 541–545 | 541–545 | 1284–1316 | 1284–1316 | 1284–1316 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/nrf5340/adapter_zephyr_minheap.json) | 585–587 | 679–681 | 820–822 | 1396–1424 | 1614–1629 | 1929–1962 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | 311 | 311 | 311 | 715–725 | 715–725 | 715–725 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | 193–194 | 193–194 | 193–194 | 491–519 | 491–519 | 491–519 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | 200–201 | 425–426 | 2675–2676 | 498–514 | 1054–1138 | 6454–7528 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | 547–552 | 750–756 | 2774–2780 | 1084–1114 | 1528–1634 | 6011–6870 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | 201–203 | 201–203 | 201–203 | 472–487 | 472–487 | 472–487 |
| reference sorted list, no lock (ours; timed in the same images) | 212 | 212 | 212 | 518 | 518 | 518 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | 145 | 268 | 1438 | 313–333 | 530–664 | 2510–3814 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | 172–173 | 222–223 | 672–673 | 387–417 | 487–537 | 1387–1617 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | 402–406 | 452–456 | 902–906 | 895–927 | 1005–1067 | 1995–2327 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/nrf5340/adapter_zephyr.json) | 541–546 | 421–425 | 1186–1190 | 1284–1316 | 954–1011 | 2439–2926 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/nrf5340/adapter_zephyr_minheap.json) | 585–587 | 345–346 | 345–346 | 1396–1424 | 796–820 | 796–820 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | 311 | 226 | 676 | 715–725 | 493–529 | 1483–1879 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | 193–194 | 193–194 | 193–194 | 491–519 | 468–501 | 468–501 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | 200–201 | 425–426 | 2675–2676 | 498–514 | 1054–1138 | 6454–7528 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | 547–552 | 750–756 | 2774–2780 | 1084–1114 | 1528–1634 | 6011–6870 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | 201–203 | 198–200 | 493–495 | 472–487 | 430–449 | 915–975 |
| reference sorted list, no lock (ours; timed in the same images) | 212 | 165 | 750 | 518 | 336 | 1281 |

**start: the new alarm due last** (`start_last`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | 151 | 322 | 2032 | 333–361 | 677–820 | 4007–5410 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | 179–180 | 269–270 | 1169–1170 | 407–438 | 587–654 | 2387–2814 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | 400–405 | 490–495 | 1390–1395 | 894–927 | 1092–1179 | 3072–3699 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/nrf5340/adapter_zephyr.json) | 337–340 | 490–493 | 2020–2023 | 764–794 | 1073–1172 | 4043–5021 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/nrf5340/adapter_zephyr_minheap.json) | 345–346 | 345–346 | 345–346 | 796–820 | 796–820 | 796–820 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | 183 | 273 | 1173 | 399–412 | 602–676 | 2582–3376 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | 193–194 | 193–194 | 193–194 | 491–519 | 468–501 | 468–501 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | 200–201 | 425–426 | 2675–2676 | 498–514 | 1054–1138 | 6454–7528 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | 547–552 | 750–756 | 2774–2780 | 1084–1114 | 1528–1634 | 6011–6870 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | 172–174 | 226–228 | 809–811 | 396–418 | 490–506 | 1416–1541 |
| reference sorted list, no lock (ours; timed in the same images) | 108 | 225 | 1395 | 251 | 440 | 2330 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | 26 | 26 | 26 | 82–96 | 82–96 | 82–96 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | 117 | 117 | 117 | 278–311 | 278–311 | 278–311 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | 272–277 | 395–398 | 395–398 | 656–673 | 875–894 | 875–894 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/nrf5340/adapter_zephyr.json) | 433–444 | 455–468 | 455–468 | 1077–1128 | 1119–1167 | 1119–1167 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/nrf5340/adapter_zephyr_minheap.json) | 492–494 | 793–797 | 1054–1058 | 1181–1222 | 1849–1900 | 2419–2482 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | 153 | 233–234 | 233–234 | 396–435 | 561–598 | 561–598 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | 112–113 | 112–113 | 112–113 | 276–282 | 276–282 | 276–282 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | 81–83 | 278–282 | 1988–1992 | 225–234 | 567–744 | 3177–5334 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | 114–117 | 114–117 | 114–117 | 235–245 | 235–245 | 235–245 |
| reference sorted list, no lock (ours; timed in the same images) | 70 | 173 | 173 | 151 | 403 | 403 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | 26 | 60 | 375 | 82–96 | 116–191 | 431–1046 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | 117 | 175 | 715 | 278–311 | 394–417 | 1429–1767 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | 272–277 | 430–434 | 745–749 | 656–673 | 975–999 | 1830–1944 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/nrf5340/adapter_zephyr.json) | 433–444 | 228–239 | 228–239 | 1077–1128 | 520–553 | 520–553 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/nrf5340/adapter_zephyr_minheap.json) | 492–494 | 334–336 | 334–336 | 1181–1222 | 737–773 | 737–773 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | 153 | 91–92 | 91–92 | 396–435 | 204–233 | 204–233 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | 112–113 | 113–114 | 113–114 | 276–282 | 254–274 | 254–274 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | 81–83 | 274–279 | 1984–1989 | 225–234 | 620–719 | 3860–5309 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | 114–117 | 141–143 | 347–349 | 235–245 | 288–300 | 684–797 |
| reference sorted list, no lock (ours; timed in the same images) | 70 | 114 | 564 | 151 | 237 | 1182 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | 26 | 88 | 718 | 82–96 | 144–267 | 774–1977 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | 117 | 223 | 1303 | 278–311 | 486–537 | 2556–3237 |
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | 272–277 | 475–481 | 1105–1111 | 656–673 | 1139–1160 | 2857–3050 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/nrf5340/adapter_zephyr.json) | 433–444 | 220–231 | 220–231 | 1077–1128 | 515–547 | 515–547 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/nrf5340/adapter_zephyr_minheap.json) | 492–494 | 278–279 | 278–279 | 1181–1222 | 620–653 | 620–653 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | 153 | 91–92 | 91–92 | 396–435 | 204–233 | 204–233 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | 112–113 | 113–114 | 113–114 | 276–282 | 254–274 | 254–274 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | 81–83 | 281–284 | 1991–1994 | 225–234 | 688–744 | 4558–5334 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | 114–117 | 159–161 | 565–567 | 235–245 | 322–342 | 1092–1308 |
| reference sorted list, no lock (ours; timed in the same images) | 70 | 154 | 1054 | 151 | 321 | 2211 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | 47 | 47 | 47 | 136–170 | 136–170 | 136–170 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | 14 | 14 | 14 | 53–61 | 53–61 | 53–61 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [RIOT ztimer (C)](../../records/timers/nrf5340/adapter_riot_ztimer.json) | 232–235 | 389–391 | 389–391 | 571–584 | 906–924 | 906–924 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/nrf5340/adapter_zephyr.json) | 372–377 | 372–377 | 372–377 | 858–863 | 858–863 | 858–863 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/nrf5340/adapter_zephyr_minheap.json) | 398–407 | 398–408 | 398–408 | 919–927 | 919–927 | 919–927 |
| [NuttX watchdog timers (C)](../../records/timers/nrf5340/adapter_nuttx.json) | 266–269 | 266–269 | 266–269 | 597–634 | 597–634 | 597–634 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/nrf5340/adapter_threadx.json) | 284–286 | 284–286 | 284–286 | 752–764 | 752–764 | 752–764 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | 14–15 | 14–15 | 14–15 | 53–61 | 53–61 | 53–61 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/nrf5340/adapter_embassy.json) | 319–322 | 554–557 | 1904–1907 | 626–654 | 1157–1283 | 4037–5153 |
| [rtic-time timer queue (Rust)](../../records/timers/nrf5340/adapter_rtic.json) | 211–221 | 211–221 | 211–221 | 500–508 | 500–508 | 500–508 |
| reference sorted list, no lock (ours; timed in the same images) | 127 | 237 | 237 | 294 | 554 | 554 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | 66 | 66 | 66 | 158–193 | 158–193 | 158–193 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | 86 | 86 | 86 | 190–210 | 190–210 | 190–210 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | 88 | 88 | 88 | 159–165 | 159–165 | 159–165 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/nrf5340/adapter_multitimer.json) | 117 | 122 | 122 | 302–331 | 312–348 | 312–348 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/nrf5340/adapter_lwip.json) | 198–199 | 206–207 | 206–207 | 482–511 | 508–534 | 508–534 |
| [Contiki-NG ctimer (C)](../../records/timers/nrf5340/adapter_contiki.json) | 466–470 | 1014–1018 | 6234–6238 | 1082–1093 | 2618–2746 | 17288–18676 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="raspberry-pi-pico-2-h-cycles" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: cycles in one context</summary>

Raspberry Pi Pico 2 H (RP2350A, core 0, Cortex-M33) at 150 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | 99–101 | 162–163 | 792–793 | 3262–3263 | 4864–4865 | 20884–20885 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | 122–123 | 122 | 122 | 4656–4658 | 4656–4658 | 4656–4658 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | 280–286 | 274–275 | 274–275 | 9926–10069 | 9926–10069 | 9926–10069 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/rp2350/adapter_zephyr.json) | 389–390 | 387 | 387 | 13904–13933 | 13904–13933 | 13904–13933 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/rp2350/adapter_zephyr_minheap.json) | 433–434 | 507 | 624 | 15307–15379 | 17487–17559 | 20757–20829 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | 222–223 | 220–221 | 220–221 | 7917–8055 | 7917–8055 | 7917–8055 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | 150–151 | 150–151 | 150–151 | 5613–5752 | 5613–5752 | 5613–5752 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | 150 | 373–374 | 2623–2624 | 5560–5701 | 11338–11479 | 69118–69259 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | 355–358 | 553–554 | 2577 | 10950–11018 | 15554–15622 | 61696–61764 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | 157–159 | 155 | 155 | 5387 | 5387 | 5387 |
| reference sorted list, no lock (ours; timed in the same images) | 155 | 153 | 153 | 5550 | 5550 | 5550 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | 99–100 | 222–223 | 1392–1393 | 3262–3263 | 6159–6160 | 33834–33835 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | 122 | 172 | 622 | 4656–4658 | 5681–5683 | 14906–14908 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | 274–275 | 324–325 | 774–775 | 9926–10069 | 11086–11229 | 21526–21669 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/rp2350/adapter_zephyr.json) | 387 | 320 | 1085 | 13904–13933 | 9791–9793 | 25091–25093 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/rp2350/adapter_zephyr_minheap.json) | 429 | 249 | 249 | 15307–15379 | 8438–8441 | 8438–8441 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | 220–221 | 172–173 | 622–623 | 7917–8055 | 5156–5294 | 16811–16949 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | 150–151 | 150–151 | 150–151 | 5613–5752 | 5392–5531 | 5392–5531 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | 148–149 | 373–374 | 2623–2624 | 5560–5701 | 11338–11479 | 69118–69259 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | 350 | 553 | 2577 | 10950–11018 | 15554–15622 | 61696–61764 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | 155 | 163 | 458 | 5387 | 4752 | 9264 |
| reference sorted list, no lock (ours; timed in the same images) | 153 | 133 | 718 | 5550 | 3342 | 13782 |

**start: the new alarm due last** (`start_last`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | 105–106 | 276–277 | 1986–1987 | 3564–3565 | 7497–7498 | 46827–46828 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | 129 | 219 | 1119 | 4861–4863 | 6706–6708 | 25156–25158 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | 274–275 | 364–365 | 1264–1265 | 9860–10068 | 11948–12156 | 32828–33036 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/rp2350/adapter_zephyr.json) | 236 | 389 | 1919 | 8021–8023 | 11081–11083 | 41681–41683 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/rp2350/adapter_zephyr_minheap.json) | 249 | 249 | 249 | 8438–8441 | 8438–8441 | 8438–8441 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | 129–130 | 219–220 | 1119–1120 | 4163–4301 | 6494–6632 | 29804–29942 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | 150–151 | 150–151 | 150–151 | 5613–5752 | 5392–5531 | 5392–5531 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | 148–149 | 373–374 | 2623–2624 | 5560–5701 | 11338–11479 | 69118–69259 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | 350 | 553 | 2577 | 10950–11018 | 15554–15622 | 61696–61764 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | 136–137 | 191 | 774 | 4498 | 5243 | 14046 |
| reference sorted list, no lock (ours; timed in the same images) | 76 | 193 | 1363 | 2414 | 4502 | 25382 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | 22 | 20 | 20 | 1027–1029 | 1027–1029 | 1027–1029 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | 87 | 84–85 | 84–85 | 3458–3531 | 3458–3531 | 3458–3531 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | 206–214 | 272–273 | 272 | 7445–7446 | 9727–9795 | 9727–9795 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/rp2350/adapter_zephyr.json) | 324–326 | 338–339 | 336 | 12530–12667 | 12854–12991 | 12854–12991 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/rp2350/adapter_zephyr_minheap.json) | 356–357 | 598 | 814 | 13385–13584 | 20039–20237 | 25835–26033 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | 118–119 | 168 | 167 | 4892–4964 | 6562–6634 | 6562–6634 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | 91 | 86 | 86 | 3044–3046 | 3044–3046 | 3044–3046 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | 69–71 | 249–250 | 1958–1959 | 2626–2828 | 7315–7521 | 46645–46851 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | 83–84 | 79 | 79 | 2425–2493 | 2425–2493 | 2425–2493 |
| reference sorted list, no lock (ours; timed in the same images) | 51 | 125 | 124 | 1421 | 4489 | 4489 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | 20 | 54 | 369 | 1027–1029 | 1917–1919 | 9927–9929 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | 84–85 | 142–143 | 682–683 | 3458–3531 | 4370–4443 | 14810–14883 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | 197 | 307–308 | 622 | 7445–7446 | 10752–10820 | 19977–20045 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/rp2350/adapter_zephyr.json) | 313 | 166 | 166 | 12530–12667 | 5855–5993 | 5855–5993 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/rp2350/adapter_zephyr_minheap.json) | 349 | 234–235 | 233 | 13385–13584 | 7660–7861 | 7660–7861 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | 113 | 62 | 62 | 4892–4964 | 2303–2373 | 2303–2373 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | 86 | 87 | 87 | 3044–3046 | 2904–2906 | 2904–2906 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | 63–64 | 245–246 | 1955–1956 | 2626–2828 | 7202–7408 | 47747–47953 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | 79 | 106 | 310 | 2425–2493 | 2900–2968 | 7563–7631 |
| reference sorted list, no lock (ours; timed in the same images) | 48 | 92 | 542 | 1421 | 2133 | 10143 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | 20 | 82 | 712 | 1027–1029 | 2629–2631 | 18649–18651 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | 84–85 | 190–191 | 1270–1271 | 3458–3531 | 5298–5371 | 26178–26251 |
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | 197 | 352 | 982 | 7445–7446 | 12424–12492 | 30874–30942 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/rp2350/adapter_zephyr.json) | 313 | 158 | 158 | 12530–12667 | 5844–5982 | 5844–5982 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/rp2350/adapter_zephyr_minheap.json) | 349 | 188 | 188 | 13385–13584 | 6559–6692 | 6559–6692 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | 113 | 62 | 62 | 4892–4964 | 2303–2373 | 2303–2373 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | 86 | 87 | 87 | 3044–3046 | 2904–2906 | 2904–2906 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | 63–64 | 250–251 | 1960–1961 | 2626–2828 | 7558–7764 | 49318–49524 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | 79 | 122 | 528 | 2425–2493 | 3294–3362 | 12221–12289 |
| reference sorted list, no lock (ours; timed in the same images) | 48 | 132 | 1032 | 1421 | 2845 | 18865 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | 37–39 | 37–39 | 37–39 | 1715–1997 | 1715–1997 | 1715–1997 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | 13 | 13 | 13 | 715 | 715 | 715 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [RIOT ztimer (C)](../../records/timers/rp2350/adapter_riot_ztimer.json) | 165 | 276 | 276 | 6689–6831 | 10277–10348 | 10277–10348 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/rp2350/adapter_zephyr.json) | 258–259 | 258–259 | 258–259 | 9594–9879 | 9594–9879 | 9594–9879 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/rp2350/adapter_zephyr_minheap.json) | 281–282 | 280–282 | 280–282 | 10251–10455 | 10251–10455 | 10251–10455 |
| [NuttX watchdog timers (C)](../../records/timers/rp2350/adapter_nuttx.json) | 178–179 | 178–179 | 178–179 | 6798–6937 | 6798–6937 | 6798–6937 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/rp2350/adapter_threadx.json) | 214–218 | 214–218 | 214–218 | 8600–8957 | 8600–8957 | 8600–8957 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | 13 | 13 | 13 | 715 | 715 | 715 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/rp2350/adapter_embassy.json) | 197 | 404 | 1754 | 6596–6597 | 12605–12606 | 45635–45636 |
| [rtic-time timer queue (Rust)](../../records/timers/rp2350/adapter_rtic.json) | 150 | 150 | 150 | 5758 | 5758 | 5758 |
| reference sorted list, no lock (ours; timed in the same images) | 88 | 171 | 171 | 3362 | 6333 | 6333 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | 50 | 50 | 50 | 2035–2039 | 2035–2039 | 2035–2039 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | 54–55 | 54–55 | 54–55 | 2009–2010 | 2009–2010 | 2009–2010 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | 47 | 47 | 47 | 1220 | 1220 | 1220 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/rp2350/adapter_multitimer.json) | 91 | 96 | 96 | 3751–3755 | 3832–3836 | 3832–3836 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/rp2350/adapter_lwip.json) | 137–138 | 145–146 | 145–146 | 5591–5663 | 5839–5911 | 5839–5911 |
| [Contiki-NG ctimer (C)](../../records/timers/rp2350/adapter_contiki.json) | 325 | 865 | 6085 | 10996–11271 | 30807–31082 | 220257–220532 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="nucleo-g474re-cycles" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: cycles in one context</summary>

NUCLEO-G474RE (STM32G474RET6, Cortex-M4F) at 170 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | 154–166 | 212–220 | 842–850 | 227–234 | 351–371 | 1521–1811 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | 186–188 | 185–186 | 185–186 | 314–315 | 314–315 | 314–315 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | 497–524 | 489–518 | 489–518 | 693–699 | 693–699 | 693–699 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g474/adapter_zephyr.json) | 683–697 | 605–709 | 605–709 | 988 | 988 | 988 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g474/adapter_zephyr_minheap.json) | 747–783 | 838–889 | 991–1042 | 1081–1096 | 1273–1308 | 1561–1626 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | 358–371 | 348–365 | 348–365 | 554–561 | 554–561 | 554–561 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | 201–205 | 201–205 | 201–205 | 402–412 | 402–412 | 402–412 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | 274–297 | 523–553 | 3043–3073 | 360–371 | 866–918 | 5816–6498 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | 661–670 | 899–905 | 3165–3175 | 846–873 | 1303–1338 | 5892–5967 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | 304–312 | 304–312 | 304–312 | 392–402 | 392–402 | 392–402 |
| reference sorted list, no lock (ours; timed in the same images) | 233 | 225 | 225 | 372 | 372 | 372 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | 154–166 | 272–280 | 1442–1450 | 227–234 | 466–481 | 2671–2911 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | 186–188 | 235–236 | 685–686 | 314–315 | 400–424 | 1165–1414 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | 497–524 | 550–579 | 1090–1119 | 693–699 | 809–818 | 1799–1943 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g474/adapter_zephyr.json) | 683–697 | 414–522 | 1269–1377 | 988 | 753–781 | 2148–2311 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g474/adapter_zephyr_minheap.json) | 747–783 | 392–437 | 392–437 | 1081–1096 | 627 | 627 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | 358–371 | 250–259 | 790–799 | 554–561 | 421–435 | 1501–1560 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | 201–205 | 199–203 | 199–203 | 402–412 | 387–396 | 387–396 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | 274–297 | 523–553 | 3043–3073 | 360–371 | 866–918 | 5816–6498 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | 661–670 | 899–905 | 3165–3175 | 846–873 | 1303–1338 | 5892–5967 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | 304–312 | 281–282 | 629–636 | 392–402 | 379–386 | 855–885 |
| reference sorted list, no lock (ours; timed in the same images) | 233 | 161 | 746 | 372 | 265 | 1255 |

**start: the new alarm due last** (`start_last`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | 163–174 | 327–335 | 2037–2045 | 248–255 | 579–590 | 3819–4010 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | 193–196 | 282–283 | 1182–1183 | 331–336 | 484–534 | 2014–2514 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | 492–523 | 592–625 | 1672–1705 | 699 | 897–924 | 2877–3174 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g474/adapter_zephyr.json) | 390–411 | 485–582 | 2195–2292 | 595–603 | 874–909 | 3664–3969 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g474/adapter_zephyr_minheap.json) | 411–439 | 392–437 | 392–437 | 627 | 627 | 627 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | 208–214 | 306–315 | 1386–1395 | 322–333 | 538–558 | 2698–2808 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | 201–205 | 199–203 | 199–203 | 402–412 | 387–396 | 387–396 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | 274–297 | 523–553 | 3043–3073 | 360–371 | 866–918 | 5816–6498 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | 661–670 | 899–905 | 3165–3175 | 846–873 | 1303–1338 | 5892–5967 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | 252–256 | 310–317 | 1006–1013 | 347–350 | 433 | 1353–1421 |
| reference sorted list, no lock (ours; timed in the same images) | 112 | 221 | 1391 | 177 | 375 | 2355 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | 47–51 | 48–51 | 48–51 | 60–65 | 60–65 | 60–65 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | 162–175 | 162–175 | 162–175 | 216–239 | 216–239 | 216–239 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | 397–416 | 494–510 | 494–510 | 519–532 | 672–689 | 672–689 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g474/adapter_zephyr.json) | 626–646 | 665–672 | 665–672 | 824–830 | 867–873 | 867–873 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g474/adapter_zephyr_minheap.json) | 660–687 | 1043–1085 | 1334–1376 | 889–912 | 1529–1547 | 2093–2099 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | 237–251 | 361–386 | 361–386 | 298–313 | 427–436 | 427–436 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | 148–165 | 148–162 | 148–162 | 204–215 | 204–215 | 204–215 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | 156 | 384–414 | 2274–2304 | 173–190 | 591–595 | 4191–4375 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | 155–159 | 155–159 | 155–159 | 188–190 | 188–190 | 188–190 |
| reference sorted list, no lock (ours; timed in the same images) | 91 | 229 | 229 | 110 | 308 | 308 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | 47–51 | 81–91 | 396–406 | 60–65 | 130–140 | 715–860 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | 162–175 | 234–239 | 909–914 | 216–239 | 320–339 | 1355–1419 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | 397–416 | 541–562 | 946–967 | 519–532 | 757–799 | 1522–1789 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g474/adapter_zephyr.json) | 626–646 | 291–308 | 291–308 | 824–830 | 409–412 | 409–412 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g474/adapter_zephyr_minheap.json) | 660–687 | 428–456 | 428–456 | 889–912 | 574–596 | 574–596 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | 237–251 | 144–146 | 144–146 | 298–313 | 161–163 | 161–163 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | 148–165 | 155 | 155 | 204–215 | 199–206 | 199–206 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | 156 | 382–407 | 2317–2342 | 173–190 | 585–594 | 4275–4554 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | 155–159 | 194–198 | 494–502 | 188–190 | 246–249 | 741–777 |
| reference sorted list, no lock (ours; timed in the same images) | 91 | 129 | 579 | 110 | 177 | 897 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | 47–51 | 109–119 | 739–749 | 60–65 | 182–204 | 1352–1644 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | 162–175 | 294–299 | 1644–1649 | 216–239 | 412–435 | 2482–2595 |
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | 397–416 | 615–631 | 1425–1441 | 519–532 | 897–947 | 2427–2927 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g474/adapter_zephyr.json) | 626–646 | 285–307 | 285–307 | 824–830 | 396–404 | 396–404 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g474/adapter_zephyr_minheap.json) | 660–687 | 336–371 | 336–371 | 889–912 | 462–482 | 462–482 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | 237–251 | 144–146 | 144–146 | 298–313 | 161–163 | 161–163 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | 148–165 | 155 | 155 | 204–215 | 199–206 | 199–206 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | 156 | 388–418 | 2368–2398 | 173–190 | 614–632 | 4394–4772 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | 155–159 | 219–229 | 805–813 | 188–190 | 292 | 1263–1331 |
| reference sorted list, no lock (ours; timed in the same images) | 91 | 169 | 1069 | 110 | 241 | 1681 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | 97–99 | 97–99 | 97–99 | 98–111 | 98–111 | 98–111 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | 33–43 | 33–43 | 33–43 | 34–43 | 34–43 | 34–43 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [RIOT ztimer (C)](../../records/timers/stm32g474/adapter_riot_ztimer.json) | 389–395 | 552–574 | 552–574 | 430–437 | 688–700 | 688–700 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g474/adapter_zephyr.json) | 504–511 | 504–511 | 504–511 | 627–636 | 627–636 | 627–636 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g474/adapter_zephyr_minheap.json) | 563–571 | 569–571 | 569–571 | 706–721 | 706–721 | 706–721 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g474/adapter_nuttx.json) | 352–396 | 362–388 | 362–388 | 444–451 | 444–451 | 444–451 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g474/adapter_threadx.json) | 386–400 | 386–400 | 386–400 | 557–559 | 557–559 | 557–559 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | 23–26 | 23–26 | 23–26 | 34–43 | 34–43 | 34–43 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g474/adapter_embassy.json) | 406–417 | 696–710 | 2226–2240 | 468–469 | 971–979 | 4121–4219 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g474/adapter_rtic.json) | 229–236 | 229–236 | 229–236 | 385–397 | 385–397 | 385–397 |
| reference sorted list, no lock (ours; timed in the same images) | 184 | 328 | 328 | 216 | 404 | 404 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | 68 | 68 | 68 | 135–139 | 135–139 | 135–139 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | 75 | 75 | 75 | 143–144 | 143–144 | 143–144 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | 63–71 | 63–71 | 63–71 | 89–91 | 89–91 | 89–91 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g474/adapter_multitimer.json) | 169–174 | 174–179 | 174–179 | 245–249 | 253–255 | 253–255 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g474/adapter_lwip.json) | 241–267 | 246–266 | 246–266 | 364–372 | 386–391 | 386–391 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g474/adapter_contiki.json) | 592–635 | 1233–1280 | 7443–7490 | 812–824 | 2188–2258 | 15328–16208 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="nucleo-h723zg-cycles" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>: cycles in one context</summary>

NUCLEO-H723ZG (STM32H723ZGT6, Cortex-M7) at 520 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | 93–94 | 103 | 373 | 371–440 | 320–610 | 590–3310 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | 125–126 | 121–128 | 121–128 | 512–588 | 498–576 | 498–576 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | 276–278 | 243–253 | 243–253 | 1174–1266 | 1084–1182 | 1084–1182 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32h723/adapter_zephyr.json) | 356–360 | 353–354 | 353–354 | 1548–1644 | 1540–1638 | 1540–1638 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32h723/adapter_zephyr_minheap.json) | 405–409 | 457–468 | 535–546 | 1668–1744 | 1814–1990 | 2078–2338 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | 177–178 | 172–173 | 172–173 | 750–812 | 726–778 | 726–778 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | 152–153 | 157 | 157 | 618–704 | 652–724 | 652–724 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | 128–130 | 226–237 | 1261–1272 | 546–602 | 628–1122 | 1662–7062 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | 314–317 | 402–426 | 1525–1527 | 1236–1330 | 1592–1686 | 5538–6104 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | 184–185 | 179–180 | 179–180 | 694–752 | 663–738 | 663–738 |
| reference sorted list, no lock (ours; timed in the same images) | 135 | 128 | 128 | 610 | 566 | 566 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | 93–94 | 128 | 623 | 371–440 | 358–636 | 854–3560 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | 125–126 | 146–161 | 371–611 | 512–588 | 552–706 | 778–2098 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | 276–278 | 262–272 | 487–497 | 1174–1266 | 1110–1334 | 1334–2774 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32h723/adapter_zephyr.json) | 356–360 | 258–264 | 663–669 | 1548–1644 | 1068–1170 | 2440–2790 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32h723/adapter_zephyr_minheap.json) | 405–409 | 221–226 | 221–226 | 1668–1744 | 934–996 | 934–996 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | 177–178 | 132 | 402 | 750–812 | 404–552 | 674–1970 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | 152–153 | 153–154 | 153–154 | 618–704 | 612–690 | 612–690 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | 128–130 | 226–237 | 1261–1272 | 546–602 | 628–1122 | 1662–7062 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | 314–317 | 403–427 | 1525–1528 | 1236–1330 | 1592–1686 | 5538–6104 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | 184–185 | 180–181 | 360–361 | 694–752 | 556–630 | 1008–1190 |
| reference sorted list, no lock (ours; timed in the same images) | 134 | 99 | 459 | 610 | 252 | 612 |

**start: the new alarm due last** (`start_last`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | 99 | 150 | 870 | 397–450 | 380–658 | 1100–3808 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | 130–132 | 168–213 | 618–1113 | 538–598 | 574–832 | 1024–3696 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | 267–268 | 278–293 | 728–743 | 1166–1262 | 1122–1426 | 1572–4306 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32h723/adapter_zephyr.json) | 214–233 | 291–297 | 1101–1107 | 890–1000 | 1166–1258 | 3904–4498 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32h723/adapter_zephyr_minheap.json) | 244–249 | 221–226 | 221–226 | 984–1050 | 934–996 | 934–996 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | 126–127 | 159 | 699 | 426–482 | 432–686 | 972–3566 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | 152–153 | 153–154 | 153–154 | 618–704 | 612–690 | 612–690 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | 128–130 | 226–237 | 1261–1272 | 546–602 | 628–1122 | 1662–7062 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | 314–317 | 402–426 | 1525–1527 | 1236–1330 | 1592–1686 | 5538–6104 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | 164–165 | 195–196 | 555–556 | 586–594 | 624–686 | 1420–1804 |
| reference sorted list, no lock (ours; timed in the same images) | 81 | 135 | 855 | 286 | 288 | 1008 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | 32 | 32 | 32 | 104–146 | 104–146 | 104–146 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | 116–118 | 118–120 | 118–120 | 424–518 | 451–518 | 451–518 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | 241–245 | 251–261 | 251–261 | 956–1092 | 1096–1184 | 1096–1184 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32h723/adapter_zephyr.json) | 341–345 | 335–346 | 335–346 | 1436–1574 | 1425–1542 | 1425–1542 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32h723/adapter_zephyr_minheap.json) | 374–377 | 585–590 | 738–746 | 1596–1664 | 2162–2324 | 2654–2926 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | 145–146 | 179–182 | 179–182 | 648–724 | 787–883 | 787–883 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | 111 | 111 | 111 | 388–448 | 388–448 | 388–448 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | 86–90 | 214–217 | 1114–1117 | 304–352 | 602–934 | 1502–6334 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | 102–103 | 102–103 | 102–103 | 326–368 | 326–368 | 326–368 |
| reference sorted list, no lock (ours; timed in the same images) | 61 | 130 | 130 | 184 | 524 | 524 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | 32 | 58 | 193 | 104–146 | 156–276 | 292–1626 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | 116–118 | 158 | 473 | 424–518 | 509–632 | 823–2035 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | 241–245 | 291–292 | 471–472 | 956–1092 | 1110–1306 | 1290–2746 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32h723/adapter_zephyr.json) | 341–345 | 196–202 | 196–202 | 1436–1574 | 776–839 | 776–839 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32h723/adapter_zephyr_minheap.json) | 374–377 | 276–279 | 276–279 | 1596–1664 | 986–1100 | 984–1100 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | 145–146 | 80–81 | 80–81 | 648–724 | 292–350 | 292–350 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | 111 | 97 | 97 | 388–448 | 350–380 | 350–380 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | 86–90 | 209–211 | 1092–1094 | 304–352 | 598–878 | 1474–5380 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | 102–103 | 158–159 | 297–298 | 326–368 | 492–544 | 904–1078 |
| reference sorted list, no lock (ours; timed in the same images) | 61 | 89 | 314 | 184 | 330 | 1680 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | 32 | 70 | 340 | 104–146 | 168–396 | 438–3096 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | 116–118 | 186 | 816 | 424–518 | 537–752 | 1167–3603 |
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | 241–245 | 342–344 | 702–704 | 956–1092 | 1268–1558 | 1628–4404 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32h723/adapter_zephyr.json) | 341–345 | 197–203 | 197–203 | 1436–1574 | 776–844 | 776–844 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32h723/adapter_zephyr_minheap.json) | 374–377 | 230–232 | 230–232 | 1596–1664 | 878–960 | 878–960 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | 145–146 | 80–81 | 80–81 | 648–724 | 292–350 | 292–350 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | 111 | 97 | 97 | 388–448 | 350–380 | 350–380 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | 86–90 | 206–208 | 1061–1063 | 304–352 | 564–992 | 1420–6752 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | 102–103 | 174–176 | 440–441 | 326–368 | 534–590 | 1272–1642 |
| reference sorted list, no lock (ours; timed in the same images) | 61 | 109 | 559 | 184 | 450 | 3150 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | 53–54 | 53 | 53 | 206–286 | 206–286 | 206–286 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | 19–20 | 19–20 | 19–20 | 74–88 | 74–88 | 74–88 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [RIOT ztimer (C)](../../records/timers/stm32h723/adapter_riot_ztimer.json) | 185–190 | 246–258 | 246–258 | 814–906 | 1080–1144 | 1080–1144 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32h723/adapter_zephyr.json) | 224–232 | 224–240 | 224–240 | 930–1024 | 948–1032 | 948–1032 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32h723/adapter_zephyr_minheap.json) | 258–259 | 261–274 | 261–274 | 1082–1104 | 1080–1142 | 1080–1142 |
| [NuttX watchdog timers (C)](../../records/timers/stm32h723/adapter_nuttx.json) | 179–180 | 179–182 | 179–182 | 784–840 | 791–839 | 791–839 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32h723/adapter_threadx.json) | 272–274 | 272–274 | 272–274 | 1042–1144 | 1042–1144 | 1042–1144 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | 19 | 19 | 19 | 78–90 | 78–90 | 78–90 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32h723/adapter_embassy.json) | 197–198 | 353 | 1155–1163 | 722–808 | 1322–1384 | 4026–4592 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32h723/adapter_rtic.json) | 152 | 152 | 152 | 622–668 | 604–648 | 604–648 |
| reference sorted list, no lock (ours; timed in the same images) | 91 | 162 | 162 | 364 | 708 | 708 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | 37–39 | 37 | 37 | 191–208 | 188–208 | 188–208 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | 37 | 37–43 | 37–43 | 196–246 | 212–246 | 212–246 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | 44–46 | 37–44 | 37–44 | 160–187 | 130–170 | 130–170 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32h723/adapter_multitimer.json) | 97 | 95 | 95 | 362–420 | 356–426 | 356–426 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32h723/adapter_lwip.json) | 151–160 | 162 | 162 | 622–734 | 626–746 | 626–746 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32h723/adapter_contiki.json) | 311–317 | 615–616 | 3320–3323 | 1149–1274 | 2497–3250 | 14570–21992 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="nucleo-g0b1re-cycles" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>: cycles in one context</summary>

NUCLEO-G0B1RE (STM32G0B1RET6, Cortex-M0+) at 64 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | 178–185 | 250–257 | 970–977 | 215–225 | 333–341 | 1413–1601 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | 250–256 | 250–256 | 250–256 | 285–289 | 285–289 | 285–289 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | 568–582 | 568–582 | 568–582 | 660–666 | 660–666 | 660–666 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g0b1/adapter_zephyr.json) | 773–776 | 773–776 | 773–776 | 903–907 | 903–907 | 903–907 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g0b1/adapter_zephyr_minheap.json) | 877–901 | 1051–1069 | 1312–1321 | 1044–1048 | 1248–1252 | 1548–1564 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | 481–499 | 481–499 | 481–499 | 570–574 | 570–574 | 570–574 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | 291–297 | 293–297 | 293–297 | 332–334 | 332–334 | 332–334 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | 291–298 | 552–559 | 3162–3169 | 337–343 | 742–748 | 4792–4798 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | 693–696 | 1132–1148 | 5543–5693 | 815–823 | 1406–1412 | 7255–7395 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | 301–304 | 301–304 | 301–304 | 351–357 | 351–357 | 351–357 |
| reference sorted list, no lock (ours; timed in the same images) | 320 | 320 | 320 | 374 | 374 | 374 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | 178–185 | 327–332 | 1722–1727 | 215–225 | 446–448 | 2563–2651 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | 250–256 | 300–306 | 750–756 | 285–289 | 365–369 | 1085–1089 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | 568–582 | 628–642 | 1168–1182 | 660–666 | 750–766 | 1560–1666 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g0b1/adapter_zephyr.json) | 773–776 | 601–610 | 2041–2095 | 903–907 | 708–720 | 2463–2565 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g0b1/adapter_zephyr_minheap.json) | 877–901 | 481–493 | 481–493 | 1044–1048 | 584–590 | 584–590 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | 481–499 | 340–368 | 1150–1268 | 570–574 | 440–456 | 1700–1806 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | 291–297 | 299–304 | 299–304 | 332–334 | 343 | 343 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | 291–298 | 552–559 | 3162–3169 | 337–343 | 742–748 | 4792–4798 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | 693–696 | 1134–1151 | 5545–5696 | 815–823 | 1408–1416 | 7257–7399 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | 301–304 | 299–304 | 703–803 | 351–357 | 358 | 944–992 |
| reference sorted list, no lock (ours; timed in the same images) | 320 | 198 | 828 | 374 | 250 | 1150 |

**start: the new alarm due last** (`start_last`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | 187–192 | 394–399 | 2464–2469 | 228–238 | 543–553 | 3693–3703 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | 257–263 | 347–353 | 1247–1253 | 298–302 | 442–446 | 1882–1886 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | 561–576 | 669–684 | 1749–1764 | 656–664 | 818–844 | 2438–2644 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g0b1/adapter_zephyr.json) | 437–446 | 728–743 | 3608–3713 | 519–523 | 870–892 | 4380–4582 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g0b1/adapter_zephyr_minheap.json) | 481–493 | 481–493 | 481–493 | 584–590 | 584–590 | 584–590 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | 254–268 | 416–451 | 2036–2251 | 307–315 | 559–585 | 3079–3285 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | 291–297 | 299–304 | 299–304 | 332–334 | 343 | 343 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | 291–298 | 552–559 | 3162–3169 | 337–343 | 742–748 | 4792–4798 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | 695–699 | 1134–1151 | 5545–5696 | 819–825 | 1408–1416 | 7257–7399 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | 255–260 | 341–359 | 1151–1349 | 298 | 421–425 | 1591–1685 |
| reference sorted list, no lock (ours; timed in the same images) | 136 | 262 | 1522 | 164 | 344 | 2144 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | 46–48 | 46–48 | 46–48 | 55–57 | 55–57 | 55–57 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | 194–198 | 194–198 | 194–198 | 221–229 | 221–229 | 221–229 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | 414–420 | 569–583 | 569–583 | 475–479 | 667–669 | 667–669 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g0b1/adapter_zephyr.json) | 666–674 | 696–710 | 696–710 | 766–780 | 814–828 | 814–828 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g0b1/adapter_zephyr_minheap.json) | 737–743 | 1271–1276 | 1745–1759 | 842–850 | 1512–1518 | 2109–2115 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | 226–233 | 356–359 | 356–359 | 260–268 | 414–424 | 414–424 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | 153–160 | 153–160 | 153–160 | 175–185 | 175–185 | 175–185 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | 137–140 | 380–389 | 2360–2369 | 152–154 | 502–506 | 3562–3566 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | 148–150 | 148–150 | 148–150 | 170–172 | 170–172 | 170–172 |
| reference sorted list, no lock (ours; timed in the same images) | 85 | 269 | 269 | 107 | 320 | 320 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | 46–48 | 86–88 | 446–448 | 55–57 | 115–127 | 655–757 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | 194–198 | 264–269 | 939–944 | 221–229 | 331–335 | 1366–1370 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | 414–420 | 612–627 | 1017–1032 | 475–479 | 742–744 | 1417–1419 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g0b1/adapter_zephyr.json) | 666–674 | 327–335 | 327–335 | 766–780 | 388–392 | 388–392 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g0b1/adapter_zephyr_minheap.json) | 737–743 | 449–456 | 449–456 | 842–850 | 530–532 | 530–532 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | 226–233 | 119–121 | 119–121 | 260–268 | 134–140 | 134–140 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | 153–160 | 154–155 | 154–155 | 175–185 | 178–184 | 178–184 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | 137–140 | 376–384 | 2401–2409 | 152–154 | 494–508 | 3509–3703 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | 148–150 | 180–182 | 496–498 | 170–172 | 221–225 | 673–723 |
| reference sorted list, no lock (ours; timed in the same images) | 85 | 134 | 629 | 107 | 182 | 947 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | 46–48 | 118–120 | 838–840 | 55–57 | 163–183 | 1243–1443 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | 194–198 | 324–329 | 1674–1679 | 221–229 | 423–427 | 2493–2497 |
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | 414–420 | 672–686 | 1482–1496 | 475–479 | 830–836 | 2180–2186 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g0b1/adapter_zephyr.json) | 666–674 | 315–323 | 315–323 | 766–780 | 369–375 | 369–375 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g0b1/adapter_zephyr_minheap.json) | 737–743 | 356–363 | 356–363 | 842–850 | 415 | 415 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | 226–233 | 119–121 | 119–121 | 260–268 | 134–140 | 134–140 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | 153–160 | 154–155 | 154–155 | 175–185 | 178–184 | 178–184 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | 137–140 | 385–393 | 2455–2463 | 152–154 | 492–524 | 3462–3854 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | 148–150 | 208–210 | 838–840 | 170–172 | 261–269 | 1161–1259 |
| reference sorted list, no lock (ours; timed in the same images) | 85 | 178 | 1168 | 107 | 250 | 1780 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | 95–101 | 95–101 | 95–101 | 107–111 | 107–111 | 107–111 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | 28–30 | 28–30 | 28–30 | 30–32 | 30–32 | 30–32 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [RIOT ztimer (C)](../../records/timers/stm32g0b1/adapter_riot_ztimer.json) | 366–377 | 570–580 | 570–580 | 409–421 | 659–661 | 659–661 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/stm32g0b1/adapter_zephyr.json) | 592–602 | 592–602 | 592–602 | 714–716 | 714–716 | 714–716 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/stm32g0b1/adapter_zephyr_minheap.json) | 698–707 | 698–707 | 698–707 | 835–845 | 835–845 | 835–845 |
| [NuttX watchdog timers (C)](../../records/timers/stm32g0b1/adapter_nuttx.json) | 413–426 | 413–426 | 413–426 | 482–484 | 482–484 | 482–484 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/stm32g0b1/adapter_threadx.json) | 481–489 | 481–489 | 481–489 | 564–580 | 564–580 | 564–580 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | 28–30 | 28–30 | 28–30 | 30–32 | 30–32 | 30–32 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/stm32g0b1/adapter_embassy.json) | 391–396 | 907–928 | 4417–4618 | 452–456 | 1106–1116 | 5696–5886 |
| [rtic-time timer queue (Rust)](../../records/timers/stm32g0b1/adapter_rtic.json) | 302–310 | 302–310 | 302–310 | 357–359 | 357–359 | 357–359 |
| reference sorted list, no lock (ours; timed in the same images) | 177 | 360 | 360 | 207 | 424 | 424 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | 120–130 | 120–130 | 120–130 | 134–142 | 134–142 | 134–142 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | 107–110 | 107–110 | 107–110 | 116–118 | 116–118 | 116–118 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | 73–81 | 73–81 | 73–81 | 82–88 | 82–88 | 82–88 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/stm32g0b1/adapter_multitimer.json) | 238–244 | 247–254 | 247–254 | 267–269 | 280–284 | 280–284 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/stm32g0b1/adapter_lwip.json) | 328–333 | 336–341 | 336–341 | 362–368 | 374–380 | 374–380 |
| [Contiki-NG ctimer (C)](../../records/timers/stm32g0b1/adapter_contiki.json) | 659–665 | 1704–1787 | 11604–12407 | 781–785 | 1994–2080 | 13514–14500 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<details id="sam-d20-xplained-pro-cycles" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>: cycles in one context</summary>

SAM D20 Xplained Pro (ATSAMD20J18A, Cortex-M0+) at 48 MHz, code in flash. Cycles per call: the range of the means over the eight placements, first pass, the counter-read overhead subtracted. Two rows differ only where their ranges do not overlap.

**start: the new alarm due first** (`start_first`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | 174–176 | 246–248 | 966–968 | 196 | 304 | 1384 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | 229–234 | 229–234 | 229–234 | 253 | 253 | 253 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | 530–535 | 530–535 | 530–535 | 580 | 580 | 580 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/samd20/adapter_zephyr.json) | 722–726 | 722–726 | 722–726 | 797 | 797 | 797 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/samd20/adapter_zephyr_minheap.json) | 840–845 | 1008–1013 | 1257–1265 | 931 | 1125 | 1416 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | 458–462 | 458–462 | 458–462 | 503 | 503 | 503 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | 258–267 | 258–267 | 258–267 | 293 | 293 | 293 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | 263–273 | 526–534 | 3136–3144 | 296 | 683 | 4553 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | 656–664 | 1078–1088 | 5263–5319 | 738 | 1314 | 7095 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | 280–287 | 280–287 | 280–287 | 311 | 311 | 311 |
| reference sorted list, no lock (ours; timed in the same images) | 305 | 305 | 305 | 337 | 337 | 337 |

**start: the new alarm due in the middle** (`start_middle`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | 174–176 | 322–323 | 1717–1718 | 196 | 409 | 2434 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | 229–234 | 280–285 | 730–735 | 253 | 328 | 1003 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | 530–535 | 590–595 | 1130–1135 | 580 | 670 | 1480 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/samd20/adapter_zephyr.json) | 722–726 | 555–566 | 1770–1871 | 797 | 645 | 2310 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/samd20/adapter_zephyr_minheap.json) | 840–845 | 473–478 | 473–478 | 931 | 532 | 532 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | 458–462 | 336–340 | 1146–1150 | 503 | 403 | 1573 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | 258–267 | 269–274 | 269–274 | 293 | 302 | 302 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | 263–273 | 526–534 | 3136–3144 | 296 | 678 | 4503 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | 656–664 | 1080–1090 | 5265–5321 | 738 | 1316 | 7097 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | 280–287 | 289–293 | 695–698 | 311 | 325 | 912 |
| reference sorted list, no lock (ours; timed in the same images) | 305 | 196 | 826 | 337 | 234 | 1089 |

**start: the new alarm due last** (`start_last`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | 182–183 | 389–390 | 2459–2460 | 207 | 504 | 3474 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | 237–242 | 327–332 | 1227–1232 | 264 | 399 | 1749 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | 526–531 | 634–639 | 1714–1719 | 579 | 741 | 2361 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/samd20/adapter_zephyr.json) | 420–424 | 664–684 | 3094–3294 | 466 | 799 | 4129 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/samd20/adapter_zephyr_minheap.json) | 473–478 | 473–478 | 473–478 | 532 | 532 | 532 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | 251–255 | 413–417 | 2033–2037 | 281 | 515 | 2855 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | 258–267 | 269–274 | 269–274 | 293 | 302 | 302 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | 263–273 | 526–534 | 3136–3144 | 295 | 673 | 4453 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | 659–666 | 1080–1090 | 5265–5321 | 740 | 1316 | 7097 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | 242–245 | 331–334 | 1141–1144 | 266 | 386 | 1556 |
| reference sorted list, no lock (ours; timed in the same images) | 134 | 260 | 1520 | 151 | 322 | 2032 |

**stop: of the alarm due first** (`stop_first`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | 46 | 46 | 46 | 49 | 49 | 49 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | 181–183 | 181–183 | 181–183 | 197 | 197 | 197 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | 378–380 | 533–537 | 533–537 | 413 | 585 | 585 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/samd20/adapter_zephyr.json) | 598–615 | 640–654 | 640–654 | 669 | 715 | 715 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/samd20/adapter_zephyr_minheap.json) | 661–671 | 1203–1208 | 1682–1685 | 733 | 1365 | 1929 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | 204–209 | 331–338 | 331–338 | 222 | 363 | 363 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | 145–151 | 145–151 | 145–151 | 158 | 158 | 158 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | 120–123 | 362–364 | 2342–2344 | 131 | 456 | 3336 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | 141–144 | 141–144 | 141–144 | 154 | 154 | 154 |
| reference sorted list, no lock (ours; timed in the same images) | 87 | 258 | 258 | 97 | 284 | 284 |

**stop: of the alarm in the middle** (`stop_middle`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | 46 | 86 | 446 | 49 | 109 | 649 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | 181–183 | 253–255 | 928–930 | 197 | 302 | 1292 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | 378–380 | 579–583 | 984–988 | 413 | 655 | 1285 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/samd20/adapter_zephyr.json) | 598–615 | 307–317 | 307–317 | 669 | 348 | 348 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/samd20/adapter_zephyr_minheap.json) | 661–671 | 424–428 | 424–428 | 733 | 477 | 477 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | 204–209 | 110–116 | 110–116 | 222 | 121 | 121 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | 145–151 | 149–151 | 149–151 | 158 | 161 | 161 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | 120–123 | 363–364 | 2388–2389 | 131 | 455 | 3380 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | 141–144 | 182–184 | 498–500 | 154 | 205 | 657 |
| reference sorted list, no lock (ours; timed in the same images) | 87 | 134 | 629 | 97 | 167 | 887 |

**stop: of the alarm due last** (`stop_last`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | 46 | 118 | 838 | 49 | 157 | 1237 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | 181–183 | 313–315 | 1663–1665 | 197 | 390 | 2370 |
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | 378–380 | 636–640 | 1446–1450 | 413 | 736 | 1996 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/samd20/adapter_zephyr.json) | 598–615 | 290–301 | 290–301 | 669 | 329 | 329 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/samd20/adapter_zephyr_minheap.json) | 661–671 | 330–334 | 330–334 | 733 | 369 | 369 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | 204–209 | 110–116 | 110–116 | 222 | 121 | 121 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | 145–151 | 149–151 | 149–151 | 158 | 161 | 161 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | 120–123 | 367–369 | 2437–2439 | 131 | 462 | 3432 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | 141–144 | 210–212 | 840–842 | 154 | 245 | 1145 |
| reference sorted list, no lock (ours; timed in the same images) | 87 | 178 | 1168 | 97 | 231 | 1671 |

**expiry: a tick with nothing due (a periodic tick)** (`expire_nothing_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | 85–89 | 85–89 | 85–89 | 93 | 93 | 93 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | 24 | 24 | 24 | 26 | 26 | 26 |

**expiry: one alarm due** (`expire_one_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [RIOT ztimer (C)](../../records/timers/samd20/adapter_riot_ztimer.json) | 327–332 | 527–529 | 527–529 | 352 | 573 | 573 |
| [Zephyr k_timer, timeout queue DLIST (C)](../../records/timers/samd20/adapter_zephyr.json) | 569–577 | 569–577 | 569–577 | 634 | 634 | 634 |
| [Zephyr k_timer, timeout queue MINHEAP (C)](../../records/timers/samd20/adapter_zephyr_minheap.json) | 672–680 | 672–680 | 672–680 | 749 | 749 | 749 |
| [NuttX watchdog timers (C)](../../records/timers/samd20/adapter_nuttx.json) | 381–388 | 381–388 | 381–388 | 419 | 419 | 419 |
| [ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)](../../records/timers/samd20/adapter_threadx.json) | 457–470 | 457–470 | 457–470 | 505 | 505 | 505 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | 24 | 24 | 24 | 26 | 26 | 26 |
| [embassy-time-queue-utils, generic queue (Rust)](../../records/timers/samd20/adapter_embassy.json) | 370–372 | 862–865 | 4192–4195 | 398 | 1026 | 5616 |
| [rtic-time timer queue (Rust)](../../records/timers/samd20/adapter_rtic.json) | 287–288 | 287–288 | 287–288 | 314 | 314 | 314 |
| reference sorted list, no lock (ours; timed in the same images) | 167 | 342 | 342 | 181 | 377 | 377 |

**poll: nothing due (an expiry in the main loop)** (`poll_nothing_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | 108–112 | 108–112 | 108–112 | 120 | 120 | 120 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | 91–94 | 91–94 | 91–94 | 101 | 101 | 101 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | 71 | 71 | 71 | 76 | 76 | 76 |

**poll: one alarm due** (`poll_one_due`)

| Configuration | N = 1, cache on | N = 10, cache on | N = 100, cache on | N = 1, cache off | N = 10, cache off | N = 100, cache off |
|---|---:|---:|---:|---:|---:|---:|
| [MultiTimer (C)](../../records/timers/samd20/adapter_multitimer.json) | 213–215 | 224–226 | 224–226 | 230 | 244 | 244 |
| [lwIP timeouts, NO_SYS (C)](../../records/timers/samd20/adapter_lwip.json) | 293–295 | 300–303 | 300–303 | 317 | 327 | 327 |
| [Contiki-NG ctimer (C)](../../records/timers/samd20/adapter_contiki.json) | 640–643 | 1473–1615 | 9213–10795 | 700 | 1813 | 12433 |

Not timed: our reference with interrupts off, which is ours, not a library: its cost here is the reference's plus a save and restore of the interrupt mask, and the interrupt sweep tests it on the boards.

</details>

<!-- /table:timers-cycles -->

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
