# MPSC/SPMC campaign mp-campaign-20261210T022752Z

Runs: 16; valid: 16; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| DNedic lockfree mpmc::Queue | mpsc | 8 | 5,600,511 | 40,134,414 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,511 | 41,595,635 | 218,875 | 240,048 | 8 of 8 |
| DNedic lockfree mpmc::Queue | spmc | 8 | 5,600,003 | 42,477,128 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,001 | 41,592,056 | 1,473 | 226,070 | 8 of 8 |

Control caught: random interrupts 8 of 8 runs; aimed interrupts 8 of 8 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 4 | mpsc | aimed | 4 | 18.3 % | 33 of 35 | 6,399 | 0 |
| slot 7 | mpsc | aimed | 4 | 27.6 % | 59 of 62 | 6,588 | 0 |
| slot 4 | spmc | aimed | 4 | 17.2 % | 45 of 45 | 4,304 | 8 |
| slot 6 | spmc | aimed | 4 | 27.3 % | 71 of 74 | 5,124 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-10T02:27:52Z | mpsc | 1 | random | flash | 1,000,000 | 0x892f9583u / 0x280871d4u / 0xeb0c6155u | valid |
| 1 | 2026-12-10T02:29:17Z | spmc | 1 | random | flash | 1,000,000 | 0xb144d230u / 0x3713d53bu / 0xb6055a4bu | valid |
| 2 | 2026-12-10T02:30:44Z | mpsc | 2 | random | flash | 1,000,000 | 0xbfa0c43cu / 0x36b590e2u / 0xc11ba6c8u | valid |
| 3 | 2026-12-10T02:31:57Z | spmc | 2 | random | flash | 1,000,000 | 0x37093755u / 0xa80e3cfcu / 0x2700b3c4u | valid |
| 4 | 2026-12-10T02:33:10Z | mpsc | 3 | aimed | flash | 500,000 | 0x0b9fcdf5u / 0x19d7c368u / 0x008e1319u | valid |
| 5 | 2026-12-10T02:34:03Z | spmc | 3 | aimed | flash | 500,000 | 0x296a1368u / 0x936678f7u / 0xb6499e43u | valid |
| 6 | 2026-12-10T02:34:55Z | mpsc | 4 | aimed | flash | 300,000 | 0x3c43d582u / 0x07ec6922u / 0xacd19efdu | valid |
| 7 | 2026-12-10T02:35:34Z | spmc | 4 | aimed | flash | 300,000 | 0xcf0880f6u / 0xb387dfd8u / 0xa148098eu | valid |
| 8 | 2026-12-10T02:36:13Z | mpsc | 1 | random | flash | 1,000,000 | 0xb47bbd3eu / 0xd0f6270fu / 0xdfe42ee6u | valid |
| 9 | 2026-12-10T02:37:37Z | spmc | 1 | random | flash | 1,000,000 | 0x06715327u / 0xba8d408bu / 0x946c6094u | valid |
| 10 | 2026-12-10T02:39:04Z | mpsc | 2 | random | flash | 1,000,000 | 0xd7f4fd07u / 0x707bf0c1u / 0x2e296ecau | valid |
| 11 | 2026-12-10T02:40:17Z | spmc | 2 | random | flash | 1,000,000 | 0x433a7c9eu / 0x5c8c69bbu / 0xc4e9d2c9u | valid |
| 12 | 2026-12-10T02:41:30Z | mpsc | 3 | aimed | flash | 500,000 | 0xb74a1fdbu / 0x022b159cu / 0x2a4b89c5u | valid |
| 13 | 2026-12-10T02:42:23Z | spmc | 3 | aimed | flash | 500,000 | 0xdab71945u / 0x04059f36u / 0xb32767c9u | valid |
| 14 | 2026-12-10T02:43:15Z | mpsc | 4 | aimed | flash | 300,000 | 0x0a362da1u / 0xb952af98u / 0x062d7dc9u | valid |
| 15 | 2026-12-10T02:43:54Z | spmc | 4 | aimed | flash | 300,000 | 0x9b2c4e0au / 0x6763af12u / 0xea5b6e2fu | valid |
