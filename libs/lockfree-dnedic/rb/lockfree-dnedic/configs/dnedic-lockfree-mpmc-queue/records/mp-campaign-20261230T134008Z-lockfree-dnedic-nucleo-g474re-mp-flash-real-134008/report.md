# MPSC/SPMC campaign mp-campaign-20261230T134008Z-lockfree-dnedic-nucleo-g474re-mp-flash-real-134008

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| DNedic lockfree mpmc::Queue | mpmc | 8 | 5,600,564 | 9,775,002 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,084 | 8,284,223 | 0 | 654,292 | 4 of 8 |
| DNedic lockfree mpmc::Queue | mpsc | 8 | 5,600,765 | 45,537,406 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,510 | 41,752,841 | 210,970 | 230,989 | 8 of 8 |
| DNedic lockfree mpmc::Queue | spmc | 8 | 5,600,007 | 50,405,925 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,004 | 42,271,237 | 1,452 | 217,470 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | aimed | 4 | 35.4 % | 64 of 70 | 3,302 | 0 |
| slot 3 | mpmc | aimed | 4 | 36.3 % | 59 of 62 | 2,342 | 0 |
| slot 4 | mpsc | aimed | 4 | 33.3 % | 65 of 68 | 7,992 | 2 |
| slot 7 | mpsc | aimed | 4 | 27.0 % | 59 of 62 | 6,514 | 0 |
| slot 4 | spmc | aimed | 4 | 31.4 % | 66 of 80 | 5,763 | 8 |
| slot 6 | spmc | aimed | 4 | 26.8 % | 71 of 74 | 5,168 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T13:40:08Z | mpsc | 1 | random | flash | 1,000,000 | 0xc21c7691u / 0x1d8a1ef9u / 0x22d4b073u | valid |
| 1 | 2026-12-30T13:41:37Z | spmc | 1 | random | flash | 1,000,000 | 0xbeda4b24u / 0x8a40b877u / 0x24b69286u | valid |
| 2 | 2026-12-30T13:43:12Z | mpmc | 1 | random | flash | 1,000,000 | 0x7a75f7ddu / 0x6b4f2dc1u / 0xa32b630bu | valid |
| 3 | 2026-12-30T13:43:46Z | mpsc | 2 | random | flash | 1,000,000 | 0xd102bc38u / 0xdfe13e81u / 0x888129a8u | valid |
| 4 | 2026-12-30T13:45:01Z | spmc | 2 | random | flash | 1,000,000 | 0xd419d10au / 0x40d6a3f0u / 0xb9743070u | valid |
| 5 | 2026-12-30T13:46:17Z | mpmc | 2 | random | flash | 1,000,000 | 0x0c97b7b5u / 0x1b739631u / 0x815d18e6u | valid |
| 6 | 2026-12-30T13:46:55Z | mpsc | 3 | aimed | flash | 500,000 | 0x7423311du / 0xa4c26639u / 0xd861847eu | valid |
| 7 | 2026-12-30T13:47:49Z | spmc | 3 | aimed | flash | 500,000 | 0x2e5ccc8fu / 0x1927f964u / 0x4f0c1724u | valid |
| 8 | 2026-12-30T13:48:44Z | mpmc | 3 | aimed | flash | 500,000 | 0xd8e0354bu / 0xaaca6f28u / 0xa6b1e876u | valid |
| 9 | 2026-12-30T13:49:16Z | mpsc | 4 | aimed | flash | 300,000 | 0x47129dcbu / 0xbedec667u / 0x6c2734deu | valid |
| 10 | 2026-12-30T13:49:55Z | spmc | 4 | aimed | flash | 300,000 | 0xce7a33c3u / 0xbcd25b4eu / 0x87dc2610u | valid |
| 11 | 2026-12-30T13:50:34Z | mpmc | 4 | aimed | flash | 300,000 | 0xaf50f85fu / 0x9fda880bu / 0xa65c7149u | valid |
| 12 | 2026-12-30T13:51:05Z | mpsc | 1 | random | flash | 1,000,000 | 0x2831c76du / 0xee3776b4u / 0x5440b83bu | valid |
| 13 | 2026-12-30T13:52:34Z | spmc | 1 | random | flash | 1,000,000 | 0xda6dc3a6u / 0x02042766u / 0xe8f612a3u | valid |
| 14 | 2026-12-30T13:54:09Z | mpmc | 1 | random | flash | 1,000,000 | 0x01e5975du / 0xa0b2cf27u / 0x6005e8fcu | valid |
| 15 | 2026-12-30T13:54:43Z | mpsc | 2 | random | flash | 1,000,000 | 0xc046fb57u / 0x154dd4f2u / 0x5628e6bcu | valid |
| 16 | 2026-12-30T13:55:56Z | spmc | 2 | random | flash | 1,000,000 | 0xde58f74bu / 0xa5213925u / 0x27a09ba4u | valid |
| 17 | 2026-12-30T13:57:12Z | mpmc | 2 | random | flash | 1,000,000 | 0x5473ca15u / 0x23b3ce90u / 0xea9acef0u | valid |
| 18 | 2026-12-30T13:57:51Z | mpsc | 3 | aimed | flash | 500,000 | 0x5cf905f0u / 0xb611d73du / 0x9b1cade0u | valid |
| 19 | 2026-12-30T13:58:46Z | spmc | 3 | aimed | flash | 500,000 | 0x7d5cc602u / 0x603d6615u / 0x2e8d1007u | valid |
| 20 | 2026-12-30T13:59:41Z | mpmc | 3 | aimed | flash | 500,000 | 0x7591ce90u / 0x2e366a3eu / 0xe91b52d5u | valid |
| 21 | 2026-12-30T14:00:14Z | mpsc | 4 | aimed | flash | 300,000 | 0x7acea05cu / 0x4594afd0u / 0xb2cba0ccu | valid |
| 22 | 2026-12-30T14:00:53Z | spmc | 4 | aimed | flash | 300,000 | 0xffab42eau / 0x8313bc8cu / 0xcd8aec1au | valid |
| 23 | 2026-12-30T14:01:32Z | mpmc | 4 | aimed | flash | 300,000 | 0x9c243a1fu / 0x83abb346u / 0x2ba2fcb2u | valid |
