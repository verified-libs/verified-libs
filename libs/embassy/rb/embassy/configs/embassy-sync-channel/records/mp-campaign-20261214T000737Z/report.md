# MPSC/SPMC campaign mp-campaign-20261214T000737Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,076 | 7,667,152 | 0 | 572,836 | 4 of 8 |
| embassy-sync Channel (Rust) | mpmc | 8 | 5,600,570 | 9,321,925 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,513 | 30,753,883 | 114,734 | 122,383 | 8 of 8 |
| embassy-sync Channel (Rust) | mpsc | 8 | 5,600,763 | 41,948,731 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,006 | 30,738,284 | 947 | 111,458 | 8 of 8 |
| embassy-sync Channel (Rust) | spmc | 8 | 5,600,006 | 46,310,917 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 61.8 % | 38 of 43 | 675 | 82 |
| slot 4 | mpmc | aimed | 4 | 28.0 % | 54 of 58 | 2,406 | 0 |
| slot 7 | mpsc | aimed | 4 | 58.7 % | 37 of 42 | 5,996 | 83 |
| slot 8 | mpsc | aimed | 4 | 17.9 % | 54 of 58 | 5,476 | 0 |
| slot 6 | spmc | aimed | 4 | 59.0 % | 48 of 55 | 4,547 | 88 |
| slot 7 | spmc | aimed | 4 | 18.7 % | 65 of 70 | 4,468 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-14T00:07:38Z | mpsc | 1 | random | flash | 1,000,000 | 0x4774d9d2u / 0xc1f1c24bu / 0x46f13efau | valid |
| 1 | 2026-12-14T00:09:04Z | spmc | 1 | random | flash | 1,000,000 | 0x1f4fcec0u / 0x0c58a870u / 0x0c6a7e99u | valid |
| 2 | 2026-12-14T00:10:35Z | mpmc | 1 | random | flash | 1,000,000 | 0xe8f64780u / 0x2226ec2bu / 0xc05a4614u | valid |
| 3 | 2026-12-14T00:11:09Z | mpsc | 2 | random | flash | 1,000,000 | 0x7218bb1fu / 0x25307a56u / 0xb805ac68u | valid |
| 4 | 2026-12-14T00:12:19Z | spmc | 2 | random | flash | 1,000,000 | 0x27684994u / 0xfb668af0u / 0x11f140d4u | valid |
| 5 | 2026-12-14T00:13:31Z | mpmc | 2 | random | flash | 1,000,000 | 0x9686cc0bu / 0x169947f9u / 0x3e4ff24au | valid |
| 6 | 2026-12-14T00:14:10Z | mpsc | 3 | aimed | flash | 500,000 | 0x1bd60745u / 0x7782c2a9u / 0x09cfd3d5u | valid |
| 7 | 2026-12-14T00:15:00Z | spmc | 3 | aimed | flash | 500,000 | 0x8e955c3du / 0x6a546b34u / 0x6a60149eu | valid |
| 8 | 2026-12-14T00:15:49Z | mpmc | 3 | aimed | flash | 500,000 | 0xdbcbf3acu / 0x25a06c90u / 0x270f6b5fu | valid |
| 9 | 2026-12-14T00:16:22Z | mpsc | 4 | aimed | flash | 300,000 | 0xe6dd1aadu / 0xf15038a5u / 0x5541775au | valid |
| 10 | 2026-12-14T00:16:59Z | spmc | 4 | aimed | flash | 300,000 | 0xc2b76806u / 0x0ad99616u / 0x7fcc1892u | valid |
| 11 | 2026-12-14T00:17:36Z | mpmc | 4 | aimed | flash | 300,000 | 0xc969dfcau / 0x2b04c303u / 0xa5367ea8u | valid |
| 12 | 2026-12-14T00:18:06Z | mpsc | 1 | random | flash | 1,000,000 | 0xcf7d30cau / 0x5be600b9u / 0xc042486cu | valid |
| 13 | 2026-12-14T00:19:32Z | spmc | 1 | random | flash | 1,000,000 | 0x89a1baadu / 0xcad10161u / 0x6b43ce9bu | valid |
| 14 | 2026-12-14T00:21:03Z | mpmc | 1 | random | flash | 1,000,000 | 0xf70d5fffu / 0x3abc163cu / 0xfb00420bu | valid |
| 15 | 2026-12-14T00:21:37Z | mpsc | 2 | random | flash | 1,000,000 | 0x4b7f6e2au / 0x1c6446a8u / 0x4a2c2a1au | valid |
| 16 | 2026-12-14T00:22:48Z | spmc | 2 | random | flash | 1,000,000 | 0x09122516u / 0xce62b072u / 0xa19af77bu | valid |
| 17 | 2026-12-14T00:23:59Z | mpmc | 2 | random | flash | 1,000,000 | 0xbcb3b860u / 0x4045a519u / 0x86d05f38u | valid |
| 18 | 2026-12-14T00:24:38Z | mpsc | 3 | aimed | flash | 500,000 | 0x3a54ad7du / 0x090c053cu / 0x7cd3d723u | valid |
| 19 | 2026-12-14T00:25:28Z | spmc | 3 | aimed | flash | 500,000 | 0x46c4d3c7u / 0xac89ae21u / 0x3f70a264u | valid |
| 20 | 2026-12-14T00:26:18Z | mpmc | 3 | aimed | flash | 500,000 | 0x0bb6e063u / 0xbf27f917u / 0x1484e1afu | valid |
| 21 | 2026-12-14T00:26:50Z | mpsc | 4 | aimed | flash | 300,000 | 0x095078f0u / 0x276fabc1u / 0x179c85edu | valid |
| 22 | 2026-12-14T00:27:27Z | spmc | 4 | aimed | flash | 300,000 | 0x6626934cu / 0xd73c9caau / 0xe6a5409cu | valid |
| 23 | 2026-12-14T00:28:04Z | mpmc | 4 | aimed | flash | 300,000 | 0x69111e54u / 0xd3a19707u / 0xf7d8bfd7u | valid |
