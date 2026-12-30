# MPSC/SPMC campaign mp-campaign-20261211T200410Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,126 | 8,779,923 | 0 | 621,408 | 4 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpmc | 8 | 5,600,636 | 9,516,481 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,516 | 62,210,125 | 162,349 | 175,040 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpsc | 8 | 5,600,507 | 53,940,184 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,006 | 63,409,418 | 751 | 148,278 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | spmc | 8 | 5,600,003 | 59,655,416 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState, Topology::MPMC | mpmc | aimed | 4 | 2.4 % | 5 of 5 | 3,709 | 4 |
| slot 5 | mpmc | aimed | 4 | 35.8 % | 54 of 58 | 2,438 | 0 |
| control: an SPSC queue with two producers | mpsc | aimed | 4 | 1.9 % | 5 of 5 | 6,524 | 4 |
| slot 10 | mpsc | aimed | 4 | 23.1 % | 54 of 58 | 6,980 | 0 |
| control: an SPSC queue with two consumers | spmc | aimed | 4 | 2.8 % | 16 of 17 | 1,452 | 10 |
| slot 9 | spmc | aimed | 4 | 20.5 % | 65 of 74 | 3,938 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T20:04:10Z | mpsc | 1 | random | flash | 1,000,000 | 0x01a0c25fu / 0xc648ed8fu / 0x9efa743cu | valid |
| 1 | 2026-12-11T20:08:47Z | spmc | 1 | random | flash | 1,000,000 | 0x2589847fu / 0xbb7db42cu / 0x03a1d0e8u | valid |
| 2 | 2026-12-11T20:13:45Z | mpmc | 1 | random | flash | 1,000,000 | 0x4ca17aafu / 0xb05b165du / 0x3eb41676u | valid |
| 3 | 2026-12-11T20:14:37Z | mpsc | 2 | random | flash | 1,000,000 | 0xad31c754u / 0x53686bf5u / 0x7d8654deu | valid |
| 4 | 2026-12-11T20:17:59Z | spmc | 2 | random | flash | 1,000,000 | 0x38c7a40cu / 0x5b3b6f08u / 0xef3a602cu | valid |
| 5 | 2026-12-11T20:21:27Z | mpmc | 2 | random | flash | 1,000,000 | 0x215071edu / 0x025df42fu / 0x42acaa68u | valid |
| 6 | 2026-12-11T20:22:35Z | mpsc | 3 | aimed | flash | 500,000 | 0x5201ca2cu / 0xd57f9e7cu / 0xed9fa483u | valid |
| 7 | 2026-12-11T20:24:33Z | spmc | 3 | aimed | flash | 500,000 | 0xe53cf9c8u / 0xd1646849u / 0x48a40464u | valid |
| 8 | 2026-12-11T20:26:31Z | mpmc | 3 | aimed | flash | 500,000 | 0xd4095906u / 0x3a73ec12u / 0x25e0ce62u | valid |
| 9 | 2026-12-11T20:27:22Z | mpsc | 4 | aimed | flash | 300,000 | 0x2a4141f0u / 0x961787d9u / 0x977a025bu | valid |
| 10 | 2026-12-11T20:28:36Z | spmc | 4 | aimed | flash | 300,000 | 0xa906398eu / 0xa8c38a10u / 0x595fd53eu | valid |
| 11 | 2026-12-11T20:29:50Z | mpmc | 4 | aimed | flash | 300,000 | 0x4c895280u / 0xbc3aaa7du / 0x2d930dfbu | valid |
| 12 | 2026-12-11T20:30:35Z | mpsc | 1 | random | flash | 1,000,000 | 0x0a30035fu / 0x15c44a96u / 0xd0c14496u | valid |
| 13 | 2026-12-11T20:35:12Z | spmc | 1 | random | flash | 1,000,000 | 0x842d12beu / 0x26e8dc5fu / 0xfcfc0727u | valid |
| 14 | 2026-12-11T20:40:10Z | mpmc | 1 | random | flash | 1,000,000 | 0x796f8372u / 0x59500777u / 0x7abeb172u | valid |
| 15 | 2026-12-11T20:41:01Z | mpsc | 2 | random | flash | 1,000,000 | 0x7f89190fu / 0xe15c8b24u / 0x0ddfd634u | valid |
| 16 | 2026-12-11T20:44:24Z | spmc | 2 | random | flash | 1,000,000 | 0xb479e814u / 0x75aaf205u / 0x9315a02cu | valid |
| 17 | 2026-12-11T20:47:52Z | mpmc | 2 | random | flash | 1,000,000 | 0xf624df35u / 0xdf2e7904u / 0x3d7cf959u | valid |
| 18 | 2026-12-11T20:49:00Z | mpsc | 3 | aimed | flash | 500,000 | 0x0b309699u / 0xb5ebf3bau / 0x6d60fe1au | valid |
| 19 | 2026-12-11T20:50:58Z | spmc | 3 | aimed | flash | 500,000 | 0x6fbf07e0u / 0xf44ad27fu / 0xf8456c3fu | valid |
| 20 | 2026-12-11T20:52:56Z | mpmc | 3 | aimed | flash | 500,000 | 0x5508a132u / 0x3ca2f145u / 0x8466a445u | valid |
| 21 | 2026-12-11T20:53:47Z | mpsc | 4 | aimed | flash | 300,000 | 0xb5a83286u / 0xc3f6a401u / 0x972b8c2eu | valid |
| 22 | 2026-12-11T20:55:01Z | spmc | 4 | aimed | flash | 300,000 | 0xb9527986u / 0x81d71dbfu / 0x73ac7507u | valid |
| 23 | 2026-12-11T20:56:14Z | mpmc | 4 | aimed | flash | 300,000 | 0xdacb5dcbu / 0x79d410eeu / 0x442769d0u | valid |
