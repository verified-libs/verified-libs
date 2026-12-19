# MPSC/SPMC campaign mp-campaign-20261213T203149Z

Runs: 24; valid: 22; invalid: 2; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,151 | 8,496,803 | 0 | 604,454 | 4 of 8 |
| embassy-sync Channel (Rust) | mpmc | 8 | 5,600,571 | 9,875,826 | 0 | 0 | 2 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,763 | 62,117,975 | 264,392 | 289,554 | 8 of 8 |
| embassy-sync Channel (Rust) | mpsc | 8 | 5,600,760 | 104,667,384 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 6 | 3,600,001 | 15,913,529 | 1,225 | 206,330 | 6 of 6 |
| embassy-sync Channel (Rust) | spmc | 6 | 3,600,003 | 19,540,574 | 0 | 0 | 6 of 6 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 60.8 % | 204 of 207 | 120 | 119 |
| slot 4 | mpmc | aimed | 4 | 42.7 % | 73 of 73 | 2,288 | 0 |
| slot 7 | mpsc | aimed | 4 | 62.0 % | 205 of 210 | 277 | 121 |
| slot 8 | mpsc | aimed | 4 | 35.3 % | 73 of 73 | 3,959 | 0 |
| slot 6 | spmc | aimed | 4 | 59.4 % | 213 of 220 | 260 | 123 |
| slot 7 | spmc | aimed | 4 | 35.7 % | 84 of 86 | 3,446 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T20:31:49Z | mpsc | 1 | random | flash | 1,000,000 | 0x01dd6f54u / 0xf4e4340eu / 0x43d78081u | valid |
| 1 | 2026-12-13T20:42:07Z | spmc | 1 | random | flash | 1,000,000 | 0xbb28c477u / 0x9baf18a2u / 0xe72b5134u | invalid (starved: embassy-sync Channel (Rust)) |
| 2 | 2026-12-13T20:55:43Z | mpmc | 1 | random | flash | 1,000,000 | 0x25d3d616u / 0x8ff98867u / 0xf198e92eu | valid |
| 3 | 2026-12-13T20:56:31Z | mpsc | 2 | random | flash | 1,000,000 | 0x139e4e54u / 0x12bca8d0u / 0x150235bfu | valid |
| 4 | 2026-12-13T21:00:11Z | spmc | 2 | random | flash | 1,000,000 | 0x2f3e6e65u / 0x144be53cu / 0x1d2a52a8u | valid |
| 5 | 2026-12-13T21:04:02Z | mpmc | 2 | random | flash | 1,000,000 | 0x939b2203u / 0x6b455733u / 0x3def1e06u | valid |
| 6 | 2026-12-13T21:05:09Z | mpsc | 3 | aimed | flash | 500,000 | 0x20de7dc7u / 0x1567f3ddu / 0xc07383a6u | valid |
| 7 | 2026-12-13T21:07:10Z | spmc | 3 | aimed | flash | 500,000 | 0x46057854u / 0xa98547f0u / 0x98c9e1c7u | valid |
| 8 | 2026-12-13T21:09:09Z | mpmc | 3 | aimed | flash | 500,000 | 0x7caf92e0u / 0xf8eea770u / 0x6f274be3u | valid |
| 9 | 2026-12-13T21:10:05Z | mpsc | 4 | aimed | flash | 300,000 | 0x4d3750d7u / 0x6e1f90a8u / 0xadd343e9u | valid |
| 10 | 2026-12-13T21:11:22Z | spmc | 4 | aimed | flash | 300,000 | 0x32e29f86u / 0x5203a805u / 0x56d184ebu | valid |
| 11 | 2026-12-13T21:12:38Z | mpmc | 4 | aimed | flash | 300,000 | 0xe06eaaa5u / 0xa9fb32acu / 0x462b529au | valid |
| 12 | 2026-12-13T21:13:15Z | mpsc | 1 | random | flash | 1,000,000 | 0xd1c0b7f6u / 0x4967ec00u / 0x09ffaae9u | valid |
| 13 | 2026-12-13T21:23:33Z | spmc | 1 | random | flash | 1,000,000 | 0x53a3fa98u / 0x1bb133a6u / 0x6d58e0e4u | invalid (starved: embassy-sync Channel (Rust)) |
| 14 | 2026-12-13T21:37:09Z | mpmc | 1 | random | flash | 1,000,000 | 0x07a946d4u / 0x16bcfe3eu / 0x16d1b981u | valid |
| 15 | 2026-12-13T21:37:57Z | mpsc | 2 | random | flash | 1,000,000 | 0x2d536f06u / 0x5201a023u / 0x98e7557bu | valid |
| 16 | 2026-12-13T21:41:42Z | spmc | 2 | random | flash | 1,000,000 | 0x86412e3eu / 0xea7a9f17u / 0x4870c87du | valid |
| 17 | 2026-12-13T21:45:33Z | mpmc | 2 | random | flash | 1,000,000 | 0xffc3c688u / 0x7b0b9671u / 0x150dd116u | valid |
| 18 | 2026-12-13T21:46:40Z | mpsc | 3 | aimed | flash | 500,000 | 0x642533a4u / 0x8040517bu / 0x7fa18789u | valid |
| 19 | 2026-12-13T21:48:41Z | spmc | 3 | aimed | flash | 500,000 | 0x6290e883u / 0x1e5be6eau / 0xa082afbau | valid |
| 20 | 2026-12-13T21:50:40Z | mpmc | 3 | aimed | flash | 500,000 | 0x1c5fb91fu / 0x7eb1f279u / 0xdebb3530u | valid |
| 21 | 2026-12-13T21:51:35Z | mpsc | 4 | aimed | flash | 300,000 | 0x99fe040cu / 0x46560bfdu / 0x496f148bu | valid |
| 22 | 2026-12-13T21:52:53Z | spmc | 4 | aimed | flash | 300,000 | 0xb8fcc656u / 0x0d356303u / 0x19c58f18u | valid |
| 23 | 2026-12-13T21:54:09Z | mpmc | 4 | aimed | flash | 300,000 | 0x0c808943u / 0xae48a556u / 0xbb131009u | valid |
