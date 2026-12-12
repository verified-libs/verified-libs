# MPSC/SPMC campaign mp-campaign-20261212T103357Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,105 | 8,778,934 | 0 | 623,040 | 4 of 8 |
| embassy-sync Channel (Rust) | mpmc | 8 | 5,600,585 | 9,814,202 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,527 | 62,183,316 | 162,265 | 174,875 | 8 of 8 |
| embassy-sync Channel (Rust) | mpsc | 8 | 5,600,759 | 63,416,039 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,003 | 63,340,105 | 761 | 148,345 | 8 of 8 |
| embassy-sync Channel (Rust) | spmc | 8 | 5,600,007 | 76,578,056 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 42.0 % | 25 of 26 | 2,712 | 0 |
| slot 4 | mpmc | aimed | 4 | 35.8 % | 54 of 58 | 2,432 | 0 |
| slot 7 | mpsc | aimed | 4 | 33.3 % | 25 of 26 | 7,910 | 0 |
| slot 8 | mpsc | aimed | 4 | 23.1 % | 54 of 58 | 6,968 | 0 |
| slot 6 | spmc | aimed | 4 | 33.8 % | 36 of 38 | 5,728 | 6 |
| slot 7 | spmc | aimed | 4 | 20.5 % | 65 of 70 | 3,946 | 6 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T10:33:57Z | mpsc | 1 | random | flash | 1,000,000 | 0x7be0ce70u / 0x34025ca5u / 0x6684bd41u | valid |
| 1 | 2026-12-12T10:38:59Z | spmc | 1 | random | flash | 1,000,000 | 0xc5bfe105u / 0x7e96a24bu / 0x2498f361u | valid |
| 2 | 2026-12-12T10:44:46Z | mpmc | 1 | random | flash | 1,000,000 | 0xe0e24c55u / 0x19850806u / 0xcc1a3be1u | valid |
| 3 | 2026-12-12T10:45:37Z | mpsc | 2 | random | flash | 1,000,000 | 0xe26de238u / 0x54ff58a5u / 0x98f8b448u | valid |
| 4 | 2026-12-12T10:49:05Z | spmc | 2 | random | flash | 1,000,000 | 0x7a9a9205u / 0xa430307du / 0x4210ce5eu | valid |
| 5 | 2026-12-12T10:52:42Z | mpmc | 2 | random | flash | 1,000,000 | 0xb2b22f95u / 0xa4d8ca3cu / 0x34e2ef77u | valid |
| 6 | 2026-12-12T10:53:50Z | mpsc | 3 | aimed | flash | 500,000 | 0x72fbb04bu / 0x902770e6u / 0xc015fa06u | valid |
| 7 | 2026-12-12T10:55:50Z | spmc | 3 | aimed | flash | 500,000 | 0x57893eaau / 0x96e98848u / 0x03a202f5u | valid |
| 8 | 2026-12-12T10:57:52Z | mpmc | 3 | aimed | flash | 500,000 | 0x955289bau / 0xa3e01221u / 0xd5e82293u | valid |
| 9 | 2026-12-12T10:58:43Z | mpsc | 4 | aimed | flash | 300,000 | 0x3e535de9u / 0x87f6db54u / 0xe2fa6502u | valid |
| 10 | 2026-12-12T10:59:58Z | spmc | 4 | aimed | flash | 300,000 | 0x0f7adf8fu / 0x7bcca46cu / 0xf9c5e295u | valid |
| 11 | 2026-12-12T11:01:12Z | mpmc | 4 | aimed | flash | 300,000 | 0x2fd8d28bu / 0xf7a756e6u / 0xb83f3fb8u | valid |
| 12 | 2026-12-12T11:01:57Z | mpsc | 1 | random | flash | 1,000,000 | 0xdfeef6a7u / 0xbe71431fu / 0x3dd41959u | valid |
| 13 | 2026-12-12T11:06:59Z | spmc | 1 | random | flash | 1,000,000 | 0x478d8813u / 0xc2bdf572u / 0x4c38c9edu | valid |
| 14 | 2026-12-12T11:12:46Z | mpmc | 1 | random | flash | 1,000,000 | 0x0696c09au / 0x52a06af6u / 0x41ac6714u | valid |
| 15 | 2026-12-12T11:13:37Z | mpsc | 2 | random | flash | 1,000,000 | 0xc5c7ec26u / 0x62aaf03cu / 0xa5020c22u | valid |
| 16 | 2026-12-12T11:17:05Z | spmc | 2 | random | flash | 1,000,000 | 0xf52e973cu / 0x3da461abu / 0xc6b53c0du | valid |
| 17 | 2026-12-12T11:20:41Z | mpmc | 2 | random | flash | 1,000,000 | 0xd4d2890au / 0x78771222u / 0xa9d62fedu | valid |
| 18 | 2026-12-12T11:21:49Z | mpsc | 3 | aimed | flash | 500,000 | 0x47da6403u / 0x985ca43eu / 0x0df411dcu | valid |
| 19 | 2026-12-12T11:23:50Z | spmc | 3 | aimed | flash | 500,000 | 0xa97a6231u / 0x0bf1ca61u / 0x2b7f387du | valid |
| 20 | 2026-12-12T11:25:52Z | mpmc | 3 | aimed | flash | 500,000 | 0x68c0de70u / 0x6f0657b6u / 0xed9b96d4u | valid |
| 21 | 2026-12-12T11:26:43Z | mpsc | 4 | aimed | flash | 300,000 | 0x1380a1c4u / 0x5bec5ef8u / 0x3b144eaeu | valid |
| 22 | 2026-12-12T11:27:58Z | spmc | 4 | aimed | flash | 300,000 | 0x2712a168u / 0x17092059u / 0x4c946c77u | valid |
| 23 | 2026-12-12T11:29:12Z | mpmc | 4 | aimed | flash | 300,000 | 0x781b1c1cu / 0xc52defeeu / 0x573c583fu | valid |
