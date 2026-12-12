# MPSC/SPMC campaign mp-campaign-20261211T100841Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| DNedic lockfree mpmc::Queue | mpmc | 8 | 5,600,549 | 8,362,450 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,058 | 7,500,981 | 0 | 515,747 | 4 of 8 |
| DNedic lockfree mpmc::Queue | mpsc | 8 | 5,600,508 | 28,031,739 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,511 | 28,689,382 | 190,446 | 203,169 | 8 of 8 |
| DNedic lockfree mpmc::Queue | spmc | 8 | 5,600,005 | 29,187,503 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 28,419,359 | 1,255 | 201,566 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | aimed | 4 | 16.2 % | 26 of 35 | 1,959 | 0 |
| slot 5 | mpmc | aimed | 4 | 31.1 % | 43 of 64 | 1,900 | 8 |
| slot 10 | mpsc | aimed | 4 | 20.9 % | 46 of 68 | 4,364 | 4 |
| slot 4 | mpsc | aimed | 4 | 11.0 % | 26 of 35 | 4,237 | 0 |
| slot 4 | spmc | aimed | 4 | 11.1 % | 33 of 45 | 1,377 | 8 |
| slot 9 | spmc | aimed | 4 | 22.4 % | 57 of 76 | 3,776 | 10 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T10:08:42Z | mpsc | 1 | random | flash | 1,000,000 | 0x3ae9943cu / 0xc2f90127u / 0xe39a2092u | valid |
| 1 | 2026-12-11T10:09:16Z | spmc | 1 | random | flash | 1,000,000 | 0x4235097au / 0x92d16779u / 0xa5737498u | valid |
| 2 | 2026-12-11T10:09:50Z | mpmc | 1 | random | flash | 1,000,000 | 0xe4aa2c87u / 0x280c0be0u / 0xb1d9d6e4u | valid |
| 3 | 2026-12-11T10:10:14Z | mpsc | 2 | random | flash | 1,000,000 | 0x8abeb983u / 0xf227bf68u / 0x806e809au | valid |
| 4 | 2026-12-11T10:10:46Z | spmc | 2 | random | flash | 1,000,000 | 0x7a9dc543u / 0x5eac99e9u / 0xce0d777au | valid |
| 5 | 2026-12-11T10:11:18Z | mpmc | 2 | random | flash | 1,000,000 | 0x5665ccb5u / 0x1dd70887u / 0x0a98b3e6u | valid |
| 6 | 2026-12-11T10:11:43Z | mpsc | 3 | aimed | flash | 500,000 | 0x66158b4au / 0x1505ee83u / 0x9c9ea740u | valid |
| 7 | 2026-12-11T10:12:09Z | spmc | 3 | aimed | flash | 500,000 | 0xd772d056u / 0x1360722au / 0x7c794244u | valid |
| 8 | 2026-12-11T10:12:35Z | mpmc | 3 | aimed | flash | 500,000 | 0x43f107d7u / 0xd2739065u / 0x80bf88d0u | valid |
| 9 | 2026-12-11T10:12:58Z | mpsc | 4 | aimed | flash | 300,000 | 0x4762bb65u / 0xe3cd8e22u / 0x96fc27d6u | valid |
| 10 | 2026-12-11T10:13:22Z | spmc | 4 | aimed | flash | 300,000 | 0xd0c9b80au / 0x40b23e35u / 0x64aa7222u | valid |
| 11 | 2026-12-11T10:13:46Z | mpmc | 4 | aimed | flash | 300,000 | 0x99418c77u / 0x7a959b83u / 0xda404124u | valid |
| 12 | 2026-12-11T10:14:08Z | mpsc | 1 | random | flash | 1,000,000 | 0xf4404e47u / 0x1d409439u / 0x64d1507eu | valid |
| 13 | 2026-12-11T10:14:42Z | spmc | 1 | random | flash | 1,000,000 | 0xa8cd062bu / 0xce7c81a8u / 0x4273bbdbu | valid |
| 14 | 2026-12-11T10:15:16Z | mpmc | 1 | random | flash | 1,000,000 | 0x272cac51u / 0x17217ea3u / 0x68da78bau | valid |
| 15 | 2026-12-11T10:15:39Z | mpsc | 2 | random | flash | 1,000,000 | 0x5737ee92u / 0x4d5383b4u / 0x20035d38u | valid |
| 16 | 2026-12-11T10:16:11Z | spmc | 2 | random | flash | 1,000,000 | 0x03523d25u / 0xf4f45eccu / 0xc2d7b5abu | valid |
| 17 | 2026-12-11T10:16:43Z | mpmc | 2 | random | flash | 1,000,000 | 0x5a490de9u / 0xcd65e070u / 0xbfa164b3u | valid |
| 18 | 2026-12-11T10:17:08Z | mpsc | 3 | aimed | flash | 500,000 | 0xb88d0c12u / 0x8936d258u / 0x99a52e1fu | valid |
| 19 | 2026-12-11T10:17:35Z | spmc | 3 | aimed | flash | 500,000 | 0x58309542u / 0x3aef48f2u / 0x0aef68fau | valid |
| 20 | 2026-12-11T10:18:01Z | mpmc | 3 | aimed | flash | 500,000 | 0x21de2731u / 0xa1a7d193u / 0xe9da14f3u | valid |
| 21 | 2026-12-11T10:18:24Z | mpsc | 4 | aimed | flash | 300,000 | 0xe38a2161u / 0x6db96cabu / 0xbe98907au | valid |
| 22 | 2026-12-11T10:18:48Z | spmc | 4 | aimed | flash | 300,000 | 0x9d6deef2u / 0x6e5c8e48u / 0x11064dc9u | valid |
| 23 | 2026-12-11T10:19:11Z | mpmc | 4 | aimed | flash | 300,000 | 0x6fe11489u / 0xc5a45032u / 0x2e7c43d6u | valid |
