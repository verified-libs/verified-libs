# MPSC/SPMC campaign mp-campaign-20261211T134823Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,106 | 8,499,008 | 0 | 606,713 | 4 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpmc | 8 | 5,600,571 | 9,128,115 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,764 | 62,099,855 | 264,311 | 289,554 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpsc | 8 | 5,600,745 | 51,185,100 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,001 | 67,002,298 | 1,598 | 273,643 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | spmc | 8 | 5,600,005 | 58,864,451 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState, Topology::MPMC | mpmc | aimed | 4 | 30.6 % | 10 of 10 | 7,579 | 1 |
| slot 5 | mpmc | aimed | 4 | 42.7 % | 72 of 73 | 2,316 | 0 |
| control: an SPSC queue with two producers | mpsc | aimed | 4 | 20.2 % | 11 of 11 | 12,272 | 0 |
| slot 10 | mpsc | aimed | 4 | 35.3 % | 73 of 73 | 3,952 | 0 |
| control: an SPSC queue with two consumers | spmc | aimed | 4 | 20.9 % | 23 of 27 | 2,792 | 5 |
| slot 9 | spmc | aimed | 4 | 35.7 % | 85 of 86 | 3,420 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T13:48:23Z | mpsc | 1 | random | flash | 1,000,000 | 0x20b5f20eu / 0x5157f067u / 0x01cf8de9u | valid |
| 1 | 2026-12-11T13:54:45Z | spmc | 1 | random | flash | 1,000,000 | 0xb29c2740u / 0x4e1d9eddu / 0x080176ddu | valid |
| 2 | 2026-12-11T14:02:03Z | mpmc | 1 | random | flash | 1,000,000 | 0x29e8c897u / 0xc4f2bd43u / 0x05db967au | valid |
| 3 | 2026-12-11T14:02:52Z | mpsc | 2 | random | flash | 1,000,000 | 0x2e377ec1u / 0x757bc162u / 0x124d202eu | valid |
| 4 | 2026-12-11T14:06:14Z | spmc | 2 | random | flash | 1,000,000 | 0xdbf569b2u / 0x7fb24250u / 0x3a102d3cu | valid |
| 5 | 2026-12-11T14:09:43Z | mpmc | 2 | random | flash | 1,000,000 | 0xf584c5efu / 0x3f708093u / 0x8a70d9d0u | valid |
| 6 | 2026-12-11T14:10:52Z | mpsc | 3 | aimed | flash | 500,000 | 0x23dc27b1u / 0x4c84e30fu / 0xa9a28e87u | valid |
| 7 | 2026-12-11T14:12:46Z | spmc | 3 | aimed | flash | 500,000 | 0x546df204u / 0x0d3b214cu / 0x343848e0u | valid |
| 8 | 2026-12-11T14:14:39Z | mpmc | 3 | aimed | flash | 500,000 | 0x9b704aa7u / 0x71a68a80u / 0xbc8dd143u | valid |
| 9 | 2026-12-11T14:15:34Z | mpsc | 4 | aimed | flash | 300,000 | 0x17e7a0cau / 0xe72d83e9u / 0x1fe6bd18u | valid |
| 10 | 2026-12-11T14:16:49Z | spmc | 4 | aimed | flash | 300,000 | 0xa9b62012u / 0x6618e435u / 0xfb8a6664u | valid |
| 11 | 2026-12-11T14:18:02Z | mpmc | 4 | aimed | flash | 300,000 | 0x8940d0a9u / 0x4e73c960u / 0x0bf2b9b8u | valid |
| 12 | 2026-12-11T14:18:41Z | mpsc | 1 | random | flash | 1,000,000 | 0x72c2bed8u / 0xd0bcf51au / 0x91ed22ccu | valid |
| 13 | 2026-12-11T14:25:02Z | spmc | 1 | random | flash | 1,000,000 | 0xce6a01e0u / 0x518278feu / 0x136fc295u | valid |
| 14 | 2026-12-11T14:32:21Z | mpmc | 1 | random | flash | 1,000,000 | 0x4736c23cu / 0x50b81ac8u / 0x2784b84bu | valid |
| 15 | 2026-12-11T14:33:10Z | mpsc | 2 | random | flash | 1,000,000 | 0xabd43446u / 0xa843e022u / 0xc08b58abu | valid |
| 16 | 2026-12-11T14:36:33Z | spmc | 2 | random | flash | 1,000,000 | 0xd1a22669u / 0xf2534e48u / 0xcfebd0b8u | valid |
| 17 | 2026-12-11T14:40:02Z | mpmc | 2 | random | flash | 1,000,000 | 0xdcf0f6b3u / 0x33a38fa6u / 0x2679631fu | valid |
| 18 | 2026-12-11T14:41:10Z | mpsc | 3 | aimed | flash | 500,000 | 0x2b964bd9u / 0xb422352du / 0xbf392516u | valid |
| 19 | 2026-12-11T14:43:04Z | spmc | 3 | aimed | flash | 500,000 | 0xa8d9be18u / 0xcb214c14u / 0x2d78df25u | valid |
| 20 | 2026-12-11T14:44:57Z | mpmc | 3 | aimed | flash | 500,000 | 0x2a43131cu / 0xc73222d9u / 0x852396f7u | valid |
| 21 | 2026-12-11T14:45:52Z | mpsc | 4 | aimed | flash | 300,000 | 0x5ab02361u / 0x1f91f107u / 0x3d850eecu | valid |
| 22 | 2026-12-11T14:47:06Z | spmc | 4 | aimed | flash | 300,000 | 0xcd63cd32u / 0x0390cc55u / 0x95a99cffu | valid |
| 23 | 2026-12-11T14:48:20Z | mpmc | 4 | aimed | flash | 300,000 | 0xcb00f781u / 0xb4685cc9u / 0xc27fdbd8u | valid |
