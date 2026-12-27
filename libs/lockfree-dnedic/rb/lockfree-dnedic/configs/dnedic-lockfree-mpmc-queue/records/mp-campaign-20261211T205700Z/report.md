# MPSC/SPMC campaign mp-campaign-20261211T205700Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| DNedic lockfree mpmc::Queue | mpmc | 8 | 5,600,626 | 9,735,465 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,112 | 8,783,988 | 0 | 620,913 | 4 of 8 |
| DNedic lockfree mpmc::Queue | mpsc | 8 | 5,600,618 | 61,171,866 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,516 | 62,243,710 | 162,272 | 174,979 | 8 of 8 |
| DNedic lockfree mpmc::Queue | spmc | 8 | 5,600,004 | 68,925,237 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,003 | 63,371,532 | 734 | 147,912 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | aimed | 4 | 26.8 % | 32 of 33 | 3,526 | 2 |
| slot 5 | mpmc | aimed | 4 | 35.7 % | 54 of 58 | 2,434 | 0 |
| slot 10 | mpsc | aimed | 4 | 23.1 % | 54 of 58 | 6,944 | 0 |
| slot 4 | mpsc | aimed | 4 | 20.9 % | 31 of 33 | 7,004 | 2 |
| slot 4 | spmc | aimed | 4 | 19.7 % | 40 of 43 | 3,987 | 10 |
| slot 9 | spmc | aimed | 4 | 20.5 % | 65 of 70 | 3,964 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T20:57:01Z | mpsc | 1 | random | flash | 1,000,000 | 0x3bbeb9e6u / 0x44a4484du / 0x7a7bc230u | valid |
| 1 | 2026-12-11T21:01:57Z | spmc | 1 | random | flash | 1,000,000 | 0x3f22efa8u / 0xe17772b6u / 0x04ec22f7u | valid |
| 2 | 2026-12-11T21:07:23Z | mpmc | 1 | random | flash | 1,000,000 | 0x48f921a6u / 0x73aa720du / 0x41721771u | valid |
| 3 | 2026-12-11T21:08:15Z | mpsc | 2 | random | flash | 1,000,000 | 0xff9f48feu / 0x1cb58185u / 0x838ca2a9u | valid |
| 4 | 2026-12-11T21:11:43Z | spmc | 2 | random | flash | 1,000,000 | 0xfaa8b163u / 0xc96cea9du / 0x79fb7eb8u | valid |
| 5 | 2026-12-11T21:15:16Z | mpmc | 2 | random | flash | 1,000,000 | 0x8096c578u / 0xd980bd93u / 0x92058cd0u | valid |
| 6 | 2026-12-11T21:16:25Z | mpsc | 3 | aimed | flash | 500,000 | 0xd559f303u / 0x75bd0d7fu / 0xd8aba275u | valid |
| 7 | 2026-12-11T21:18:26Z | spmc | 3 | aimed | flash | 500,000 | 0xfead8d9au / 0x49682bceu / 0xb3b7044du | valid |
| 8 | 2026-12-11T21:20:27Z | mpmc | 3 | aimed | flash | 500,000 | 0x5d058718u / 0x1f6c04acu / 0x742a3cc2u | valid |
| 9 | 2026-12-11T21:21:20Z | mpsc | 4 | aimed | flash | 300,000 | 0x3627eb23u / 0x16157bb1u / 0xfc2f8184u | valid |
| 10 | 2026-12-11T21:22:35Z | spmc | 4 | aimed | flash | 300,000 | 0x82e9b305u / 0x16cb3a3bu / 0x0b919bfbu | valid |
| 11 | 2026-12-11T21:23:50Z | mpmc | 4 | aimed | flash | 300,000 | 0x8f504200u / 0x83b49445u / 0xc86d5f80u | valid |
| 12 | 2026-12-11T21:24:36Z | mpsc | 1 | random | flash | 1,000,000 | 0xf79330f3u / 0x6c7107feu / 0x9e836cfau | valid |
| 13 | 2026-12-11T21:29:33Z | spmc | 1 | random | flash | 1,000,000 | 0x0ec95851u / 0xa696247du / 0x03eaa44cu | valid |
| 14 | 2026-12-11T21:34:58Z | mpmc | 1 | random | flash | 1,000,000 | 0x9b91f189u / 0x2ee75580u / 0x0162e639u | valid |
| 15 | 2026-12-11T21:35:50Z | mpsc | 2 | random | flash | 1,000,000 | 0x31e39fc0u / 0x785fc6c3u / 0x0ba4357au | valid |
| 16 | 2026-12-11T21:39:18Z | spmc | 2 | random | flash | 1,000,000 | 0x40211709u / 0x8aa4e02du / 0xa1c3ccefu | valid |
| 17 | 2026-12-11T21:42:52Z | mpmc | 2 | random | flash | 1,000,000 | 0x46e35564u / 0xe5a45170u / 0x5112b199u | valid |
| 18 | 2026-12-11T21:44:01Z | mpsc | 3 | aimed | flash | 500,000 | 0x087667ccu / 0xe67636d5u / 0x4cbf739eu | valid |
| 19 | 2026-12-11T21:46:02Z | spmc | 3 | aimed | flash | 500,000 | 0x01968155u / 0xe0ebbdc3u / 0x8e244734u | valid |
| 20 | 2026-12-11T21:48:03Z | mpmc | 3 | aimed | flash | 500,000 | 0x05be1143u / 0x17a3ac77u / 0x7dc4caf4u | valid |
| 21 | 2026-12-11T21:48:56Z | mpsc | 4 | aimed | flash | 300,000 | 0x12f95958u / 0x61ac20ceu / 0x1d863d9fu | valid |
| 22 | 2026-12-11T21:50:11Z | spmc | 4 | aimed | flash | 300,000 | 0xaf7456f6u / 0x69f2687bu / 0x0901c965u | valid |
| 23 | 2026-12-11T21:51:26Z | mpmc | 4 | aimed | flash | 300,000 | 0x50e5a90bu / 0xc53cc0d5u / 0x427d4337u | valid |
