# MPSC/SPMC campaign mp-campaign-20261216T032036Z-heapless-sam-d20-xpro-mp-flash-real-032036

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,121 | 8,496,740 | 0 | 606,403 | 4 of 8 |
| heapless mpmc::Queue (Rust) | mpmc | 8 | 5,600,331 | 9,562,975 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,764 | 62,141,313 | 264,265 | 289,451 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,765 | 68,966,185 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 66,944,506 | 1,527 | 274,389 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,003 | 84,303,941 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpmc | aimed | 4 | 36.2 % | 208 of 221 | 113 | 35 |
| slot 3 | mpmc | aimed | 4 | 42.7 % | 73 of 73 | 2,293 | 0 |
| slot 5 | mpsc | aimed | 4 | 31.8 % | 216 of 216 | 378 | 39 |
| slot 7 | mpsc | aimed | 4 | 35.3 % | 73 of 73 | 3,965 | 0 |
| slot 5 | spmc | aimed | 4 | 31.8 % | 226 of 237 | 297 | 43 |
| slot 6 | spmc | aimed | 4 | 35.6 % | 84 of 86 | 3,426 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T03:20:36Z | mpsc | 1 | random | flash | 1,000,000 | 0xb1c853beu / 0x6cb259e2u / 0x2a9c7e72u | valid |
| 1 | 2026-12-16T03:28:10Z | spmc | 1 | random | flash | 1,000,000 | 0xec824ebfu / 0x1f45d94eu / 0xeb84f822u | valid |
| 2 | 2026-12-16T03:37:16Z | mpmc | 1 | random | flash | 1,000,000 | 0xacc6fff2u / 0xa6612652u / 0xcba52103u | valid |
| 3 | 2026-12-16T03:38:02Z | mpsc | 2 | random | flash | 1,000,000 | 0x708ee64eu / 0x7e0dc333u / 0x75469f2au | valid |
| 4 | 2026-12-16T03:41:29Z | spmc | 2 | random | flash | 1,000,000 | 0xe830419cu / 0xe2a14dcfu / 0xa7ee612fu | valid |
| 5 | 2026-12-16T03:45:05Z | mpmc | 2 | random | flash | 1,000,000 | 0x725e5cb4u / 0x3e8cd510u / 0x6aa0c483u | valid |
| 6 | 2026-12-16T03:46:11Z | mpsc | 3 | aimed | flash | 500,000 | 0x0fee1b5bu / 0x1cf5e8c6u / 0x9413ef02u | valid |
| 7 | 2026-12-16T03:48:08Z | spmc | 3 | aimed | flash | 500,000 | 0x92dfc7c2u / 0xee2a5a83u / 0x71ee5dc7u | valid |
| 8 | 2026-12-16T03:50:04Z | mpmc | 3 | aimed | flash | 500,000 | 0xdfaa4332u / 0xe314ed56u / 0x9b37fd37u | valid |
| 9 | 2026-12-16T03:50:58Z | mpsc | 4 | aimed | flash | 300,000 | 0xdfb08524u / 0x2fefdaebu / 0x9f56a4b6u | valid |
| 10 | 2026-12-16T03:52:13Z | spmc | 4 | aimed | flash | 300,000 | 0x696b5c3au / 0x4c9acc21u / 0xe9114fceu | valid |
| 11 | 2026-12-16T03:53:27Z | mpmc | 4 | aimed | flash | 300,000 | 0x4181469du / 0x1ea12accu / 0x27e60a5fu | valid |
| 12 | 2026-12-16T03:54:04Z | mpsc | 1 | random | flash | 1,000,000 | 0xa1d81637u / 0x2c1ad9bfu / 0x68add7f1u | valid |
| 13 | 2026-12-16T04:01:37Z | spmc | 1 | random | flash | 1,000,000 | 0x44b8d4d1u / 0xaf274468u / 0x78925907u | valid |
| 14 | 2026-12-16T04:10:43Z | mpmc | 1 | random | flash | 1,000,000 | 0xd8b2c57du / 0xffc3b6f9u / 0x0de801adu | valid |
| 15 | 2026-12-16T04:11:29Z | mpsc | 2 | random | flash | 1,000,000 | 0xbe0d235cu / 0xe370d638u / 0xb594cef0u | valid |
| 16 | 2026-12-16T04:14:56Z | spmc | 2 | random | flash | 1,000,000 | 0x44213d03u / 0x8b6073aeu / 0xbcf9a8beu | valid |
| 17 | 2026-12-16T04:18:32Z | mpmc | 2 | random | flash | 1,000,000 | 0xccb573a3u / 0x864c69c5u / 0x28358448u | valid |
| 18 | 2026-12-16T04:19:38Z | mpsc | 3 | aimed | flash | 500,000 | 0x6e05433fu / 0x70a12d14u / 0x2bd8ca7cu | valid |
| 19 | 2026-12-16T04:21:36Z | spmc | 3 | aimed | flash | 500,000 | 0x2ac6e9cau / 0x472d3d6bu / 0x5ed84427u | valid |
| 20 | 2026-12-16T04:23:32Z | mpmc | 3 | aimed | flash | 500,000 | 0x81ec78bau / 0x2a8532d9u / 0x826f9221u | valid |
| 21 | 2026-12-16T04:24:26Z | mpsc | 4 | aimed | flash | 300,000 | 0x5979e8bbu / 0xdd80e389u / 0x11a43853u | valid |
| 22 | 2026-12-16T04:25:41Z | spmc | 4 | aimed | flash | 300,000 | 0xcb1f78a4u / 0x5e7b759bu / 0xdd172249u | valid |
| 23 | 2026-12-16T04:26:55Z | mpmc | 4 | aimed | flash | 300,000 | 0x8517cbb0u / 0xb3dd4b0fu / 0x25e19dd5u | valid |
