# MPSC/SPMC campaign mp-campaign-20261211T234234Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| FreeRTOS stream buffer in critical sections (C) | mpmc | 8 | 5,600,593 | 10,828,128 | 0 | 0 | 2 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,122 | 8,784,567 | 0 | 607,341 | 4 of 8 |
| FreeRTOS stream buffer in critical sections (C) | mpsc | 8 | 5,601,003 | 118,004,680 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,530 | 62,221,588 | 162,044 | 174,772 | 8 of 8 |
| FreeRTOS stream buffer in critical sections (C) | spmc | 8 | 5,600,004 | 94,408,205 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,001 | 63,423,829 | 775 | 148,110 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 4 | mpmc | aimed | 4 | 58.3 % | 33 of 34 | 2,824 | 39 |
| slot 5 | mpmc | aimed | 4 | 35.7 % | 54 of 58 | 2,403 | 0 |
| slot 10 | mpsc | aimed | 4 | 23.1 % | 54 of 58 | 6,947 | 0 |
| slot 8 | mpsc | aimed | 4 | 56.9 % | 30 of 31 | 8,529 | 42 |
| slot 7 | spmc | aimed | 4 | 47.3 % | 35 of 43 | 4,161 | 48 |
| slot 9 | spmc | aimed | 4 | 20.5 % | 65 of 70 | 3,948 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T23:42:34Z | mpsc | 1 | random | flash | 1,000,000 | 0xfc84e5ccu / 0x5c12cbbdu / 0x1eb45940u | valid |
| 1 | 2026-12-11T23:50:37Z | spmc | 1 | random | flash | 1,000,000 | 0x13a5a446u / 0x113624d2u / 0x0d4d2a1fu | valid |
| 2 | 2026-12-11T23:57:23Z | mpmc | 1 | random | flash | 1,000,000 | 0x03d93307u / 0x5485ea74u / 0x2bd94853u | valid |
| 3 | 2026-12-11T23:58:19Z | mpsc | 2 | random | flash | 1,000,000 | 0xed2387fcu / 0x3d9966a9u / 0x79dc4784u | valid |
| 4 | 2026-12-12T00:02:15Z | spmc | 2 | random | flash | 1,000,000 | 0x4d161fe4u / 0xe933b2ffu / 0xc1ae0708u | valid |
| 5 | 2026-12-12T00:06:06Z | mpmc | 2 | random | flash | 1,000,000 | 0xf6218554u / 0x9845925bu / 0xcab3afb4u | valid |
| 6 | 2026-12-12T00:07:17Z | mpsc | 3 | aimed | flash | 500,000 | 0xbdd5054fu / 0x89b8ddb4u / 0x12552a53u | valid |
| 7 | 2026-12-12T00:09:31Z | spmc | 3 | aimed | flash | 500,000 | 0x9c255929u / 0x01bfef7fu / 0xff8d49c1u | valid |
| 8 | 2026-12-12T00:11:41Z | mpmc | 3 | aimed | flash | 500,000 | 0xbebfdf3bu / 0xa05bcc70u / 0x13387943u | valid |
| 9 | 2026-12-12T00:12:36Z | mpsc | 4 | aimed | flash | 300,000 | 0xaf65b419u / 0x6d5eda7au / 0x96421954u | valid |
| 10 | 2026-12-12T00:13:56Z | spmc | 4 | aimed | flash | 300,000 | 0x8c48afccu / 0xaf35e027u / 0x2f451c60u | valid |
| 11 | 2026-12-12T00:15:14Z | mpmc | 4 | aimed | flash | 300,000 | 0x4a94cedbu / 0xbec95befu / 0x6751f7a9u | valid |
| 12 | 2026-12-12T00:16:02Z | mpsc | 1 | random | flash | 1,000,000 | 0x7bff60dcu / 0x4849fb45u / 0xa4be3dd3u | valid |
| 13 | 2026-12-12T00:24:05Z | spmc | 1 | random | flash | 1,000,000 | 0x7ddd285au / 0x0c87f091u / 0x753157d7u | valid |
| 14 | 2026-12-12T00:30:51Z | mpmc | 1 | random | flash | 1,000,000 | 0xb3246942u / 0x9acc5d18u / 0x517ea411u | valid |
| 15 | 2026-12-12T00:31:47Z | mpsc | 2 | random | flash | 1,000,000 | 0x76ebf9a1u / 0x1b51123eu / 0x22127959u | valid |
| 16 | 2026-12-12T00:35:43Z | spmc | 2 | random | flash | 1,000,000 | 0xddba86e5u / 0x5f9cc936u / 0x3fb3cf73u | valid |
| 17 | 2026-12-12T00:39:34Z | mpmc | 2 | random | flash | 1,000,000 | 0xef43a200u / 0x3fbfc98cu / 0x3f491386u | valid |
| 18 | 2026-12-12T00:40:45Z | mpsc | 3 | aimed | flash | 500,000 | 0x3a8785f6u / 0x6b22bf73u / 0xfea64740u | valid |
| 19 | 2026-12-12T00:42:59Z | spmc | 3 | aimed | flash | 500,000 | 0x0f269111u / 0x16cded65u / 0x89a993c7u | valid |
| 20 | 2026-12-12T00:45:09Z | mpmc | 3 | aimed | flash | 500,000 | 0x17bb6353u / 0x209ec160u / 0x58eb7a10u | valid |
| 21 | 2026-12-12T00:46:04Z | mpsc | 4 | aimed | flash | 300,000 | 0xab385a41u / 0x54f8bc73u / 0xaa46dae1u | valid |
| 22 | 2026-12-12T00:47:24Z | spmc | 4 | aimed | flash | 300,000 | 0xd18ede5au / 0xa7cf3dccu / 0x446868ffu | valid |
| 23 | 2026-12-12T00:48:42Z | mpmc | 4 | aimed | flash | 300,000 | 0xf154579cu / 0xb544548cu / 0x7f1f9c0bu | valid |
