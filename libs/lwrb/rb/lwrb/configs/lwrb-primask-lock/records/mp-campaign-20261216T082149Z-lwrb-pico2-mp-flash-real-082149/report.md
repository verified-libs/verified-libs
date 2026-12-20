# MPSC/SPMC campaign mp-campaign-20261216T082149Z-lwrb-pico2-mp-flash-real-082149

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,089 | 7,666,504 | 0 | 573,342 | 4 of 8 |
| lwrb + PRIMASK lock (C) | mpmc | 8 | 5,600,552 | 8,600,240 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,513 | 30,744,985 | 114,359 | 122,123 | 8 of 8 |
| lwrb + PRIMASK lock (C) | mpsc | 8 | 5,600,510 | 30,536,123 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,005 | 30,754,786 | 944 | 111,419 | 8 of 8 |
| lwrb + PRIMASK lock (C) | spmc | 8 | 5,600,003 | 31,244,905 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 27.4 % | 8 of 8 | 3,843 | 0 |
| slot 5 | mpmc | aimed | 4 | 27.9 % | 54 of 58 | 2,423 | 0 |
| slot 10 | mpsc | aimed | 4 | 17.9 % | 54 of 58 | 5,518 | 0 |
| slot 7 | mpsc | aimed | 4 | 18.3 % | 8 of 8 | 7,810 | 0 |
| slot 6 | spmc | aimed | 4 | 18.2 % | 19 of 20 | 2,812 | 6 |
| slot 9 | spmc | aimed | 4 | 18.8 % | 65 of 70 | 4,523 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T08:21:50Z | mpsc | 1 | random | flash | 1,000,000 | 0xf0e144d2u / 0x0567a91au / 0xf1eef6d3u | valid |
| 1 | 2026-12-16T08:23:03Z | spmc | 1 | random | flash | 1,000,000 | 0xda082460u / 0xcca936f1u / 0x16b9d131u | valid |
| 2 | 2026-12-16T08:24:17Z | mpmc | 1 | random | flash | 1,000,000 | 0x995e7c8eu / 0x5785bbb0u / 0x15650330u | valid |
| 3 | 2026-12-16T08:24:50Z | mpsc | 2 | random | flash | 1,000,000 | 0xc68ebb86u / 0xedec51f1u / 0xb0b248b4u | valid |
| 4 | 2026-12-16T08:25:58Z | spmc | 2 | random | flash | 1,000,000 | 0xcfdf834eu / 0x8c4775d5u / 0x901669ecu | valid |
| 5 | 2026-12-16T08:27:05Z | mpmc | 2 | random | flash | 1,000,000 | 0xd78e35d8u / 0x78f45630u / 0xdfc9d103u | valid |
| 6 | 2026-12-16T08:27:44Z | mpsc | 3 | aimed | flash | 500,000 | 0xac556a51u / 0x90decb46u / 0xf2b451edu | valid |
| 7 | 2026-12-16T08:28:30Z | spmc | 3 | aimed | flash | 500,000 | 0x10244b08u / 0x9fce9901u / 0x954938cau | valid |
| 8 | 2026-12-16T08:29:17Z | mpmc | 3 | aimed | flash | 500,000 | 0xfda5db0eu / 0xb19bef6au / 0x8e4344b8u | valid |
| 9 | 2026-12-16T08:29:48Z | mpsc | 4 | aimed | flash | 300,000 | 0x65850b99u / 0x941de665u / 0x2bee3068u | valid |
| 10 | 2026-12-16T08:30:25Z | spmc | 4 | aimed | flash | 300,000 | 0x1e5ca3c3u / 0x929c9e66u / 0xb6e52bbeu | valid |
| 11 | 2026-12-16T08:31:01Z | mpmc | 4 | aimed | flash | 300,000 | 0xafe870a6u / 0x03955159u / 0xf0c6a4f8u | valid |
| 12 | 2026-12-16T08:31:30Z | mpsc | 1 | random | flash | 1,000,000 | 0x844a164cu / 0x1336d49au / 0xb09de6c6u | valid |
| 13 | 2026-12-16T08:32:43Z | spmc | 1 | random | flash | 1,000,000 | 0xe209ad8eu / 0x03dd3617u / 0x057adf00u | valid |
| 14 | 2026-12-16T08:33:57Z | mpmc | 1 | random | flash | 1,000,000 | 0x60d79f70u / 0x13c2aa3fu / 0x17a734d8u | valid |
| 15 | 2026-12-16T08:34:30Z | mpsc | 2 | random | flash | 1,000,000 | 0x0eb9ebd3u / 0xb07aacc0u / 0xdb42b6f5u | valid |
| 16 | 2026-12-16T08:35:37Z | spmc | 2 | random | flash | 1,000,000 | 0x72328db8u / 0xbad44b16u / 0x88ee837du | valid |
| 17 | 2026-12-16T08:36:44Z | mpmc | 2 | random | flash | 1,000,000 | 0x154825efu / 0x12fff0eeu / 0xbcb39472u | valid |
| 18 | 2026-12-16T08:37:23Z | mpsc | 3 | aimed | flash | 500,000 | 0x163604c0u / 0xc247768bu / 0xaf766b97u | valid |
| 19 | 2026-12-16T08:38:09Z | spmc | 3 | aimed | flash | 500,000 | 0xbe3738bau / 0x53063bbdu / 0x22fec131u | valid |
| 20 | 2026-12-16T08:38:56Z | mpmc | 3 | aimed | flash | 500,000 | 0xd1775992u / 0xaa1870d1u / 0xccd7399bu | valid |
| 21 | 2026-12-16T08:39:28Z | mpsc | 4 | aimed | flash | 300,000 | 0xbc615f6eu / 0x1780eaacu / 0x541bf751u | valid |
| 22 | 2026-12-16T08:40:04Z | spmc | 4 | aimed | flash | 300,000 | 0x902d97a1u / 0xb60f6facu / 0x0e5e8ad2u | valid |
| 23 | 2026-12-16T08:40:40Z | mpmc | 4 | aimed | flash | 300,000 | 0x586e46edu / 0x971bf837u / 0x2b0fd813u | valid |
