# MPSC/SPMC campaign mp-campaign-20261211T074527Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,064 | 8,568,367 | 0 | 687,455 | 4 of 8 |
| lwrb + PRIMASK lock (C) | mpmc | 8 | 5,600,545 | 9,495,640 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,762 | 54,798,894 | 255,493 | 276,867 | 8 of 8 |
| lwrb + PRIMASK lock (C) | mpsc | 8 | 5,600,743 | 50,024,861 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,005 | 57,213,391 | 1,599 | 256,595 | 8 of 8 |
| lwrb + PRIMASK lock (C) | spmc | 8 | 5,600,005 | 56,412,172 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 34.5 % | 7 of 7 | 7,606 | 0 |
| slot 5 | mpmc | aimed | 4 | 38.2 % | 73 of 73 | 2,263 | 0 |
| slot 10 | mpsc | aimed | 4 | 31.5 % | 73 of 73 | 7,572 | 0 |
| slot 7 | mpsc | aimed | 4 | 27.2 % | 7 of 7 | 15,035 | 0 |
| slot 6 | spmc | aimed | 4 | 25.9 % | 16 of 20 | 1,304 | 4 |
| slot 9 | spmc | aimed | 4 | 30.0 % | 81 of 86 | 4,210 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T07:45:27Z | mpsc | 1 | random | flash | 1,000,000 | 0x06043944u / 0xe8d816dbu / 0x1fdea394u | valid |
| 1 | 2026-12-11T07:49:37Z | spmc | 1 | random | flash | 1,000,000 | 0xe5dec68bu / 0x485a6c0au / 0xd288e946u | valid |
| 2 | 2026-12-11T07:54:14Z | mpmc | 1 | random | flash | 1,000,000 | 0x38ac89edu / 0x5b71dadcu / 0x3b84f7dcu | valid |
| 3 | 2026-12-11T07:55:01Z | mpsc | 2 | random | flash | 1,000,000 | 0x61b2f8ddu / 0x1959082cu / 0x08f1e9e5u | valid |
| 4 | 2026-12-11T07:57:36Z | spmc | 2 | random | flash | 1,000,000 | 0x416bda94u / 0x0bb25d7fu / 0x75e21044u | valid |
| 5 | 2026-12-11T08:00:16Z | mpmc | 2 | random | flash | 1,000,000 | 0x628cd714u / 0xafcf2f49u / 0x998083b5u | valid |
| 6 | 2026-12-11T08:01:16Z | mpsc | 3 | aimed | flash | 500,000 | 0x94849520u / 0x350a7a7fu / 0x5a61b69au | valid |
| 7 | 2026-12-11T08:03:11Z | spmc | 3 | aimed | flash | 500,000 | 0x77c03c02u / 0xb4978033u / 0xf4f6a00cu | valid |
| 8 | 2026-12-11T08:05:07Z | mpmc | 3 | aimed | flash | 500,000 | 0x725fdae6u / 0x68154f79u / 0x43ea0ecdu | valid |
| 9 | 2026-12-11T08:05:52Z | mpsc | 4 | aimed | flash | 300,000 | 0xf3ddf156u / 0x81c4b049u / 0x3bf1629eu | valid |
| 10 | 2026-12-11T08:06:56Z | spmc | 4 | aimed | flash | 300,000 | 0xd5364e46u / 0x6ef9e0fau / 0x3b1afd64u | valid |
| 11 | 2026-12-11T08:08:00Z | mpmc | 4 | aimed | flash | 300,000 | 0x1741ab6bu / 0x9c12d121u / 0xfc77c22bu | valid |
| 12 | 2026-12-11T08:08:38Z | mpsc | 1 | random | flash | 1,000,000 | 0x81a45d2fu / 0xe32e7b09u / 0x51f93de9u | valid |
| 13 | 2026-12-11T08:12:48Z | spmc | 1 | random | flash | 1,000,000 | 0x9b0ffe6eu / 0x481203c8u / 0x249a7717u | valid |
| 14 | 2026-12-11T08:17:27Z | mpmc | 1 | random | flash | 1,000,000 | 0xfdf630d5u / 0x42dd587au / 0xdc87ad63u | valid |
| 15 | 2026-12-11T08:18:13Z | mpsc | 2 | random | flash | 1,000,000 | 0xf83bcb70u / 0x37f32e85u / 0x7a762416u | valid |
| 16 | 2026-12-11T08:20:48Z | spmc | 2 | random | flash | 1,000,000 | 0xe28ce35du / 0xb668ca9bu / 0xb39e5f14u | valid |
| 17 | 2026-12-11T08:23:28Z | mpmc | 2 | random | flash | 1,000,000 | 0x226f3246u / 0xb476ab3eu / 0xa3856b08u | valid |
| 18 | 2026-12-11T08:24:28Z | mpsc | 3 | aimed | flash | 500,000 | 0x414caf88u / 0xd38a649du / 0xe68be2d0u | valid |
| 19 | 2026-12-11T08:26:23Z | spmc | 3 | aimed | flash | 500,000 | 0x6acb0253u / 0x7e16f2ddu / 0x55486049u | valid |
| 20 | 2026-12-11T08:28:19Z | mpmc | 3 | aimed | flash | 500,000 | 0xaafbacc1u / 0x29672d72u / 0x48967531u | valid |
| 21 | 2026-12-11T08:29:05Z | mpsc | 4 | aimed | flash | 300,000 | 0x26c17cf2u / 0xcaacc27fu / 0xd1fc0ce3u | valid |
| 22 | 2026-12-11T08:30:09Z | spmc | 4 | aimed | flash | 300,000 | 0x0c284d9eu / 0x7531d52du / 0x54aa0112u | valid |
| 23 | 2026-12-11T08:31:12Z | mpmc | 4 | aimed | flash | 300,000 | 0xa5d2567eu / 0xfad68837u / 0x38b46a06u | valid |
