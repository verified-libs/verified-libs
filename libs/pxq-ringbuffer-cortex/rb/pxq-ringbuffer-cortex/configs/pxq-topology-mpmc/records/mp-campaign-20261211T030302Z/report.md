# MPSC/SPMC campaign mp-campaign-20261211T030302Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,047 | 8,276,556 | 0 | 657,511 | 4 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpmc | 8 | 5,600,573 | 8,999,590 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,510 | 41,744,490 | 215,261 | 235,806 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpsc | 8 | 5,600,507 | 37,129,452 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,005 | 42,259,612 | 1,528 | 219,378 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | spmc | 8 | 5,600,057 | 40,170,793 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState, Topology::MPMC | mpmc | aimed | 4 | 5.7 % | 5 of 5 | 6,251 | 4 |
| slot 5 | mpmc | aimed | 4 | 36.8 % | 59 of 62 | 2,380 | 0 |
| control: an SPSC queue with two producers | mpsc | aimed | 4 | 4.2 % | 5 of 5 | 18,005 | 4 |
| slot 10 | mpsc | aimed | 4 | 27.2 % | 59 of 62 | 6,486 | 0 |
| control: an SPSC queue with two consumers | spmc | aimed | 4 | 5.1 % | 17 of 21 | 1,478 | 10 |
| slot 9 | spmc | aimed | 4 | 27.1 % | 71 of 74 | 5,234 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T03:03:02Z | mpsc | 1 | random | flash | 1,000,000 | 0x25a350eeu / 0xc3564534u / 0x2641086bu | valid |
| 1 | 2026-12-11T03:04:24Z | spmc | 1 | random | flash | 1,000,000 | 0x1458e4d6u / 0x75010cb6u / 0x6eb54f60u | valid |
| 2 | 2026-12-11T03:05:50Z | mpmc | 1 | random | flash | 1,000,000 | 0x2f4dec21u / 0x990ce1a6u / 0xb246111eu | valid |
| 3 | 2026-12-11T03:06:23Z | mpsc | 2 | random | flash | 1,000,000 | 0xd45beaeeu / 0x8cf3ae55u / 0x1f832867u | valid |
| 4 | 2026-12-11T03:07:35Z | spmc | 2 | random | flash | 1,000,000 | 0x8f436297u / 0x680cd318u / 0xd8732c1au | valid |
| 5 | 2026-12-11T03:08:48Z | mpmc | 2 | random | flash | 1,000,000 | 0x1b83fd1cu / 0x0f7f531cu / 0x78c13307u | valid |
| 6 | 2026-12-11T03:09:26Z | mpsc | 3 | aimed | flash | 500,000 | 0xcb96f967u / 0x2a598d1bu / 0xba4b5218u | valid |
| 7 | 2026-12-11T03:10:18Z | spmc | 3 | aimed | flash | 500,000 | 0x3b1470deu / 0x3f664607u / 0x5ac7dcd7u | valid |
| 8 | 2026-12-11T03:11:10Z | mpmc | 3 | aimed | flash | 500,000 | 0xb5efa644u / 0x0410feaeu / 0x6e519320u | valid |
| 9 | 2026-12-11T03:11:42Z | mpsc | 4 | aimed | flash | 300,000 | 0x4a7585c5u / 0xd1ae25c2u / 0xd7144b81u | valid |
| 10 | 2026-12-11T03:12:21Z | spmc | 4 | aimed | flash | 300,000 | 0xefb46316u / 0xda508271u / 0x5393f7bbu | valid |
| 11 | 2026-12-11T03:12:59Z | mpmc | 4 | aimed | flash | 300,000 | 0x583844e1u / 0xf689e4d2u / 0xa99773eau | valid |
| 12 | 2026-12-11T03:13:30Z | mpsc | 1 | random | flash | 1,000,000 | 0xb3a82d3au / 0xf3e6b1cbu / 0x6cb823a4u | valid |
| 13 | 2026-12-11T03:14:52Z | spmc | 1 | random | flash | 1,000,000 | 0x3dc2f87cu / 0x2bb7a12cu / 0x72723e86u | valid |
| 14 | 2026-12-11T03:16:18Z | mpmc | 1 | random | flash | 1,000,000 | 0x962838f6u / 0x3cc28e48u / 0x078d5d30u | valid |
| 15 | 2026-12-11T03:16:51Z | mpsc | 2 | random | flash | 1,000,000 | 0x95ac62cau / 0x17b821d6u / 0xbda4ea68u | valid |
| 16 | 2026-12-11T03:18:02Z | spmc | 2 | random | flash | 1,000,000 | 0x45ab2816u / 0xb71fe43du / 0xc9ad7c02u | valid |
| 17 | 2026-12-11T03:19:15Z | mpmc | 2 | random | flash | 1,000,000 | 0x6837436cu / 0xeee70687u / 0xd2ac9ff9u | valid |
| 18 | 2026-12-11T03:19:53Z | mpsc | 3 | aimed | flash | 500,000 | 0x28eff3b0u / 0xaa396d63u / 0xa7097408u | valid |
| 19 | 2026-12-11T03:20:45Z | spmc | 3 | aimed | flash | 500,000 | 0x7716cdc9u / 0xcae7c734u / 0x5823c081u | valid |
| 20 | 2026-12-11T03:21:37Z | mpmc | 3 | aimed | flash | 500,000 | 0x752deb0du / 0x2dbc1b77u / 0xe22a08ddu | valid |
| 21 | 2026-12-11T03:22:09Z | mpsc | 4 | aimed | flash | 300,000 | 0x27787d06u / 0xbe791379u / 0xd6c69dffu | valid |
| 22 | 2026-12-11T03:22:48Z | spmc | 4 | aimed | flash | 300,000 | 0x16f39b2fu / 0xcf33a55bu / 0xa38df071u | valid |
| 23 | 2026-12-11T03:23:26Z | mpmc | 4 | aimed | flash | 300,000 | 0x0ec99970u / 0x928a1e0au / 0xd5cce96eu | valid |
