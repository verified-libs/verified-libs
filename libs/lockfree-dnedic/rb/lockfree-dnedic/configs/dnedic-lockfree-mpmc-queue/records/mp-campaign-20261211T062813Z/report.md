# MPSC/SPMC campaign mp-campaign-20261211T062813Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,068 | 8,572,777 | 0 | 685,167 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,762 | 54,840,177 | 255,783 | 277,252 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 57,252,006 | 1,684 | 256,977 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 5 | mpmc | aimed | 4 | 38.2 % | 73 of 73 | 2,271 | 0 |
| slot 10 | mpsc | aimed | 4 | 31.4 % | 73 of 73 | 7,633 | 0 |
| slot 9 | spmc | aimed | 4 | 30.0 % | 81 of 86 | 4,197 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T06:28:13Z | mpsc | 1 | random | flash | 1,000,000 | 0x3156c40bu / 0x99f7dba0u / 0x53bfa768u | valid |
| 1 | 2026-12-11T06:30:36Z | spmc | 1 | random | flash | 1,000,000 | 0x95f8acd6u / 0x0557114au / 0xe7651491u | valid |
| 2 | 2026-12-11T06:33:08Z | mpmc | 1 | random | flash | 1,000,000 | 0x6d8ae5f2u / 0xd2169d56u / 0x4eb31914u | valid |
| 3 | 2026-12-11T06:33:42Z | mpsc | 2 | random | flash | 1,000,000 | 0x13dea42eu / 0xe3b93874u / 0x8e20377du | valid |
| 4 | 2026-12-11T06:35:12Z | spmc | 2 | random | flash | 1,000,000 | 0x70117bb2u / 0xd8695b3du / 0xa8df6cbfu | valid |
| 5 | 2026-12-11T06:36:42Z | mpmc | 2 | random | flash | 1,000,000 | 0x266ba9cfu / 0xb7057c0fu / 0x2331c5d9u | valid |
| 6 | 2026-12-11T06:37:23Z | mpsc | 3 | aimed | flash | 500,000 | 0x3501ad15u / 0x71cc0c98u / 0x77577fbcu | valid |
| 7 | 2026-12-11T06:38:32Z | spmc | 3 | aimed | flash | 500,000 | 0x44aa0255u / 0xa04aafceu / 0xc35e4e24u | valid |
| 8 | 2026-12-11T06:39:39Z | mpmc | 3 | aimed | flash | 500,000 | 0x803e0a6du / 0x8100f99du / 0x52f8cdecu | valid |
| 9 | 2026-12-11T06:40:09Z | mpsc | 4 | aimed | flash | 300,000 | 0xe5a3c973u / 0xbbaa4845u / 0xfa419d53u | valid |
| 10 | 2026-12-11T06:40:52Z | spmc | 4 | aimed | flash | 300,000 | 0x9db74589u / 0xc1bc0da0u / 0xe48316a9u | valid |
| 11 | 2026-12-11T06:41:33Z | mpmc | 4 | aimed | flash | 300,000 | 0x284911dfu / 0xb7a86eaau / 0x5c40141bu | valid |
| 12 | 2026-12-11T06:42:02Z | mpsc | 1 | random | flash | 1,000,000 | 0xe81ed5dcu / 0xee1e1832u / 0x3b572ff3u | valid |
| 13 | 2026-12-11T06:44:25Z | spmc | 1 | random | flash | 1,000,000 | 0xe635f9b4u / 0x5f87d7e8u / 0x67af35f3u | valid |
| 14 | 2026-12-11T06:46:57Z | mpmc | 1 | random | flash | 1,000,000 | 0x6594eb88u / 0xe21bd5ddu / 0xe4ba6a27u | valid |
| 15 | 2026-12-11T06:47:31Z | mpsc | 2 | random | flash | 1,000,000 | 0xf6b79077u / 0xb79f145au / 0xc8674f2eu | valid |
| 16 | 2026-12-11T06:49:01Z | spmc | 2 | random | flash | 1,000,000 | 0x3d921547u / 0x7ae9cbdfu / 0x7b4fc46fu | valid |
| 17 | 2026-12-11T06:50:31Z | mpmc | 2 | random | flash | 1,000,000 | 0xc08130ebu / 0xfd02b1dfu / 0x5714f848u | valid |
| 18 | 2026-12-11T06:51:12Z | mpsc | 3 | aimed | flash | 500,000 | 0x2af064b2u / 0x9075872du / 0x58ae10ceu | valid |
| 19 | 2026-12-11T06:52:21Z | spmc | 3 | aimed | flash | 500,000 | 0x278fd5a0u / 0xcd9b39fau / 0x708ca035u | valid |
| 20 | 2026-12-11T06:53:27Z | mpmc | 3 | aimed | flash | 500,000 | 0x182d0295u / 0xd5c5c6a4u / 0xb1be55e8u | valid |
| 21 | 2026-12-11T06:53:58Z | mpsc | 4 | aimed | flash | 300,000 | 0x32c9380fu / 0xa20b7f2eu / 0x9afd20e9u | valid |
| 22 | 2026-12-11T06:54:41Z | spmc | 4 | aimed | flash | 300,000 | 0x7be2c0b6u / 0x1ae31506u / 0xd537e808u | valid |
| 23 | 2026-12-11T06:55:22Z | mpmc | 4 | aimed | flash | 300,000 | 0x5f75fadcu / 0xc4173f7bu / 0x4c2ef86bu | valid |
