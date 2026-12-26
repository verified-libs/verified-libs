# MPSC/SPMC campaign mp-campaign-20261212T074627Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,055 | 7,503,417 | 0 | 515,917 | 4 of 8 |
| embassy-sync Channel (Rust) | mpmc | 8 | 5,600,541 | 8,428,695 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,502 | 28,699,088 | 192,294 | 205,198 | 8 of 8 |
| embassy-sync Channel (Rust) | mpsc | 8 | 5,600,506 | 29,341,196 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,003 | 28,414,082 | 1,328 | 203,428 | 8 of 8 |
| embassy-sync Channel (Rust) | spmc | 8 | 5,600,002 | 31,954,171 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 37.3 % | 19 of 26 | 1,870 | 0 |
| slot 4 | mpmc | aimed | 4 | 31.1 % | 41 of 64 | 2,458 | 8 |
| slot 7 | mpsc | aimed | 4 | 28.2 % | 16 of 26 | 4,596 | 1 |
| slot 8 | mpsc | aimed | 4 | 21.0 % | 46 of 68 | 4,424 | 4 |
| slot 6 | spmc | aimed | 4 | 28.5 % | 27 of 38 | 1,432 | 6 |
| slot 7 | spmc | aimed | 4 | 22.5 % | 58 of 76 | 3,728 | 10 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T07:46:27Z | mpsc | 1 | random | flash | 1,000,000 | 0xec931196u / 0xa03ea4a4u / 0xf751390au | valid |
| 1 | 2026-12-12T07:47:02Z | spmc | 1 | random | flash | 1,000,000 | 0x59b05b78u / 0x64e223ddu / 0xbba05ff9u | valid |
| 2 | 2026-12-12T07:47:37Z | mpmc | 1 | random | flash | 1,000,000 | 0x75556036u / 0xd39d1aecu / 0xf4b7a928u | valid |
| 3 | 2026-12-12T07:48:01Z | mpsc | 2 | random | flash | 1,000,000 | 0x9d5eead1u / 0x31a4f7f0u / 0x6017ffeau | valid |
| 4 | 2026-12-12T07:48:33Z | spmc | 2 | random | flash | 1,000,000 | 0x714f5503u / 0xe0d79117u / 0xe22579d0u | valid |
| 5 | 2026-12-12T07:49:06Z | mpmc | 2 | random | flash | 1,000,000 | 0x36870301u / 0xda8844beu / 0xba8571f7u | valid |
| 6 | 2026-12-12T07:49:31Z | mpsc | 3 | aimed | flash | 500,000 | 0xeafb7e3bu / 0x3d43902eu / 0xaab5d1ccu | valid |
| 7 | 2026-12-12T07:49:58Z | spmc | 3 | aimed | flash | 500,000 | 0xf49bf609u / 0x79a0a2bcu / 0xbb18fd48u | valid |
| 8 | 2026-12-12T07:50:24Z | mpmc | 3 | aimed | flash | 500,000 | 0xc52268f0u / 0xdd27aa74u / 0x5c905a6du | valid |
| 9 | 2026-12-12T07:50:47Z | mpsc | 4 | aimed | flash | 300,000 | 0x08cd7b50u / 0xd7057ffdu / 0xb308bcd8u | valid |
| 10 | 2026-12-12T07:51:11Z | spmc | 4 | aimed | flash | 300,000 | 0x6be0c0a8u / 0xcae55f0bu / 0x5cf0a2f8u | valid |
| 11 | 2026-12-12T07:51:35Z | mpmc | 4 | aimed | flash | 300,000 | 0x6d77c098u / 0xa962e1ceu / 0x3044fd8fu | valid |
| 12 | 2026-12-12T07:51:58Z | mpsc | 1 | random | flash | 1,000,000 | 0x091196cfu / 0x9da430fcu / 0xfc7d4180u | valid |
| 13 | 2026-12-12T07:52:32Z | spmc | 1 | random | flash | 1,000,000 | 0xe4c99303u / 0xf28633c5u / 0x270445bcu | valid |
| 14 | 2026-12-12T07:53:08Z | mpmc | 1 | random | flash | 1,000,000 | 0x4165f1cdu / 0x1be01d48u / 0x03c8bd07u | valid |
| 15 | 2026-12-12T07:53:32Z | mpsc | 2 | random | flash | 1,000,000 | 0x848296d6u / 0x881321fbu / 0x8e67ad68u | valid |
| 16 | 2026-12-12T07:54:04Z | spmc | 2 | random | flash | 1,000,000 | 0xd3971199u / 0x7d714341u / 0x79dbcb71u | valid |
| 17 | 2026-12-12T07:54:37Z | mpmc | 2 | random | flash | 1,000,000 | 0xb9e3776cu / 0xb7a232bfu / 0xdcc02306u | valid |
| 18 | 2026-12-12T07:55:02Z | mpsc | 3 | aimed | flash | 500,000 | 0x55a107f6u / 0xdab29cd5u / 0x8747fde9u | valid |
| 19 | 2026-12-12T07:55:28Z | spmc | 3 | aimed | flash | 500,000 | 0x82d49229u / 0xaf986e59u / 0xf5f0039du | valid |
| 20 | 2026-12-12T07:55:55Z | mpmc | 3 | aimed | flash | 500,000 | 0x0cb2f2eeu / 0xfa5be5bfu / 0xbf8f9be9u | valid |
| 21 | 2026-12-12T07:56:18Z | mpsc | 4 | aimed | flash | 300,000 | 0xbad956abu / 0x4540fb10u / 0x1b3bb348u | valid |
| 22 | 2026-12-12T07:56:42Z | spmc | 4 | aimed | flash | 300,000 | 0xd2955539u / 0xcba6ba09u / 0xc58bfea5u | valid |
| 23 | 2026-12-12T07:57:06Z | mpmc | 4 | aimed | flash | 300,000 | 0x00760051u / 0x7ce6b866u / 0xe4eec82fu | valid |
