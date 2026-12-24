# MPSC/SPMC campaign mp-campaign-20261216T012907Z-heapless-nrf5340dk-mp-flash-real-012907

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,101 | 8,782,394 | 0 | 591,542 | 4 of 8 |
| heapless mpmc::Queue (Rust) | mpmc | 8 | 5,600,603 | 9,762,924 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,525 | 62,181,384 | 162,018 | 174,923 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,654 | 64,470,447 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,003 | 63,380,412 | 763 | 148,421 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,003 | 69,000,434 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpmc | aimed | 4 | 36.7 % | 70 of 117 | 1,023 | 84 |
| slot 3 | mpmc | aimed | 4 | 35.7 % | 54 of 58 | 2,436 | 0 |
| slot 5 | mpsc | aimed | 4 | 26.4 % | 75 of 115 | 2,182 | 87 |
| slot 7 | mpsc | aimed | 4 | 23.1 % | 54 of 58 | 6,921 | 0 |
| slot 5 | spmc | aimed | 4 | 24.6 % | 72 of 111 | 3,114 | 96 |
| slot 6 | spmc | aimed | 4 | 20.5 % | 65 of 70 | 3,960 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T01:29:08Z | mpsc | 1 | random | flash | 1,000,000 | 0x1230712du / 0x468466e0u / 0x39780fbdu | valid |
| 1 | 2026-12-16T01:34:13Z | spmc | 1 | random | flash | 1,000,000 | 0x2b2dab06u / 0x91a554d7u / 0x3d1d9b44u | valid |
| 2 | 2026-12-16T01:39:37Z | mpmc | 1 | random | flash | 1,000,000 | 0x82b6ea4au / 0xc06ade04u / 0xb9332d64u | valid |
| 3 | 2026-12-16T01:40:27Z | mpsc | 2 | random | flash | 1,000,000 | 0x74353ccdu / 0x3f4e8165u / 0x7b921261u | valid |
| 4 | 2026-12-16T01:43:56Z | spmc | 2 | random | flash | 1,000,000 | 0xe8717f52u / 0x7145855au / 0x929d888du | valid |
| 5 | 2026-12-16T01:47:29Z | mpmc | 2 | random | flash | 1,000,000 | 0xa272dddcu / 0x4afdb7c1u / 0x85a283d0u | valid |
| 6 | 2026-12-16T01:48:36Z | mpsc | 3 | aimed | flash | 500,000 | 0x4a8510a7u / 0xdb753084u / 0x662c9712u | valid |
| 7 | 2026-12-16T01:50:37Z | spmc | 3 | aimed | flash | 500,000 | 0xb50efe7fu / 0xbcc82892u / 0x6ba8091fu | valid |
| 8 | 2026-12-16T01:52:37Z | mpmc | 3 | aimed | flash | 500,000 | 0xcc2c2714u / 0xb1bab812u / 0x2eac58f0u | valid |
| 9 | 2026-12-16T01:53:28Z | mpsc | 4 | aimed | flash | 300,000 | 0x149f41abu / 0x5005f166u / 0xb84d3f28u | valid |
| 10 | 2026-12-16T01:54:42Z | spmc | 4 | aimed | flash | 300,000 | 0x1ed938e4u / 0x2ad69c02u / 0x9d7fd847u | valid |
| 11 | 2026-12-16T01:55:56Z | mpmc | 4 | aimed | flash | 300,000 | 0xfefdd970u / 0xd60d5087u / 0xe5df1d38u | valid |
| 12 | 2026-12-16T01:56:41Z | mpsc | 1 | random | flash | 1,000,000 | 0x57715e47u / 0x3d8778cbu / 0x3cb2c8cdu | valid |
| 13 | 2026-12-16T02:01:46Z | spmc | 1 | random | flash | 1,000,000 | 0xcd25bd80u / 0xe75f90eeu / 0xaedd237fu | valid |
| 14 | 2026-12-16T02:07:10Z | mpmc | 1 | random | flash | 1,000,000 | 0x3a23e74au / 0x6675e14du / 0xde910ac3u | valid |
| 15 | 2026-12-16T02:08:00Z | mpsc | 2 | random | flash | 1,000,000 | 0xdad15343u / 0x5ea0aac6u / 0x9e54dfd8u | valid |
| 16 | 2026-12-16T02:11:29Z | spmc | 2 | random | flash | 1,000,000 | 0x4baab792u / 0x65232aadu / 0xe17d6cc3u | valid |
| 17 | 2026-12-16T02:15:02Z | mpmc | 2 | random | flash | 1,000,000 | 0xd8da0152u / 0x7e7649dcu / 0xc787e694u | valid |
| 18 | 2026-12-16T02:16:09Z | mpsc | 3 | aimed | flash | 500,000 | 0x77bd257fu / 0xb71da076u / 0x00956bc9u | valid |
| 19 | 2026-12-16T02:18:10Z | spmc | 3 | aimed | flash | 500,000 | 0xe9ce275cu / 0xcb9c077au / 0xe61d2a32u | valid |
| 20 | 2026-12-16T02:20:10Z | mpmc | 3 | aimed | flash | 500,000 | 0x41da4890u / 0xa71689b4u / 0x547b6148u | valid |
| 21 | 2026-12-16T02:21:01Z | mpsc | 4 | aimed | flash | 300,000 | 0xf502aa61u / 0x1be0b510u / 0xb857c2b8u | valid |
| 22 | 2026-12-16T02:22:15Z | spmc | 4 | aimed | flash | 300,000 | 0xa772f2e2u / 0x97f1638au / 0x67672901u | valid |
| 23 | 2026-12-16T02:23:29Z | mpmc | 4 | aimed | flash | 300,000 | 0x9952413au / 0x64cadc09u / 0x1559ee4fu | valid |
