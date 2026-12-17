# MPSC/SPMC campaign mp-campaign-20261216T030741Z-heapless-nucleo-g474re-mp-flash-real-030741

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,043 | 8,282,368 | 0 | 665,501 | 4 of 8 |
| heapless mpmc::Queue (Rust) | mpmc | 8 | 5,600,545 | 9,286,194 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,517 | 41,783,901 | 212,217 | 232,641 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,508 | 41,143,707 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,001 | 42,246,851 | 1,506 | 217,524 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,002 | 44,484,170 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpmc | aimed | 4 | 35.9 % | 102 of 139 | 762 | 78 |
| slot 3 | mpmc | aimed | 4 | 36.2 % | 59 of 62 | 2,323 | 0 |
| slot 5 | mpsc | aimed | 4 | 27.8 % | 93 of 125 | 4,313 | 89 |
| slot 7 | mpsc | aimed | 4 | 27.0 % | 59 of 62 | 6,474 | 0 |
| slot 5 | spmc | aimed | 4 | 25.7 % | 89 of 115 | 3,226 | 97 |
| slot 6 | spmc | aimed | 4 | 26.9 % | 71 of 74 | 5,228 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T03:07:41Z | mpsc | 1 | random | flash | 1,000,000 | 0x1f7c9472u / 0x5b7f8a6au / 0x003aa86du | valid |
| 1 | 2026-12-16T03:09:06Z | spmc | 1 | random | flash | 1,000,000 | 0x7c4cefa5u / 0xba06d374u / 0xc69e7a07u | valid |
| 2 | 2026-12-16T03:10:36Z | mpmc | 1 | random | flash | 1,000,000 | 0xd1169cb9u / 0xe2a58231u / 0x74bde8f5u | valid |
| 3 | 2026-12-16T03:11:08Z | mpsc | 2 | random | flash | 1,000,000 | 0x942715b3u / 0xba757277u / 0x0c1d609du | valid |
| 4 | 2026-12-16T03:12:21Z | spmc | 2 | random | flash | 1,000,000 | 0x1b2eae66u / 0xba05e726u / 0x6ed6c9dau | valid |
| 5 | 2026-12-16T03:13:35Z | mpmc | 2 | random | flash | 1,000,000 | 0xcb7149e3u / 0xa13655e7u / 0x7e59a3a1u | valid |
| 6 | 2026-12-16T03:14:13Z | mpsc | 3 | aimed | flash | 500,000 | 0xd416df8eu / 0xe3a198d3u / 0x7f6257ebu | valid |
| 7 | 2026-12-16T03:15:06Z | spmc | 3 | aimed | flash | 500,000 | 0x31ec1712u / 0xee4f37eau / 0x52ebc27bu | valid |
| 8 | 2026-12-16T03:15:59Z | mpmc | 3 | aimed | flash | 500,000 | 0x29a1654eu / 0x6662a847u / 0x075cee30u | valid |
| 9 | 2026-12-16T03:16:31Z | mpsc | 4 | aimed | flash | 300,000 | 0xbf1cf7b3u / 0x6b20f03cu / 0xc41d3a90u | valid |
| 10 | 2026-12-16T03:17:09Z | spmc | 4 | aimed | flash | 300,000 | 0x97349555u / 0xcaf30d75u / 0xc02311f2u | valid |
| 11 | 2026-12-16T03:17:48Z | mpmc | 4 | aimed | flash | 300,000 | 0xde3c7ca0u / 0x53b68a51u / 0xfa186339u | valid |
| 12 | 2026-12-16T03:18:18Z | mpsc | 1 | random | flash | 1,000,000 | 0x0985bd8cu / 0xac51734eu / 0x06b5d142u | valid |
| 13 | 2026-12-16T03:19:43Z | spmc | 1 | random | flash | 1,000,000 | 0x1f2ea427u / 0x17dc9be1u / 0xed153726u | valid |
| 14 | 2026-12-16T03:21:12Z | mpmc | 1 | random | flash | 1,000,000 | 0x64e2c86au / 0x3d649f79u / 0xd3897cb6u | valid |
| 15 | 2026-12-16T03:21:45Z | mpsc | 2 | random | flash | 1,000,000 | 0x1c4d164fu / 0x6bf90568u / 0xb9240baeu | valid |
| 16 | 2026-12-16T03:22:57Z | spmc | 2 | random | flash | 1,000,000 | 0xfb0c113bu / 0x1c2d87b0u / 0xc9c39601u | valid |
| 17 | 2026-12-16T03:24:13Z | mpmc | 2 | random | flash | 1,000,000 | 0x776c31feu / 0x2351c8a7u / 0xc81190e4u | valid |
| 18 | 2026-12-16T03:24:51Z | mpsc | 3 | aimed | flash | 500,000 | 0xf97503d5u / 0xe48fd034u / 0xa8a91d36u | valid |
| 19 | 2026-12-16T03:25:44Z | spmc | 3 | aimed | flash | 500,000 | 0xf9dc44a9u / 0x7c199c45u / 0x5ea75c5bu | valid |
| 20 | 2026-12-16T03:26:37Z | mpmc | 3 | aimed | flash | 500,000 | 0x44cb9fcdu / 0xa0b9a12eu / 0x1888b03eu | valid |
| 21 | 2026-12-16T03:27:09Z | mpsc | 4 | aimed | flash | 300,000 | 0x0b97fa99u / 0xdb447fa0u / 0xcba662f0u | valid |
| 22 | 2026-12-16T03:27:48Z | spmc | 4 | aimed | flash | 300,000 | 0xd39e2ae0u / 0xaca218eau / 0x66eeabb7u | valid |
| 23 | 2026-12-16T03:28:26Z | mpmc | 4 | aimed | flash | 300,000 | 0xef281ff5u / 0xc6ce40a7u / 0xb497f048u | valid |
