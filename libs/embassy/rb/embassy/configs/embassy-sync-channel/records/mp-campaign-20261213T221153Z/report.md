# MPSC/SPMC campaign mp-campaign-20261213T221153Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,171 | 8,784,029 | 0 | 606,629 | 4 of 8 |
| embassy-sync Channel (Rust) | mpmc | 8 | 5,600,526 | 10,130,746 | 0 | 0 | 2 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,515 | 62,217,228 | 162,210 | 174,985 | 8 of 8 |
| embassy-sync Channel (Rust) | mpsc | 8 | 5,600,762 | 103,475,070 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,000 | 63,392,392 | 769 | 148,201 | 8 of 8 |
| embassy-sync Channel (Rust) | spmc | 8 | 5,600,003 | 130,007,687 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 57.2 % | 39 of 46 | 546 | 65 |
| slot 4 | mpmc | aimed | 4 | 35.7 % | 54 of 58 | 2,438 | 0 |
| slot 7 | mpsc | aimed | 4 | 56.6 % | 38 of 45 | 8,110 | 66 |
| slot 8 | mpsc | aimed | 4 | 23.1 % | 54 of 58 | 7,003 | 0 |
| slot 6 | spmc | aimed | 4 | 53.1 % | 41 of 58 | 4,273 | 74 |
| slot 7 | spmc | aimed | 4 | 20.5 % | 65 of 70 | 3,956 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T22:11:53Z | mpsc | 1 | random | flash | 1,000,000 | 0x573d28b1u / 0x58293dbeu / 0x063c8ddfu | valid |
| 1 | 2026-12-13T22:19:03Z | spmc | 1 | random | flash | 1,000,000 | 0x552ef3c8u / 0x5aa6323bu / 0xc4c98a5cu | valid |
| 2 | 2026-12-13T22:27:55Z | mpmc | 1 | random | flash | 1,000,000 | 0xa955bd21u / 0xc7939b14u / 0xc7063e82u | valid |
| 3 | 2026-12-13T22:28:47Z | mpsc | 2 | random | flash | 1,000,000 | 0xeefad4b6u / 0xc09303b4u / 0xbbdbd60au | valid |
| 4 | 2026-12-13T22:32:33Z | spmc | 2 | random | flash | 1,000,000 | 0xeecbbeedu / 0xaeb4ffc5u / 0xba84a47fu | valid |
| 5 | 2026-12-13T22:36:30Z | mpmc | 2 | random | flash | 1,000,000 | 0xf5dc5edeu / 0xa7bc66e8u / 0xa0e810afu | valid |
| 6 | 2026-12-13T22:37:39Z | mpsc | 3 | aimed | flash | 500,000 | 0xea879752u / 0x98414218u / 0x6658f8cau | valid |
| 7 | 2026-12-13T22:39:48Z | spmc | 3 | aimed | flash | 500,000 | 0x16ff5f5au / 0xdfdd5898u / 0xedfd8ec0u | valid |
| 8 | 2026-12-13T22:41:58Z | mpmc | 3 | aimed | flash | 500,000 | 0xd79d8f06u / 0xaeb401afu / 0x47b7b79bu | valid |
| 9 | 2026-12-13T22:42:50Z | mpsc | 4 | aimed | flash | 300,000 | 0x4947f079u / 0x90b3942fu / 0xdfba8bfeu | valid |
| 10 | 2026-12-13T22:44:07Z | spmc | 4 | aimed | flash | 300,000 | 0x1da57d1eu / 0x4ecf5423u / 0xc37d96eau | valid |
| 11 | 2026-12-13T22:45:29Z | mpmc | 4 | aimed | flash | 300,000 | 0x451592a0u / 0xf0038a0du / 0x84f5e289u | valid |
| 12 | 2026-12-13T22:46:15Z | mpsc | 1 | random | flash | 1,000,000 | 0x831be9c5u / 0x6f621b78u / 0xe3cede1eu | valid |
| 13 | 2026-12-13T22:53:26Z | spmc | 1 | random | flash | 1,000,000 | 0xff1616ebu / 0x2095cf9au / 0x83fedfadu | valid |
| 14 | 2026-12-13T23:02:18Z | mpmc | 1 | random | flash | 1,000,000 | 0x1106c537u / 0x8f6f3509u / 0xb025c44du | valid |
| 15 | 2026-12-13T23:03:10Z | mpsc | 2 | random | flash | 1,000,000 | 0xf2370e74u / 0x9f2a643eu / 0x40b79205u | valid |
| 16 | 2026-12-13T23:06:57Z | spmc | 2 | random | flash | 1,000,000 | 0x87e2c4ebu / 0x661a5e37u / 0x95f037edu | valid |
| 17 | 2026-12-13T23:10:53Z | mpmc | 2 | random | flash | 1,000,000 | 0xf2143da6u / 0xc3c40186u / 0xe8a7de44u | valid |
| 18 | 2026-12-13T23:12:02Z | mpsc | 3 | aimed | flash | 500,000 | 0xdccd1646u / 0x0b31e474u / 0xb6f36c69u | valid |
| 19 | 2026-12-13T23:14:11Z | spmc | 3 | aimed | flash | 500,000 | 0x77877f97u / 0xcdd4095au / 0x0f36bf88u | valid |
| 20 | 2026-12-13T23:16:21Z | mpmc | 3 | aimed | flash | 500,000 | 0x09bd668du / 0x696a00b4u / 0xdbf1ca4eu | valid |
| 21 | 2026-12-13T23:17:14Z | mpsc | 4 | aimed | flash | 300,000 | 0x44a551f2u / 0xea8b1fd5u / 0x36bb7494u | valid |
| 22 | 2026-12-13T23:18:30Z | spmc | 4 | aimed | flash | 300,000 | 0xc0566a12u / 0xb467f345u / 0xf0d66817u | valid |
| 23 | 2026-12-13T23:19:48Z | mpmc | 4 | aimed | flash | 300,000 | 0xedd62ee3u / 0xb6169d5du / 0x50948c3bu | valid |
