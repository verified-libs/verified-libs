# MPSC/SPMC campaign mp-campaign-20261216T082303Z-lwrb-nrf5340dk-mp-flash-real-082303

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,119 | 8,796,539 | 0 | 587,416 | 4 of 8 |
| lwrb + PRIMASK lock (C) | mpmc | 8 | 5,600,591 | 9,690,117 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,513 | 62,204,935 | 162,191 | 174,801 | 8 of 8 |
| lwrb + PRIMASK lock (C) | mpsc | 8 | 5,600,539 | 61,351,964 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,005 | 63,371,714 | 747 | 148,178 | 8 of 8 |
| lwrb + PRIMASK lock (C) | spmc | 8 | 5,600,005 | 64,915,995 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 33.3 % | 8 of 8 | 3,584 | 0 |
| slot 5 | mpmc | aimed | 4 | 35.7 % | 54 of 58 | 2,448 | 0 |
| slot 10 | mpsc | aimed | 4 | 23.1 % | 54 of 58 | 6,975 | 0 |
| slot 7 | mpsc | aimed | 4 | 23.6 % | 8 of 8 | 10,229 | 0 |
| slot 6 | spmc | aimed | 4 | 19.1 % | 19 of 20 | 2,924 | 6 |
| slot 9 | spmc | aimed | 4 | 20.5 % | 65 of 74 | 3,955 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T08:23:03Z | mpsc | 1 | random | flash | 1,000,000 | 0xb70a29bbu / 0xedc6cf65u / 0x1cba02f6u | valid |
| 1 | 2026-12-16T08:28:00Z | spmc | 1 | random | flash | 1,000,000 | 0x7614a9cfu / 0x9fa3ece5u / 0x67d25b2eu | valid |
| 2 | 2026-12-16T08:33:11Z | mpmc | 1 | random | flash | 1,000,000 | 0x99d7b675u / 0x27241f2eu / 0xacd77181u | valid |
| 3 | 2026-12-16T08:34:02Z | mpsc | 2 | random | flash | 1,000,000 | 0x884540b1u / 0x46741517u / 0xff281496u | valid |
| 4 | 2026-12-16T08:37:29Z | spmc | 2 | random | flash | 1,000,000 | 0x3bcbad01u / 0xf293e26fu / 0x2581701bu | valid |
| 5 | 2026-12-16T08:40:59Z | mpmc | 2 | random | flash | 1,000,000 | 0xa9f3c74cu / 0x943a9fb1u / 0x2f4562f9u | valid |
| 6 | 2026-12-16T08:42:07Z | mpsc | 3 | aimed | flash | 500,000 | 0x3a56e9b3u / 0x171b2abcu / 0xac00b23cu | valid |
| 7 | 2026-12-16T08:44:07Z | spmc | 3 | aimed | flash | 500,000 | 0x3b4545eeu / 0x73aac978u / 0xe088d3f9u | valid |
| 8 | 2026-12-16T08:46:06Z | mpmc | 3 | aimed | flash | 500,000 | 0x299d2273u / 0x983edc13u / 0x9f128722u | valid |
| 9 | 2026-12-16T08:46:57Z | mpsc | 4 | aimed | flash | 300,000 | 0x19bd53a2u / 0x8ebb6942u / 0x2d732c01u | valid |
| 10 | 2026-12-16T08:48:11Z | spmc | 4 | aimed | flash | 300,000 | 0x0957ac7au / 0x57db2370u / 0x930ea0c2u | valid |
| 11 | 2026-12-16T08:49:24Z | mpmc | 4 | aimed | flash | 300,000 | 0x210a669du / 0xd8cc18efu / 0x0a981aaeu | valid |
| 12 | 2026-12-16T08:50:09Z | mpsc | 1 | random | flash | 1,000,000 | 0x59a690bbu / 0x3ed3575fu / 0x06750d66u | valid |
| 13 | 2026-12-16T08:55:05Z | spmc | 1 | random | flash | 1,000,000 | 0xbb654b4cu / 0xecc8a29fu / 0x778064a9u | valid |
| 14 | 2026-12-16T09:00:17Z | mpmc | 1 | random | flash | 1,000,000 | 0xdf240583u / 0xea50235eu / 0xc1433ccau | valid |
| 15 | 2026-12-16T09:01:08Z | mpsc | 2 | random | flash | 1,000,000 | 0x942049c2u / 0xdf9bf274u / 0xd715800fu | valid |
| 16 | 2026-12-16T09:04:35Z | spmc | 2 | random | flash | 1,000,000 | 0x37bff248u / 0x467f44c3u / 0x520ba4f2u | valid |
| 17 | 2026-12-16T09:08:05Z | mpmc | 2 | random | flash | 1,000,000 | 0xf0fca35fu / 0x88da33e6u / 0xa0033305u | valid |
| 18 | 2026-12-16T09:09:13Z | mpsc | 3 | aimed | flash | 500,000 | 0xaa2095cau / 0xa4e9c329u / 0x4dd7e6e6u | valid |
| 19 | 2026-12-16T09:11:13Z | spmc | 3 | aimed | flash | 500,000 | 0xd3e9020bu / 0x9a7a0171u / 0x471f672au | valid |
| 20 | 2026-12-16T09:13:12Z | mpmc | 3 | aimed | flash | 500,000 | 0xe28f3bf8u / 0x1b4fc66eu / 0xdc1ba410u | valid |
| 21 | 2026-12-16T09:14:03Z | mpsc | 4 | aimed | flash | 300,000 | 0xe084c7cfu / 0x63fdfcefu / 0x0868ed9eu | valid |
| 22 | 2026-12-16T09:15:17Z | spmc | 4 | aimed | flash | 300,000 | 0x526b0773u / 0x930bbe20u / 0x684a4716u | valid |
| 23 | 2026-12-16T09:16:30Z | mpmc | 4 | aimed | flash | 300,000 | 0x410ecf53u / 0xc39c05f8u / 0x5074eb3cu | valid |
