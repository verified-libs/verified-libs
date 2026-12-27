# MPSC/SPMC campaign mp-campaign-20261211T163223Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,109 | 8,500,996 | 0 | 603,634 | 4 of 8 |
| lwrb + PRIMASK lock (C) | mpmc | 8 | 5,600,594 | 9,256,633 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,766 | 62,137,322 | 265,088 | 290,280 | 8 of 8 |
| lwrb + PRIMASK lock (C) | mpsc | 8 | 5,600,762 | 57,661,780 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,003 | 67,046,283 | 1,547 | 269,829 | 8 of 8 |
| lwrb + PRIMASK lock (C) | spmc | 8 | 5,600,002 | 66,171,479 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 40.0 % | 7 of 7 | 7,103 | 0 |
| slot 5 | mpmc | aimed | 4 | 42.7 % | 73 of 73 | 2,310 | 0 |
| slot 10 | mpsc | aimed | 4 | 35.3 % | 73 of 73 | 3,961 | 0 |
| slot 7 | mpsc | aimed | 4 | 32.1 % | 7 of 7 | 12,201 | 0 |
| slot 6 | spmc | aimed | 4 | 31.0 % | 18 of 20 | 1,442 | 4 |
| slot 9 | spmc | aimed | 4 | 35.6 % | 84 of 86 | 3,414 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T16:32:23Z | mpsc | 1 | random | flash | 1,000,000 | 0x37f1ee71u / 0xdfeb51fbu / 0x9b90e557u | valid |
| 1 | 2026-12-11T16:39:11Z | spmc | 1 | random | flash | 1,000,000 | 0x2143a846u / 0xa1ab7231u / 0xd271b08cu | valid |
| 2 | 2026-12-11T16:47:01Z | mpmc | 1 | random | flash | 1,000,000 | 0x60478128u / 0x2a7d3691u / 0x8421aa90u | valid |
| 3 | 2026-12-11T16:47:51Z | mpsc | 2 | random | flash | 1,000,000 | 0xcd4a233du / 0xb3310250u / 0x0048952bu | valid |
| 4 | 2026-12-11T16:51:17Z | spmc | 2 | random | flash | 1,000,000 | 0xda12b4d6u / 0x1548420au / 0x7f229770u | valid |
| 5 | 2026-12-11T16:54:50Z | mpmc | 2 | random | flash | 1,000,000 | 0x384e0c7bu / 0x088a5bccu / 0xf85ab748u | valid |
| 6 | 2026-12-11T16:55:59Z | mpsc | 3 | aimed | flash | 500,000 | 0xc37d3df5u / 0x830f679eu / 0x1b9e61ecu | valid |
| 7 | 2026-12-11T16:57:55Z | spmc | 3 | aimed | flash | 500,000 | 0xbea33a13u / 0x6c7c2200u / 0x3e147e88u | valid |
| 8 | 2026-12-11T16:59:48Z | mpmc | 3 | aimed | flash | 500,000 | 0xaa8d228du / 0xb29326b3u / 0x73276002u | valid |
| 9 | 2026-12-11T17:00:43Z | mpsc | 4 | aimed | flash | 300,000 | 0xac80bc6au / 0xe2ddd704u / 0xe06d2f37u | valid |
| 10 | 2026-12-11T17:01:59Z | spmc | 4 | aimed | flash | 300,000 | 0xc4c905a1u / 0x4e80db42u / 0x736a2331u | valid |
| 11 | 2026-12-11T17:03:13Z | mpmc | 4 | aimed | flash | 300,000 | 0x1b9401efu / 0xe49841a7u / 0x84065150u | valid |
| 12 | 2026-12-11T17:03:53Z | mpsc | 1 | random | flash | 1,000,000 | 0xa48a6dc3u / 0xf5acf01du / 0x7e6541c8u | valid |
| 13 | 2026-12-11T17:10:42Z | spmc | 1 | random | flash | 1,000,000 | 0x9f2e4976u / 0x831d0ea0u / 0x68bd7ee6u | valid |
| 14 | 2026-12-11T17:18:32Z | mpmc | 1 | random | flash | 1,000,000 | 0x32693164u / 0xcef1c270u / 0xdf61c1bbu | valid |
| 15 | 2026-12-11T17:19:21Z | mpsc | 2 | random | flash | 1,000,000 | 0x04e13953u / 0xc50d99deu / 0x6530556eu | valid |
| 16 | 2026-12-11T17:22:48Z | spmc | 2 | random | flash | 1,000,000 | 0x25a681edu / 0xa4951075u / 0x4fa3f622u | valid |
| 17 | 2026-12-11T17:26:22Z | mpmc | 2 | random | flash | 1,000,000 | 0xc07f82a1u / 0xa9aef107u / 0x38451e8eu | valid |
| 18 | 2026-12-11T17:27:31Z | mpsc | 3 | aimed | flash | 500,000 | 0xcb230cfeu / 0x509b3946u / 0xda9fd2afu | valid |
| 19 | 2026-12-11T17:29:26Z | spmc | 3 | aimed | flash | 500,000 | 0xb25f857au / 0x10ee4c9eu / 0x4d1878d8u | valid |
| 20 | 2026-12-11T17:31:20Z | mpmc | 3 | aimed | flash | 500,000 | 0xf3f1851bu / 0x515bf0cfu / 0xda9af7c2u | valid |
| 21 | 2026-12-11T17:32:16Z | mpsc | 4 | aimed | flash | 300,000 | 0xc3a93309u / 0x4901b9adu / 0x97e8fc4eu | valid |
| 22 | 2026-12-11T17:33:31Z | spmc | 4 | aimed | flash | 300,000 | 0xb02300e1u / 0x032e8556u / 0x51d5fbdcu | valid |
| 23 | 2026-12-11T17:34:46Z | mpmc | 4 | aimed | flash | 300,000 | 0x80ae31aeu / 0xb8d5d14au / 0xafe5356bu | valid |
