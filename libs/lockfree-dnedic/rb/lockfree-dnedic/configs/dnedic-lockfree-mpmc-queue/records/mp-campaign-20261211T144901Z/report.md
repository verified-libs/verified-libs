# MPSC/SPMC campaign mp-campaign-20261211T144901Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,097 | 8,498,056 | 0 | 605,267 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,766 | 62,153,586 | 264,520 | 290,009 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,000 | 67,055,642 | 1,523 | 273,212 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 5 | mpmc | aimed | 4 | 42.7 % | 73 of 73 | 2,296 | 0 |
| slot 10 | mpsc | aimed | 4 | 35.3 % | 73 of 73 | 3,983 | 0 |
| slot 9 | spmc | aimed | 4 | 35.6 % | 84 of 86 | 3,432 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T14:49:01Z | mpsc | 1 | random | flash | 1,000,000 | 0x67161334u / 0x7af05e5eu / 0xfc0f256au | valid |
| 1 | 2026-12-11T14:52:43Z | spmc | 1 | random | flash | 1,000,000 | 0x8643279du / 0xcbdf7b6du / 0xd1833babu | valid |
| 2 | 2026-12-11T14:56:49Z | mpmc | 1 | random | flash | 1,000,000 | 0xbb8e0df6u / 0x72ee7d59u / 0xd0eab82du | valid |
| 3 | 2026-12-11T14:57:22Z | mpsc | 2 | random | flash | 1,000,000 | 0x87e706c1u / 0x10037f20u / 0x7cff8d6bu | valid |
| 4 | 2026-12-11T14:59:14Z | spmc | 2 | random | flash | 1,000,000 | 0xef78db88u / 0xdfc3f381u / 0x626762a1u | valid |
| 5 | 2026-12-11T15:01:08Z | mpmc | 2 | random | flash | 1,000,000 | 0x967586ceu / 0x5f90ffd8u / 0x460cea32u | valid |
| 6 | 2026-12-11T15:01:50Z | mpsc | 3 | aimed | flash | 500,000 | 0x390ba3f6u / 0x54156b3du / 0x9d1c9ed4u | valid |
| 7 | 2026-12-11T15:02:56Z | spmc | 3 | aimed | flash | 500,000 | 0x42c45bacu / 0xda4c0dd8u / 0xf77a8dc8u | valid |
| 8 | 2026-12-11T15:03:58Z | mpmc | 3 | aimed | flash | 500,000 | 0x3d760a80u / 0x607f0cf5u / 0x716d4799u | valid |
| 9 | 2026-12-11T15:04:30Z | mpsc | 4 | aimed | flash | 300,000 | 0x326db1fbu / 0x72170525u / 0x17d85f38u | valid |
| 10 | 2026-12-11T15:05:15Z | spmc | 4 | aimed | flash | 300,000 | 0x2f24b6d7u / 0xa0466eadu / 0xe1dff6b3u | valid |
| 11 | 2026-12-11T15:05:58Z | mpmc | 4 | aimed | flash | 300,000 | 0xa4b89a79u / 0xa6904caau / 0xffc32e8du | valid |
| 12 | 2026-12-11T15:06:24Z | mpsc | 1 | random | flash | 1,000,000 | 0x2cf2f8a4u / 0x39762f52u / 0x6b8f285bu | valid |
| 13 | 2026-12-11T15:10:05Z | spmc | 1 | random | flash | 1,000,000 | 0x140736a5u / 0x13a95552u / 0xbe5f7331u | valid |
| 14 | 2026-12-11T15:14:11Z | mpmc | 1 | random | flash | 1,000,000 | 0x3ce65b1du / 0xd90f40c6u / 0x140e9b95u | valid |
| 15 | 2026-12-11T15:14:44Z | mpsc | 2 | random | flash | 1,000,000 | 0x81a12e8cu / 0x94f50605u / 0xd67b1105u | valid |
| 16 | 2026-12-11T15:16:36Z | spmc | 2 | random | flash | 1,000,000 | 0x049c9639u / 0xc7bf5c10u / 0xc685db19u | valid |
| 17 | 2026-12-11T15:18:30Z | mpmc | 2 | random | flash | 1,000,000 | 0xc72f9af1u / 0xfa859c69u / 0x0782e758u | valid |
| 18 | 2026-12-11T15:19:12Z | mpsc | 3 | aimed | flash | 500,000 | 0x2fb05634u / 0xad0fc40bu / 0x656dd139u | valid |
| 19 | 2026-12-11T15:20:18Z | spmc | 3 | aimed | flash | 500,000 | 0x4e7e1f03u / 0x3b3008a6u / 0x72ab8ed3u | valid |
| 20 | 2026-12-11T15:21:20Z | mpmc | 3 | aimed | flash | 500,000 | 0x05a1f711u / 0x10582914u / 0xde272980u | valid |
| 21 | 2026-12-11T15:21:51Z | mpsc | 4 | aimed | flash | 300,000 | 0x33892731u / 0x621729f1u / 0x4f22694cu | valid |
| 22 | 2026-12-11T15:22:37Z | spmc | 4 | aimed | flash | 300,000 | 0x028b7b0au / 0xdc6b712au / 0x48dc2518u | valid |
| 23 | 2026-12-11T15:23:20Z | mpmc | 4 | aimed | flash | 300,000 | 0x7f6608fdu / 0xf35a8801u / 0x9b587febu | valid |
