# MPSC/SPMC campaign mp-campaign-20261216T081818Z-lwrb-sam-d20-xpro-mp-flash-real-081818

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,120 | 8,497,711 | 0 | 607,853 | 3 of 8 |
| lwrb + PRIMASK lock (C) | mpmc | 8 | 5,600,617 | 9,253,537 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,763 | 62,196,307 | 264,634 | 289,890 | 8 of 8 |
| lwrb + PRIMASK lock (C) | mpsc | 8 | 5,600,762 | 57,695,401 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 67,024,425 | 1,552 | 274,857 | 8 of 8 |
| lwrb + PRIMASK lock (C) | spmc | 8 | 5,600,004 | 66,216,607 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 40.0 % | 7 of 7 | 7,083 | 0 |
| slot 5 | mpmc | aimed | 4 | 42.7 % | 73 of 73 | 2,286 | 0 |
| slot 10 | mpsc | aimed | 4 | 35.3 % | 73 of 73 | 3,941 | 0 |
| slot 7 | mpsc | aimed | 4 | 31.8 % | 7 of 7 | 12,120 | 0 |
| slot 6 | spmc | aimed | 4 | 31.0 % | 19 of 20 | 1,440 | 4 |
| slot 9 | spmc | aimed | 4 | 35.6 % | 84 of 86 | 3,424 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T08:18:18Z | mpsc | 1 | random | flash | 1,000,000 | 0x5ee76293u / 0xa5b41103u / 0x99ade68eu | valid |
| 1 | 2026-12-16T08:25:03Z | spmc | 1 | random | flash | 1,000,000 | 0x9de7ed24u / 0x826aa74du / 0xfc0e2a82u | valid |
| 2 | 2026-12-16T08:32:49Z | mpmc | 1 | random | flash | 1,000,000 | 0x24b5f815u / 0xfc6d1d20u / 0x30005734u | valid |
| 3 | 2026-12-16T08:33:35Z | mpsc | 2 | random | flash | 1,000,000 | 0x3f2b6d9du / 0x928c9503u / 0x3c998db5u | valid |
| 4 | 2026-12-16T08:36:57Z | spmc | 2 | random | flash | 1,000,000 | 0x0f1423c4u / 0x6362f8a0u / 0xb7271427u | valid |
| 5 | 2026-12-16T08:40:26Z | mpmc | 2 | random | flash | 1,000,000 | 0xb1e158abu / 0xdb7e8fb6u / 0x72af760fu | valid |
| 6 | 2026-12-16T08:41:31Z | mpsc | 3 | aimed | flash | 500,000 | 0x231acecbu / 0x957a8eddu / 0x5bc1a0fcu | valid |
| 7 | 2026-12-16T08:43:23Z | spmc | 3 | aimed | flash | 500,000 | 0x74e0cd17u / 0x55175168u / 0xfe2f5a05u | valid |
| 8 | 2026-12-16T08:45:13Z | mpmc | 3 | aimed | flash | 500,000 | 0xf84158b9u / 0xd313edbcu / 0xe90974f7u | valid |
| 9 | 2026-12-16T08:46:04Z | mpsc | 4 | aimed | flash | 300,000 | 0x3c6ca28cu / 0x29532736u / 0xaf31a7c3u | valid |
| 10 | 2026-12-16T08:47:16Z | spmc | 4 | aimed | flash | 300,000 | 0x65b41e3cu / 0x7f586b38u / 0x15fa2702u | valid |
| 11 | 2026-12-16T08:48:26Z | mpmc | 4 | aimed | flash | 300,000 | 0x61c8f451u / 0xa386f9f3u / 0x803ea79cu | valid |
| 12 | 2026-12-16T08:49:02Z | mpsc | 1 | random | flash | 1,000,000 | 0x67427e20u / 0xa733434bu / 0xe884e952u | valid |
| 13 | 2026-12-16T08:55:47Z | spmc | 1 | random | flash | 1,000,000 | 0x56350b65u / 0x0a57244au / 0x9e4e9e78u | valid |
| 14 | 2026-12-16T09:03:33Z | mpmc | 1 | random | flash | 1,000,000 | 0xeb6d64fbu / 0xa417c246u / 0x11044cd4u | valid |
| 15 | 2026-12-16T09:04:19Z | mpsc | 2 | random | flash | 1,000,000 | 0x7436ea4bu / 0x3952f571u / 0x2d8bb02eu | valid |
| 16 | 2026-12-16T09:07:41Z | spmc | 2 | random | flash | 1,000,000 | 0x8921cf2au / 0x5330bf5bu / 0xd91a6e0au | valid |
| 17 | 2026-12-16T09:11:10Z | mpmc | 2 | random | flash | 1,000,000 | 0x1df06cb4u / 0xe111d6eau / 0xf789eacau | valid |
| 18 | 2026-12-16T09:12:15Z | mpsc | 3 | aimed | flash | 500,000 | 0xf8c9961eu / 0xcd9790b2u / 0x9d215037u | valid |
| 19 | 2026-12-16T09:14:06Z | spmc | 3 | aimed | flash | 500,000 | 0xdba86bd5u / 0xf918dcc7u / 0x2059f30au | valid |
| 20 | 2026-12-16T09:15:56Z | mpmc | 3 | aimed | flash | 500,000 | 0x784c78c1u / 0x4e496476u / 0x8d7d4af3u | valid |
| 21 | 2026-12-16T09:16:47Z | mpsc | 4 | aimed | flash | 300,000 | 0x27ee08e2u / 0xa1cf558bu / 0x7b299fecu | valid |
| 22 | 2026-12-16T09:17:59Z | spmc | 4 | aimed | flash | 300,000 | 0xb2f67dd5u / 0x48e5264bu / 0x52249edfu | valid |
| 23 | 2026-12-16T09:19:09Z | mpmc | 4 | aimed | flash | 300,000 | 0xbc453ee8u / 0xc25b6e20u / 0x72f95238u | valid |
