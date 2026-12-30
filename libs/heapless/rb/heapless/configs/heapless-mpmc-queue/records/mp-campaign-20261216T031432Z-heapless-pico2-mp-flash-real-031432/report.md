# MPSC/SPMC campaign mp-campaign-20261216T031432Z-heapless-pico2-mp-flash-real-031432

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,069 | 7,666,507 | 0 | 573,135 | 4 of 8 |
| heapless mpmc::Queue (Rust) | mpmc | 8 | 5,600,540 | 8,683,142 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,512 | 30,744,904 | 126,072 | 134,666 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,513 | 31,218,142 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,003 | 30,643,979 | 914 | 123,588 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,005 | 32,215,352 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpmc | aimed | 4 | 31.8 % | 89 of 134 | 1,222 | 76 |
| slot 3 | mpmc | aimed | 4 | 28.1 % | 54 of 58 | 2,424 | 0 |
| slot 5 | mpsc | aimed | 4 | 20.9 % | 76 of 124 | 1,461 | 81 |
| slot 7 | mpsc | aimed | 4 | 18.0 % | 54 of 58 | 5,535 | 0 |
| slot 5 | spmc | aimed | 4 | 21.4 % | 87 of 135 | 1,431 | 84 |
| slot 6 | spmc | aimed | 4 | 18.8 % | 65 of 70 | 4,492 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T03:14:33Z | mpsc | 1 | random | flash | 1,000,000 | 0x00ceb907u / 0x3c59c997u / 0xb7962322u | valid |
| 1 | 2026-12-16T03:15:46Z | spmc | 1 | random | flash | 1,000,000 | 0x33a6c7dfu / 0x370c22e0u / 0x19f6b410u | valid |
| 2 | 2026-12-16T03:17:01Z | mpmc | 1 | random | flash | 1,000,000 | 0x0be1bea6u / 0xe481eb87u / 0x48447832u | valid |
| 3 | 2026-12-16T03:17:34Z | mpsc | 2 | random | flash | 1,000,000 | 0x16869113u / 0x421f1870u / 0x3559243eu | valid |
| 4 | 2026-12-16T03:18:41Z | spmc | 2 | random | flash | 1,000,000 | 0xa1f04174u / 0xb1a02cdbu / 0x2cb72205u | valid |
| 5 | 2026-12-16T03:19:49Z | mpmc | 2 | random | flash | 1,000,000 | 0x941fc2cbu / 0x408af9acu / 0xf308d2b6u | valid |
| 6 | 2026-12-16T03:20:28Z | mpsc | 3 | aimed | flash | 500,000 | 0x78e218eau / 0x590f1952u / 0xec891d20u | valid |
| 7 | 2026-12-16T03:21:14Z | spmc | 3 | aimed | flash | 500,000 | 0x26caa679u / 0xb1a1f0f5u / 0x9e9d2decu | valid |
| 8 | 2026-12-16T03:22:01Z | mpmc | 3 | aimed | flash | 500,000 | 0x0fd2114eu / 0x629c8f76u / 0x2e809378u | valid |
| 9 | 2026-12-16T03:22:33Z | mpsc | 4 | aimed | flash | 300,000 | 0xf87967fcu / 0xffb3c571u / 0xcf41ca7eu | valid |
| 10 | 2026-12-16T03:23:12Z | spmc | 4 | aimed | flash | 300,000 | 0xf62bbef8u / 0xb9580806u / 0xecf8e6ebu | valid |
| 11 | 2026-12-16T03:23:49Z | mpmc | 4 | aimed | flash | 300,000 | 0xc2ade4e5u / 0x05f5e4fau / 0x40fe53f0u | valid |
| 12 | 2026-12-16T03:24:19Z | mpsc | 1 | random | flash | 1,000,000 | 0xc0df6026u / 0xb1e01782u / 0x8493de05u | valid |
| 13 | 2026-12-16T03:25:32Z | spmc | 1 | random | flash | 1,000,000 | 0x9f5e2f99u / 0x7a855d41u / 0xb9b2eea1u | valid |
| 14 | 2026-12-16T03:26:47Z | mpmc | 1 | random | flash | 1,000,000 | 0xeedbafd9u / 0xfec78f29u / 0xd2af7fd8u | valid |
| 15 | 2026-12-16T03:27:20Z | mpsc | 2 | random | flash | 1,000,000 | 0x667edf31u / 0x6548a7f6u / 0xb00942f4u | valid |
| 16 | 2026-12-16T03:28:27Z | spmc | 2 | random | flash | 1,000,000 | 0x98753a5du / 0x4122c2beu / 0x3d16b4c0u | valid |
| 17 | 2026-12-16T03:29:35Z | mpmc | 2 | random | flash | 1,000,000 | 0x5ff434c2u / 0xa5a5a800u / 0xc5307101u | valid |
| 18 | 2026-12-16T03:30:14Z | mpsc | 3 | aimed | flash | 500,000 | 0x0cff3201u / 0x82dfcaabu / 0xdcbc9ea7u | valid |
| 19 | 2026-12-16T03:31:01Z | spmc | 3 | aimed | flash | 500,000 | 0x9a677c17u / 0x968b02f5u / 0x5213258cu | valid |
| 20 | 2026-12-16T03:31:48Z | mpmc | 3 | aimed | flash | 500,000 | 0x4f1a370bu / 0x84b0f51eu / 0x59c23cd8u | valid |
| 21 | 2026-12-16T03:32:20Z | mpsc | 4 | aimed | flash | 300,000 | 0x712f2cd6u / 0xd69cb92bu / 0x46ea6056u | valid |
| 22 | 2026-12-16T03:32:56Z | spmc | 4 | aimed | flash | 300,000 | 0x5a8ebd82u / 0x7c0b4a21u / 0xc82a255cu | valid |
| 23 | 2026-12-16T03:33:33Z | mpmc | 4 | aimed | flash | 300,000 | 0x59290956u / 0x9f28c542u / 0x963d25c1u | valid |
