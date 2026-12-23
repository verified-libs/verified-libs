# MPSC/SPMC campaign mp-campaign-20261213T185651Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,072 | 8,567,685 | 0 | 685,564 | 4 of 8 |
| embassy-sync Channel (Rust) | mpmc | 8 | 5,600,692 | 10,069,894 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,763 | 54,824,654 | 254,910 | 276,223 | 8 of 8 |
| embassy-sync Channel (Rust) | mpsc | 8 | 5,600,765 | 79,391,417 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,000 | 57,205,048 | 1,673 | 257,029 | 8 of 8 |
| embassy-sync Channel (Rust) | spmc | 8 | 5,600,002 | 105,979,421 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 54.3 % | 204 of 212 | 234 | 119 |
| slot 4 | mpmc | aimed | 4 | 38.1 % | 73 of 73 | 2,276 | 0 |
| slot 7 | mpsc | aimed | 4 | 54.8 % | 205 of 213 | 842 | 121 |
| slot 8 | mpsc | aimed | 4 | 31.4 % | 73 of 73 | 7,635 | 0 |
| slot 6 | spmc | aimed | 4 | 52.0 % | 209 of 220 | 915 | 123 |
| slot 7 | spmc | aimed | 4 | 30.0 % | 80 of 86 | 4,212 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T18:56:51Z | mpsc | 1 | random | flash | 1,000,000 | 0x350a7beeu / 0xee6f7e81u / 0x201bd1f5u | valid |
| 1 | 2026-12-13T19:02:29Z | spmc | 1 | random | flash | 1,000,000 | 0xaf78cdcfu / 0x364533deu / 0x5e5c39a5u | valid |
| 2 | 2026-12-13T19:09:48Z | mpmc | 1 | random | flash | 1,000,000 | 0xefc2720eu / 0x148456b9u / 0x1d7ff462u | valid |
| 3 | 2026-12-13T19:10:35Z | mpsc | 2 | random | flash | 1,000,000 | 0x100cc813u / 0xb92b5aabu / 0x3db3f92cu | valid |
| 4 | 2026-12-13T19:13:20Z | spmc | 2 | random | flash | 1,000,000 | 0x3f906873u / 0xd2e0a434u / 0xf0145f47u | valid |
| 5 | 2026-12-13T19:16:14Z | mpmc | 2 | random | flash | 1,000,000 | 0x6104ade5u / 0xce76f050u / 0xdaf99ca8u | valid |
| 6 | 2026-12-13T19:17:15Z | mpsc | 3 | aimed | flash | 500,000 | 0x93827ef4u / 0xb4550a82u / 0x7c9d7f4eu | valid |
| 7 | 2026-12-13T19:19:26Z | spmc | 3 | aimed | flash | 500,000 | 0x86181c54u / 0x106b6583u / 0xfa7a05efu | valid |
| 8 | 2026-12-13T19:21:41Z | mpmc | 3 | aimed | flash | 500,000 | 0x38db1eeau / 0xb1c70ec3u / 0xcceaa4f2u | valid |
| 9 | 2026-12-13T19:22:29Z | mpsc | 4 | aimed | flash | 300,000 | 0xc59d7620u / 0x76592775u / 0xd89a2447u | valid |
| 10 | 2026-12-13T19:23:37Z | spmc | 4 | aimed | flash | 300,000 | 0xef10ba68u / 0xd8b8e55cu / 0x7bcb094au | valid |
| 11 | 2026-12-13T19:24:45Z | mpmc | 4 | aimed | flash | 300,000 | 0xa2d25244u / 0x3a40252fu / 0x88fff5fcu | valid |
| 12 | 2026-12-13T19:25:25Z | mpsc | 1 | random | flash | 1,000,000 | 0x31cb0f54u / 0x89616e86u / 0x40eedd6bu | valid |
| 13 | 2026-12-13T19:31:03Z | spmc | 1 | random | flash | 1,000,000 | 0x89fd7f2du / 0x4b90ab5eu / 0xbbbee939u | valid |
| 14 | 2026-12-13T19:38:21Z | mpmc | 1 | random | flash | 1,000,000 | 0xae141fd3u / 0x6a696005u / 0xf2690d0eu | valid |
| 15 | 2026-12-13T19:39:07Z | mpsc | 2 | random | flash | 1,000,000 | 0x625154e6u / 0x74ba735du / 0xfbceae66u | valid |
| 16 | 2026-12-13T19:41:53Z | spmc | 2 | random | flash | 1,000,000 | 0xf0a4706bu / 0x8bce8a6eu / 0x925948aau | valid |
| 17 | 2026-12-13T19:44:46Z | mpmc | 2 | random | flash | 1,000,000 | 0xdf934f2du / 0x0226ed6eu / 0xd3aa8bb7u | valid |
| 18 | 2026-12-13T19:45:48Z | mpsc | 3 | aimed | flash | 500,000 | 0x35df1ba3u / 0x8280bf35u / 0x6cf45ec3u | valid |
| 19 | 2026-12-13T19:47:59Z | spmc | 3 | aimed | flash | 500,000 | 0x63fcdb27u / 0x08fc6176u / 0xd16aeb37u | valid |
| 20 | 2026-12-13T19:50:14Z | mpmc | 3 | aimed | flash | 500,000 | 0xae26266eu / 0x9fda5b92u / 0x44a0052au | valid |
| 21 | 2026-12-13T19:51:02Z | mpsc | 4 | aimed | flash | 300,000 | 0x87073708u / 0x63fbe51bu / 0x532eb07au | valid |
| 22 | 2026-12-13T19:52:10Z | spmc | 4 | aimed | flash | 300,000 | 0x8823a1ffu / 0xe5e61311u / 0xcca4d577u | valid |
| 23 | 2026-12-13T19:53:17Z | mpmc | 4 | aimed | flash | 300,000 | 0xe7da8be0u / 0x4ea8ba71u / 0x605d7dd5u | valid |
