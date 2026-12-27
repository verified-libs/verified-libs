# MPSC/SPMC campaign mp-campaign-20261211T224752Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,119 | 8,782,626 | 0 | 625,029 | 4 of 8 |
| lwrb + PRIMASK lock (C) | mpmc | 8 | 5,600,598 | 9,686,015 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,524 | 62,186,378 | 162,033 | 174,753 | 8 of 8 |
| lwrb + PRIMASK lock (C) | mpsc | 8 | 5,600,516 | 61,333,520 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,003 | 63,423,247 | 732 | 148,274 | 8 of 8 |
| lwrb + PRIMASK lock (C) | spmc | 8 | 5,600,006 | 64,956,250 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 33.3 % | 8 of 8 | 3,620 | 0 |
| slot 5 | mpmc | aimed | 4 | 35.7 % | 54 of 58 | 2,420 | 0 |
| slot 10 | mpsc | aimed | 4 | 23.1 % | 54 of 58 | 6,924 | 0 |
| slot 7 | mpsc | aimed | 4 | 23.7 % | 8 of 8 | 10,206 | 0 |
| slot 6 | spmc | aimed | 4 | 19.1 % | 19 of 20 | 2,862 | 6 |
| slot 9 | spmc | aimed | 4 | 20.5 % | 65 of 70 | 3,956 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T22:47:52Z | mpsc | 1 | random | flash | 1,000,000 | 0xb69284e4u / 0xcdc740e2u / 0xe05d04e6u | valid |
| 1 | 2026-12-11T22:52:49Z | spmc | 1 | random | flash | 1,000,000 | 0xafa91460u / 0xca75b455u / 0xdfcbd8dfu | valid |
| 2 | 2026-12-11T22:58:03Z | mpmc | 1 | random | flash | 1,000,000 | 0xa20b9a9au / 0x54ca0e16u / 0x708bc432u | valid |
| 3 | 2026-12-11T22:58:55Z | mpsc | 2 | random | flash | 1,000,000 | 0x0fd70b9du / 0xf90d77a9u / 0xb4a2cfa4u | valid |
| 4 | 2026-12-11T23:02:23Z | spmc | 2 | random | flash | 1,000,000 | 0x29217d70u / 0x337bf6a1u / 0x29cda811u | valid |
| 5 | 2026-12-11T23:05:55Z | mpmc | 2 | random | flash | 1,000,000 | 0xbf0d2318u / 0x8c7b82c6u / 0x84ee0004u | valid |
| 6 | 2026-12-11T23:07:04Z | mpsc | 3 | aimed | flash | 500,000 | 0x2cae7a58u / 0x860cf302u / 0x92499d73u | valid |
| 7 | 2026-12-11T23:09:05Z | spmc | 3 | aimed | flash | 500,000 | 0x4d1f0a93u / 0x97a4ccb5u / 0xb7b194cau | valid |
| 8 | 2026-12-11T23:11:05Z | mpmc | 3 | aimed | flash | 500,000 | 0xb3593430u / 0x1ffe4ebfu / 0xb4431bf0u | valid |
| 9 | 2026-12-11T23:11:57Z | mpsc | 4 | aimed | flash | 300,000 | 0x0c3829c6u / 0xef87b3acu / 0xffbe5db6u | valid |
| 10 | 2026-12-11T23:13:13Z | spmc | 4 | aimed | flash | 300,000 | 0x6375730au / 0x84f19003u / 0x4e81837eu | valid |
| 11 | 2026-12-11T23:14:27Z | mpmc | 4 | aimed | flash | 300,000 | 0x61dbd593u / 0x09120209u / 0x98fdd30du | valid |
| 12 | 2026-12-11T23:15:13Z | mpsc | 1 | random | flash | 1,000,000 | 0x5e2a0dfau / 0xb5f7e95au / 0x44143831u | valid |
| 13 | 2026-12-11T23:20:10Z | spmc | 1 | random | flash | 1,000,000 | 0x3bed0b44u / 0x099e3d79u / 0x4be396fdu | valid |
| 14 | 2026-12-11T23:25:23Z | mpmc | 1 | random | flash | 1,000,000 | 0x7f4f269au / 0xe9ab4f93u / 0x7b99e3f3u | valid |
| 15 | 2026-12-11T23:26:15Z | mpsc | 2 | random | flash | 1,000,000 | 0x90fd105cu / 0x4d7aa338u / 0x8ac0fdf9u | valid |
| 16 | 2026-12-11T23:29:44Z | spmc | 2 | random | flash | 1,000,000 | 0x42ae9580u / 0xac4bd4c9u / 0x0e7fd231u | valid |
| 17 | 2026-12-11T23:33:15Z | mpmc | 2 | random | flash | 1,000,000 | 0x03586fa7u / 0xf9ba8d58u / 0x02e87a95u | valid |
| 18 | 2026-12-11T23:34:24Z | mpsc | 3 | aimed | flash | 500,000 | 0x120525a7u / 0x46216391u / 0xbc1eed27u | valid |
| 19 | 2026-12-11T23:36:25Z | spmc | 3 | aimed | flash | 500,000 | 0x91ffd28au / 0xda05a667u / 0x37a31a07u | valid |
| 20 | 2026-12-11T23:38:25Z | mpmc | 3 | aimed | flash | 500,000 | 0xdcc557ebu / 0xbbb87609u / 0x2b36fb1eu | valid |
| 21 | 2026-12-11T23:39:17Z | mpsc | 4 | aimed | flash | 300,000 | 0x470b4c68u / 0xf0205000u / 0x6a774585u | valid |
| 22 | 2026-12-11T23:40:33Z | spmc | 4 | aimed | flash | 300,000 | 0x12321480u / 0x194ceaf6u / 0x440dbac0u | valid |
| 23 | 2026-12-11T23:41:47Z | mpmc | 4 | aimed | flash | 300,000 | 0xd64cd144u / 0x4fa06fa7u / 0xaed4a5c5u | valid |
