# MPSC/SPMC campaign mp-campaign-20261212T091749Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,191 | 8,499,463 | 0 | 604,291 | 4 of 8 |
| embassy-sync Channel (Rust) | mpmc | 8 | 5,600,683 | 9,428,873 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,767 | 62,178,158 | 264,844 | 290,388 | 8 of 8 |
| embassy-sync Channel (Rust) | mpsc | 8 | 5,600,761 | 58,312,121 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,003 | 66,991,853 | 1,550 | 274,864 | 8 of 8 |
| embassy-sync Channel (Rust) | spmc | 8 | 5,600,002 | 79,213,241 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 50.5 % | 188 of 190 | 106 | 34 |
| slot 4 | mpmc | aimed | 4 | 42.7 % | 73 of 73 | 2,298 | 0 |
| slot 7 | mpsc | aimed | 4 | 46.5 % | 189 of 194 | 272 | 35 |
| slot 8 | mpsc | aimed | 4 | 35.3 % | 73 of 73 | 3,968 | 0 |
| slot 6 | spmc | aimed | 4 | 45.8 % | 197 of 208 | 245 | 38 |
| slot 7 | spmc | aimed | 4 | 35.6 % | 84 of 86 | 3,413 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T09:17:49Z | mpsc | 1 | random | flash | 1,000,000 | 0x5256eef5u / 0x666ed414u / 0xa3fd867au | valid |
| 1 | 2026-12-12T09:24:35Z | spmc | 1 | random | flash | 1,000,000 | 0xad65fde6u / 0x675784c2u / 0xdd6a06ecu | valid |
| 2 | 2026-12-12T09:33:19Z | mpmc | 1 | random | flash | 1,000,000 | 0x1d7ca7fbu / 0x3595024bu / 0x7a92ce52u | valid |
| 3 | 2026-12-12T09:34:05Z | mpsc | 2 | random | flash | 1,000,000 | 0xe17a0b28u / 0x1cbe509du / 0x547a8ba7u | valid |
| 4 | 2026-12-12T09:37:28Z | spmc | 2 | random | flash | 1,000,000 | 0x8f124714u / 0x76a640a9u / 0xb2c03db9u | valid |
| 5 | 2026-12-12T09:41:02Z | mpmc | 2 | random | flash | 1,000,000 | 0xc488594fu / 0x96c3a260u / 0xa0001602u | valid |
| 6 | 2026-12-12T09:42:07Z | mpsc | 3 | aimed | flash | 500,000 | 0x0f98668au / 0x8513426fu / 0x4c0f50a7u | valid |
| 7 | 2026-12-12T09:44:04Z | spmc | 3 | aimed | flash | 500,000 | 0x0b10013du / 0xc44644d4u / 0x7931254eu | valid |
| 8 | 2026-12-12T09:45:58Z | mpmc | 3 | aimed | flash | 500,000 | 0x86438c65u / 0xc510a13au / 0x87a15caeu | valid |
| 9 | 2026-12-12T09:46:52Z | mpsc | 4 | aimed | flash | 300,000 | 0xafc30549u / 0x2996d4a9u / 0x5e47361fu | valid |
| 10 | 2026-12-12T09:48:06Z | spmc | 4 | aimed | flash | 300,000 | 0x24b0619fu / 0xa7fd09ddu / 0x66d2b433u | valid |
| 11 | 2026-12-12T09:49:19Z | mpmc | 4 | aimed | flash | 300,000 | 0x3c1af20fu / 0x80cd60beu / 0xd559ac4fu | valid |
| 12 | 2026-12-12T09:49:56Z | mpsc | 1 | random | flash | 1,000,000 | 0x94147100u / 0xfce73afcu / 0x56780dccu | valid |
| 13 | 2026-12-12T09:56:43Z | spmc | 1 | random | flash | 1,000,000 | 0xe21dcabfu / 0x57c55de4u / 0xbd64eaa9u | valid |
| 14 | 2026-12-12T10:05:26Z | mpmc | 1 | random | flash | 1,000,000 | 0x19abb868u / 0xc6160df2u / 0x49290e90u | valid |
| 15 | 2026-12-12T10:06:12Z | mpsc | 2 | random | flash | 1,000,000 | 0xa5cffd0cu / 0xeed7a9d9u / 0xbe5d5e89u | valid |
| 16 | 2026-12-12T10:09:35Z | spmc | 2 | random | flash | 1,000,000 | 0x57c4359du / 0xbfb377adu / 0xabfec14fu | valid |
| 17 | 2026-12-12T10:13:09Z | mpmc | 2 | random | flash | 1,000,000 | 0xaadce4eau / 0x3ae08c87u / 0xd3b04cd1u | valid |
| 18 | 2026-12-12T10:14:15Z | mpsc | 3 | aimed | flash | 500,000 | 0x20caf9fau / 0x5ed8b428u / 0xc60a5f5bu | valid |
| 19 | 2026-12-12T10:16:11Z | spmc | 3 | aimed | flash | 500,000 | 0xc3f03427u / 0x17ace619u / 0xfcf7abf1u | valid |
| 20 | 2026-12-12T10:18:06Z | mpmc | 3 | aimed | flash | 500,000 | 0x07df23a0u / 0x979c4127u / 0x7f5c6385u | valid |
| 21 | 2026-12-12T10:18:59Z | mpsc | 4 | aimed | flash | 300,000 | 0x82300698u / 0x19540222u / 0x267c755bu | valid |
| 22 | 2026-12-12T10:20:14Z | spmc | 4 | aimed | flash | 300,000 | 0x74cc19a6u / 0xa85685d7u / 0x652e95a9u | valid |
| 23 | 2026-12-12T10:21:27Z | mpmc | 4 | aimed | flash | 300,000 | 0x32cf5852u / 0x1994ccc4u / 0x0c10e529u | valid |
