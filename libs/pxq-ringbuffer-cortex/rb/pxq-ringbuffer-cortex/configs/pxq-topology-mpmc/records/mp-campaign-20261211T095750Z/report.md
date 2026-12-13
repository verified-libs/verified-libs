# MPSC/SPMC campaign mp-campaign-20261211T095750Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,046 | 7,504,591 | 0 | 515,396 | 4 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpmc | 8 | 5,600,544 | 8,150,947 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,509 | 28,700,031 | 190,975 | 203,827 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpsc | 8 | 5,600,459 | 27,619,653 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,001 | 28,422,162 | 1,233 | 200,450 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | spmc | 8 | 5,600,005 | 28,511,764 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState, Topology::MPMC | mpmc | aimed | 4 | 22.8 % | 5 of 8 | 8,854 | 1 |
| slot 5 | mpmc | aimed | 4 | 31.0 % | 41 of 60 | 2,457 | 8 |
| control: an SPSC queue with two producers | mpsc | aimed | 4 | 14.9 % | 5 of 9 | 4,057 | 0 |
| slot 10 | mpsc | aimed | 4 | 20.9 % | 46 of 68 | 4,296 | 4 |
| control: an SPSC queue with two consumers | spmc | aimed | 4 | 15.7 % | 14 of 24 | 1,052 | 7 |
| slot 9 | spmc | aimed | 4 | 22.4 % | 58 of 76 | 3,772 | 10 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T09:57:51Z | mpsc | 1 | random | flash | 1,000,000 | 0x3c401642u / 0x69d78caau / 0x1b3ed8bbu | valid |
| 1 | 2026-12-11T09:58:25Z | spmc | 1 | random | flash | 1,000,000 | 0x61971ddeu / 0xb2a1d9a6u / 0x99e28665u | valid |
| 2 | 2026-12-11T09:58:59Z | mpmc | 1 | random | flash | 1,000,000 | 0xe0f3de6bu / 0x167afba8u / 0xed078437u | valid |
| 3 | 2026-12-11T09:59:22Z | mpsc | 2 | random | flash | 1,000,000 | 0xff703177u / 0x11f0aacbu / 0xe85c38b6u | valid |
| 4 | 2026-12-11T09:59:54Z | spmc | 2 | random | flash | 1,000,000 | 0xb741f71au / 0x0d36d95du / 0xbad97f56u | valid |
| 5 | 2026-12-11T10:00:26Z | mpmc | 2 | random | flash | 1,000,000 | 0x2e2cd747u / 0x9a6d1f84u / 0x9193a954u | valid |
| 6 | 2026-12-11T10:00:51Z | mpsc | 3 | aimed | flash | 500,000 | 0x7cb9b057u / 0xabce3555u / 0x03822c49u | valid |
| 7 | 2026-12-11T10:01:17Z | spmc | 3 | aimed | flash | 500,000 | 0x3e9cdfb7u / 0x2bc28801u / 0x9b7bcb01u | valid |
| 8 | 2026-12-11T10:01:44Z | mpmc | 3 | aimed | flash | 500,000 | 0x49780d05u / 0xe3a75030u / 0x0575340au | valid |
| 9 | 2026-12-11T10:02:06Z | mpsc | 4 | aimed | flash | 300,000 | 0xd707b508u / 0x52b7bfb9u / 0xf6349d28u | valid |
| 10 | 2026-12-11T10:02:30Z | spmc | 4 | aimed | flash | 300,000 | 0x10cc3ca9u / 0x9ae39904u / 0x0b0146d9u | valid |
| 11 | 2026-12-11T10:02:54Z | mpmc | 4 | aimed | flash | 300,000 | 0x631e4798u / 0xe5140e65u / 0x9bbc6f28u | valid |
| 12 | 2026-12-11T10:03:16Z | mpsc | 1 | random | flash | 1,000,000 | 0x399c98e8u / 0x3e4af573u / 0xf8964aecu | valid |
| 13 | 2026-12-11T10:03:50Z | spmc | 1 | random | flash | 1,000,000 | 0xdae54fe9u / 0xf3a02e22u / 0x72c6d184u | valid |
| 14 | 2026-12-11T10:04:24Z | mpmc | 1 | random | flash | 1,000,000 | 0x76868ce1u / 0x91bd81b7u / 0xa0756184u | valid |
| 15 | 2026-12-11T10:04:47Z | mpsc | 2 | random | flash | 1,000,000 | 0x7c7d9eb7u / 0x4f388f9fu / 0x1be27ef0u | valid |
| 16 | 2026-12-11T10:05:19Z | spmc | 2 | random | flash | 1,000,000 | 0xb3e35f76u / 0x1596e382u / 0xf8e0fc7fu | valid |
| 17 | 2026-12-11T10:05:51Z | mpmc | 2 | random | flash | 1,000,000 | 0xc29ec2eau / 0xd0e0b828u / 0x59b9d7a4u | valid |
| 18 | 2026-12-11T10:06:16Z | mpsc | 3 | aimed | flash | 500,000 | 0x27e719f8u / 0x45de989bu / 0xfa2a5f46u | valid |
| 19 | 2026-12-11T10:06:42Z | spmc | 3 | aimed | flash | 500,000 | 0xe7d0b326u / 0x4560bbe3u / 0x328048f0u | valid |
| 20 | 2026-12-11T10:07:08Z | mpmc | 3 | aimed | flash | 500,000 | 0xbb04604au / 0x048ec39du / 0xffa82c05u | valid |
| 21 | 2026-12-11T10:07:31Z | mpsc | 4 | aimed | flash | 300,000 | 0xbc0e1c20u / 0xaa632f79u / 0x5ba16665u | valid |
| 22 | 2026-12-11T10:07:55Z | spmc | 4 | aimed | flash | 300,000 | 0xd287e9a7u / 0x98f69dceu / 0x44f56a2bu | valid |
| 23 | 2026-12-11T10:08:19Z | mpmc | 4 | aimed | flash | 300,000 | 0x1f28a87au / 0xf8c40f2au / 0xe1016a95u | valid |
