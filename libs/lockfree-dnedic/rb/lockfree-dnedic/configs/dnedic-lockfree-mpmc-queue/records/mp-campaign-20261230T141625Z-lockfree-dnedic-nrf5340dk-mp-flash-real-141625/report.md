# MPSC/SPMC campaign mp-campaign-20261230T141625Z-lockfree-dnedic-nrf5340dk-mp-flash-real-141625

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| DNedic lockfree mpmc::Queue | mpmc | 8 | 5,600,475 | 10,038,370 | 0 | 0 | 2 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,134 | 8,784,354 | 0 | 564,321 | 4 of 8 |
| DNedic lockfree mpmc::Queue | mpsc | 8 | 5,600,765 | 70,003,414 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,513 | 62,246,682 | 161,917 | 174,362 | 8 of 8 |
| DNedic lockfree mpmc::Queue | spmc | 8 | 5,600,003 | 79,390,748 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,008 | 63,414,956 | 780 | 147,871 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | aimed | 4 | 45.5 % | 67 of 69 | 3,521 | 0 |
| slot 3 | mpmc | aimed | 4 | 35.6 % | 54 of 58 | 2,440 | 0 |
| slot 4 | mpsc | aimed | 4 | 38.6 % | 68 of 68 | 7,843 | 1 |
| slot 7 | mpsc | aimed | 4 | 23.1 % | 54 of 58 | 6,926 | 0 |
| slot 4 | spmc | aimed | 4 | 36.8 % | 68 of 80 | 5,676 | 7 |
| slot 6 | spmc | aimed | 4 | 20.6 % | 65 of 70 | 3,946 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T14:16:25Z | mpsc | 1 | random | flash | 1,000,000 | 0xdbbd7c2cu / 0xdf1a8352u / 0xbd50d56bu | valid |
| 1 | 2026-12-30T14:21:46Z | spmc | 1 | random | flash | 1,000,000 | 0x67973b0fu / 0x6bf68dacu / 0x564e211au | valid |
| 2 | 2026-12-30T14:27:41Z | mpmc | 1 | random | flash | 1,000,000 | 0xfe956b4du / 0xc2302775u / 0x40b79ef1u | valid |
| 3 | 2026-12-30T14:28:31Z | mpsc | 2 | random | flash | 1,000,000 | 0x36b05eacu / 0xca3bb770u / 0xf0c52810u | valid |
| 4 | 2026-12-30T14:32:03Z | spmc | 2 | random | flash | 1,000,000 | 0x903523eeu / 0xc96b3f10u / 0xe3d03ea4u | valid |
| 5 | 2026-12-30T14:35:41Z | mpmc | 2 | random | flash | 1,000,000 | 0xa111a94au / 0xbf1647c8u / 0x9482b79au | valid |
| 6 | 2026-12-30T14:36:49Z | mpsc | 3 | aimed | flash | 500,000 | 0x58e6f059u / 0xfd7d3205u / 0x2f26534fu | valid |
| 7 | 2026-12-30T14:38:52Z | spmc | 3 | aimed | flash | 500,000 | 0x7331f96du / 0x1c1c5bbdu / 0x02c5a7e7u | valid |
| 8 | 2026-12-30T14:40:55Z | mpmc | 3 | aimed | flash | 500,000 | 0x22e19b07u / 0x1ece94d0u / 0x11c095a0u | valid |
| 9 | 2026-12-30T14:41:47Z | mpsc | 4 | aimed | flash | 300,000 | 0x11af7ed5u / 0xdbaa9a45u / 0xdf685e95u | valid |
| 10 | 2026-12-30T14:43:01Z | spmc | 4 | aimed | flash | 300,000 | 0x8ce34b4du / 0x92608788u / 0x0ca95ea6u | valid |
| 11 | 2026-12-30T14:44:16Z | mpmc | 4 | aimed | flash | 300,000 | 0x8fdf05e7u / 0x11c4f788u / 0x8371946eu | valid |
| 12 | 2026-12-30T14:45:01Z | mpsc | 1 | random | flash | 1,000,000 | 0xcc3e0a41u / 0x823fee31u / 0xf89a7be9u | valid |
| 13 | 2026-12-30T14:50:21Z | spmc | 1 | random | flash | 1,000,000 | 0x6525ca8bu / 0x3899c835u / 0xe7ccc686u | valid |
| 14 | 2026-12-30T14:56:17Z | mpmc | 1 | random | flash | 1,000,000 | 0xc625ee43u / 0x8c3ea1a4u / 0xfaba1a38u | valid |
| 15 | 2026-12-30T14:57:07Z | mpsc | 2 | random | flash | 1,000,000 | 0xabb0a154u / 0x3bb97b77u / 0x2e766a8au | valid |
| 16 | 2026-12-30T15:00:39Z | spmc | 2 | random | flash | 1,000,000 | 0xd7b38963u / 0x60f2303eu / 0x28fdb151u | valid |
| 17 | 2026-12-30T15:04:17Z | mpmc | 2 | random | flash | 1,000,000 | 0xa42da776u / 0x1a9216a5u / 0x3d651ce0u | valid |
| 18 | 2026-12-30T15:05:25Z | mpsc | 3 | aimed | flash | 500,000 | 0x01654e1eu / 0xdeded217u / 0xc77a66ceu | valid |
| 19 | 2026-12-30T15:07:28Z | spmc | 3 | aimed | flash | 500,000 | 0x19285795u / 0x370f1d9fu / 0x1393fe08u | valid |
| 20 | 2026-12-30T15:09:31Z | mpmc | 3 | aimed | flash | 500,000 | 0x3a65ec90u / 0xdfbd7f71u / 0x6a98c2c1u | valid |
| 21 | 2026-12-30T15:10:23Z | mpsc | 4 | aimed | flash | 300,000 | 0x22f61c3eu / 0xa16bf75bu / 0xb7398d19u | valid |
| 22 | 2026-12-30T15:11:38Z | spmc | 4 | aimed | flash | 300,000 | 0x371c1aadu / 0x16ffb769u / 0x9ee42932u | valid |
| 23 | 2026-12-30T15:12:52Z | mpmc | 4 | aimed | flash | 300,000 | 0x28589e5fu / 0x0e421f29u / 0xd8d418e0u | valid |
