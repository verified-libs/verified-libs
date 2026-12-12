# MPSC/SPMC campaign mp-campaign-20261211T040643Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,068 | 8,276,136 | 0 | 667,197 | 4 of 8 |
| lwrb + PRIMASK lock (C) | mpmc | 8 | 5,600,552 | 9,220,906 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,510 | 41,733,687 | 214,299 | 234,816 | 8 of 8 |
| lwrb + PRIMASK lock (C) | mpsc | 8 | 5,600,508 | 41,146,156 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,001 | 42,270,804 | 1,464 | 217,643 | 8 of 8 |
| lwrb + PRIMASK lock (C) | spmc | 8 | 5,600,000 | 42,972,876 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 35.0 % | 8 of 8 | 4,070 | 0 |
| slot 5 | mpmc | aimed | 4 | 36.8 % | 59 of 62 | 2,370 | 0 |
| slot 10 | mpsc | aimed | 4 | 27.2 % | 59 of 62 | 6,494 | 0 |
| slot 7 | mpsc | aimed | 4 | 25.1 % | 8 of 8 | 10,134 | 0 |
| slot 6 | spmc | aimed | 4 | 23.8 % | 20 of 24 | 1,474 | 6 |
| slot 9 | spmc | aimed | 4 | 27.1 % | 71 of 74 | 5,200 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T04:06:43Z | mpsc | 1 | random | flash | 1,000,000 | 0xa69fabb8u / 0x234e8a26u / 0x8ce28255u | valid |
| 1 | 2026-12-11T04:08:09Z | spmc | 1 | random | flash | 1,000,000 | 0xe0b9eccau / 0xdeff6daau / 0x901fdb82u | valid |
| 2 | 2026-12-11T04:09:38Z | mpmc | 1 | random | flash | 1,000,000 | 0x9ce4bca7u / 0x7126c7f4u / 0x8233663cu | valid |
| 3 | 2026-12-11T04:10:11Z | mpsc | 2 | random | flash | 1,000,000 | 0x8b042ffau / 0x82ad7e1cu / 0x12627745u | valid |
| 4 | 2026-12-11T04:11:24Z | spmc | 2 | random | flash | 1,000,000 | 0xd8e1f138u / 0x9b78f171u / 0x19ba3e2fu | valid |
| 5 | 2026-12-11T04:12:38Z | mpmc | 2 | random | flash | 1,000,000 | 0x8c47080du / 0xd60d742eu / 0xd73db6bcu | valid |
| 6 | 2026-12-11T04:13:17Z | mpsc | 3 | aimed | flash | 500,000 | 0x72c777b2u / 0xc6f15c4fu / 0x339ae1e3u | valid |
| 7 | 2026-12-11T04:14:10Z | spmc | 3 | aimed | flash | 500,000 | 0xf0ede168u / 0xf582f4deu / 0xe61f6f6eu | valid |
| 8 | 2026-12-11T04:15:02Z | mpmc | 3 | aimed | flash | 500,000 | 0xfad1b3e1u / 0xbe5c9c84u / 0x98c52d58u | valid |
| 9 | 2026-12-11T04:15:35Z | mpsc | 4 | aimed | flash | 300,000 | 0x00057e94u / 0x41557b3eu / 0x2f9fd52bu | valid |
| 10 | 2026-12-11T04:16:14Z | spmc | 4 | aimed | flash | 300,000 | 0x8e78c696u / 0xcaa7a5b7u / 0x8fef9ae2u | valid |
| 11 | 2026-12-11T04:16:53Z | mpmc | 4 | aimed | flash | 300,000 | 0xdcaf848cu / 0x470c0503u / 0xc0a4464du | valid |
| 12 | 2026-12-11T04:17:23Z | mpsc | 1 | random | flash | 1,000,000 | 0x7d0c9ca6u / 0x9a6a7729u / 0xf496bfe2u | valid |
| 13 | 2026-12-11T04:18:49Z | spmc | 1 | random | flash | 1,000,000 | 0x506dec09u / 0xe9017bc4u / 0x5a31a48eu | valid |
| 14 | 2026-12-11T04:20:17Z | mpmc | 1 | random | flash | 1,000,000 | 0x8ee0b5ecu / 0xffec4e3eu / 0x67d015efu | valid |
| 15 | 2026-12-11T04:20:50Z | mpsc | 2 | random | flash | 1,000,000 | 0x85cc01cdu / 0x1484914eu / 0xa97f06f8u | valid |
| 16 | 2026-12-11T04:22:03Z | spmc | 2 | random | flash | 1,000,000 | 0xa8935230u / 0x1f71fec7u / 0x33beecdcu | valid |
| 17 | 2026-12-11T04:23:17Z | mpmc | 2 | random | flash | 1,000,000 | 0x967eb6a0u / 0x16eafc81u / 0x70e6eb28u | valid |
| 18 | 2026-12-11T04:23:56Z | mpsc | 3 | aimed | flash | 500,000 | 0x3ec9a409u / 0xec7de237u / 0x7cdba4d6u | valid |
| 19 | 2026-12-11T04:24:48Z | spmc | 3 | aimed | flash | 500,000 | 0x46544970u / 0x4e2b4a64u / 0xfda3d650u | valid |
| 20 | 2026-12-11T04:25:41Z | mpmc | 3 | aimed | flash | 500,000 | 0x9960bf59u / 0xc3c48c90u / 0x2323772cu | valid |
| 21 | 2026-12-11T04:26:14Z | mpsc | 4 | aimed | flash | 300,000 | 0xaf7d8d2fu / 0xb971696du / 0x12bd635du | valid |
| 22 | 2026-12-11T04:26:53Z | spmc | 4 | aimed | flash | 300,000 | 0x7e565e0eu / 0x02ce581au / 0x3d81737bu | valid |
| 23 | 2026-12-11T04:27:32Z | mpmc | 4 | aimed | flash | 300,000 | 0x114cb343u / 0x1f36c508u / 0x1e3cd13fu | valid |
