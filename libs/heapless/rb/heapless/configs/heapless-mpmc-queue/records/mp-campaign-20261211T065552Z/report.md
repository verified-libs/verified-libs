# MPSC/SPMC campaign mp-campaign-20261211T065552Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,053 | 8,578,547 | 0 | 683,581 | 4 of 8 |
| heapless mpmc::Queue (Rust) | mpmc | 8 | 5,600,540 | 9,930,397 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,764 | 54,844,188 | 255,438 | 276,981 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,761 | 58,081,762 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,003 | 57,228,310 | 1,698 | 256,592 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,004 | 68,077,155 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpmc | aimed | 4 | 49.5 % | 242 of 253 | 225 | 37 |
| slot 5 | mpmc | aimed | 4 | 38.3 % | 73 of 73 | 2,283 | 0 |
| slot 10 | mpsc | aimed | 4 | 31.4 % | 73 of 73 | 7,566 | 0 |
| slot 5 | mpsc | aimed | 4 | 44.6 % | 247 of 252 | 1,410 | 41 |
| slot 5 | spmc | aimed | 4 | 43.9 % | 246 of 260 | 1,366 | 45 |
| slot 9 | spmc | aimed | 4 | 30.0 % | 81 of 86 | 4,135 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T06:55:52Z | mpsc | 1 | random | flash | 1,000,000 | 0xf4beb95fu / 0xd3353d88u / 0x25f1d4fcu | valid |
| 1 | 2026-12-11T07:00:23Z | spmc | 1 | random | flash | 1,000,000 | 0xf63739fbu / 0xce1ff685u / 0x056af05bu | valid |
| 2 | 2026-12-11T07:05:34Z | mpmc | 1 | random | flash | 1,000,000 | 0x528e1adeu / 0x6f642fd2u / 0x140ea878u | valid |
| 3 | 2026-12-11T07:06:21Z | mpsc | 2 | random | flash | 1,000,000 | 0xedf325e5u / 0x1bb08836u / 0xed22ca17u | valid |
| 4 | 2026-12-11T07:09:00Z | spmc | 2 | random | flash | 1,000,000 | 0xc4147c04u / 0x350e9cf7u / 0xa092569au | valid |
| 5 | 2026-12-11T07:11:44Z | mpmc | 2 | random | flash | 1,000,000 | 0xa47eea68u / 0xc44eb32au / 0x36bf82f6u | valid |
| 6 | 2026-12-11T07:12:45Z | mpsc | 3 | aimed | flash | 500,000 | 0xdc69d605u / 0xf37f66d1u / 0x37881f0fu | valid |
| 7 | 2026-12-11T07:14:50Z | spmc | 3 | aimed | flash | 500,000 | 0xb69c3ba6u / 0xbdca4366u / 0x3228f2a1u | valid |
| 8 | 2026-12-11T07:16:57Z | mpmc | 3 | aimed | flash | 500,000 | 0x35849074u / 0x93b621e8u / 0x82cf88f9u | valid |
| 9 | 2026-12-11T07:17:45Z | mpsc | 4 | aimed | flash | 300,000 | 0xf1209b2bu / 0xe6039960u / 0x6579d98du | valid |
| 10 | 2026-12-11T07:18:52Z | spmc | 4 | aimed | flash | 300,000 | 0xab48c8d2u / 0x54cfda48u / 0xc6121683u | valid |
| 11 | 2026-12-11T07:19:58Z | mpmc | 4 | aimed | flash | 300,000 | 0x5d2cb42bu / 0xca403e38u / 0x32acdb42u | valid |
| 12 | 2026-12-11T07:20:38Z | mpsc | 1 | random | flash | 1,000,000 | 0x576ba896u / 0x3a13f8e4u / 0x55cdec9bu | valid |
| 13 | 2026-12-11T07:25:09Z | spmc | 1 | random | flash | 1,000,000 | 0xcccbfd61u / 0x352c3151u / 0x23acc850u | valid |
| 14 | 2026-12-11T07:30:21Z | mpmc | 1 | random | flash | 1,000,000 | 0xf3f140efu / 0xd594860eu / 0xab5fc719u | valid |
| 15 | 2026-12-11T07:31:08Z | mpsc | 2 | random | flash | 1,000,000 | 0xaebba5ebu / 0xa8f8e94bu / 0x3cee6c5du | valid |
| 16 | 2026-12-11T07:33:47Z | spmc | 2 | random | flash | 1,000,000 | 0x03e4f34eu / 0x26c240b4u / 0xf38b7809u | valid |
| 17 | 2026-12-11T07:36:31Z | mpmc | 2 | random | flash | 1,000,000 | 0xb3d71187u / 0xd163ec57u / 0x212c0959u | valid |
| 18 | 2026-12-11T07:37:32Z | mpsc | 3 | aimed | flash | 500,000 | 0x7b205ffbu / 0x29ea8c52u / 0xc99ee070u | valid |
| 19 | 2026-12-11T07:39:37Z | spmc | 3 | aimed | flash | 500,000 | 0xc6457d38u / 0x9303b800u / 0x8b735ad4u | valid |
| 20 | 2026-12-11T07:41:45Z | mpmc | 3 | aimed | flash | 500,000 | 0x1f340f17u / 0xc8076b2cu / 0xf8dfccddu | valid |
| 21 | 2026-12-11T07:42:32Z | mpsc | 4 | aimed | flash | 300,000 | 0xe6b622d3u / 0x1c987b05u / 0xe4947bb2u | valid |
| 22 | 2026-12-11T07:43:39Z | spmc | 4 | aimed | flash | 300,000 | 0xcd082254u / 0xdde74eceu / 0x30dcdb6fu | valid |
| 23 | 2026-12-11T07:44:46Z | mpmc | 4 | aimed | flash | 300,000 | 0xa8029c73u / 0xefe82b20u / 0xc14b31dfu | valid |
