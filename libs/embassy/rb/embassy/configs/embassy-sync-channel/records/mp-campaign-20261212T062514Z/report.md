# MPSC/SPMC campaign mp-campaign-20261212T062514Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,079 | 8,273,335 | 0 | 640,368 | 4 of 8 |
| embassy-sync Channel (Rust) | mpmc | 8 | 5,600,591 | 9,371,027 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,511 | 41,737,829 | 215,215 | 235,911 | 8 of 8 |
| embassy-sync Channel (Rust) | mpsc | 8 | 5,600,615 | 41,718,915 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 42,286,950 | 1,415 | 218,419 | 8 of 8 |
| embassy-sync Channel (Rust) | spmc | 8 | 5,600,003 | 47,716,871 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 41.4 % | 23 of 26 | 828 | 0 |
| slot 4 | mpmc | aimed | 4 | 36.8 % | 59 of 62 | 2,348 | 0 |
| slot 7 | mpsc | aimed | 4 | 34.1 % | 22 of 26 | 8,657 | 0 |
| slot 8 | mpsc | aimed | 4 | 27.2 % | 59 of 62 | 6,529 | 0 |
| slot 6 | spmc | aimed | 4 | 34.3 % | 35 of 38 | 5,732 | 6 |
| slot 7 | spmc | aimed | 4 | 27.1 % | 71 of 74 | 5,122 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T06:25:15Z | mpsc | 1 | random | flash | 1,000,000 | 0xb8362d69u / 0x1c7639e3u / 0x4b7d98d3u | valid |
| 1 | 2026-12-12T06:26:42Z | spmc | 1 | random | flash | 1,000,000 | 0x64077627u / 0x2c249e9bu / 0x63d3dabdu | valid |
| 2 | 2026-12-12T06:28:16Z | mpmc | 1 | random | flash | 1,000,000 | 0x45ce3b9cu / 0x3f59499eu / 0x723f3fbeu | valid |
| 3 | 2026-12-12T06:28:49Z | mpsc | 2 | random | flash | 1,000,000 | 0x72de18d2u / 0xebb6b030u / 0x940f0bb6u | valid |
| 4 | 2026-12-12T06:30:02Z | spmc | 2 | random | flash | 1,000,000 | 0x46b177c7u / 0x01c8516eu / 0xd0012e27u | valid |
| 5 | 2026-12-12T06:31:16Z | mpmc | 2 | random | flash | 1,000,000 | 0xbe9d50dfu / 0x8ee61c61u / 0x8aadbe18u | valid |
| 6 | 2026-12-12T06:31:55Z | mpsc | 3 | aimed | flash | 500,000 | 0x03a75941u / 0x857ebbb0u / 0xd598d99bu | valid |
| 7 | 2026-12-12T06:32:49Z | spmc | 3 | aimed | flash | 500,000 | 0xdf713e68u / 0xd6c9edd1u / 0x25c235d4u | valid |
| 8 | 2026-12-12T06:33:43Z | mpmc | 3 | aimed | flash | 500,000 | 0x58ed763cu / 0xb160a477u / 0x41ec321du | valid |
| 9 | 2026-12-12T06:34:15Z | mpsc | 4 | aimed | flash | 300,000 | 0xc21c49b2u / 0xaf3a9900u / 0x81a292fau | valid |
| 10 | 2026-12-12T06:34:55Z | spmc | 4 | aimed | flash | 300,000 | 0x98c16feau / 0x17d0804cu / 0xd843fea1u | valid |
| 11 | 2026-12-12T06:35:34Z | mpmc | 4 | aimed | flash | 300,000 | 0x4e451c99u / 0x6cea3ffcu / 0x13e012adu | valid |
| 12 | 2026-12-12T06:36:04Z | mpsc | 1 | random | flash | 1,000,000 | 0x5017c881u / 0x27fd718au / 0x306ed21du | valid |
| 13 | 2026-12-12T06:37:30Z | spmc | 1 | random | flash | 1,000,000 | 0x9292b88eu / 0xf517ac9du / 0x6887f354u | valid |
| 14 | 2026-12-12T06:39:03Z | mpmc | 1 | random | flash | 1,000,000 | 0xdbb07d29u / 0xdaa7aa69u / 0x357cc335u | valid |
| 15 | 2026-12-12T06:39:36Z | mpsc | 2 | random | flash | 1,000,000 | 0xd4981faeu / 0x62572be2u / 0xcf658c94u | valid |
| 16 | 2026-12-12T06:40:48Z | spmc | 2 | random | flash | 1,000,000 | 0x926e289du / 0x1d6630d0u / 0xd5f58b6au | valid |
| 17 | 2026-12-12T06:42:03Z | mpmc | 2 | random | flash | 1,000,000 | 0x35207a86u / 0xe7abf225u / 0xe8f496ddu | valid |
| 18 | 2026-12-12T06:42:41Z | mpsc | 3 | aimed | flash | 500,000 | 0xeb2db413u / 0x8732ab05u / 0x16359d6au | valid |
| 19 | 2026-12-12T06:43:34Z | spmc | 3 | aimed | flash | 500,000 | 0x4bbfbb0du / 0xa4a5b462u / 0x8108f80bu | valid |
| 20 | 2026-12-12T06:44:27Z | mpmc | 3 | aimed | flash | 500,000 | 0xa96d136bu / 0x9bb2fb92u / 0x576ee8c1u | valid |
| 21 | 2026-12-12T06:45:00Z | mpsc | 4 | aimed | flash | 300,000 | 0xadac2a31u / 0x1bb05889u / 0x6e929de4u | valid |
| 22 | 2026-12-12T06:45:38Z | spmc | 4 | aimed | flash | 300,000 | 0x55e43d0fu / 0x870d4947u / 0xf3a034a1u | valid |
| 23 | 2026-12-12T06:46:17Z | mpmc | 4 | aimed | flash | 300,000 | 0xdd667ef5u / 0x3d5a145fu / 0x9cf85924u | valid |
