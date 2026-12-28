# MPSC/SPMC campaign mp-campaign-20261212T022631Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| FreeRTOS stream buffer in critical sections (C) | mpmc | 8 | 5,600,579 | 9,536,644 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,072 | 7,663,119 | 0 | 575,087 | 4 of 8 |
| FreeRTOS stream buffer in critical sections (C) | mpsc | 8 | 5,600,757 | 41,243,892 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,515 | 30,763,312 | 115,188 | 122,993 | 8 of 8 |
| FreeRTOS stream buffer in critical sections (C) | spmc | 8 | 5,600,005 | 38,346,075 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,009 | 30,763,153 | 919 | 111,249 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 4 | mpmc | aimed | 4 | 62.5 % | 33 of 34 | 3,096 | 39 |
| slot 5 | mpmc | aimed | 4 | 28.0 % | 54 of 58 | 2,408 | 0 |
| slot 10 | mpsc | aimed | 4 | 17.9 % | 54 of 58 | 5,535 | 0 |
| slot 8 | mpsc | aimed | 4 | 57.3 % | 30 of 31 | 8,527 | 42 |
| slot 7 | spmc | aimed | 4 | 50.1 % | 41 of 43 | 4,717 | 48 |
| slot 9 | spmc | aimed | 4 | 18.7 % | 65 of 70 | 4,478 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T02:26:31Z | mpsc | 1 | random | flash | 1,000,000 | 0xaa7c79beu / 0x5838881bu / 0xd697b2ceu | valid |
| 1 | 2026-12-12T02:27:57Z | spmc | 1 | random | flash | 1,000,000 | 0x17dbe008u / 0x42396d27u / 0x5006688au | valid |
| 2 | 2026-12-12T02:29:19Z | mpmc | 1 | random | flash | 1,000,000 | 0x31158211u / 0xbf909a0au / 0x32dd1d29u | valid |
| 3 | 2026-12-12T02:29:54Z | mpsc | 2 | random | flash | 1,000,000 | 0x296bc3eeu / 0x6952ec82u / 0x03ef4084u | valid |
| 4 | 2026-12-12T02:31:05Z | spmc | 2 | random | flash | 1,000,000 | 0x196c40e4u / 0x636ca44cu / 0xa6e57a6bu | valid |
| 5 | 2026-12-12T02:32:16Z | mpmc | 2 | random | flash | 1,000,000 | 0xe5ca129cu / 0xbfcce480u / 0xf2aac996u | valid |
| 6 | 2026-12-12T02:32:56Z | mpsc | 3 | aimed | flash | 500,000 | 0x0dc5b56du / 0x762b4f63u / 0xa1df0e09u | valid |
| 7 | 2026-12-12T02:33:46Z | spmc | 3 | aimed | flash | 500,000 | 0x8e3e4d1du / 0x5c22578du / 0x63bcfc12u | valid |
| 8 | 2026-12-12T02:34:36Z | mpmc | 3 | aimed | flash | 500,000 | 0x7144f7d6u / 0xc7021fbdu / 0x9a059846u | valid |
| 9 | 2026-12-12T02:35:09Z | mpsc | 4 | aimed | flash | 300,000 | 0x257daa32u / 0xa3392037u / 0xf1a457cdu | valid |
| 10 | 2026-12-12T02:35:47Z | spmc | 4 | aimed | flash | 300,000 | 0x6c9dd9d4u / 0x0a119ac6u / 0x10cb0f8cu | valid |
| 11 | 2026-12-12T02:36:25Z | mpmc | 4 | aimed | flash | 300,000 | 0x9d395313u / 0x7f8443d0u / 0xa1114852u | valid |
| 12 | 2026-12-12T02:36:56Z | mpsc | 1 | random | flash | 1,000,000 | 0x4ed68238u / 0x25ec87f9u / 0xa6313078u | valid |
| 13 | 2026-12-12T02:38:21Z | spmc | 1 | random | flash | 1,000,000 | 0x1811a390u / 0x0513d8abu / 0xfacaebe5u | valid |
| 14 | 2026-12-12T02:39:43Z | mpmc | 1 | random | flash | 1,000,000 | 0x4d3881f8u / 0xda6b5d5eu / 0xeac5d4a9u | valid |
| 15 | 2026-12-12T02:40:18Z | mpsc | 2 | random | flash | 1,000,000 | 0x56184dfeu / 0xadf86183u / 0x485eca7cu | valid |
| 16 | 2026-12-12T02:41:29Z | spmc | 2 | random | flash | 1,000,000 | 0x115a5639u / 0x56d922f5u / 0xbe476438u | valid |
| 17 | 2026-12-12T02:42:40Z | mpmc | 2 | random | flash | 1,000,000 | 0x7b69e1d4u / 0x5e691e19u / 0x53febdf2u | valid |
| 18 | 2026-12-12T02:43:20Z | mpsc | 3 | aimed | flash | 500,000 | 0xb043f183u / 0x6874f2a8u / 0x371407f4u | valid |
| 19 | 2026-12-12T02:44:11Z | spmc | 3 | aimed | flash | 500,000 | 0x1f10968fu / 0xb19c6859u / 0x7d4748abu | valid |
| 20 | 2026-12-12T02:45:00Z | mpmc | 3 | aimed | flash | 500,000 | 0xc60be361u / 0x8d2bb318u / 0x498cdc75u | valid |
| 21 | 2026-12-12T02:45:33Z | mpsc | 4 | aimed | flash | 300,000 | 0xa3304ac0u / 0x34df5106u / 0xa2195fc5u | valid |
| 22 | 2026-12-12T02:46:11Z | spmc | 4 | aimed | flash | 300,000 | 0x3a346aefu / 0xd1d56443u / 0xd336c610u | valid |
| 23 | 2026-12-12T02:46:49Z | mpmc | 4 | aimed | flash | 300,000 | 0x9ad64eb1u / 0xfe421d5fu / 0x8c9ea38fu | valid |
