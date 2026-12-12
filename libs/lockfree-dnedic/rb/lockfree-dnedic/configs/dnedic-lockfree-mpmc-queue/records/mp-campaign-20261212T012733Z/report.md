# MPSC/SPMC campaign mp-campaign-20261212T012733Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| DNedic lockfree mpmc::Queue | mpmc | 8 | 5,600,557 | 8,665,040 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,051 | 7,665,701 | 0 | 573,682 | 4 of 8 |
| DNedic lockfree mpmc::Queue | mpsc | 8 | 5,600,515 | 30,354,683 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,516 | 30,735,678 | 114,396 | 122,050 | 8 of 8 |
| DNedic lockfree mpmc::Queue | spmc | 8 | 5,600,005 | 31,825,913 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 30,742,167 | 915 | 111,557 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | aimed | 4 | 19.3 % | 32 of 33 | 3,788 | 2 |
| slot 5 | mpmc | aimed | 4 | 28.0 % | 54 of 58 | 2,410 | 0 |
| slot 10 | mpsc | aimed | 4 | 17.9 % | 54 of 58 | 5,538 | 0 |
| slot 4 | mpsc | aimed | 4 | 13.3 % | 31 of 33 | 5,007 | 2 |
| slot 4 | spmc | aimed | 4 | 14.1 % | 41 of 43 | 4,955 | 10 |
| slot 9 | spmc | aimed | 4 | 18.7 % | 65 of 70 | 4,504 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T01:27:33Z | mpsc | 1 | random | flash | 1,000,000 | 0xbd0b9980u / 0x525f36c7u / 0xc4a3dadau | valid |
| 1 | 2026-12-12T01:28:46Z | spmc | 1 | random | flash | 1,000,000 | 0x93da9edbu / 0x8c864709u / 0x23fef866u | valid |
| 2 | 2026-12-12T01:30:01Z | mpmc | 1 | random | flash | 1,000,000 | 0x259816b6u / 0xf490db95u / 0x7197ef9cu | valid |
| 3 | 2026-12-12T01:30:36Z | mpsc | 2 | random | flash | 1,000,000 | 0x5c81a329u / 0xd10a01e1u / 0x4f942060u | valid |
| 4 | 2026-12-12T01:31:43Z | spmc | 2 | random | flash | 1,000,000 | 0x0e7e75bcu / 0xfe5c08f3u / 0x3d12846cu | valid |
| 5 | 2026-12-12T01:32:51Z | mpmc | 2 | random | flash | 1,000,000 | 0x2749b83fu / 0xfd41cc2fu / 0xfd19cbcbu | valid |
| 6 | 2026-12-12T01:33:31Z | mpsc | 3 | aimed | flash | 500,000 | 0xd17432e1u / 0x5cf6bd06u / 0x2ffd072bu | valid |
| 7 | 2026-12-12T01:34:18Z | spmc | 3 | aimed | flash | 500,000 | 0x17b86aa0u / 0x3ec51831u / 0x0750f517u | valid |
| 8 | 2026-12-12T01:35:06Z | mpmc | 3 | aimed | flash | 500,000 | 0x7604d0b0u / 0x52d7d6b6u / 0x491d3ad6u | valid |
| 9 | 2026-12-12T01:35:38Z | mpsc | 4 | aimed | flash | 300,000 | 0xe7bcb8f4u / 0xc48a0a01u / 0x4bd8ba4au | valid |
| 10 | 2026-12-12T01:36:15Z | spmc | 4 | aimed | flash | 300,000 | 0xbbc728f2u / 0x7b8b1022u / 0x50596570u | valid |
| 11 | 2026-12-12T01:36:52Z | mpmc | 4 | aimed | flash | 300,000 | 0xd8c47ae6u / 0xef766f8bu / 0x9221644fu | valid |
| 12 | 2026-12-12T01:37:22Z | mpsc | 1 | random | flash | 1,000,000 | 0x3d485211u / 0x0ff76807u / 0x9b6f570du | valid |
| 13 | 2026-12-12T01:38:35Z | spmc | 1 | random | flash | 1,000,000 | 0x3723de4au / 0xd39a024cu / 0xcf1b5890u | valid |
| 14 | 2026-12-12T01:39:50Z | mpmc | 1 | random | flash | 1,000,000 | 0xd071882du / 0x613970f5u / 0x6eb39694u | valid |
| 15 | 2026-12-12T01:40:24Z | mpsc | 2 | random | flash | 1,000,000 | 0xdb136ce5u / 0x2e26306du / 0x22cdb987u | valid |
| 16 | 2026-12-12T01:41:32Z | spmc | 2 | random | flash | 1,000,000 | 0x3b349e25u / 0xb64c84c5u / 0x2516d603u | valid |
| 17 | 2026-12-12T01:42:40Z | mpmc | 2 | random | flash | 1,000,000 | 0xf4e7dc03u / 0x06cc8f83u / 0xf568cb97u | valid |
| 18 | 2026-12-12T01:43:19Z | mpsc | 3 | aimed | flash | 500,000 | 0xae635e1cu / 0x78a3f291u / 0xf64ba7ddu | valid |
| 19 | 2026-12-12T01:44:07Z | spmc | 3 | aimed | flash | 500,000 | 0x851b1a2eu / 0x01684675u / 0x66d7d540u | valid |
| 20 | 2026-12-12T01:44:54Z | mpmc | 3 | aimed | flash | 500,000 | 0x6d1481cau / 0x9223e942u / 0x083ef6bbu | valid |
| 21 | 2026-12-12T01:45:27Z | mpsc | 4 | aimed | flash | 300,000 | 0xefef2b6eu / 0x26744f42u / 0x8b76cdefu | valid |
| 22 | 2026-12-12T01:46:03Z | spmc | 4 | aimed | flash | 300,000 | 0x6a625affu / 0xd6253318u / 0x40725509u | valid |
| 23 | 2026-12-12T01:46:40Z | mpmc | 4 | aimed | flash | 300,000 | 0xaaa30381u / 0xc243f87fu / 0x0af8184cu | valid |
