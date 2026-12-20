# MPSC/SPMC campaign mp-campaign-20261211T054310Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,133 | 8,566,154 | 0 | 687,096 | 4 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpmc | 8 | 5,600,562 | 9,337,441 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,760 | 54,852,182 | 255,614 | 277,094 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpsc | 8 | 5,600,559 | 45,522,591 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,003 | 57,222,274 | 1,663 | 257,669 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | spmc | 8 | 5,600,001 | 51,106,607 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState, Topology::MPMC | mpmc | aimed | 4 | 23.9 % | 10 of 10 | 6,720 | 1 |
| slot 5 | mpmc | aimed | 4 | 38.2 % | 73 of 73 | 2,277 | 0 |
| control: an SPSC queue with two producers | mpsc | aimed | 4 | 17.0 % | 11 of 11 | 19,461 | 0 |
| slot 10 | mpsc | aimed | 4 | 31.4 % | 73 of 73 | 7,581 | 0 |
| control: an SPSC queue with two consumers | spmc | aimed | 4 | 17.0 % | 23 of 23 | 2,660 | 5 |
| slot 9 | spmc | aimed | 4 | 30.0 % | 82 of 86 | 4,187 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T05:43:10Z | mpsc | 1 | random | flash | 1,000,000 | 0x4e85c70eu / 0x89ab9dafu / 0x41888e28u | valid |
| 1 | 2026-12-11T05:47:07Z | spmc | 1 | random | flash | 1,000,000 | 0xa459d8b6u / 0x52c7cb4du / 0x99ad053du | valid |
| 2 | 2026-12-11T05:51:30Z | mpmc | 1 | random | flash | 1,000,000 | 0x89b16bb1u / 0x896e6d83u / 0xe386e988u | valid |
| 3 | 2026-12-11T05:52:16Z | mpsc | 2 | random | flash | 1,000,000 | 0xef3de225u / 0x09bc0c3fu / 0x24606c70u | valid |
| 4 | 2026-12-11T05:54:49Z | spmc | 2 | random | flash | 1,000,000 | 0xca562f80u / 0x5596ad8au / 0x958e2c94u | valid |
| 5 | 2026-12-11T05:57:26Z | mpmc | 2 | random | flash | 1,000,000 | 0xc747253bu / 0x8434eb47u / 0x97dc1f31u | valid |
| 6 | 2026-12-11T05:58:26Z | mpsc | 3 | aimed | flash | 500,000 | 0x2be447b1u / 0x7ef75ec6u / 0xa3b9f206u | valid |
| 7 | 2026-12-11T06:00:18Z | spmc | 3 | aimed | flash | 500,000 | 0xd1762216u / 0xc406bb04u / 0xb7ad0200u | valid |
| 8 | 2026-12-11T06:02:12Z | mpmc | 3 | aimed | flash | 500,000 | 0xb6b05a66u / 0x8f6e281cu / 0x81079cb7u | valid |
| 9 | 2026-12-11T06:02:57Z | mpsc | 4 | aimed | flash | 300,000 | 0x3eb711deu / 0x16277f07u / 0x2c8427f0u | valid |
| 10 | 2026-12-11T06:04:00Z | spmc | 4 | aimed | flash | 300,000 | 0x7bfd6b0au / 0xc4fdb937u / 0x651e92c6u | valid |
| 11 | 2026-12-11T06:05:03Z | mpmc | 4 | aimed | flash | 300,000 | 0xfb288898u / 0xa1fa6857u / 0x4f823173u | valid |
| 12 | 2026-12-11T06:05:41Z | mpsc | 1 | random | flash | 1,000,000 | 0x91bb7b96u / 0xe966657eu / 0x82b8f98cu | valid |
| 13 | 2026-12-11T06:09:38Z | spmc | 1 | random | flash | 1,000,000 | 0xfd59033au / 0xa8521a09u / 0x79d800f0u | valid |
| 14 | 2026-12-11T06:14:00Z | mpmc | 1 | random | flash | 1,000,000 | 0x5da6600fu / 0x9386558cu / 0x4abf8be7u | valid |
| 15 | 2026-12-11T06:14:46Z | mpsc | 2 | random | flash | 1,000,000 | 0xddf06047u / 0xb987a5ccu / 0x57a49880u | valid |
| 16 | 2026-12-11T06:17:19Z | spmc | 2 | random | flash | 1,000,000 | 0x4fcfda21u / 0x348b02e5u / 0x077ae79fu | valid |
| 17 | 2026-12-11T06:19:56Z | mpmc | 2 | random | flash | 1,000,000 | 0xb4aa232fu / 0xe1d63eeau / 0x711372f1u | valid |
| 18 | 2026-12-11T06:20:56Z | mpsc | 3 | aimed | flash | 500,000 | 0x502b7a37u / 0x46b8e8c0u / 0x9c050e74u | valid |
| 19 | 2026-12-11T06:22:49Z | spmc | 3 | aimed | flash | 500,000 | 0x92df4c0du / 0x271b5ff5u / 0x045195d4u | valid |
| 20 | 2026-12-11T06:24:42Z | mpmc | 3 | aimed | flash | 500,000 | 0x342d94f7u / 0xab24e13bu / 0x94aab863u | valid |
| 21 | 2026-12-11T06:25:27Z | mpsc | 4 | aimed | flash | 300,000 | 0x8f862783u / 0xe521ee3eu / 0xae9baf1eu | valid |
| 22 | 2026-12-11T06:26:31Z | spmc | 4 | aimed | flash | 300,000 | 0x1845a7d8u / 0x6b8657c5u / 0x6b7dccebu | valid |
| 23 | 2026-12-11T06:27:33Z | mpmc | 4 | aimed | flash | 300,000 | 0x60fe019bu / 0xcb436e8eu / 0x37418908u | valid |
