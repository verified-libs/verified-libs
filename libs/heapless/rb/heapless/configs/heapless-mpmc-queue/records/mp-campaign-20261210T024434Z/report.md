# MPSC/SPMC campaign mp-campaign-20261210T024434Z

Runs: 16; valid: 16; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,510 | 41,610,498 | 220,656 | 242,184 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,514 | 40,963,273 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,003 | 41,561,755 | 1,600 | 225,421 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,008 | 43,741,450 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 8 of 8 runs; aimed interrupts 8 of 8 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 5 | mpsc | aimed | 4 | 28.4 % | 83 of 119 | 4,430 | 80 |
| slot 7 | mpsc | aimed | 4 | 27.7 % | 59 of 62 | 6,580 | 0 |
| slot 5 | spmc | aimed | 4 | 25.9 % | 93 of 127 | 3,280 | 97 |
| slot 6 | spmc | aimed | 4 | 27.4 % | 71 of 74 | 5,126 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-10T02:44:34Z | mpsc | 1 | random | flash | 1,000,000 | 0x9adb666bu / 0xe71174a7u / 0xea38ccdfu | valid |
| 1 | 2026-12-10T02:45:59Z | spmc | 1 | random | flash | 1,000,000 | 0x8cc16650u / 0x71fbe360u / 0x4482e86cu | valid |
| 2 | 2026-12-10T02:47:28Z | mpsc | 2 | random | flash | 1,000,000 | 0x00c63df6u / 0x48e3ed23u / 0xa10dbabdu | valid |
| 3 | 2026-12-10T02:48:41Z | spmc | 2 | random | flash | 1,000,000 | 0x08438404u / 0x1b575412u / 0xe7231adfu | valid |
| 4 | 2026-12-10T02:49:54Z | mpsc | 3 | aimed | flash | 500,000 | 0xf10a6a1fu / 0xb1ed39cdu / 0x3d9c93f2u | valid |
| 5 | 2026-12-10T02:50:48Z | spmc | 3 | aimed | flash | 500,000 | 0x372ef8e5u / 0x56c1da6cu / 0xc52afb26u | valid |
| 6 | 2026-12-10T02:51:41Z | mpsc | 4 | aimed | flash | 300,000 | 0xe2a28653u / 0x507bf9bfu / 0xa64f57afu | valid |
| 7 | 2026-12-10T02:52:20Z | spmc | 4 | aimed | flash | 300,000 | 0xa8f964a9u / 0x6e2c8968u / 0x6345ded8u | valid |
| 8 | 2026-12-10T02:52:59Z | mpsc | 1 | random | flash | 1,000,000 | 0x91090208u / 0xa429fa2cu / 0xd193620eu | valid |
| 9 | 2026-12-10T02:54:24Z | spmc | 1 | random | flash | 1,000,000 | 0xe6ad23e2u / 0x02cc8b37u / 0xb7e42520u | valid |
| 10 | 2026-12-10T02:55:52Z | mpsc | 2 | random | flash | 1,000,000 | 0xff0379dcu / 0x603fea4fu / 0x069699e8u | valid |
| 11 | 2026-12-10T02:57:05Z | spmc | 2 | random | flash | 1,000,000 | 0xbfb4fe99u / 0x0c85df1eu / 0x109958ecu | valid |
| 12 | 2026-12-10T02:58:19Z | mpsc | 3 | aimed | flash | 500,000 | 0xe20a448eu / 0x8f8b06fbu / 0xbe715d09u | valid |
| 13 | 2026-12-10T02:59:12Z | spmc | 3 | aimed | flash | 500,000 | 0xde910e42u / 0x34af19beu / 0x5f5f20a1u | valid |
| 14 | 2026-12-10T03:00:05Z | mpsc | 4 | aimed | flash | 300,000 | 0x37a8f7f5u / 0xbfa430c0u / 0x6e8a7e53u | valid |
| 15 | 2026-12-10T03:00:44Z | spmc | 4 | aimed | flash | 300,000 | 0x2f7d2eeeu / 0x723cb119u / 0xf73a8fa3u | valid |
