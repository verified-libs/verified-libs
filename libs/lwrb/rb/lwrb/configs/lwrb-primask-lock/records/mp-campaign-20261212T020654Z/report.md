# MPSC/SPMC campaign mp-campaign-20261212T020654Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,071 | 7,665,241 | 0 | 573,029 | 4 of 8 |
| lwrb + PRIMASK lock (C) | mpmc | 8 | 5,600,539 | 8,599,171 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,515 | 30,733,808 | 114,439 | 122,186 | 8 of 8 |
| lwrb + PRIMASK lock (C) | mpsc | 8 | 5,600,514 | 30,524,660 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,004 | 30,756,494 | 930 | 111,137 | 8 of 8 |
| lwrb + PRIMASK lock (C) | spmc | 8 | 5,600,004 | 31,252,738 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 27.5 % | 8 of 8 | 3,826 | 0 |
| slot 5 | mpmc | aimed | 4 | 28.0 % | 54 of 58 | 2,426 | 0 |
| slot 10 | mpsc | aimed | 4 | 18.0 % | 54 of 58 | 5,542 | 0 |
| slot 7 | mpsc | aimed | 4 | 18.4 % | 8 of 8 | 7,780 | 0 |
| slot 6 | spmc | aimed | 4 | 18.2 % | 19 of 20 | 2,836 | 6 |
| slot 9 | spmc | aimed | 4 | 18.7 % | 65 of 70 | 4,502 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T02:06:54Z | mpsc | 1 | random | flash | 1,000,000 | 0x13131bcfu / 0x8a792811u / 0x700788c4u | valid |
| 1 | 2026-12-12T02:08:08Z | spmc | 1 | random | flash | 1,000,000 | 0x74b568bcu / 0x9ee3295eu / 0x5b845c11u | valid |
| 2 | 2026-12-12T02:09:23Z | mpmc | 1 | random | flash | 1,000,000 | 0x6b6b5008u / 0xca5aef72u / 0x475dc131u | valid |
| 3 | 2026-12-12T02:09:57Z | mpsc | 2 | random | flash | 1,000,000 | 0x4697a82fu / 0x999e733eu / 0x20aecacbu | valid |
| 4 | 2026-12-12T02:11:04Z | spmc | 2 | random | flash | 1,000,000 | 0x3b67659fu / 0x18880e45u / 0x2a672eb0u | valid |
| 5 | 2026-12-12T02:12:12Z | mpmc | 2 | random | flash | 1,000,000 | 0xabee7f90u / 0x3fc8a7ddu / 0x70647807u | valid |
| 6 | 2026-12-12T02:12:52Z | mpsc | 3 | aimed | flash | 500,000 | 0xc91cd70eu / 0x64fb4240u / 0x130512a7u | valid |
| 7 | 2026-12-12T02:13:39Z | spmc | 3 | aimed | flash | 500,000 | 0x0e0dbf49u / 0x75ef1712u / 0xf0fe99e4u | valid |
| 8 | 2026-12-12T02:14:26Z | mpmc | 3 | aimed | flash | 500,000 | 0x824adc2eu / 0x8845868du / 0x70a193a0u | valid |
| 9 | 2026-12-12T02:14:58Z | mpsc | 4 | aimed | flash | 300,000 | 0x7dcea9f1u / 0x4fe4bdb9u / 0xf9d7ab9bu | valid |
| 10 | 2026-12-12T02:15:35Z | spmc | 4 | aimed | flash | 300,000 | 0xf8502a31u / 0x209b26a7u / 0xfd8e13dcu | valid |
| 11 | 2026-12-12T02:16:12Z | mpmc | 4 | aimed | flash | 300,000 | 0x1ce9ac0eu / 0x546d00bau / 0x5c5dadf2u | valid |
| 12 | 2026-12-12T02:16:42Z | mpsc | 1 | random | flash | 1,000,000 | 0x094688bfu / 0x3c90df35u / 0x81e1d3b8u | valid |
| 13 | 2026-12-12T02:17:56Z | spmc | 1 | random | flash | 1,000,000 | 0x00b8d486u / 0x92a15fc0u / 0xf2de8fc4u | valid |
| 14 | 2026-12-12T02:19:10Z | mpmc | 1 | random | flash | 1,000,000 | 0x49ee9fc5u / 0x26748403u / 0xf6ebde63u | valid |
| 15 | 2026-12-12T02:19:44Z | mpsc | 2 | random | flash | 1,000,000 | 0x316a1c33u / 0x5bdd0284u / 0x10ad98bbu | valid |
| 16 | 2026-12-12T02:20:52Z | spmc | 2 | random | flash | 1,000,000 | 0xaef182f5u / 0x73a286e5u / 0x3ae4e36fu | valid |
| 17 | 2026-12-12T02:22:00Z | mpmc | 2 | random | flash | 1,000,000 | 0x21121fc6u / 0x44024cbbu / 0xe0612d45u | valid |
| 18 | 2026-12-12T02:22:40Z | mpsc | 3 | aimed | flash | 500,000 | 0xe2f1c933u / 0x26ef73adu / 0xb75fc78fu | valid |
| 19 | 2026-12-12T02:23:27Z | spmc | 3 | aimed | flash | 500,000 | 0x8a834260u / 0x46064676u / 0x75318001u | valid |
| 20 | 2026-12-12T02:24:14Z | mpmc | 3 | aimed | flash | 500,000 | 0xd161be32u / 0x3a4cc5bdu / 0x725fe769u | valid |
| 21 | 2026-12-12T02:24:46Z | mpsc | 4 | aimed | flash | 300,000 | 0x368ebf2au / 0xd9f5860eu / 0x475fd1dau | valid |
| 22 | 2026-12-12T02:25:23Z | spmc | 4 | aimed | flash | 300,000 | 0xecbd67d7u / 0xd06c8d52u / 0xf20de8cdu | valid |
| 23 | 2026-12-12T02:26:00Z | mpmc | 4 | aimed | flash | 300,000 | 0x846744a6u / 0xe1dea372u / 0x16f57babu | valid |
