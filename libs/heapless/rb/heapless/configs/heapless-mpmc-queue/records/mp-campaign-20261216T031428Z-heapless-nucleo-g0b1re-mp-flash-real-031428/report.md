# MPSC/SPMC campaign mp-campaign-20261216T031428Z-heapless-nucleo-g0b1re-mp-flash-real-031428

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,071 | 8,572,044 | 0 | 688,649 | 4 of 8 |
| heapless mpmc::Queue (Rust) | mpmc | 8 | 5,600,558 | 9,927,291 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,765 | 54,820,154 | 255,081 | 276,371 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,766 | 58,054,617 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,001 | 57,192,009 | 1,536 | 256,419 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,002 | 68,044,804 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpmc | aimed | 4 | 31.9 % | 210 of 220 | 224 | 37 |
| slot 3 | mpmc | aimed | 4 | 38.1 % | 73 of 73 | 2,273 | 0 |
| slot 5 | mpsc | aimed | 4 | 28.2 % | 216 of 221 | 827 | 39 |
| slot 7 | mpsc | aimed | 4 | 31.4 % | 73 of 73 | 7,663 | 0 |
| slot 5 | spmc | aimed | 4 | 28.0 % | 217 of 229 | 840 | 43 |
| slot 6 | spmc | aimed | 4 | 30.0 % | 81 of 86 | 4,164 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T03:14:29Z | mpsc | 1 | random | flash | 1,000,000 | 0x28efc0c5u / 0x19ffd331u / 0xefcede41u | valid |
| 1 | 2026-12-16T03:18:59Z | spmc | 1 | random | flash | 1,000,000 | 0x7b81beacu / 0x54d1080fu / 0xdbdfe666u | valid |
| 2 | 2026-12-16T03:24:10Z | mpmc | 1 | random | flash | 1,000,000 | 0xb00a6c8du / 0x4266ffa4u / 0x4bdfb4fbu | valid |
| 3 | 2026-12-16T03:24:56Z | mpsc | 2 | random | flash | 1,000,000 | 0x1e953bfcu / 0x3b83398du / 0x490c4776u | valid |
| 4 | 2026-12-16T03:27:35Z | spmc | 2 | random | flash | 1,000,000 | 0xf6a81c97u / 0xdacb190bu / 0xda3b6baau | valid |
| 5 | 2026-12-16T03:30:18Z | mpmc | 2 | random | flash | 1,000,000 | 0x7e42561fu / 0x9a8fa8beu / 0xc9b11df4u | valid |
| 6 | 2026-12-16T03:31:19Z | mpsc | 3 | aimed | flash | 500,000 | 0xb480c0c8u / 0xb3b5f789u / 0x16b7609cu | valid |
| 7 | 2026-12-16T03:33:24Z | spmc | 3 | aimed | flash | 500,000 | 0x5ee861f9u / 0x844d398bu / 0x17793207u | valid |
| 8 | 2026-12-16T03:35:30Z | mpmc | 3 | aimed | flash | 500,000 | 0x9ee7bdd1u / 0x1197fcdau / 0x403c9883u | valid |
| 9 | 2026-12-16T03:36:18Z | mpsc | 4 | aimed | flash | 300,000 | 0x08fc923cu / 0xe1f23b62u / 0x5e74f6bbu | valid |
| 10 | 2026-12-16T03:37:24Z | spmc | 4 | aimed | flash | 300,000 | 0xca5122b8u / 0x3abb5ce8u / 0xa867c464u | valid |
| 11 | 2026-12-16T03:38:30Z | mpmc | 4 | aimed | flash | 300,000 | 0x17d26dbfu / 0xcdd3c01fu / 0xf16c5713u | valid |
| 12 | 2026-12-16T03:39:10Z | mpsc | 1 | random | flash | 1,000,000 | 0x9866a7ebu / 0x1ee403cbu / 0xee0f9d47u | valid |
| 13 | 2026-12-16T03:43:40Z | spmc | 1 | random | flash | 1,000,000 | 0x70f0146eu / 0xd7afadafu / 0x18209dedu | valid |
| 14 | 2026-12-16T03:48:51Z | mpmc | 1 | random | flash | 1,000,000 | 0xf26c238bu / 0xb55af909u / 0xdc442c07u | valid |
| 15 | 2026-12-16T03:49:37Z | mpsc | 2 | random | flash | 1,000,000 | 0xc056b026u / 0x225eccaeu / 0xaba57774u | valid |
| 16 | 2026-12-16T03:52:15Z | spmc | 2 | random | flash | 1,000,000 | 0xc6972c4fu / 0x4b5de02cu / 0xb93c502au | valid |
| 17 | 2026-12-16T03:54:59Z | mpmc | 2 | random | flash | 1,000,000 | 0xfaf6b2b5u / 0xfea719a6u / 0x9360f742u | valid |
| 18 | 2026-12-16T03:55:59Z | mpsc | 3 | aimed | flash | 500,000 | 0x71e323c3u / 0xe8c8d17fu / 0x72081b03u | valid |
| 19 | 2026-12-16T03:58:04Z | spmc | 3 | aimed | flash | 500,000 | 0x1fcd8efeu / 0x512a65eeu / 0x3d0c422cu | valid |
| 20 | 2026-12-16T04:00:10Z | mpmc | 3 | aimed | flash | 500,000 | 0x51934cacu / 0x6593a0a2u / 0x53821731u | valid |
| 21 | 2026-12-16T04:00:58Z | mpsc | 4 | aimed | flash | 300,000 | 0x738ee4f8u / 0x5c46cd31u / 0xe7777babu | valid |
| 22 | 2026-12-16T04:02:04Z | spmc | 4 | aimed | flash | 300,000 | 0x2367c3d5u / 0xbd977097u / 0xc17d0739u | valid |
| 23 | 2026-12-16T04:03:10Z | mpmc | 4 | aimed | flash | 300,000 | 0x08cde598u / 0xd156279cu / 0x8f160787u | valid |
