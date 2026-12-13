# MPSC/SPMC campaign mp-campaign-20261211T215213Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,130 | 8,782,093 | 0 | 576,610 | 4 of 8 |
| heapless mpmc::Queue (Rust) | mpmc | 8 | 5,600,639 | 9,765,162 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,514 | 62,177,737 | 162,061 | 174,883 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,597 | 64,470,734 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,004 | 63,360,582 | 771 | 148,677 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,007 | 68,993,378 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpmc | aimed | 4 | 36.6 % | 68 of 107 | 1,212 | 83 |
| slot 5 | mpmc | aimed | 4 | 35.7 % | 54 of 58 | 2,416 | 0 |
| slot 10 | mpsc | aimed | 4 | 23.1 % | 54 of 58 | 6,924 | 0 |
| slot 5 | mpsc | aimed | 4 | 27.0 % | 77 of 120 | 2,157 | 87 |
| slot 5 | spmc | aimed | 4 | 24.9 % | 74 of 114 | 3,125 | 95 |
| slot 9 | spmc | aimed | 4 | 20.5 % | 65 of 70 | 3,945 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T21:52:13Z | mpsc | 1 | random | flash | 1,000,000 | 0x2f3d172bu / 0xf12922f4u / 0xa24ba078u | valid |
| 1 | 2026-12-11T21:57:20Z | spmc | 1 | random | flash | 1,000,000 | 0xe6eeda50u / 0xe71925bbu / 0x2b337a35u | valid |
| 2 | 2026-12-11T22:02:45Z | mpmc | 1 | random | flash | 1,000,000 | 0xa0a6e743u / 0xe9edcb4au / 0x18f292afu | valid |
| 3 | 2026-12-11T22:03:37Z | mpsc | 2 | random | flash | 1,000,000 | 0xf4676d08u / 0xde097d99u / 0xed4bc01au | valid |
| 4 | 2026-12-11T22:07:07Z | spmc | 2 | random | flash | 1,000,000 | 0x82ac13ebu / 0xe1bf0231u / 0x3b966249u | valid |
| 5 | 2026-12-11T22:10:40Z | mpmc | 2 | random | flash | 1,000,000 | 0x36d0c403u / 0xf4bf1927u / 0x6f5ec33eu | valid |
| 6 | 2026-12-11T22:11:49Z | mpsc | 3 | aimed | flash | 500,000 | 0x05bc3ebau / 0x818e38edu / 0x6dcfdf56u | valid |
| 7 | 2026-12-11T22:13:51Z | spmc | 3 | aimed | flash | 500,000 | 0x40e1c63eu / 0x3a141d1au / 0x2f99f3e9u | valid |
| 8 | 2026-12-11T22:15:53Z | mpmc | 3 | aimed | flash | 500,000 | 0x988cca3du / 0x10ab72c8u / 0x8b362932u | valid |
| 9 | 2026-12-11T22:16:45Z | mpsc | 4 | aimed | flash | 300,000 | 0x42e264e0u / 0xd70aee51u / 0x3875dc3bu | valid |
| 10 | 2026-12-11T22:18:01Z | spmc | 4 | aimed | flash | 300,000 | 0x9c485040u / 0xf303a382u / 0xec4f32afu | valid |
| 11 | 2026-12-11T22:19:15Z | mpmc | 4 | aimed | flash | 300,000 | 0xe577abc9u / 0x5ca69f8cu / 0xe9aa9e39u | valid |
| 12 | 2026-12-11T22:20:02Z | mpsc | 1 | random | flash | 1,000,000 | 0x220654adu / 0x05fe197fu / 0x2554f3e7u | valid |
| 13 | 2026-12-11T22:25:08Z | spmc | 1 | random | flash | 1,000,000 | 0x3b771e7eu / 0xd78ee0a6u / 0xf33af10fu | valid |
| 14 | 2026-12-11T22:30:33Z | mpmc | 1 | random | flash | 1,000,000 | 0xfc890699u / 0x467dd6aau / 0x57a44318u | valid |
| 15 | 2026-12-11T22:31:25Z | mpsc | 2 | random | flash | 1,000,000 | 0x24b727dfu / 0x20734284u / 0x930bd1e2u | valid |
| 16 | 2026-12-11T22:34:55Z | spmc | 2 | random | flash | 1,000,000 | 0x18141554u / 0xf154ce8au / 0xba5f7f81u | valid |
| 17 | 2026-12-11T22:38:29Z | mpmc | 2 | random | flash | 1,000,000 | 0xd97f8c54u / 0xa65a4705u / 0x04d6c925u | valid |
| 18 | 2026-12-11T22:39:38Z | mpsc | 3 | aimed | flash | 500,000 | 0xe73c69b5u / 0xbe55f60du / 0x574861fbu | valid |
| 19 | 2026-12-11T22:41:40Z | spmc | 3 | aimed | flash | 500,000 | 0x555c6a57u / 0xcbb0ad64u / 0x4ec00a4eu | valid |
| 20 | 2026-12-11T22:43:41Z | mpmc | 3 | aimed | flash | 500,000 | 0xc178578du / 0x3267e021u / 0x23949597u | valid |
| 21 | 2026-12-11T22:44:34Z | mpsc | 4 | aimed | flash | 300,000 | 0x7b0ceb41u / 0x8deb3e4du / 0x1b44cdeau | valid |
| 22 | 2026-12-11T22:45:49Z | spmc | 4 | aimed | flash | 300,000 | 0xfbd628ffu / 0xf96f1f32u / 0x5c5f3f96u | valid |
| 23 | 2026-12-11T22:47:04Z | mpmc | 4 | aimed | flash | 300,000 | 0x997a9cc0u / 0xd3de7c55u / 0x1824fae5u | valid |
