# MPSC/SPMC campaign mp-campaign-20261211T042803Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| FreeRTOS stream buffer in critical sections (C) | mpmc | 8 | 5,600,627 | 10,869,334 | 0 | 0 | 2 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,102 | 8,274,741 | 0 | 660,453 | 4 of 8 |
| FreeRTOS stream buffer in critical sections (C) | mpsc | 8 | 5,601,006 | 68,667,413 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,513 | 41,715,325 | 214,485 | 235,191 | 8 of 8 |
| FreeRTOS stream buffer in critical sections (C) | spmc | 8 | 5,600,001 | 60,353,447 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,000 | 42,270,107 | 1,460 | 218,519 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 4 | mpmc | aimed | 4 | 53.4 % | 33 of 34 | 3,794 | 39 |
| slot 5 | mpmc | aimed | 4 | 36.8 % | 59 of 62 | 2,400 | 0 |
| slot 10 | mpsc | aimed | 4 | 27.2 % | 59 of 62 | 6,530 | 0 |
| slot 8 | mpsc | aimed | 4 | 53.6 % | 30 of 31 | 8,909 | 42 |
| slot 7 | spmc | aimed | 4 | 46.3 % | 35 of 43 | 4,520 | 48 |
| slot 9 | spmc | aimed | 4 | 27.1 % | 71 of 74 | 5,082 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T04:28:03Z | mpsc | 1 | random | flash | 1,000,000 | 0x007a278au / 0x93f34cb9u / 0x52471515u | valid |
| 1 | 2026-12-11T04:29:58Z | spmc | 1 | random | flash | 1,000,000 | 0x1f68c2efu / 0x0b518d78u / 0xde1a4010u | valid |
| 2 | 2026-12-11T04:31:45Z | mpmc | 1 | random | flash | 1,000,000 | 0xee5c063du / 0xf79873b3u / 0xc142a4e5u | valid |
| 3 | 2026-12-11T04:32:20Z | mpsc | 2 | random | flash | 1,000,000 | 0x3d7636c2u / 0x1946c837u / 0x48350208u | valid |
| 4 | 2026-12-11T04:33:41Z | spmc | 2 | random | flash | 1,000,000 | 0x518c4f23u / 0x16594dd5u / 0xdc1d843cu | valid |
| 5 | 2026-12-11T04:35:01Z | mpmc | 2 | random | flash | 1,000,000 | 0x29e6cb2bu / 0x3e1e90a7u / 0xc36d7b53u | valid |
| 6 | 2026-12-11T04:35:42Z | mpsc | 3 | aimed | flash | 500,000 | 0xead3ae26u / 0xcce6dfb9u / 0x2e5f46a6u | valid |
| 7 | 2026-12-11T04:36:41Z | spmc | 3 | aimed | flash | 500,000 | 0x38688d4au / 0xf5ba8268u / 0xb3f2cd37u | valid |
| 8 | 2026-12-11T04:37:39Z | mpmc | 3 | aimed | flash | 500,000 | 0xdded78d8u / 0xe4aee371u / 0x2deb72a5u | valid |
| 9 | 2026-12-11T04:38:13Z | mpsc | 4 | aimed | flash | 300,000 | 0x7ad902bcu / 0x11a7b08du / 0xdca9f708u | valid |
| 10 | 2026-12-11T04:38:54Z | spmc | 4 | aimed | flash | 300,000 | 0x8ec61047u / 0x9805b706u / 0x3c381507u | valid |
| 11 | 2026-12-11T04:39:35Z | mpmc | 4 | aimed | flash | 300,000 | 0xa74b9f41u / 0xff68a7ffu / 0xfcf73dc5u | valid |
| 12 | 2026-12-11T04:40:07Z | mpsc | 1 | random | flash | 1,000,000 | 0xa411b863u / 0xa078dd58u / 0xf6f2ec7bu | valid |
| 13 | 2026-12-11T04:42:03Z | spmc | 1 | random | flash | 1,000,000 | 0x4d894bcfu / 0x6f1ef468u / 0xbca70ba8u | valid |
| 14 | 2026-12-11T04:43:50Z | mpmc | 1 | random | flash | 1,000,000 | 0x45dfb5a2u / 0xdb341073u / 0x020f390au | valid |
| 15 | 2026-12-11T04:44:25Z | mpsc | 2 | random | flash | 1,000,000 | 0x831c69f5u / 0x1da3de00u / 0xb47b977cu | valid |
| 16 | 2026-12-11T04:45:46Z | spmc | 2 | random | flash | 1,000,000 | 0x45ef6f16u / 0xe063ca8au / 0x344ce852u | valid |
| 17 | 2026-12-11T04:47:06Z | mpmc | 2 | random | flash | 1,000,000 | 0xfdf6bcd1u / 0x6dad6b70u / 0x6a9f894fu | valid |
| 18 | 2026-12-11T04:47:46Z | mpsc | 3 | aimed | flash | 500,000 | 0x0bb4d806u / 0xb6a8d7afu / 0xa9f3901bu | valid |
| 19 | 2026-12-11T04:48:46Z | spmc | 3 | aimed | flash | 500,000 | 0x78e2181bu / 0x36db132cu / 0xf30242b0u | valid |
| 20 | 2026-12-11T04:49:44Z | mpmc | 3 | aimed | flash | 500,000 | 0xef6331ecu / 0x42a5e6e7u / 0xa3a3910fu | valid |
| 21 | 2026-12-11T04:50:18Z | mpsc | 4 | aimed | flash | 300,000 | 0xa20fb136u / 0xdefd79c3u / 0xfd5913d4u | valid |
| 22 | 2026-12-11T04:50:59Z | spmc | 4 | aimed | flash | 300,000 | 0xb1a6cb9fu / 0xd072caa4u / 0x7e50d4ebu | valid |
| 23 | 2026-12-11T04:51:40Z | mpmc | 4 | aimed | flash | 300,000 | 0x075d0d47u / 0xffd0e5fbu / 0x3e92199au | valid |
