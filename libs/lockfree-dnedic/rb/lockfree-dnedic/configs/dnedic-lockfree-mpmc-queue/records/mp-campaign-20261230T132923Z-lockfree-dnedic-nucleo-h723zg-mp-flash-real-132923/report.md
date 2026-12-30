# MPSC/SPMC campaign mp-campaign-20261230T132923Z-lockfree-dnedic-nucleo-h723zg-mp-flash-real-132923

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| DNedic lockfree mpmc::Queue | mpmc | 8 | 5,600,540 | 9,065,402 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,034 | 7,509,154 | 0 | 513,969 | 4 of 8 |
| DNedic lockfree mpmc::Queue | mpsc | 8 | 5,600,763 | 31,854,683 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,500 | 28,703,661 | 191,472 | 204,253 | 8 of 8 |
| DNedic lockfree mpmc::Queue | spmc | 8 | 5,600,002 | 33,275,340 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 28,403,797 | 1,261 | 201,956 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | aimed | 4 | 33.1 % | 45 of 70 | 255 | 0 |
| slot 3 | mpmc | aimed | 4 | 31.0 % | 42 of 64 | 2,473 | 8 |
| slot 4 | mpsc | aimed | 4 | 29.3 % | 44 of 69 | 5,139 | 2 |
| slot 7 | mpsc | aimed | 4 | 20.9 % | 46 of 68 | 4,339 | 4 |
| slot 4 | spmc | aimed | 4 | 28.7 % | 47 of 80 | 2,685 | 8 |
| slot 6 | spmc | aimed | 4 | 22.5 % | 58 of 76 | 3,806 | 10 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T13:29:23Z | mpsc | 1 | random | flash | 1,000,000 | 0x66e300c1u / 0x74af72fbu / 0xb3d6bd7du | valid |
| 1 | 2026-12-30T13:29:57Z | spmc | 1 | random | flash | 1,000,000 | 0xcd9b7322u / 0xcc6a974fu / 0x2bf07364u | valid |
| 2 | 2026-12-30T13:30:33Z | mpmc | 1 | random | flash | 1,000,000 | 0x94f0b839u / 0xfbffd0c7u / 0x52eb9d6du | valid |
| 3 | 2026-12-30T13:30:56Z | mpsc | 2 | random | flash | 1,000,000 | 0xe70b14b8u / 0x61fed7ecu / 0xa9ada00au | valid |
| 4 | 2026-12-30T13:31:28Z | spmc | 2 | random | flash | 1,000,000 | 0x9a9dd23cu / 0x81c7eed1u / 0x74c20d60u | valid |
| 5 | 2026-12-30T13:32:00Z | mpmc | 2 | random | flash | 1,000,000 | 0xba53bdd3u / 0x78bcc75au / 0x49e27f22u | valid |
| 6 | 2026-12-30T13:32:25Z | mpsc | 3 | aimed | flash | 500,000 | 0xafd230dau / 0xbfac706cu / 0x378a6125u | valid |
| 7 | 2026-12-30T13:32:51Z | spmc | 3 | aimed | flash | 500,000 | 0x7135f02du / 0x955db793u / 0xd25ef9d9u | valid |
| 8 | 2026-12-30T13:33:17Z | mpmc | 3 | aimed | flash | 500,000 | 0xe1610a04u / 0x2115f95au / 0x90292045u | valid |
| 9 | 2026-12-30T13:33:40Z | mpsc | 4 | aimed | flash | 300,000 | 0xbe2986c4u / 0xead02e51u / 0x8208a928u | valid |
| 10 | 2026-12-30T13:34:04Z | spmc | 4 | aimed | flash | 300,000 | 0xf00b1e9cu / 0x8457afaau / 0xfbaab507u | valid |
| 11 | 2026-12-30T13:34:27Z | mpmc | 4 | aimed | flash | 300,000 | 0x510e1b42u / 0xf77553c1u / 0x3ca5c5bcu | valid |
| 12 | 2026-12-30T13:34:49Z | mpsc | 1 | random | flash | 1,000,000 | 0x3c5e26ceu / 0x21f6ea83u / 0x96b412ffu | valid |
| 13 | 2026-12-30T13:35:24Z | spmc | 1 | random | flash | 1,000,000 | 0x6dff2a34u / 0x3ba1dca2u / 0x582f9de7u | valid |
| 14 | 2026-12-30T13:35:59Z | mpmc | 1 | random | flash | 1,000,000 | 0x430ae95du / 0x4d71db7fu / 0xd8c9646au | valid |
| 15 | 2026-12-30T13:36:22Z | mpsc | 2 | random | flash | 1,000,000 | 0x5e923e7au / 0xc1c8bda7u / 0x21546f57u | valid |
| 16 | 2026-12-30T13:36:54Z | spmc | 2 | random | flash | 1,000,000 | 0x02e1069du / 0xe304bd31u / 0x43fa5dadu | valid |
| 17 | 2026-12-30T13:37:26Z | mpmc | 2 | random | flash | 1,000,000 | 0x77779cceu / 0xc21315b5u / 0x73e72572u | valid |
| 18 | 2026-12-30T13:37:51Z | mpsc | 3 | aimed | flash | 500,000 | 0xf9195aa3u / 0xb7a3f28fu / 0x84a45186u | valid |
| 19 | 2026-12-30T13:38:17Z | spmc | 3 | aimed | flash | 500,000 | 0xa2138377u / 0xda81ba69u / 0x21902171u | valid |
| 20 | 2026-12-30T13:38:44Z | mpmc | 3 | aimed | flash | 500,000 | 0x4bd9e70cu / 0xae03c512u / 0x48a3f5d4u | valid |
| 21 | 2026-12-30T13:39:07Z | mpsc | 4 | aimed | flash | 300,000 | 0x6e2d1eb4u / 0xf7a4b9b5u / 0x454dd5f4u | valid |
| 22 | 2026-12-30T13:39:30Z | spmc | 4 | aimed | flash | 300,000 | 0xe8579a14u / 0x14bf3d8du / 0xd7c026adu | valid |
| 23 | 2026-12-30T13:39:54Z | mpmc | 4 | aimed | flash | 300,000 | 0x3de8b8b7u / 0xb6fdf95cu / 0xfc9b4e5au | valid |
