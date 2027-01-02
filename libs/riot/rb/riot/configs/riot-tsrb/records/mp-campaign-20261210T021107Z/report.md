# MPSC/SPMC campaign mp-campaign-20261210T021107Z

Runs: 16; valid: 16; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| RIOT tsrb | mpsc | 8 | 5,600,512 | 40,679,362 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,513 | 41,613,879 | 219,981 | 241,024 | 8 of 8 |
| RIOT tsrb | spmc | 8 | 5,600,002 | 42,820,849 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,005 | 41,604,742 | 1,442 | 226,217 | 8 of 8 |

Control caught: random interrupts 8 of 8 runs; aimed interrupts 8 of 8 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpsc | aimed | 4 | 25.3 % | 23 of 23 | 18,396 | 4 |
| slot 7 | mpsc | aimed | 4 | 27.6 % | 59 of 62 | 6,573 | 0 |
| slot 2 | spmc | aimed | 4 | 23.8 % | 35 of 39 | 6,823 | 10 |
| slot 6 | spmc | aimed | 4 | 27.4 % | 71 of 74 | 5,168 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-10T02:11:07Z | mpsc | 1 | random | flash | 1,000,000 | 0x2c4baf27u / 0xa9346f64u / 0x994e3c21u | valid |
| 1 | 2026-12-10T02:12:32Z | spmc | 1 | random | flash | 1,000,000 | 0x8de24fbau / 0x493cea90u / 0x9eb7d450u | valid |
| 2 | 2026-12-10T02:14:00Z | mpsc | 2 | random | flash | 1,000,000 | 0x83c501e9u / 0x6ae021b9u / 0x9fec7f55u | valid |
| 3 | 2026-12-10T02:15:13Z | spmc | 2 | random | flash | 1,000,000 | 0x7d8c9c23u / 0xd56553edu / 0x0e18a859u | valid |
| 4 | 2026-12-10T02:16:26Z | mpsc | 3 | aimed | flash | 500,000 | 0xed546e00u / 0x5910b671u / 0x433bd4d5u | valid |
| 5 | 2026-12-10T02:17:19Z | spmc | 3 | aimed | flash | 500,000 | 0x3498c165u / 0xdbdb282fu / 0x567b622cu | valid |
| 6 | 2026-12-10T02:18:11Z | mpsc | 4 | aimed | flash | 300,000 | 0x1c77101au / 0xf848c79bu / 0xba10385bu | valid |
| 7 | 2026-12-10T02:18:50Z | spmc | 4 | aimed | flash | 300,000 | 0xa9f993feu / 0x49405a08u / 0xedff1d3bu | valid |
| 8 | 2026-12-10T02:19:29Z | mpsc | 1 | random | flash | 1,000,000 | 0x13d48299u / 0xfdcc13d4u / 0x09e053f7u | valid |
| 9 | 2026-12-10T02:20:54Z | spmc | 1 | random | flash | 1,000,000 | 0xc2ca3f10u / 0xf6b8bbb7u / 0x4e7f6899u | valid |
| 10 | 2026-12-10T02:22:22Z | mpsc | 2 | random | flash | 1,000,000 | 0xc1b8627du / 0xee37c53bu / 0x1d394073u | valid |
| 11 | 2026-12-10T02:23:34Z | spmc | 2 | random | flash | 1,000,000 | 0xc20404b1u / 0x5d8452c1u / 0x79548127u | valid |
| 12 | 2026-12-10T02:24:48Z | mpsc | 3 | aimed | flash | 500,000 | 0x6109f3f5u / 0x23227c71u / 0xbd338b18u | valid |
| 13 | 2026-12-10T02:25:41Z | spmc | 3 | aimed | flash | 500,000 | 0x15aa084bu / 0xd4737ea5u / 0x14b1e46au | valid |
| 14 | 2026-12-10T02:26:34Z | mpsc | 4 | aimed | flash | 300,000 | 0x707e07efu / 0xe6e4ec4du / 0xf399d380u | valid |
| 15 | 2026-12-10T02:27:12Z | spmc | 4 | aimed | flash | 300,000 | 0x11420ebbu / 0x67b8d2c1u / 0x6c5f7009u | valid |
