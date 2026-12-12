# MPSC/SPMC campaign mp-campaign-20261211T032357Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| DNedic lockfree mpmc::Queue | mpmc | 8 | 5,600,537 | 9,285,543 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,056 | 8,277,611 | 0 | 638,349 | 4 of 8 |
| DNedic lockfree mpmc::Queue | mpsc | 8 | 5,600,517 | 40,352,065 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,512 | 41,724,324 | 214,736 | 235,096 | 8 of 8 |
| DNedic lockfree mpmc::Queue | spmc | 8 | 5,600,006 | 43,514,629 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,000 | 42,245,258 | 1,439 | 218,509 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | aimed | 4 | 22.4 % | 35 of 35 | 2,853 | 0 |
| slot 5 | mpmc | aimed | 4 | 36.8 % | 59 of 62 | 2,346 | 0 |
| slot 10 | mpsc | aimed | 4 | 27.2 % | 59 of 62 | 6,496 | 0 |
| slot 4 | mpsc | aimed | 4 | 17.9 % | 33 of 35 | 6,548 | 0 |
| slot 4 | spmc | aimed | 4 | 16.8 % | 45 of 45 | 4,371 | 8 |
| slot 9 | spmc | aimed | 4 | 27.1 % | 71 of 78 | 4,162 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T03:23:58Z | mpsc | 1 | random | flash | 1,000,000 | 0x70118debu / 0x0b3374a7u / 0x3192d5eeu | valid |
| 1 | 2026-12-11T03:25:22Z | spmc | 1 | random | flash | 1,000,000 | 0x2b137778u / 0x6968a516u / 0xa121f968u | valid |
| 2 | 2026-12-11T03:26:52Z | mpmc | 1 | random | flash | 1,000,000 | 0xb5bd2356u / 0x553da28au / 0x20a4ee88u | valid |
| 3 | 2026-12-11T03:27:25Z | mpsc | 2 | random | flash | 1,000,000 | 0xddf50c77u / 0x3bd4b4b9u / 0xd1e3ecfdu | valid |
| 4 | 2026-12-11T03:28:37Z | spmc | 2 | random | flash | 1,000,000 | 0xcbbd58e6u / 0xa408a34bu / 0x4b7dd2bfu | valid |
| 5 | 2026-12-11T03:29:51Z | mpmc | 2 | random | flash | 1,000,000 | 0x59f20341u / 0x5d795b47u / 0x361f9105u | valid |
| 6 | 2026-12-11T03:30:30Z | mpsc | 3 | aimed | flash | 500,000 | 0x0f4fff6bu / 0x472b4cf3u / 0x1c4f1314u | valid |
| 7 | 2026-12-11T03:31:23Z | spmc | 3 | aimed | flash | 500,000 | 0xf7b3dcc3u / 0x2e7cb161u / 0x0239042bu | valid |
| 8 | 2026-12-11T03:32:16Z | mpmc | 3 | aimed | flash | 500,000 | 0x70dd5204u / 0x7665fe61u / 0x538f8ac6u | valid |
| 9 | 2026-12-11T03:32:48Z | mpsc | 4 | aimed | flash | 300,000 | 0xfc40ff63u / 0xbc4cd2a0u / 0x86fde6cau | valid |
| 10 | 2026-12-11T03:33:27Z | spmc | 4 | aimed | flash | 300,000 | 0xa3ecee19u / 0xe78a8562u / 0xb471a2d1u | valid |
| 11 | 2026-12-11T03:34:06Z | mpmc | 4 | aimed | flash | 300,000 | 0x17d9949fu / 0x85934c98u / 0xb257d6ffu | valid |
| 12 | 2026-12-11T03:34:37Z | mpsc | 1 | random | flash | 1,000,000 | 0x1c87390cu / 0x208cf8c5u / 0x1d129f97u | valid |
| 13 | 2026-12-11T03:36:02Z | spmc | 1 | random | flash | 1,000,000 | 0x7c9ab8ecu / 0x9b0d07f7u / 0xb2d72e89u | valid |
| 14 | 2026-12-11T03:37:31Z | mpmc | 1 | random | flash | 1,000,000 | 0xac054a4cu / 0x8f50e313u / 0x7566b9cfu | valid |
| 15 | 2026-12-11T03:38:04Z | mpsc | 2 | random | flash | 1,000,000 | 0x13e64985u / 0x37bc43d0u / 0xe93d2438u | valid |
| 16 | 2026-12-11T03:39:16Z | spmc | 2 | random | flash | 1,000,000 | 0x86491525u / 0xac91db6bu / 0x16f73244u | valid |
| 17 | 2026-12-11T03:40:30Z | mpmc | 2 | random | flash | 1,000,000 | 0x72fdcec1u / 0xeb9a51bdu / 0x38e9e762u | valid |
| 18 | 2026-12-11T03:41:09Z | mpsc | 3 | aimed | flash | 500,000 | 0x2bfe3359u / 0x57906861u / 0x0dde2206u | valid |
| 19 | 2026-12-11T03:42:02Z | spmc | 3 | aimed | flash | 500,000 | 0x9aa7366cu / 0xf22b0caau / 0x55253fc5u | valid |
| 20 | 2026-12-11T03:42:55Z | mpmc | 3 | aimed | flash | 500,000 | 0x3ca252ccu / 0x44fd1effu / 0x577358b9u | valid |
| 21 | 2026-12-11T03:43:28Z | mpsc | 4 | aimed | flash | 300,000 | 0xe1d4c5a8u / 0x310e6d6cu / 0xc2f458fcu | valid |
| 22 | 2026-12-11T03:44:07Z | spmc | 4 | aimed | flash | 300,000 | 0x27a6332fu / 0xa3fb9c5eu / 0x88a14b18u | valid |
| 23 | 2026-12-11T03:44:46Z | mpmc | 4 | aimed | flash | 300,000 | 0x61f55455u / 0xf545a207u / 0x7be0d1b4u | valid |
