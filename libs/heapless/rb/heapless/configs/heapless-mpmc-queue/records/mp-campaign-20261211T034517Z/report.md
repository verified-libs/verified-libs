# MPSC/SPMC campaign mp-campaign-20261211T034517Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,121 | 8,274,752 | 0 | 640,159 | 4 of 8 |
| heapless mpmc::Queue (Rust) | mpmc | 8 | 5,600,533 | 9,287,967 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,510 | 41,736,559 | 214,899 | 235,319 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,511 | 41,131,964 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,001 | 42,286,979 | 1,432 | 217,230 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,003 | 44,475,594 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpmc | aimed | 4 | 35.7 % | 94 of 141 | 461 | 67 |
| slot 5 | mpmc | aimed | 4 | 36.9 % | 59 of 62 | 2,378 | 0 |
| slot 10 | mpsc | aimed | 4 | 27.2 % | 59 of 62 | 6,486 | 0 |
| slot 5 | mpsc | aimed | 4 | 28.0 % | 84 of 125 | 4,444 | 89 |
| slot 5 | spmc | aimed | 4 | 25.7 % | 92 of 127 | 2,862 | 97 |
| slot 9 | spmc | aimed | 4 | 27.1 % | 71 of 74 | 5,148 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T03:45:17Z | mpsc | 1 | random | flash | 1,000,000 | 0xe62ca2ddu / 0x42708fe2u / 0x9af28df6u | valid |
| 1 | 2026-12-11T03:46:43Z | spmc | 1 | random | flash | 1,000,000 | 0x83218d35u / 0xb70e80c6u / 0x6d5804c6u | valid |
| 2 | 2026-12-11T03:48:13Z | mpmc | 1 | random | flash | 1,000,000 | 0xdf51cb7bu / 0x9d7555bbu / 0x2fcfd8e6u | valid |
| 3 | 2026-12-11T03:48:46Z | mpsc | 2 | random | flash | 1,000,000 | 0x332726c7u / 0x5fd515dfu / 0xa9526fd3u | valid |
| 4 | 2026-12-11T03:49:59Z | spmc | 2 | random | flash | 1,000,000 | 0xc58f9a15u / 0xc83b646au / 0xa79ab914u | valid |
| 5 | 2026-12-11T03:51:13Z | mpmc | 2 | random | flash | 1,000,000 | 0x43692019u / 0x06977e74u / 0xee237486u | valid |
| 6 | 2026-12-11T03:51:52Z | mpsc | 3 | aimed | flash | 500,000 | 0xf7e765cau / 0xe68731dbu / 0x63e3da24u | valid |
| 7 | 2026-12-11T03:52:45Z | spmc | 3 | aimed | flash | 500,000 | 0x90b0ab33u / 0xd8d661adu / 0x46b87b64u | valid |
| 8 | 2026-12-11T03:53:39Z | mpmc | 3 | aimed | flash | 500,000 | 0x7cb8d7f5u / 0x33e98c2du / 0xe44d16b5u | valid |
| 9 | 2026-12-11T03:54:11Z | mpsc | 4 | aimed | flash | 300,000 | 0x0fc42123u / 0x7e7222b1u / 0x416fe016u | valid |
| 10 | 2026-12-11T03:54:50Z | spmc | 4 | aimed | flash | 300,000 | 0x6eb50beeu / 0xaa839cf1u / 0xe2a94d5bu | valid |
| 11 | 2026-12-11T03:55:29Z | mpmc | 4 | aimed | flash | 300,000 | 0xb3feb425u / 0x399c7098u / 0xb44a944fu | valid |
| 12 | 2026-12-11T03:56:00Z | mpsc | 1 | random | flash | 1,000,000 | 0x06f1debdu / 0x8505f23cu / 0xa1b3a145u | valid |
| 13 | 2026-12-11T03:57:25Z | spmc | 1 | random | flash | 1,000,000 | 0x41d8ec9bu / 0x09db777fu / 0xfe70d6a6u | valid |
| 14 | 2026-12-11T03:58:55Z | mpmc | 1 | random | flash | 1,000,000 | 0xf31767a8u / 0x9543c0f8u / 0xb1e3a266u | valid |
| 15 | 2026-12-11T03:59:29Z | mpsc | 2 | random | flash | 1,000,000 | 0x75684fa5u / 0x333056acu / 0x398ddb33u | valid |
| 16 | 2026-12-11T04:00:42Z | spmc | 2 | random | flash | 1,000,000 | 0xeb0980fdu / 0x06ef5b09u / 0x3728a7d7u | valid |
| 17 | 2026-12-11T04:01:56Z | mpmc | 2 | random | flash | 1,000,000 | 0xb277095bu / 0xf154d37au / 0xa08c7567u | valid |
| 18 | 2026-12-11T04:02:34Z | mpsc | 3 | aimed | flash | 500,000 | 0x9b82ffabu / 0x7833834eu / 0x5ef2a5b6u | valid |
| 19 | 2026-12-11T04:03:28Z | spmc | 3 | aimed | flash | 500,000 | 0x298f1ebbu / 0x95fa4f4du / 0x943c5ab7u | valid |
| 20 | 2026-12-11T04:04:21Z | mpmc | 3 | aimed | flash | 500,000 | 0xc098f5f9u / 0x0d814a46u / 0x6b9d6381u | valid |
| 21 | 2026-12-11T04:04:54Z | mpsc | 4 | aimed | flash | 300,000 | 0xf7b56bacu / 0xa8283051u / 0xba0fdf7du | valid |
| 22 | 2026-12-11T04:05:33Z | spmc | 4 | aimed | flash | 300,000 | 0x174d8cbbu / 0x2f2cd7d7u / 0x336f3500u | valid |
| 23 | 2026-12-11T04:06:12Z | mpmc | 4 | aimed | flash | 300,000 | 0x2176688fu / 0xa155e336u / 0x4a179b39u | valid |
