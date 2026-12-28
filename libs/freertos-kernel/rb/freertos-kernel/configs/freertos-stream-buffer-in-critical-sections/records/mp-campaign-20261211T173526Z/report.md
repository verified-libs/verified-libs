# MPSC/SPMC campaign mp-campaign-20261211T173526Z

Runs: 24; valid: 22; invalid: 2; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| FreeRTOS stream buffer in critical sections (C) | mpmc | 8 | 5,601,955 | 11,349,923 | 0 | 0 | 2 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,188 | 8,499,812 | 0 | 606,743 | 4 of 8 |
| FreeRTOS stream buffer in critical sections (C) | mpsc | 6 | 3,600,751 | 21,450,973 | 0 | 0 | 6 of 6 |
| control: an SPSC queue with two producers | mpsc | 6 | 3,600,511 | 16,173,216 | 196,223 | 219,483 | 6 of 6 |
| FreeRTOS stream buffer in critical sections (C) | spmc | 8 | 5,600,002 | 116,261,200 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,001 | 66,989,270 | 1,530 | 273,653 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 4 | mpmc | aimed | 4 | 59.6 % | 41 of 42 | 3,506 | 46 |
| slot 5 | mpmc | aimed | 4 | 42.6 % | 73 of 73 | 2,300 | 0 |
| slot 10 | mpsc | aimed | 4 | 35.3 % | 73 of 73 | 3,925 | 0 |
| slot 8 | mpsc | aimed | 4 | 60.2 % | 39 of 40 | 4,422 | 48 |
| slot 7 | spmc | aimed | 4 | 57.8 % | 45 of 53 | 3,914 | 52 |
| slot 9 | spmc | aimed | 4 | 35.7 % | 85 of 86 | 3,410 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T17:35:27Z | mpsc | 1 | random | flash | 1,000,000 | 0xcb1fb301u / 0xc3b2c470u / 0xede99586u | invalid (starved: FreeRTOS stream buffer in critical sections (C)) |
| 1 | 2026-12-11T17:48:57Z | spmc | 1 | random | flash | 1,000,000 | 0xf5357287u / 0xa663315eu / 0xbb851a46u | valid |
| 2 | 2026-12-11T18:00:36Z | mpmc | 1 | random | flash | 1,000,000 | 0x2420eed7u / 0x3e4c5305u / 0x9ed0377au | valid |
| 3 | 2026-12-11T18:01:38Z | mpsc | 2 | random | flash | 1,000,000 | 0xd718b1b9u / 0xe806d82du / 0xadad2c97u | valid |
| 4 | 2026-12-11T18:05:47Z | spmc | 2 | random | flash | 1,000,000 | 0xb9eee605u / 0xad7517c6u / 0x30785320u | valid |
| 5 | 2026-12-11T18:09:49Z | mpmc | 2 | random | flash | 1,000,000 | 0x7d1d1cbdu / 0x5930522fu / 0xd161d936u | valid |
| 6 | 2026-12-11T18:11:03Z | mpsc | 3 | aimed | flash | 500,000 | 0xad20932cu / 0xb60440e2u / 0x7039040cu | valid |
| 7 | 2026-12-11T18:13:12Z | spmc | 3 | aimed | flash | 500,000 | 0xd6120736u / 0x72d9cb00u / 0xdf64ede4u | valid |
| 8 | 2026-12-11T18:15:15Z | mpmc | 3 | aimed | flash | 500,000 | 0x182d237fu / 0xf3adf77cu / 0x9cf7d041u | valid |
| 9 | 2026-12-11T18:16:16Z | mpsc | 4 | aimed | flash | 300,000 | 0x50604e3au / 0x0611c442u / 0xa952b75fu | valid |
| 10 | 2026-12-11T18:17:39Z | spmc | 4 | aimed | flash | 300,000 | 0x78fd7c8cu / 0x38e6fdf7u / 0xaadf0318u | valid |
| 11 | 2026-12-11T18:19:00Z | mpmc | 4 | aimed | flash | 300,000 | 0xce7f4868u / 0x3be9c351u / 0xcdfa263au | valid |
| 12 | 2026-12-11T18:19:43Z | mpsc | 1 | random | flash | 1,000,000 | 0x6f7fd7a0u / 0x6d62c34bu / 0xbe8b0795u | invalid (starved: FreeRTOS stream buffer in critical sections (C)) |
| 13 | 2026-12-11T18:33:13Z | spmc | 1 | random | flash | 1,000,000 | 0x335e7d0fu / 0xc33d43fau / 0x51046b4cu | valid |
| 14 | 2026-12-11T18:44:53Z | mpmc | 1 | random | flash | 1,000,000 | 0xc98ef414u / 0xb3ff8279u / 0xf26d98a7u | valid |
| 15 | 2026-12-11T18:45:54Z | mpsc | 2 | random | flash | 1,000,000 | 0x96c227bdu / 0x1af7c7e3u / 0xf4a06211u | valid |
| 16 | 2026-12-11T18:50:04Z | spmc | 2 | random | flash | 1,000,000 | 0x34bd780eu / 0x308bdad7u / 0x0cd08215u | valid |
| 17 | 2026-12-11T18:54:06Z | mpmc | 2 | random | flash | 1,000,000 | 0x9da16235u / 0x55a2073cu / 0x820c2ba2u | valid |
| 18 | 2026-12-11T18:55:20Z | mpsc | 3 | aimed | flash | 500,000 | 0x0c7d0252u / 0x56638d93u / 0x17e91721u | valid |
| 19 | 2026-12-11T18:57:28Z | spmc | 3 | aimed | flash | 500,000 | 0xad21e01eu / 0xa623d61bu / 0x66c249acu | valid |
| 20 | 2026-12-11T18:59:32Z | mpmc | 3 | aimed | flash | 500,000 | 0x2b8c9e0bu / 0xfc4c0a79u / 0xc9eef3ceu | valid |
| 21 | 2026-12-11T19:00:33Z | mpsc | 4 | aimed | flash | 300,000 | 0xd20ffabau / 0xf7d02c84u / 0x7f845f7du | valid |
| 22 | 2026-12-11T19:01:57Z | spmc | 4 | aimed | flash | 300,000 | 0x869af83bu / 0x23996233u / 0xade407b6u | valid |
| 23 | 2026-12-11T19:03:17Z | mpmc | 4 | aimed | flash | 300,000 | 0xe4dd56b0u / 0x6b2a7c18u / 0x90eee503u | valid |
