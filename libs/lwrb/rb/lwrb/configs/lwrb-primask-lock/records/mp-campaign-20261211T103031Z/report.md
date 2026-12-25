# MPSC/SPMC campaign mp-campaign-20261211T103031Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,042 | 7,503,638 | 0 | 516,464 | 4 of 8 |
| lwrb + PRIMASK lock (C) | mpmc | 8 | 5,600,562 | 8,388,427 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,493 | 28,683,994 | 190,921 | 203,887 | 8 of 8 |
| lwrb + PRIMASK lock (C) | mpsc | 8 | 5,600,509 | 29,455,168 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,002 | 28,397,976 | 1,280 | 201,724 | 8 of 8 |
| lwrb + PRIMASK lock (C) | spmc | 8 | 5,600,002 | 29,775,574 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 3 | mpmc | aimed | 4 | 39.7 % | 8 of 8 | 8,538 | 0 |
| slot 5 | mpmc | aimed | 4 | 31.0 % | 41 of 64 | 1,875 | 8 |
| slot 10 | mpsc | aimed | 4 | 21.0 % | 46 of 68 | 4,522 | 4 |
| slot 7 | mpsc | aimed | 4 | 26.4 % | 8 of 8 | 9,690 | 0 |
| slot 6 | spmc | aimed | 4 | 26.3 % | 17 of 20 | 1,385 | 6 |
| slot 9 | spmc | aimed | 4 | 22.4 % | 58 of 76 | 3,751 | 10 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11T10:30:31Z | mpsc | 1 | random | flash | 1,000,000 | 0x3b6f3b26u / 0x5eb721f3u / 0xefaf0ae2u | valid |
| 1 | 2026-12-11T10:31:06Z | spmc | 1 | random | flash | 1,000,000 | 0xa9b7da65u / 0xe9fcecf0u / 0x536c51f9u | valid |
| 2 | 2026-12-11T10:31:41Z | mpmc | 1 | random | flash | 1,000,000 | 0x6b1b30eeu / 0x438198bcu / 0x52e2440au | valid |
| 3 | 2026-12-11T10:32:05Z | mpsc | 2 | random | flash | 1,000,000 | 0x5dcc41b3u / 0x05a20e55u / 0x393e0628u | valid |
| 4 | 2026-12-11T10:32:37Z | spmc | 2 | random | flash | 1,000,000 | 0x660b66f4u / 0x92f39f3cu / 0x62bbedacu | valid |
| 5 | 2026-12-11T10:33:10Z | mpmc | 2 | random | flash | 1,000,000 | 0xff8fac49u / 0x0beb6929u / 0xddc60cf9u | valid |
| 6 | 2026-12-11T10:33:35Z | mpsc | 3 | aimed | flash | 500,000 | 0x66a861edu / 0x1cc9b45eu / 0xd89f6e9fu | valid |
| 7 | 2026-12-11T10:34:02Z | spmc | 3 | aimed | flash | 500,000 | 0xa83e771bu / 0x27249f9du / 0xafb826a7u | valid |
| 8 | 2026-12-11T10:34:29Z | mpmc | 3 | aimed | flash | 500,000 | 0x8886e1e7u / 0x9488dc39u / 0xc9abf990u | valid |
| 9 | 2026-12-11T10:34:52Z | mpsc | 4 | aimed | flash | 300,000 | 0x836b8be5u / 0x7da6ed05u / 0x12027cacu | valid |
| 10 | 2026-12-11T10:35:16Z | spmc | 4 | aimed | flash | 300,000 | 0x44692b5eu / 0x806f401au / 0xcdcc2651u | valid |
| 11 | 2026-12-11T10:35:40Z | mpmc | 4 | aimed | flash | 300,000 | 0xad8c397au / 0xf26bf6d2u / 0xd337581au | valid |
| 12 | 2026-12-11T10:36:02Z | mpsc | 1 | random | flash | 1,000,000 | 0x203dc319u / 0x222db7aeu / 0x1bb6d937u | valid |
| 13 | 2026-12-11T10:36:37Z | spmc | 1 | random | flash | 1,000,000 | 0x9b9e91f1u / 0x9048086au / 0x1ba59512u | valid |
| 14 | 2026-12-11T10:37:12Z | mpmc | 1 | random | flash | 1,000,000 | 0xc5e7e96eu / 0xc437c381u / 0x70a2f578u | valid |
| 15 | 2026-12-11T10:37:36Z | mpsc | 2 | random | flash | 1,000,000 | 0xb8a4c713u / 0x4315b5b5u / 0x434050bfu | valid |
| 16 | 2026-12-11T10:38:08Z | spmc | 2 | random | flash | 1,000,000 | 0x6aa2939fu / 0x74230630u / 0x661c1bbau | valid |
| 17 | 2026-12-11T10:38:41Z | mpmc | 2 | random | flash | 1,000,000 | 0x556584b2u / 0xaa04abadu / 0xdcb2812au | valid |
| 18 | 2026-12-11T10:39:06Z | mpsc | 3 | aimed | flash | 500,000 | 0x42e9ca77u / 0x09c640dau / 0x3fbcde01u | valid |
| 19 | 2026-12-11T10:39:33Z | spmc | 3 | aimed | flash | 500,000 | 0xe5a26bc6u / 0x786b81b4u / 0xc74bf101u | valid |
| 20 | 2026-12-11T10:40:00Z | mpmc | 3 | aimed | flash | 500,000 | 0x1f6ecf5bu / 0x27c930feu / 0xb34b76ccu | valid |
| 21 | 2026-12-11T10:40:23Z | mpsc | 4 | aimed | flash | 300,000 | 0x1452205fu / 0x9e61a826u / 0xbf93de09u | valid |
| 22 | 2026-12-11T10:40:47Z | spmc | 4 | aimed | flash | 300,000 | 0xf7ef8f63u / 0x987a4503u / 0xab373cf7u | valid |
| 23 | 2026-12-11T10:41:11Z | mpmc | 4 | aimed | flash | 300,000 | 0xa8a8dba8u / 0x1a238221u / 0xb40b446fu | valid |
