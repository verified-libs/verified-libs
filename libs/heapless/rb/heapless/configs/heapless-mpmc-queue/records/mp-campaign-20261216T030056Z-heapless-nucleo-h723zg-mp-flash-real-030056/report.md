# MPSC/SPMC campaign mp-campaign-20261216T030056Z-heapless-nucleo-h723zg-mp-flash-real-030056

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | mpmc | 8 | 5,601,066 | 7,501,665 | 0 | 515,575 | 4 of 8 |
| heapless mpmc::Queue (Rust) | mpmc | 8 | 5,600,523 | 8,440,484 | 0 | 0 | 4 of 8 |
| control: an SPSC queue with two producers | mpsc | 8 | 5,600,499 | 28,716,631 | 192,007 | 204,901 | 8 of 8 |
| heapless mpmc::Queue (Rust) | mpsc | 8 | 5,600,498 | 29,144,430 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | spmc | 8 | 5,600,004 | 28,402,458 | 1,235 | 203,700 | 8 of 8 |
| heapless mpmc::Queue (Rust) | spmc | 8 | 5,600,005 | 30,713,065 | 0 | 0 | 8 of 8 |

Control caught: random interrupts 12 of 12 runs; aimed interrupts 12 of 12 runs.

## Coverage (valid runs)

Where the interrupts landed (cov_report.py): the share in the library's code, and the instruction boundaries of its push/pop where an interrupt can land (not masked, in a block that ran): interrupted at least 10 times in the weakest run, the median count per boundary over the runs' medians, and the most boundaries in blocks never interrupted in a run (likely paths the test did not take, e.g. a retry).

| Library | Mode | Interrupts | Runs | In library code | Boundaries >= 10x (weakest run) | Median per boundary | Never-interrupted blocks (boundaries) |
|---|---|---|---|---|---|---|---|
| slot 2 | mpmc | aimed | 4 | 37.4 % | 85 of 139 | 74 | 78 |
| slot 3 | mpmc | aimed | 4 | 31.0 % | 42 of 64 | 1,948 | 8 |
| slot 5 | mpsc | aimed | 4 | 24.9 % | 66 of 121 | 84 | 88 |
| slot 7 | mpsc | aimed | 4 | 21.0 % | 47 of 68 | 4,378 | 4 |
| slot 5 | spmc | aimed | 4 | 26.8 % | 73 of 126 | 64 | 94 |
| slot 6 | spmc | aimed | 4 | 22.5 % | 57 of 76 | 3,816 | 10 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T03:00:56Z | mpsc | 1 | random | flash | 1,000,000 | 0x8f48271du / 0xe6cf5a39u / 0x6e5b5191u | valid |
| 1 | 2026-12-16T03:01:31Z | spmc | 1 | random | flash | 1,000,000 | 0x811a8235u / 0x390216a6u / 0x5b410492u | valid |
| 2 | 2026-12-16T03:02:05Z | mpmc | 1 | random | flash | 1,000,000 | 0xc921f38fu / 0x73317b60u / 0x643c99bau | valid |
| 3 | 2026-12-16T03:02:29Z | mpsc | 2 | random | flash | 1,000,000 | 0x373e74d2u / 0x87aa9b6bu / 0x2583440du | valid |
| 4 | 2026-12-16T03:03:01Z | spmc | 2 | random | flash | 1,000,000 | 0x59f9413du / 0x90420a73u / 0x84d474b5u | valid |
| 5 | 2026-12-16T03:03:33Z | mpmc | 2 | random | flash | 1,000,000 | 0x0f4b73f0u / 0x20d660b5u / 0x86a6ae4bu | valid |
| 6 | 2026-12-16T03:04:48Z | mpsc | 3 | aimed | flash | 500,000 | 0x4506724cu / 0xddb34668u / 0x7a98e859u | valid |
| 7 | 2026-12-16T03:05:15Z | spmc | 3 | aimed | flash | 500,000 | 0x4e2db105u / 0x17c7008bu / 0x06461115u | valid |
| 8 | 2026-12-16T03:05:41Z | mpmc | 3 | aimed | flash | 500,000 | 0xf5954744u / 0x81d379e9u / 0xcada11bcu | valid |
| 9 | 2026-12-16T03:06:05Z | mpsc | 4 | aimed | flash | 300,000 | 0xf80f0951u / 0x550ffcbcu / 0x8b4774b9u | valid |
| 10 | 2026-12-16T03:06:29Z | spmc | 4 | aimed | flash | 300,000 | 0x386b7b80u / 0x0a54c29du / 0x1a7d0ffdu | valid |
| 11 | 2026-12-16T03:06:53Z | mpmc | 4 | aimed | flash | 300,000 | 0x94937495u / 0xcc3bfe44u / 0x8211c497u | valid |
| 12 | 2026-12-16T03:07:15Z | mpsc | 1 | random | flash | 1,000,000 | 0x68a4b04au / 0xbcddb952u / 0x3eb92c6au | valid |
| 13 | 2026-12-16T03:07:49Z | spmc | 1 | random | flash | 1,000,000 | 0x0a9efb1bu / 0x6beffe4cu / 0x3f080f95u | valid |
| 14 | 2026-12-16T03:08:24Z | mpmc | 1 | random | flash | 1,000,000 | 0x3d020b61u / 0xf2d6ab36u / 0x65985719u | valid |
| 15 | 2026-12-16T03:08:47Z | mpsc | 2 | random | flash | 1,000,000 | 0xd4a2ad30u / 0x17f10ee8u / 0xc442b274u | valid |
| 16 | 2026-12-16T03:09:19Z | spmc | 2 | random | flash | 1,000,000 | 0xb854034fu / 0xe904a5ddu / 0x930510eeu | valid |
| 17 | 2026-12-16T03:09:51Z | mpmc | 2 | random | flash | 1,000,000 | 0xbb99b363u / 0xc8b8b9d4u / 0x898a9081u | valid |
| 18 | 2026-12-16T03:10:16Z | mpsc | 3 | aimed | flash | 500,000 | 0x33534450u / 0x29a35557u / 0xc838e418u | valid |
| 19 | 2026-12-16T03:10:42Z | spmc | 3 | aimed | flash | 500,000 | 0x588def32u / 0xedb3ba65u / 0x9374f296u | valid |
| 20 | 2026-12-16T03:11:09Z | mpmc | 3 | aimed | flash | 500,000 | 0xcab6aa25u / 0xae0dd107u / 0x625bf764u | valid |
| 21 | 2026-12-16T03:11:31Z | mpsc | 4 | aimed | flash | 300,000 | 0xf55af1f7u / 0x6e4dc6a7u / 0x811103a4u | valid |
| 22 | 2026-12-16T03:11:55Z | spmc | 4 | aimed | flash | 300,000 | 0x1eb2a815u / 0x288cfb78u / 0xbb985511u | valid |
| 23 | 2026-12-16T03:12:19Z | mpmc | 4 | aimed | flash | 300,000 | 0x06a51a5fu / 0x9f774c16u / 0xa64e29f3u | valid |
