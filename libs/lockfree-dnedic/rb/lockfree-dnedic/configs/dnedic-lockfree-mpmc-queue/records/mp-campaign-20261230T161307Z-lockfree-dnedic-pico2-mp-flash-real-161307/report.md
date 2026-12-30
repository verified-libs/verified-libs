# MPSC/SPMC campaign mp-campaign-20261230T161307Z-lockfree-dnedic-pico2-mp-flash-real-161307

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| DNedic lockfree mpmc::Queue | mpmc | 8 | 5,600,561 | 9,063,448 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,071 | 7,666,089 | 0 | 573,506 | 4 of 8 |
| DNedic lockfree mpmc::Queue | mpsc | 8 | 5,600,570 | 32,507,531 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,515 | 30,734,796 | 126,469 | 134,953 | 8 of 8 |
| DNedic lockfree mpmc::Queue | spmc | 8 | 5,600,003 | 34,331,518 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,000 | 30,640,654 | 874 | 123,970 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | aimed | 4 | 39.0 % | 69 of 69 | 3,863 | 0 |
| slot 3 | mpmc | aimed | 4 | 28.1 % | 54 of 58 | 2,440 | 0 |
| slot 4 | mpsc | aimed | 4 | 31.4 % | 68 of 68 | 6,236 | 1 |
| slot 7 | mpsc | aimed | 4 | 18.0 % | 54 of 58 | 5,556 | 0 |
| slot 4 | spmc | aimed | 4 | 31.4 % | 77 of 80 | 6,227 | 7 |
| slot 6 | spmc | aimed | 4 | 18.8 % | 65 of 70 | 4,534 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T16:13:07Z | mpsc | 1 | random | flash | 1,000,000 | 0x9888de27u / 0x032bcf98u / 0x5198b4f5u | valid |
| 1 | 2026-12-30T16:14:21Z | spmc | 1 | random | flash | 1,000,000 | 0x5750fd26u / 0x54f096adu / 0x35f6157fu | valid |
| 2 | 2026-12-30T16:15:38Z | mpmc | 1 | random | flash | 1,000,000 | 0x2f8f3bdfu / 0x5d4246ecu / 0xa4f3ffb0u | valid |
| 3 | 2026-12-30T16:16:11Z | mpsc | 2 | random | flash | 1,000,000 | 0xa5ec1a1fu / 0x7d67eb5du / 0x1dce2fe3u | valid |
| 4 | 2026-12-30T16:17:19Z | spmc | 2 | random | flash | 1,000,000 | 0x8ea27d94u / 0xa33100d4u / 0x319e1c12u | valid |
| 5 | 2026-12-30T16:18:27Z | mpmc | 2 | random | flash | 1,000,000 | 0xa9267402u / 0x8509c10eu / 0x92f5adbeu | valid |
| 6 | 2026-12-30T16:19:06Z | mpsc | 3 | aimed | flash | 500,000 | 0xfe2e297du / 0xc88c0bc1u / 0x14f6e9b0u | valid |
| 7 | 2026-12-30T16:19:53Z | spmc | 3 | aimed | flash | 500,000 | 0x2d8d2355u / 0xb40d3d5cu / 0xd164866eu | valid |
| 8 | 2026-12-30T16:20:40Z | mpmc | 3 | aimed | flash | 500,000 | 0xda3ca1abu / 0xb3805284u / 0x7610d5d4u | valid |
| 9 | 2026-12-30T16:21:12Z | mpsc | 4 | aimed | flash | 300,000 | 0x10b563b7u / 0xcb5e657cu / 0xdbb95868u | valid |
| 10 | 2026-12-30T16:21:48Z | spmc | 4 | aimed | flash | 300,000 | 0xea4ddaa2u / 0x79bc5518u / 0x62fc0737u | valid |
| 11 | 2026-12-30T16:22:25Z | mpmc | 4 | aimed | flash | 300,000 | 0xe9bca099u / 0x4957ac81u / 0x9ad1bb8eu | valid |
| 12 | 2026-12-30T16:22:54Z | mpsc | 1 | random | flash | 1,000,000 | 0x4bd08152u / 0x6cdb1a77u / 0x5c75d99fu | valid |
| 13 | 2026-12-30T16:24:09Z | spmc | 1 | random | flash | 1,000,000 | 0xd30841a6u / 0x7301d784u / 0xa3e756e1u | valid |
| 14 | 2026-12-30T16:25:25Z | mpmc | 1 | random | flash | 1,000,000 | 0xa0cab89eu / 0x7323f37du / 0xa2e172c0u | valid |
| 15 | 2026-12-30T16:25:59Z | mpsc | 2 | random | flash | 1,000,000 | 0xf5cfe666u / 0x1a5b31b0u / 0x3e59e676u | valid |
| 16 | 2026-12-30T16:27:07Z | spmc | 2 | random | flash | 1,000,000 | 0x6919d217u / 0x7e35317bu / 0x6427865fu | valid |
| 17 | 2026-12-30T16:28:15Z | mpmc | 2 | random | flash | 1,000,000 | 0xd91c11eeu / 0xa57bcc44u / 0x030df6d1u | valid |
| 18 | 2026-12-30T16:28:54Z | mpsc | 3 | aimed | flash | 500,000 | 0x961ab497u / 0xe1936d04u / 0x666aeb10u | valid |
| 19 | 2026-12-30T16:29:42Z | spmc | 3 | aimed | flash | 500,000 | 0x59f02851u / 0xba63401cu / 0xde887e27u | valid |
| 20 | 2026-12-30T16:30:29Z | mpmc | 3 | aimed | flash | 500,000 | 0x74b0f9d1u / 0xb2bb4a36u / 0x99d89157u | valid |
| 21 | 2026-12-30T16:31:01Z | mpsc | 4 | aimed | flash | 300,000 | 0x80bf17c3u / 0x11edc395u / 0x40716858u | valid |
| 22 | 2026-12-30T16:31:37Z | spmc | 4 | aimed | flash | 300,000 | 0xafaa7bc4u / 0x9d66f5dau / 0xa5b28a65u | valid |
| 23 | 2026-12-30T16:32:14Z | mpmc | 4 | aimed | flash | 300,000 | 0x0dd8e110u / 0xe3ea52cau / 0xf541392cu | valid |
