# MPSC/SPMC campaign mp-campaign-20261212T014711Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,056 | 7,665,946 | 0 | 573,408 | 4 of 8 |
| heapless mpmc::Queue (Rust) | mpmc | 8 | 5,600,541 | 8,684,143 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,515 | 30,743,503 | 114,274 | 121,870 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,510 | 31,224,856 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,010 | 30,766,246 | 941 | 111,593 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,005 | 32,227,298 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpmc | aimed | 4 | 32.4 % | 91 of 136 | 209 | 75 |
| slot 5 | mpmc | aimed | 4 | 27.9 % | 54 of 58 | 2,416 | 0 |
| slot 10 | mpsc | aimed | 4 | 17.9 % | 54 of 58 | 5,525 | 0 |
| slot 5 | mpsc | aimed | 4 | 21.3 % | 78 of 126 | 1,716 | 81 |
| slot 5 | spmc | aimed | 4 | 21.6 % | 88 of 128 | 1,564 | 94 |
| slot 9 | spmc | aimed | 4 | 18.7 % | 65 of 70 | 4,520 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T01:47:11Z | mpsc | 1 | random | flash | 1,000,000 | 0x117bef62u / 0x69e770c0u / 0xd1d9f9c9u | valid |
| 1 | 2026-12-12T01:48:26Z | spmc | 1 | random | flash | 1,000,000 | 0xa838485du / 0x5f1761b1u / 0x034d8564u | valid |
| 2 | 2026-12-12T01:49:41Z | mpmc | 1 | random | flash | 1,000,000 | 0x1e6c0286u / 0x3d24a703u / 0xa0c93b51u | valid |
| 3 | 2026-12-12T01:50:16Z | mpsc | 2 | random | flash | 1,000,000 | 0x4b1c9b57u / 0x620af265u / 0x678af00eu | valid |
| 4 | 2026-12-12T01:51:23Z | spmc | 2 | random | flash | 1,000,000 | 0x011fab62u / 0x06fc5b55u / 0xcf716af8u | valid |
| 5 | 2026-12-12T01:52:32Z | mpmc | 2 | random | flash | 1,000,000 | 0xd99117d5u / 0x9653c9bdu / 0xd3393c02u | valid |
| 6 | 2026-12-12T01:53:11Z | mpsc | 3 | aimed | flash | 500,000 | 0xd9663aa2u / 0x5dcc966fu / 0x3e689564u | valid |
| 7 | 2026-12-12T01:53:58Z | spmc | 3 | aimed | flash | 500,000 | 0x8ab47526u / 0x662d5a14u / 0x2bc4edb2u | valid |
| 8 | 2026-12-12T01:54:46Z | mpmc | 3 | aimed | flash | 500,000 | 0x1435a26bu / 0x3cc0a2f7u / 0x875246cbu | valid |
| 9 | 2026-12-12T01:55:18Z | mpsc | 4 | aimed | flash | 300,000 | 0x298a2298u / 0x343a6260u / 0x5abeb26fu | valid |
| 10 | 2026-12-12T01:55:55Z | spmc | 4 | aimed | flash | 300,000 | 0x32cdb148u / 0x6083fd0bu / 0x07c2e0fdu | valid |
| 11 | 2026-12-12T01:56:32Z | mpmc | 4 | aimed | flash | 300,000 | 0xe06153efu / 0x844f774cu / 0x19cc3e46u | valid |
| 12 | 2026-12-12T01:57:02Z | mpsc | 1 | random | flash | 1,000,000 | 0x39636509u / 0xd748ed73u / 0xbc6b1512u | valid |
| 13 | 2026-12-12T01:58:17Z | spmc | 1 | random | flash | 1,000,000 | 0xf5342f11u / 0x5c46091eu / 0xada53518u | valid |
| 14 | 2026-12-12T01:59:32Z | mpmc | 1 | random | flash | 1,000,000 | 0x915fbcf8u / 0xb6d7af32u / 0x610f8f07u | valid |
| 15 | 2026-12-12T02:00:06Z | mpsc | 2 | random | flash | 1,000,000 | 0xd4e80aceu / 0xf5fc9133u / 0x99c71c24u | valid |
| 16 | 2026-12-12T02:01:14Z | spmc | 2 | random | flash | 1,000,000 | 0x84c24540u / 0xa6503784u / 0x61cef0aeu | valid |
| 17 | 2026-12-12T02:02:22Z | mpmc | 2 | random | flash | 1,000,000 | 0x2157cac0u / 0x72ead57cu / 0xdcc6f1d4u | valid |
| 18 | 2026-12-12T02:03:02Z | mpsc | 3 | aimed | flash | 500,000 | 0xf9959d43u / 0x1591661du / 0x5bb8df3eu | valid |
| 19 | 2026-12-12T02:03:49Z | spmc | 3 | aimed | flash | 500,000 | 0x68dd3305u / 0x7f47ce7au / 0x79c3646bu | valid |
| 20 | 2026-12-12T02:04:37Z | mpmc | 3 | aimed | flash | 500,000 | 0x5fce22e0u / 0xca42d0b5u / 0xf461c02fu | valid |
| 21 | 2026-12-12T02:05:09Z | mpsc | 4 | aimed | flash | 300,000 | 0xc474040au / 0x0b8bc8a8u / 0xaebf4d49u | valid |
| 22 | 2026-12-12T02:05:46Z | spmc | 4 | aimed | flash | 300,000 | 0xf021a7dcu / 0xae64635du / 0x7b927a80u | valid |
| 23 | 2026-12-12T02:06:23Z | mpmc | 4 | aimed | flash | 300,000 | 0x6f92f776u / 0x4ba2332fu / 0x5be89574u | valid |
