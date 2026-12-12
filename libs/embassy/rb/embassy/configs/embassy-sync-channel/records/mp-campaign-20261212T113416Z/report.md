# MPSC/SPMC campaign mp-campaign-20261212T113416Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,055 | 7,665,399 | 0 | 574,517 | 4 of 8 |
| embassy-sync Channel (Rust) | mpmc | 8 | 5,600,518 | 9,004,092 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,511 | 30,735,104 | 115,165 | 122,810 | 8 of 8 |
| embassy-sync Channel (Rust) | mpsc | 8 | 5,600,521 | 34,773,664 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,008 | 30,757,159 | 999 | 111,030 | 8 of 8 |
| embassy-sync Channel (Rust) | spmc | 8 | 5,600,012 | 38,140,981 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 50.3 % | 23 of 24 | 3,302 | 0 |
| slot 4 | mpmc | aimed | 4 | 27.9 % | 54 of 58 | 2,428 | 0 |
| slot 7 | mpsc | aimed | 4 | 42.7 % | 23 of 24 | 5,448 | 0 |
| slot 8 | mpsc | aimed | 4 | 17.9 % | 54 of 58 | 5,553 | 0 |
| slot 6 | spmc | aimed | 4 | 42.6 % | 34 of 36 | 4,665 | 6 |
| slot 7 | spmc | aimed | 4 | 18.7 % | 65 of 70 | 4,462 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T11:34:16Z | mpsc | 1 | random | flash | 1,000,000 | 0x7c3c1bc0u / 0xad81ce42u / 0xaaea0d30u | valid |
| 1 | 2026-12-12T11:35:34Z | spmc | 1 | random | flash | 1,000,000 | 0x38c18c34u / 0x5f874c5bu / 0x2b957bc4u | valid |
| 2 | 2026-12-12T11:36:55Z | mpmc | 1 | random | flash | 1,000,000 | 0x0e439561u / 0x09debf8fu / 0x91f0e966u | valid |
| 3 | 2026-12-12T11:37:29Z | mpsc | 2 | random | flash | 1,000,000 | 0xf3537a9bu / 0xd03ef9eau / 0xcb486e95u | valid |
| 4 | 2026-12-12T11:38:37Z | spmc | 2 | random | flash | 1,000,000 | 0xa066b812u / 0x1961cf85u / 0xbc4217cau | valid |
| 5 | 2026-12-12T11:39:46Z | mpmc | 2 | random | flash | 1,000,000 | 0x4454da6cu / 0x7f48310eu / 0xcdbcd341u | valid |
| 6 | 2026-12-12T11:40:25Z | mpsc | 3 | aimed | flash | 500,000 | 0x7dbb0bbeu / 0x2f643c7fu / 0x952c018cu | valid |
| 7 | 2026-12-12T11:41:13Z | spmc | 3 | aimed | flash | 500,000 | 0x93d51b49u / 0xb892c2f8u / 0x2261f1d7u | valid |
| 8 | 2026-12-12T11:42:02Z | mpmc | 3 | aimed | flash | 500,000 | 0xf936c576u / 0xadcf0fc4u / 0xfbae134du | valid |
| 9 | 2026-12-12T11:42:34Z | mpsc | 4 | aimed | flash | 300,000 | 0x1ef3cc89u / 0x6003bf9eu / 0x6fbe66e6u | valid |
| 10 | 2026-12-12T11:43:10Z | spmc | 4 | aimed | flash | 300,000 | 0xfbb8cebcu / 0x7bcfbe60u / 0x045de75fu | valid |
| 11 | 2026-12-12T11:43:47Z | mpmc | 4 | aimed | flash | 300,000 | 0x89a77e0bu / 0xde909753u / 0xb200dfe4u | valid |
| 12 | 2026-12-12T11:44:17Z | mpsc | 1 | random | flash | 1,000,000 | 0xaa3c5c9fu / 0x3e958b62u / 0xa3364c40u | valid |
| 13 | 2026-12-12T11:45:34Z | spmc | 1 | random | flash | 1,000,000 | 0xec997ec9u / 0x3bb532a1u / 0x4deda10bu | valid |
| 14 | 2026-12-12T11:46:55Z | mpmc | 1 | random | flash | 1,000,000 | 0xddf0079bu / 0x0e489629u / 0x7704d115u | valid |
| 15 | 2026-12-12T11:47:29Z | mpsc | 2 | random | flash | 1,000,000 | 0x8d1bf61bu / 0xbbbad027u / 0x3671119du | valid |
| 16 | 2026-12-12T11:48:37Z | spmc | 2 | random | flash | 1,000,000 | 0x80f258f7u / 0x11ba4dadu / 0x0ff4b4d9u | valid |
| 17 | 2026-12-12T11:49:47Z | mpmc | 2 | random | flash | 1,000,000 | 0x30e65708u / 0x43b94309u / 0xee06531du | valid |
| 18 | 2026-12-12T11:50:26Z | mpsc | 3 | aimed | flash | 500,000 | 0xd5cc37c0u / 0x69f13970u / 0x985ba49cu | valid |
| 19 | 2026-12-12T11:51:14Z | spmc | 3 | aimed | flash | 500,000 | 0xc25c9d51u / 0x34a47efcu / 0x413d3365u | valid |
| 20 | 2026-12-12T11:52:02Z | mpmc | 3 | aimed | flash | 500,000 | 0x74832936u / 0x1245b4ffu / 0xd0951501u | valid |
| 21 | 2026-12-12T11:52:34Z | mpsc | 4 | aimed | flash | 300,000 | 0x7ab7ef31u / 0x159c12feu / 0x6cacfdbbu | valid |
| 22 | 2026-12-12T11:53:11Z | spmc | 4 | aimed | flash | 300,000 | 0xbfca8654u / 0xea6f442eu / 0xc509d03du | valid |
| 23 | 2026-12-12T11:53:47Z | mpmc | 4 | aimed | flash | 300,000 | 0xd1b70921u / 0x7d27fbf6u / 0x672a1b13u | valid |
