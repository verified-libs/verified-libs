# MPSC/SPMC campaign mp-campaign-20261211T101934Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,056 | 7,504,429 | 0 | 515,818 | 4 of 8 |
| heapless mpmc::Queue (Rust) | mpmc | 8 | 5,600,554 | 8,439,611 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,500 | 28,702,331 | 191,659 | 204,561 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,509 | 29,131,951 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 28,394,252 | 1,230 | 202,850 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,006 | 30,710,468 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpmc | aimed | 4 | 37.6 % | 84 of 141 | 70 | 78 |
| slot 5 | mpmc | aimed | 4 | 31.0 % | 43 of 64 | 2,470 | 8 |
| slot 10 | mpsc | aimed | 4 | 20.9 % | 46 of 68 | 4,504 | 4 |
| slot 5 | mpsc | aimed | 4 | 25.2 % | 66 of 124 | 54 | 77 |
| slot 5 | spmc | aimed | 4 | 26.9 % | 74 of 129 | 96 | 97 |
| slot 9 | spmc | aimed | 4 | 22.4 % | 59 of 76 | 3,694 | 10 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T10:19:34Z | mpsc | 1 | random | flash | 1,000,000 | 0x85b4d5fbu / 0x2e412ad4u / 0x728729e5u | valid |
| 1 | 2026-12-11T10:20:09Z | spmc | 1 | random | flash | 1,000,000 | 0xfbd60cb5u / 0xb34b2163u / 0x526446e3u | valid |
| 2 | 2026-12-11T10:20:44Z | mpmc | 1 | random | flash | 1,000,000 | 0x00682a8eu / 0x2d6cd1d2u / 0x0449df10u | valid |
| 3 | 2026-12-11T10:21:07Z | mpsc | 2 | random | flash | 1,000,000 | 0x69bb3fa9u / 0x70ea4251u / 0xe8d230ffu | valid |
| 4 | 2026-12-11T10:21:39Z | spmc | 2 | random | flash | 1,000,000 | 0x2947b25fu / 0xa81bcca3u / 0x0ab315edu | valid |
| 5 | 2026-12-11T10:22:11Z | mpmc | 2 | random | flash | 1,000,000 | 0xca050565u / 0x75b85e2au / 0x3f671729u | valid |
| 6 | 2026-12-11T10:22:36Z | mpsc | 3 | aimed | flash | 500,000 | 0x68308fc0u / 0x42e399adu / 0x20f4221cu | valid |
| 7 | 2026-12-11T10:23:03Z | spmc | 3 | aimed | flash | 500,000 | 0x49208f67u / 0xdbb4efe3u / 0x698cd945u | valid |
| 8 | 2026-12-11T10:23:29Z | mpmc | 3 | aimed | flash | 500,000 | 0x37b613b2u / 0xf85741dcu / 0x5bb41915u | valid |
| 9 | 2026-12-11T10:23:52Z | mpsc | 4 | aimed | flash | 300,000 | 0xb7841055u / 0x9e364e5au / 0x7ba2ecf1u | valid |
| 10 | 2026-12-11T10:24:16Z | spmc | 4 | aimed | flash | 300,000 | 0x8145caf8u / 0xa6c820f0u / 0x7e25f0d0u | valid |
| 11 | 2026-12-11T10:24:39Z | mpmc | 4 | aimed | flash | 300,000 | 0xe40e405au / 0x7ca53024u / 0x62a00df4u | valid |
| 12 | 2026-12-11T10:25:01Z | mpsc | 1 | random | flash | 1,000,000 | 0xaf5a9a9cu / 0xb0f892a4u / 0xaed8a4b4u | valid |
| 13 | 2026-12-11T10:25:36Z | spmc | 1 | random | flash | 1,000,000 | 0xac40525fu / 0x90dfeb73u / 0xf45f67f3u | valid |
| 14 | 2026-12-11T10:26:11Z | mpmc | 1 | random | flash | 1,000,000 | 0xf844e70bu / 0xdf5dee10u / 0x7f36ee6bu | valid |
| 15 | 2026-12-11T10:26:34Z | mpsc | 2 | random | flash | 1,000,000 | 0x85bbcb2bu / 0xfa0173ddu / 0xeac47c32u | valid |
| 16 | 2026-12-11T10:27:07Z | spmc | 2 | random | flash | 1,000,000 | 0xb5aebd7eu / 0x7277d988u / 0x8a8272b7u | valid |
| 17 | 2026-12-11T10:27:40Z | mpmc | 2 | random | flash | 1,000,000 | 0x10bb4d72u / 0xfdefe9dcu / 0xb50188e1u | valid |
| 18 | 2026-12-11T10:28:05Z | mpsc | 3 | aimed | flash | 500,000 | 0x2460ba0eu / 0x0987ab1bu / 0x84f23e2bu | valid |
| 19 | 2026-12-11T10:28:31Z | spmc | 3 | aimed | flash | 500,000 | 0x6de2a8f1u / 0xe243ffb8u / 0x243fc6f8u | valid |
| 20 | 2026-12-11T10:28:58Z | mpmc | 3 | aimed | flash | 500,000 | 0xbf4675e4u / 0x7bad3aa0u / 0xe2f5b387u | valid |
| 21 | 2026-12-11T10:29:21Z | mpsc | 4 | aimed | flash | 300,000 | 0x9c524d1eu / 0xa5479bfcu / 0xbcbdf369u | valid |
| 22 | 2026-12-11T10:29:44Z | spmc | 4 | aimed | flash | 300,000 | 0x15a584ecu / 0x734030e2u / 0xb2bb30b0u | valid |
| 23 | 2026-12-11T10:30:08Z | mpmc | 4 | aimed | flash | 300,000 | 0xf8529f42u / 0xa5ebda5fu / 0x8d3f2ee8u | valid |
