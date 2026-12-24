# MPSC/SPMC campaign mp-campaign-20261213T181954Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,094 | 8,277,466 | 0 | 644,528 | 4 of 8 |
| embassy-sync Channel (Rust) | mpmc | 8 | 5,600,625 | 9,828,902 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,511 | 41,748,939 | 214,181 | 234,571 | 8 of 8 |
| embassy-sync Channel (Rust) | mpsc | 8 | 5,600,762 | 54,858,686 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 42,278,697 | 1,474 | 217,813 | 8 of 8 |
| embassy-sync Channel (Rust) | spmc | 8 | 5,600,004 | 64,976,693 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 52.9 % | 37 of 46 | 603 | 65 |
| slot 4 | mpmc | aimed | 4 | 36.8 % | 59 of 62 | 2,368 | 0 |
| slot 7 | mpsc | aimed | 4 | 52.2 % | 37 of 45 | 7,713 | 66 |
| slot 8 | mpsc | aimed | 4 | 27.2 % | 59 of 62 | 6,486 | 0 |
| slot 6 | spmc | aimed | 4 | 50.7 % | 39 of 58 | 4,595 | 71 |
| slot 7 | spmc | aimed | 4 | 27.1 % | 71 of 74 | 5,214 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T18:19:54Z | mpsc | 1 | random | flash | 1,000,000 | 0x87a95c0bu / 0x1534d770u / 0x495885c1u | valid |
| 1 | 2026-12-13T18:21:34Z | spmc | 1 | random | flash | 1,000,000 | 0x4cb78e56u / 0x1952111fu / 0x8ec703d6u | valid |
| 2 | 2026-12-13T18:23:26Z | mpmc | 1 | random | flash | 1,000,000 | 0x4f466966u / 0x2f81fbc1u / 0x141e06b0u | valid |
| 3 | 2026-12-13T18:23:59Z | mpsc | 2 | random | flash | 1,000,000 | 0x0c9f70beu / 0xe24edee0u / 0x987db878u | valid |
| 4 | 2026-12-13T18:25:15Z | spmc | 2 | random | flash | 1,000,000 | 0xc68a6040u / 0x529015f0u / 0xf7d7bc7au | valid |
| 5 | 2026-12-13T18:26:33Z | mpmc | 2 | random | flash | 1,000,000 | 0x6651b881u / 0x92dc3e2cu / 0xa91fcef3u | valid |
| 6 | 2026-12-13T18:27:12Z | mpsc | 3 | aimed | flash | 500,000 | 0xeb404cbau / 0x21e09aa2u / 0x1a792af7u | valid |
| 7 | 2026-12-13T18:28:07Z | spmc | 3 | aimed | flash | 500,000 | 0x723ffe57u / 0xe6bf26c5u / 0x039841a5u | valid |
| 8 | 2026-12-13T18:29:03Z | mpmc | 3 | aimed | flash | 500,000 | 0xc292ba68u / 0xdcffedadu / 0x7f5f4a48u | valid |
| 9 | 2026-12-13T18:29:36Z | mpsc | 4 | aimed | flash | 300,000 | 0xe8ae6434u / 0xd075921cu / 0x5d3c8934u | valid |
| 10 | 2026-12-13T18:30:15Z | spmc | 4 | aimed | flash | 300,000 | 0xd515db14u / 0x9e11fea3u / 0x9e57d9e5u | valid |
| 11 | 2026-12-13T18:30:55Z | mpmc | 4 | aimed | flash | 300,000 | 0x559dabe0u / 0x93e0e1d4u / 0xe0afd1e9u | valid |
| 12 | 2026-12-13T18:31:25Z | mpsc | 1 | random | flash | 1,000,000 | 0x8edc4717u / 0x9732d097u / 0xfe1f94d0u | valid |
| 13 | 2026-12-13T18:33:05Z | spmc | 1 | random | flash | 1,000,000 | 0x03fd375bu / 0x30190682u / 0x853093a8u | valid |
| 14 | 2026-12-13T18:34:57Z | mpmc | 1 | random | flash | 1,000,000 | 0x870d994bu / 0xf7cca51au / 0x93df7765u | valid |
| 15 | 2026-12-13T18:35:30Z | mpsc | 2 | random | flash | 1,000,000 | 0xd115d241u / 0x0a4f6a4au / 0x8f2db382u | valid |
| 16 | 2026-12-13T18:36:46Z | spmc | 2 | random | flash | 1,000,000 | 0x21a739e8u / 0x0a7937cfu / 0xce05a3a7u | valid |
| 17 | 2026-12-13T18:38:04Z | mpmc | 2 | random | flash | 1,000,000 | 0xc5175d3fu / 0x025d1207u / 0xd1a386f6u | valid |
| 18 | 2026-12-13T18:38:42Z | mpsc | 3 | aimed | flash | 500,000 | 0xbf5d8971u / 0x2fdb4c06u / 0xae0469aau | valid |
| 19 | 2026-12-13T18:39:38Z | spmc | 3 | aimed | flash | 500,000 | 0xb28ce2cdu / 0x3bfdec55u / 0xa536a931u | valid |
| 20 | 2026-12-13T18:40:34Z | mpmc | 3 | aimed | flash | 500,000 | 0xaf4b0fa3u / 0x289b69f3u / 0x8f41cd43u | valid |
| 21 | 2026-12-13T18:41:07Z | mpsc | 4 | aimed | flash | 300,000 | 0x87eae417u / 0xaf50a237u / 0x7ae265e1u | valid |
| 22 | 2026-12-13T18:41:46Z | spmc | 4 | aimed | flash | 300,000 | 0xb2d7b01cu / 0x1d44fa37u / 0xeee92c8au | valid |
| 23 | 2026-12-13T18:42:26Z | mpmc | 4 | aimed | flash | 300,000 | 0xa7e2c3e9u / 0xf9d21a94u / 0x184f9bddu | valid |
