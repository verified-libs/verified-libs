# MPSC/SPMC campaign mp-campaign-20261211T152346Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,154 | 8,499,864 | 0 | 606,473 | 4 of 8 |
| heapless mpmc::Queue (Rust) | mpmc | 8 | 5,600,415 | 9,568,696 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,765 | 62,155,790 | 264,604 | 289,571 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,762 | 68,983,779 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,003 | 67,006,936 | 1,603 | 275,593 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,002 | 84,363,776 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpmc | aimed | 4 | 56.5 % | 241 of 256 | 117 | 37 |
| slot 5 | mpmc | aimed | 4 | 42.7 % | 73 of 73 | 2,322 | 0 |
| slot 10 | mpsc | aimed | 4 | 35.2 % | 73 of 73 | 3,929 | 0 |
| slot 5 | mpsc | aimed | 4 | 52.8 % | 247 of 252 | 435 | 41 |
| slot 5 | spmc | aimed | 4 | 51.6 % | 248 of 265 | 410 | 40 |
| slot 9 | spmc | aimed | 4 | 35.7 % | 84 of 86 | 3,437 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T15:23:47Z | mpsc | 1 | random | flash | 1,000,000 | 0xbbbdc0c8u / 0xc45900eau / 0x311b842du | valid |
| 1 | 2026-12-11T15:31:24Z | spmc | 1 | random | flash | 1,000,000 | 0xe019f0ceu / 0x3a1d9e33u / 0x9cc2b111u | valid |
| 2 | 2026-12-11T15:40:34Z | mpmc | 1 | random | flash | 1,000,000 | 0x42958916u / 0x4b1c2351u / 0xb642468au | valid |
| 3 | 2026-12-11T15:41:24Z | mpsc | 2 | random | flash | 1,000,000 | 0x32e14bb2u / 0x3217a18du / 0x92501926u | valid |
| 4 | 2026-12-11T15:44:56Z | spmc | 2 | random | flash | 1,000,000 | 0x7b97f620u / 0x85f954e8u / 0x4aac5137u | valid |
| 5 | 2026-12-11T15:48:36Z | mpmc | 2 | random | flash | 1,000,000 | 0x4db76456u / 0xa105b016u / 0x73756e9au | valid |
| 6 | 2026-12-11T15:49:46Z | mpsc | 3 | aimed | flash | 500,000 | 0x41dc0c71u / 0xcb5d6b79u / 0xa1233155u | valid |
| 7 | 2026-12-11T15:51:48Z | spmc | 3 | aimed | flash | 500,000 | 0x68ae44afu / 0xa522f939u / 0x99f87c77u | valid |
| 8 | 2026-12-11T15:53:48Z | mpmc | 3 | aimed | flash | 500,000 | 0xe37b9803u / 0x8a6a8ba4u / 0x070a3b36u | valid |
| 9 | 2026-12-11T15:54:46Z | mpsc | 4 | aimed | flash | 300,000 | 0x9054d111u / 0xefcd19f7u / 0x6bf82c95u | valid |
| 10 | 2026-12-11T15:56:05Z | spmc | 4 | aimed | flash | 300,000 | 0xc440af07u / 0x2eefed5fu / 0x6a2ee054u | valid |
| 11 | 2026-12-11T15:57:23Z | mpmc | 4 | aimed | flash | 300,000 | 0xe9036cb5u / 0xa63f66fdu / 0xbc5fc2f7u | valid |
| 12 | 2026-12-11T15:58:04Z | mpsc | 1 | random | flash | 1,000,000 | 0x3fd36f9cu / 0x74f327a6u / 0x920176e9u | valid |
| 13 | 2026-12-11T16:05:41Z | spmc | 1 | random | flash | 1,000,000 | 0xb22cc65bu / 0xd66a1d72u / 0x8eb9b789u | valid |
| 14 | 2026-12-11T16:14:52Z | mpmc | 1 | random | flash | 1,000,000 | 0x17b8c55fu / 0x8331d064u / 0x35ebc081u | valid |
| 15 | 2026-12-11T16:15:42Z | mpsc | 2 | random | flash | 1,000,000 | 0x0619af6cu / 0xedbffe07u / 0xc00dceceu | valid |
| 16 | 2026-12-11T16:19:14Z | spmc | 2 | random | flash | 1,000,000 | 0x53b40a59u / 0xda18ee03u / 0x600a3555u | valid |
| 17 | 2026-12-11T16:22:54Z | mpmc | 2 | random | flash | 1,000,000 | 0x1ca46a0au / 0x77b573adu / 0x97783393u | valid |
| 18 | 2026-12-11T16:24:04Z | mpsc | 3 | aimed | flash | 500,000 | 0x299d7736u / 0x5628be28u / 0xd7d9b265u | valid |
| 19 | 2026-12-11T16:26:05Z | spmc | 3 | aimed | flash | 500,000 | 0x7fe7149eu / 0xd49489d0u / 0x449af78au | valid |
| 20 | 2026-12-11T16:28:05Z | mpmc | 3 | aimed | flash | 500,000 | 0x08859271u / 0xe1ee7966u / 0xbf6407a2u | valid |
| 21 | 2026-12-11T16:29:03Z | mpsc | 4 | aimed | flash | 300,000 | 0xe435b035u / 0x75ee8054u / 0xcc5fc6a1u | valid |
| 22 | 2026-12-11T16:30:23Z | spmc | 4 | aimed | flash | 300,000 | 0x79e8c3feu / 0x57cca149u / 0x19035c75u | valid |
| 23 | 2026-12-11T16:31:41Z | mpmc | 4 | aimed | flash | 300,000 | 0xaa2df819u / 0xfc6e7fcdu / 0x3860a33eu | valid |
