# MPSC/SPMC campaign mp-campaign-20261212T010805Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,059 | 7,664,232 | 0 | 574,938 | 4 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpmc | 8 | 5,600,528 | 8,423,912 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,515 | 30,749,495 | 114,587 | 122,064 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | mpsc | 8 | 5,600,508 | 28,985,587 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,008 | 30,747,750 | 970 | 111,687 | 8 of 8 |
| pxq RingBuffer_PackedState, Topology::MPMC | spmc | 8 | 5,600,008 | 30,248,361 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState, Topology::MPMC | mpmc | aimed | 4 | 2.6 % | 5 of 5 | 3,885 | 4 |
| slot 5 | mpmc | aimed | 4 | 28.0 % | 54 of 58 | 2,422 | 0 |
| control: an SPSC queue with two producers | mpsc | aimed | 4 | 1.8 % | 5 of 5 | 5,562 | 4 |
| slot 10 | mpsc | aimed | 4 | 17.9 % | 54 of 58 | 5,509 | 0 |
| control: an SPSC queue with two consumers | spmc | aimed | 4 | 2.9 % | 16 of 17 | 1,454 | 10 |
| slot 9 | spmc | aimed | 4 | 18.7 % | 65 of 70 | 4,516 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T01:08:06Z | mpsc | 1 | random | flash | 1,000,000 | 0xf003232fu / 0x8f6ae1f8u / 0x465fc836u | valid |
| 1 | 2026-12-12T01:09:18Z | spmc | 1 | random | flash | 1,000,000 | 0xea8286d0u / 0x79f6ae45u / 0x319df3bdu | valid |
| 2 | 2026-12-12T01:10:32Z | mpmc | 1 | random | flash | 1,000,000 | 0x7a81fa65u / 0xb6140759u / 0xdaea92bdu | valid |
| 3 | 2026-12-12T01:11:06Z | mpsc | 2 | random | flash | 1,000,000 | 0xfee0007bu / 0x54a15c57u / 0xa7133aecu | valid |
| 4 | 2026-12-12T01:12:13Z | spmc | 2 | random | flash | 1,000,000 | 0x33c4d201u / 0x08cfbdc9u / 0xa1578c40u | valid |
| 5 | 2026-12-12T01:13:20Z | mpmc | 2 | random | flash | 1,000,000 | 0x19a6cf58u / 0xeb1c2e0cu / 0x8ecf6387u | valid |
| 6 | 2026-12-12T01:14:00Z | mpsc | 3 | aimed | flash | 500,000 | 0xdde011aau / 0xc7781027u / 0x93dabfe9u | valid |
| 7 | 2026-12-12T01:14:46Z | spmc | 3 | aimed | flash | 500,000 | 0x1e15e0e8u / 0x0762873bu / 0x394bfc44u | valid |
| 8 | 2026-12-12T01:15:33Z | mpmc | 3 | aimed | flash | 500,000 | 0xb84832cdu / 0x98ac5adeu / 0x77fb9260u | valid |
| 9 | 2026-12-12T01:16:06Z | mpsc | 4 | aimed | flash | 300,000 | 0x1ccc2e7au / 0x0a8604afu / 0xff687676u | valid |
| 10 | 2026-12-12T01:16:42Z | spmc | 4 | aimed | flash | 300,000 | 0x4912944cu / 0x00b05078u / 0xda1fe4c8u | valid |
| 11 | 2026-12-12T01:17:19Z | mpmc | 4 | aimed | flash | 300,000 | 0x7137d14cu / 0x80ef6882u / 0x615db6bcu | valid |
| 12 | 2026-12-12T01:17:49Z | mpsc | 1 | random | flash | 1,000,000 | 0xefdd10e7u / 0x3096bc1eu / 0x93aa5935u | valid |
| 13 | 2026-12-12T01:19:01Z | spmc | 1 | random | flash | 1,000,000 | 0xcbcf7abau / 0xf21dfc37u / 0x8e5f4e51u | valid |
| 14 | 2026-12-12T01:20:15Z | mpmc | 1 | random | flash | 1,000,000 | 0x75021a50u / 0xbbf085ccu / 0xfb58157bu | valid |
| 15 | 2026-12-12T01:20:49Z | mpsc | 2 | random | flash | 1,000,000 | 0x40bc3ae3u / 0x63cf958fu / 0x0e8514e2u | valid |
| 16 | 2026-12-12T01:21:56Z | spmc | 2 | random | flash | 1,000,000 | 0xe163e865u / 0x186ffa95u / 0x10a1ce63u | valid |
| 17 | 2026-12-12T01:23:03Z | mpmc | 2 | random | flash | 1,000,000 | 0xa194f6d4u / 0xf3085c14u / 0x00a722d5u | valid |
| 18 | 2026-12-12T01:23:43Z | mpsc | 3 | aimed | flash | 500,000 | 0x2da51c7fu / 0x1020503cu / 0x66583564u | valid |
| 19 | 2026-12-12T01:24:30Z | spmc | 3 | aimed | flash | 500,000 | 0x275e3404u / 0x61d0eebeu / 0xa5331283u | valid |
| 20 | 2026-12-12T01:25:17Z | mpmc | 3 | aimed | flash | 500,000 | 0x439e0db1u / 0xb3ae7552u / 0xbf25653cu | valid |
| 21 | 2026-12-12T01:25:49Z | mpsc | 4 | aimed | flash | 300,000 | 0x408071e4u / 0x497dd939u / 0xe678593eu | valid |
| 22 | 2026-12-12T01:26:25Z | spmc | 4 | aimed | flash | 300,000 | 0x3957da5bu / 0x10ffa017u / 0x267d13abu | valid |
| 23 | 2026-12-12T01:27:02Z | mpmc | 4 | aimed | flash | 300,000 | 0xc7c7e661u / 0xd98b5329u / 0x1132de9eu | valid |
