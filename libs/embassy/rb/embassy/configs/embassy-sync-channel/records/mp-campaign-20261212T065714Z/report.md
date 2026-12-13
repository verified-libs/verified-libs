# MPSC/SPMC campaign mp-campaign-20261212T065714Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,053 | 8,568,196 | 0 | 686,082 | 4 of 8 |
| embassy-sync Channel (Rust) | mpmc | 8 | 5,600,596 | 9,713,599 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,761 | 54,861,632 | 255,071 | 276,482 | 8 of 8 |
| embassy-sync Channel (Rust) | mpsc | 8 | 5,600,762 | 50,053,520 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,001 | 57,231,985 | 1,651 | 257,483 | 8 of 8 |
| embassy-sync Channel (Rust) | spmc | 8 | 5,600,002 | 61,982,283 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 45.3 % | 186 of 190 | 218 | 34 |
| slot 4 | mpmc | aimed | 4 | 38.2 % | 73 of 73 | 2,273 | 0 |
| slot 7 | mpsc | aimed | 4 | 36.8 % | 189 of 194 | 784 | 35 |
| slot 8 | mpsc | aimed | 4 | 31.4 % | 73 of 73 | 7,613 | 0 |
| slot 6 | spmc | aimed | 4 | 37.6 % | 193 of 203 | 781 | 38 |
| slot 7 | spmc | aimed | 4 | 30.0 % | 80 of 86 | 4,163 | 4 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T06:57:15Z | mpsc | 1 | random | flash | 1,000,000 | 0x0df1898du / 0xae049b29u / 0x5f5615dbu | valid |
| 1 | 2026-12-12T07:01:22Z | spmc | 1 | random | flash | 1,000,000 | 0x576b1fd5u / 0x0d540142u / 0xa64de630u | valid |
| 2 | 2026-12-12T07:06:14Z | mpmc | 1 | random | flash | 1,000,000 | 0x18b602c8u / 0xd2d0ea58u / 0x3c17e444u | valid |
| 3 | 2026-12-12T07:07:00Z | mpsc | 2 | random | flash | 1,000,000 | 0x679a22e8u / 0x439f61e8u / 0x9ed64edau | valid |
| 4 | 2026-12-12T07:09:35Z | spmc | 2 | random | flash | 1,000,000 | 0xf2082946u / 0x8af585d6u / 0x077358afu | valid |
| 5 | 2026-12-12T07:12:16Z | mpmc | 2 | random | flash | 1,000,000 | 0x0648a6bfu / 0x6b62eef9u / 0x73ab67bbu | valid |
| 6 | 2026-12-12T07:13:16Z | mpsc | 3 | aimed | flash | 500,000 | 0x8468338bu / 0x7144492eu / 0xd43febe9u | valid |
| 7 | 2026-12-12T07:15:17Z | spmc | 3 | aimed | flash | 500,000 | 0xca2396ffu / 0xd8b94011u / 0x9996e811u | valid |
| 8 | 2026-12-12T07:17:21Z | mpmc | 3 | aimed | flash | 500,000 | 0x4df7a470u / 0x6438fdccu / 0xc3cdbbc2u | valid |
| 9 | 2026-12-12T07:18:08Z | mpsc | 4 | aimed | flash | 300,000 | 0xa23b00e9u / 0x74b07943u / 0x6f5ee01fu | valid |
| 10 | 2026-12-12T07:19:13Z | spmc | 4 | aimed | flash | 300,000 | 0x461d0337u / 0xf16b413bu / 0x2368ace1u | valid |
| 11 | 2026-12-12T07:20:18Z | mpmc | 4 | aimed | flash | 300,000 | 0xeaac6df9u / 0xdd464d3eu / 0xb3b4dc97u | valid |
| 12 | 2026-12-12T07:20:58Z | mpsc | 1 | random | flash | 1,000,000 | 0x56a5c48fu / 0x69d76bdeu / 0xb04e4ecfu | valid |
| 13 | 2026-12-12T07:25:04Z | spmc | 1 | random | flash | 1,000,000 | 0x472cab7cu / 0xe94140b2u / 0x486e1289u | valid |
| 14 | 2026-12-12T07:29:56Z | mpmc | 1 | random | flash | 1,000,000 | 0x1128a196u / 0x28326191u / 0x060fe422u | valid |
| 15 | 2026-12-12T07:30:42Z | mpsc | 2 | random | flash | 1,000,000 | 0x4c39d155u / 0x5e1fe470u / 0x2c580734u | valid |
| 16 | 2026-12-12T07:33:17Z | spmc | 2 | random | flash | 1,000,000 | 0x435845b7u / 0x355f840bu / 0xe8ed5472u | valid |
| 17 | 2026-12-12T07:35:58Z | mpmc | 2 | random | flash | 1,000,000 | 0x5046eaa3u / 0x9ca92186u / 0x270f9c71u | valid |
| 18 | 2026-12-12T07:36:59Z | mpsc | 3 | aimed | flash | 500,000 | 0x9f3a085du / 0xce0e9de9u / 0x42f19f81u | valid |
| 19 | 2026-12-12T07:39:00Z | spmc | 3 | aimed | flash | 500,000 | 0x2d910ad7u / 0xebdfdb2eu / 0xddec829au | valid |
| 20 | 2026-12-12T07:41:03Z | mpmc | 3 | aimed | flash | 500,000 | 0xc42c3888u / 0x1175735du / 0xe5cf88acu | valid |
| 21 | 2026-12-12T07:41:50Z | mpsc | 4 | aimed | flash | 300,000 | 0xa4b4050fu / 0xeb42fc9au / 0x671d54aeu | valid |
| 22 | 2026-12-12T07:42:56Z | spmc | 4 | aimed | flash | 300,000 | 0xbe62585cu / 0x5963d6e9u / 0xf025a2ddu | valid |
| 23 | 2026-12-12T07:44:01Z | mpmc | 4 | aimed | flash | 300,000 | 0x45130e30u / 0xac76c054u / 0x2cbf17a1u | valid |
