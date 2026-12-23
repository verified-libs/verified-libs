# MPSC/SPMC campaign mp-campaign-20261211T104134Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| FreeRTOS stream buffer in critical sections (C) | mpmc | 8 | 5,600,610 | 9,465,152 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,055 | 7,505,630 | 0 | 515,693 | 4 of 8 |
| FreeRTOS stream buffer in critical sections (C) | mpsc | 8 | 5,600,756 | 39,089,434 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,493 | 28,699,723 | 191,134 | 204,125 | 8 of 8 |
| FreeRTOS stream buffer in critical sections (C) | spmc | 8 | 5,600,002 | 37,986,550 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 28,404,511 | 1,306 | 203,484 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 4 | mpmc | aimed | 4 | 65.6 % | 27 of 37 | 443 | 47 |
| slot 5 | mpmc | aimed | 4 | 31.1 % | 42 of 64 | 1,904 | 8 |
| slot 10 | mpsc | aimed | 4 | 20.9 % | 46 of 68 | 4,438 | 4 |
| slot 8 | mpsc | aimed | 4 | 59.6 % | 25 of 34 | 7,061 | 50 |
| slot 7 | spmc | aimed | 4 | 56.3 % | 33 of 46 | 2,571 | 61 |
| slot 9 | spmc | aimed | 4 | 22.4 % | 58 of 76 | 3,800 | 10 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T10:41:35Z | mpsc | 1 | random | flash | 1,000,000 | 0x07adfde4u / 0xbe77b13bu / 0x41a37313u | valid |
| 1 | 2026-12-11T10:42:12Z | spmc | 1 | random | flash | 1,000,000 | 0x459b290eu / 0x2bb397dau / 0x901556a5u | valid |
| 2 | 2026-12-11T10:42:49Z | mpmc | 1 | random | flash | 1,000,000 | 0x38a480b4u / 0x83518190u / 0x551d9a96u | valid |
| 3 | 2026-12-11T10:43:13Z | mpsc | 2 | random | flash | 1,000,000 | 0x95792153u / 0xe164305cu / 0x29bbf538u | valid |
| 4 | 2026-12-11T10:43:46Z | spmc | 2 | random | flash | 1,000,000 | 0x60a93260u / 0xf8c4ed5fu / 0xffd7a13eu | valid |
| 5 | 2026-12-11T10:44:19Z | mpmc | 2 | random | flash | 1,000,000 | 0xa0405eefu / 0xe25df345u / 0x8ddd3396u | valid |
| 6 | 2026-12-11T10:44:44Z | mpsc | 3 | aimed | flash | 500,000 | 0xd9d113a1u / 0x292c35deu / 0x53b01074u | valid |
| 7 | 2026-12-11T10:45:12Z | spmc | 3 | aimed | flash | 500,000 | 0xf3d1c04bu / 0x76b4f6c7u / 0xadb0b8e5u | valid |
| 8 | 2026-12-11T10:45:39Z | mpmc | 3 | aimed | flash | 500,000 | 0xf2ea4b7bu / 0x81d48b64u / 0xa4e88142u | valid |
| 9 | 2026-12-11T10:46:02Z | mpsc | 4 | aimed | flash | 300,000 | 0xa81ccb93u / 0x171fe965u / 0x2eaa0691u | valid |
| 10 | 2026-12-11T10:46:26Z | spmc | 4 | aimed | flash | 300,000 | 0xa2fe3fbbu / 0xa87aa52du / 0x1b2e40cfu | valid |
| 11 | 2026-12-11T10:46:50Z | mpmc | 4 | aimed | flash | 300,000 | 0x0e597703u / 0x7d6cf24fu / 0xf3dfbd8bu | valid |
| 12 | 2026-12-11T10:47:12Z | mpsc | 1 | random | flash | 1,000,000 | 0x39d32ac1u / 0x000f24fcu / 0x6d6b6398u | valid |
| 13 | 2026-12-11T10:47:50Z | spmc | 1 | random | flash | 1,000,000 | 0x68e9bc29u / 0x182045bfu / 0x9e3c78e0u | valid |
| 14 | 2026-12-11T10:48:27Z | mpmc | 1 | random | flash | 1,000,000 | 0xc4fd4be5u / 0x552e2021u / 0x8c9ea403u | valid |
| 15 | 2026-12-11T10:48:51Z | mpsc | 2 | random | flash | 1,000,000 | 0x46c8a489u / 0xa7b96817u / 0xb8252fbcu | valid |
| 16 | 2026-12-11T10:49:24Z | spmc | 2 | random | flash | 1,000,000 | 0x026469e9u / 0x93e303abu / 0xa052bde2u | valid |
| 17 | 2026-12-11T10:49:57Z | mpmc | 2 | random | flash | 1,000,000 | 0x49bbf5c6u / 0xc3688cbcu / 0x52b3b235u | valid |
| 18 | 2026-12-11T10:50:22Z | mpsc | 3 | aimed | flash | 500,000 | 0x2412c837u / 0xfb4c62b9u / 0x438b6172u | valid |
| 19 | 2026-12-11T10:50:49Z | spmc | 3 | aimed | flash | 500,000 | 0x27ffa5b1u / 0x49d3c62cu / 0xa0caa0bcu | valid |
| 20 | 2026-12-11T10:51:16Z | mpmc | 3 | aimed | flash | 500,000 | 0xca473299u / 0x907d8564u / 0x4be6bcaau | valid |
| 21 | 2026-12-11T10:51:40Z | mpsc | 4 | aimed | flash | 300,000 | 0x0ddb6887u / 0x1606df21u / 0xae58203du | valid |
| 22 | 2026-12-11T10:52:04Z | spmc | 4 | aimed | flash | 300,000 | 0x2ea4265bu / 0x9544fc8eu / 0x455c5100u | valid |
| 23 | 2026-12-11T10:52:28Z | mpmc | 4 | aimed | flash | 300,000 | 0x3e711c3bu / 0xc48c141bu / 0x200ca038u | valid |
