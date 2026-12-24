# MPSC/SPMC campaign mp-campaign-20261211T083152Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| FreeRTOS stream buffer in critical sections (C) | mpmc | 8 | 5,601,056 | 11,369,913 | 0 | 0 | 2 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,074 | 8,567,196 | 0 | 687,503 | 4 of 8 |
| FreeRTOS stream buffer in critical sections (C) | mpsc | 8 | 5,601,005 | 129,318,838 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,764 | 54,828,139 | 256,194 | 277,651 | 8 of 8 |
| FreeRTOS stream buffer in critical sections (C) | spmc | 8 | 5,600,001 | 89,146,469 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 57,250,085 | 1,623 | 257,090 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 4 | mpmc | aimed | 4 | 53.1 % | 41 of 42 | 3,170 | 46 |
| slot 5 | mpmc | aimed | 4 | 38.2 % | 73 of 73 | 2,263 | 0 |
| slot 10 | mpsc | aimed | 4 | 31.4 % | 73 of 73 | 7,580 | 0 |
| slot 8 | mpsc | aimed | 4 | 52.2 % | 39 of 40 | 10,285 | 48 |
| slot 7 | spmc | aimed | 4 | 49.6 % | 45 of 53 | 4,996 | 52 |
| slot 9 | spmc | aimed | 4 | 30.0 % | 82 of 86 | 4,196 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T08:31:52Z | mpsc | 1 | random | flash | 1,000,000 | 0x48c546eau / 0x85c1d7a3u / 0x37df2c33u | valid |
| 1 | 2026-12-11T08:40:26Z | spmc | 1 | random | flash | 1,000,000 | 0xdae29811u / 0x60420a96u / 0x98d755d6u | valid |
| 2 | 2026-12-11T08:46:47Z | mpmc | 1 | random | flash | 1,000,000 | 0xbb359b0eu / 0x92db689bu / 0x153acb61u | valid |
| 3 | 2026-12-11T08:47:40Z | mpsc | 2 | random | flash | 1,000,000 | 0x93c886a4u / 0x5034d6e8u / 0xd7d40381u | valid |
| 4 | 2026-12-11T08:50:43Z | spmc | 2 | random | flash | 1,000,000 | 0x6ec88297u / 0x42f489f4u / 0xc80b82d3u | valid |
| 5 | 2026-12-11T08:53:42Z | mpmc | 2 | random | flash | 1,000,000 | 0xcb17c138u / 0x4196b63bu / 0x098d4357u | valid |
| 6 | 2026-12-11T08:54:46Z | mpsc | 3 | aimed | flash | 500,000 | 0x2630d631u / 0x61ebd39eu / 0x316aa47cu | valid |
| 7 | 2026-12-11T08:57:00Z | spmc | 3 | aimed | flash | 500,000 | 0x80f5c0cau / 0x7fe50b7au / 0xcd1e8aeau | valid |
| 8 | 2026-12-11T08:59:09Z | mpmc | 3 | aimed | flash | 500,000 | 0xb8e84a28u / 0x74d4b90du / 0x57d5fd0du | valid |
| 9 | 2026-12-11T08:59:58Z | mpsc | 4 | aimed | flash | 300,000 | 0x1cfd4158u / 0x760e7c16u / 0xe5abda98u | valid |
| 10 | 2026-12-11T09:01:08Z | spmc | 4 | aimed | flash | 300,000 | 0xa36e33a5u / 0x4b5af01cu / 0xceed2dc2u | valid |
| 11 | 2026-12-11T09:02:16Z | mpmc | 4 | aimed | flash | 300,000 | 0xd5323984u / 0xa729e9bau / 0xf54c4fb5u | valid |
| 12 | 2026-12-11T09:02:57Z | mpsc | 1 | random | flash | 1,000,000 | 0x2f952678u / 0x0eadc8fau / 0xa33db391u | valid |
| 13 | 2026-12-11T09:11:31Z | spmc | 1 | random | flash | 1,000,000 | 0x784d2896u / 0xac07e8c4u / 0x78fdcca1u | valid |
| 14 | 2026-12-11T09:17:52Z | mpmc | 1 | random | flash | 1,000,000 | 0x6798b1c0u / 0x679806adu / 0xa0c060bbu | valid |
| 15 | 2026-12-11T09:18:45Z | mpsc | 2 | random | flash | 1,000,000 | 0x629fd39eu / 0x36ff914du / 0x897da10au | valid |
| 16 | 2026-12-11T09:21:48Z | spmc | 2 | random | flash | 1,000,000 | 0xa6f39df0u / 0x6775e362u / 0x939f27d2u | valid |
| 17 | 2026-12-11T09:24:47Z | mpmc | 2 | random | flash | 1,000,000 | 0x3d65f273u / 0x43218e4bu / 0x414037dcu | valid |
| 18 | 2026-12-11T09:25:51Z | mpsc | 3 | aimed | flash | 500,000 | 0x0304fef0u / 0xbf5727f0u / 0x4913896bu | valid |
| 19 | 2026-12-11T09:28:05Z | spmc | 3 | aimed | flash | 500,000 | 0x1e6e8370u / 0xf33af415u / 0x20d10a68u | valid |
| 20 | 2026-12-11T09:30:14Z | mpmc | 3 | aimed | flash | 500,000 | 0x600dd173u / 0x377e930cu / 0x13eb4834u | valid |
| 21 | 2026-12-11T09:31:03Z | mpsc | 4 | aimed | flash | 300,000 | 0x7d5512bbu / 0xd801c3c3u / 0x738db947u | valid |
| 22 | 2026-12-11T09:32:13Z | spmc | 4 | aimed | flash | 300,000 | 0x209c9ea9u / 0x107a11b9u / 0x6d6a2f8fu | valid |
| 23 | 2026-12-11T09:33:21Z | mpmc | 4 | aimed | flash | 300,000 | 0x84a83915u / 0xeeb5bde4u / 0xaaefc932u | valid |
