# MPSC/SPMC campaign mp-campaign-20261210T014754Z

Runs: 16; valid: 16; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,513 | 41,608,520 | 220,668 | 242,074 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpsc | 8 | 5,600,507 | 36,941,201 | 0 | 0 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPSC | mpsc | 8 | 5,600,505 | 36,903,551 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,007 | 41,585,480 | 1,475 | 226,026 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | spmc | 8 | 5,600,002 | 39,351,932 | 0 | 0 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::SPMC | spmc | 8 | 5,600,002 | 39,288,082 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 8 of 8 runs; aimed interrupts 8 of 8 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState, Topology::MPMC | mpsc | aimed | 4 | 4.0 % | 5 of 5 | 17,946 | 4 |
| pxq RingBuffer_PackedState, Topology::MPSC | mpsc | aimed | 4 | 7.9 % | 14 of 18 | 4,738 | 4 |
| slot 7 | mpsc | aimed | 4 | 27.6 % | 59 of 62 | 6,637 | 0 |
| pxq RingBuffer_PackedState, Topology::MPMC | spmc | aimed | 4 | 5.3 % | 17 of 17 | 1,403 | 10 |
| pxq RingBuffer_PackedState, Topology::SPMC | spmc | aimed | 4 | 8.8 % | 25 of 26 | 4,028 | 10 |
| slot 6 | spmc | aimed | 4 | 27.4 % | 71 of 74 | 5,144 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-10T01:47:54Z | mpsc | 1 | random | flash | 1,000,000 | 0x8e9d615au / 0xe67e3e63u / 0xb8691760u | valid |
| 1 | 2026-12-10T01:49:50Z | spmc | 1 | random | flash | 1,000,000 | 0x570ac9ebu / 0x0018c2b5u / 0x2c841faau | valid |
| 2 | 2026-12-10T01:51:51Z | mpsc | 2 | random | flash | 1,000,000 | 0x538ffdf0u / 0xc939e5a5u / 0xf137819bu | valid |
| 3 | 2026-12-10T01:53:33Z | spmc | 2 | random | flash | 1,000,000 | 0x7fdcaa86u / 0x8e4114f4u / 0x98a75f9eu | valid |
| 4 | 2026-12-10T01:55:17Z | mpsc | 3 | aimed | flash | 500,000 | 0xaabd99a4u / 0x3cc7bc50u / 0xda8fee90u | valid |
| 5 | 2026-12-10T01:56:30Z | spmc | 3 | aimed | flash | 500,000 | 0xece9905bu / 0xd7121c29u / 0x48eee7e1u | valid |
| 6 | 2026-12-10T01:57:43Z | mpsc | 4 | aimed | flash | 300,000 | 0xd264e23bu / 0xcbe13b45u / 0x4b4a42b8u | valid |
| 7 | 2026-12-10T01:58:36Z | spmc | 4 | aimed | flash | 300,000 | 0x329b7040u / 0x5cbbcd6fu / 0x641184bau | valid |
| 8 | 2026-12-10T01:59:30Z | mpsc | 1 | random | flash | 1,000,000 | 0xce4c2840u / 0xba1dcdf5u / 0x3d52cad2u | valid |
| 9 | 2026-12-10T02:01:26Z | spmc | 1 | random | flash | 1,000,000 | 0x7d1600d1u / 0xb81a015au / 0xd26d4079u | valid |
| 10 | 2026-12-10T02:03:27Z | mpsc | 2 | random | flash | 1,000,000 | 0xa7c9e7e3u / 0x24af3a6du / 0xa9332a74u | valid |
| 11 | 2026-12-10T02:05:09Z | spmc | 2 | random | flash | 1,000,000 | 0xd3549f02u / 0x543c9d1au / 0x23a805a3u | valid |
| 12 | 2026-12-10T02:06:53Z | mpsc | 3 | aimed | flash | 500,000 | 0x8c67a36fu / 0xa8a1319bu / 0x860af2d5u | valid |
| 13 | 2026-12-10T02:08:06Z | spmc | 3 | aimed | flash | 500,000 | 0x9eec399bu / 0xf44c2270u / 0xd700d1c5u | valid |
| 14 | 2026-12-10T02:09:19Z | mpsc | 4 | aimed | flash | 300,000 | 0x180c0fadu / 0x3e8c951fu / 0x698420f7u | valid |
| 15 | 2026-12-10T02:10:12Z | spmc | 4 | aimed | flash | 300,000 | 0xbcd4c505u / 0x3acb5ba4u / 0x58d751aau | valid |
