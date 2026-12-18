# MPSC/SPMC campaign mp-campaign-20261213T195546Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,031 | 7,506,599 | 0 | 515,595 | 4 of 8 |
| embassy-sync Channel (Rust) | mpmc | 8 | 5,600,550 | 8,683,094 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,499 | 28,703,907 | 191,555 | 204,456 | 8 of 8 |
| embassy-sync Channel (Rust) | mpsc | 8 | 5,600,510 | 32,695,939 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 28,395,165 | 1,298 | 203,072 | 8 of 8 |
| embassy-sync Channel (Rust) | spmc | 8 | 5,600,004 | 34,678,947 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 52.8 % | 25 of 46 | 182 | 65 |
| slot 4 | mpmc | aimed | 4 | 31.0 % | 41 of 64 | 1,891 | 8 |
| slot 7 | mpsc | aimed | 4 | 42.5 % | 25 of 45 | 4,530 | 66 |
| slot 8 | mpsc | aimed | 4 | 20.9 % | 47 of 68 | 4,282 | 4 |
| slot 6 | spmc | aimed | 4 | 42.6 % | 34 of 58 | 1,380 | 71 |
| slot 7 | spmc | aimed | 4 | 22.5 % | 60 of 80 | 2,749 | 10 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T19:55:46Z | mpsc | 1 | random | flash | 1,000,000 | 0x1b743d66u / 0x3d936a40u / 0x3e41e10cu | valid |
| 1 | 2026-12-13T19:56:22Z | spmc | 1 | random | flash | 1,000,000 | 0xa466be9cu / 0x471c0f2eu / 0x20a4c8b0u | valid |
| 2 | 2026-12-13T19:56:58Z | mpmc | 1 | random | flash | 1,000,000 | 0x1801dd62u / 0x3822eef1u / 0xc71255b0u | valid |
| 3 | 2026-12-13T19:57:22Z | mpsc | 2 | random | flash | 1,000,000 | 0xd2480384u / 0x24bb6c00u / 0x9b682e94u | valid |
| 4 | 2026-12-13T19:57:54Z | spmc | 2 | random | flash | 1,000,000 | 0x579306e2u / 0xf76aedb0u / 0x76e2f03fu | valid |
| 5 | 2026-12-13T19:58:27Z | mpmc | 2 | random | flash | 1,000,000 | 0x84969c12u / 0xbb4942e0u / 0xfa7e3331u | valid |
| 6 | 2026-12-13T19:58:52Z | mpsc | 3 | aimed | flash | 500,000 | 0x62b1f4f5u / 0x5787e5bdu / 0x11561835u | valid |
| 7 | 2026-12-13T19:59:19Z | spmc | 3 | aimed | flash | 500,000 | 0x494cbb12u / 0x2c81fc48u / 0xe7a07567u | valid |
| 8 | 2026-12-13T19:59:46Z | mpmc | 3 | aimed | flash | 500,000 | 0x810ed49du / 0xbf0418b1u / 0x128e192cu | valid |
| 9 | 2026-12-13T20:00:09Z | mpsc | 4 | aimed | flash | 300,000 | 0xeebfc8cdu / 0x7756f8e7u / 0xd9baf17fu | valid |
| 10 | 2026-12-13T20:00:34Z | spmc | 4 | aimed | flash | 300,000 | 0x8c19fbbfu / 0xf3b3b074u / 0x5413d98cu | valid |
| 11 | 2026-12-13T20:00:58Z | mpmc | 4 | aimed | flash | 300,000 | 0x46c51c1du / 0x71f34b83u / 0xafe4282fu | valid |
| 12 | 2026-12-13T20:01:20Z | mpsc | 1 | random | flash | 1,000,000 | 0xef60456eu / 0x932e9c96u / 0x25c60f58u | valid |
| 13 | 2026-12-13T20:01:56Z | spmc | 1 | random | flash | 1,000,000 | 0x66aa1f7cu / 0xa87a0fc4u / 0x90ead257u | valid |
| 14 | 2026-12-13T20:02:32Z | mpmc | 1 | random | flash | 1,000,000 | 0xd523f2d8u / 0x52f71808u / 0x9a2d428eu | valid |
| 15 | 2026-12-13T20:02:56Z | mpsc | 2 | random | flash | 1,000,000 | 0xb162df47u / 0x00538de7u / 0xdd632818u | valid |
| 16 | 2026-12-13T20:03:28Z | spmc | 2 | random | flash | 1,000,000 | 0x6a3666efu / 0x69d9364fu / 0xc91d3b9cu | valid |
| 17 | 2026-12-13T20:04:01Z | mpmc | 2 | random | flash | 1,000,000 | 0x085c99b7u / 0x956bb6f1u / 0x9d794711u | valid |
| 18 | 2026-12-13T20:04:26Z | mpsc | 3 | aimed | flash | 500,000 | 0xa1ce3704u / 0x2906e2cfu / 0x96b21484u | valid |
| 19 | 2026-12-13T20:04:53Z | spmc | 3 | aimed | flash | 500,000 | 0x65fb6310u / 0x25e40b38u / 0x48919e88u | valid |
| 20 | 2026-12-13T20:05:20Z | mpmc | 3 | aimed | flash | 500,000 | 0x398cd733u / 0x4f388591u / 0xdd35363fu | valid |
| 21 | 2026-12-13T20:05:44Z | mpsc | 4 | aimed | flash | 300,000 | 0x278c20e7u / 0x9de9d053u / 0x0cdf1e18u | valid |
| 22 | 2026-12-13T20:06:08Z | spmc | 4 | aimed | flash | 300,000 | 0x7d7508d1u / 0xb27f06adu / 0x8e644a37u | valid |
| 23 | 2026-12-13T20:06:32Z | mpmc | 4 | aimed | flash | 300,000 | 0xd88932b5u / 0x1d40ca95u / 0xecc1f110u | valid |
