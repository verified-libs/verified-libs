# Stress campaign overnight-20261216T072700Z-lwrb-pico2-lwrb-071636-real

Runs started: 34; valid: 34; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| lwrb (C) | 14 | 7,400,088 | 13,225,688 | 0 | 0 | 0 | 14 / 14 | 14 / 14 |
| lwrb (C) [sweep] | 7 | 29,956,387 | 4,405,270 | 0 | 0 | 0 | 7 / 7 | 7 / 7 |
| lwrb (C) [SMP] | 8 | 4,200,033 | 14,425,794 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| lwrb (C) [sweep, SMP] | 5 | 43,043,693 | 8,363,420 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T07:27:01Z | single | 0 | on | flash | -O2 | 300,000 | 0xf1b7f041u / 0x4a063102u | valid |
| 1 | 2026-12-16T07:28:44Z | block | 0 | on | flash | -O2 | 300,000 | 0xd42b0a47u / 0xb46d6870u | valid |
| 2 | 2026-12-16T07:29:05Z | single | 2 | on | flash | -O2 | 200,000 | 0xf1e02734u / 0xd3ec1dccu | valid |
| 3 | 2026-12-16T07:29:37Z | sweep | - | on | flash | -O2 | 256 | 0x653d1982u / 0x3677856au | valid |
| 4 | 2026-12-16T07:29:54Z | sweep | - | on | flash | -O2 | 256 | 0x98589ccdu / 0x12bf6f42u | valid |
| 5 | 2026-12-16T07:30:12Z | block | 1 | on | flash | -O2 | 300,000 | 0x177910fcu / 0x573d0e00u | valid |
| 6 | 2026-12-16T07:30:30Z | single | 2 | on | flash | -O2 | 200,000 | 0x728db3e4u / 0x885a7b98u | valid |
| 7 | 2026-12-16T07:31:03Z | sweep-block | - | on | flash | -O2 | 256 | 0x5383a28fu / 0x21c40815u | valid |
| 8 | 2026-12-16T07:31:35Z | sweep-block | - | on | flash | -O2 | 256 | 0xcdf28f03u / 0x6178a0afu | valid |
| 9 | 2026-12-16T07:32:08Z | dma | 0 | on | flash | -O2 | 300,000 | 0x8968b0bbu / 0xb84ff459u | valid |
| 10 | 2026-12-16T07:32:27Z | dma | 2 | on | flash | -O2 | 200,000 | 0xfd5c0a32u / 0x189df28cu | valid |
| 11 | 2026-12-16T07:32:45Z | sweep-dma | - | on | flash | -O2 | 256 | 0x3e2c5685u / 0xeeb21d73u | valid |
| 12 | 2026-12-16T07:33:13Z | smp | 0 | on | flash | -O2 | 300,000 | 0xd7fc66deu / 0xf7941b7cu | valid |
| 13 | 2026-12-16T07:33:49Z | smp-block | 0 | on | flash | -O2 | 300,000 | 0x17a4b2a7u / 0x6f98eaceu | valid |
| 14 | 2026-12-16T07:34:07Z | smp | 2 | on | flash | -O2 | 200,000 | 0x244d26edu / 0x70b13c11u | valid |
| 15 | 2026-12-16T07:34:36Z | sweep-smp | - | on | flash | -O2 | 256 | 0x22d9f5cfu / 0x2643e6ebu | valid |
| 16 | 2026-12-16T07:35:06Z | sweep-smp | - | on | flash | -O2 | 256 | 0xbdf4138fu / 0x3f95d0bbu | valid |
| 17 | 2026-12-16T07:35:36Z | smp-block | 1 | on | flash | -O2 | 300,000 | 0xc0c67154u / 0x96875518u | valid |
| 18 | 2026-12-16T07:35:53Z | smp | 2 | on | flash | -O2 | 200,000 | 0xe501924fu / 0x782554d9u | valid |
| 19 | 2026-12-16T07:36:22Z | sweep-smp-block | - | on | flash | -O2 | 256 | 0x9938b4c8u / 0xa441dd13u | valid |
| 20 | 2026-12-16T07:37:30Z | sweep-smp-block | - | on | flash | -O2 | 256 | 0xa41e9ccfu / 0x01ee53ffu | valid |
| 21 | 2026-12-16T07:38:38Z | dma | 0 | on | flash | -O2 | 300,000 | 0xb4640640u / 0x1394e6ffu | valid |
| 22 | 2026-12-16T07:38:58Z | dma | 2 | on | flash | -O2 | 200,000 | 0xf85b243au / 0xdfc9efa5u | valid |
| 23 | 2026-12-16T07:39:16Z | sweep-dma | - | on | flash | -O2 | 256 | 0x38dfefa7u / 0x6914d688u | valid |
| 24 | 2026-12-16T07:39:44Z | single | 2 | on | sram | -O2 | 200,000 | 0x31d3f5acu / 0x17297a87u | valid |
| 25 | 2026-12-16T07:41:17Z | block | 0 | on | sram | -O2 | 300,000 | 0x9c1a88a1u / 0x51c6ee57u | valid |
| 26 | 2026-12-16T07:41:38Z | block | 1 | on | sram | -O2 | 300,000 | 0x133fc26du / 0x4f1d366au | valid |
| 27 | 2026-12-16T07:41:57Z | dma | 1 | on | sram | -O2 | 300,000 | 0xc18ccebeu / 0xa8557b5au | valid |
| 28 | 2026-12-16T07:42:16Z | sweep-block | - | on | sram | -O2 | 256 | 0xfe393e6eu / 0x817cfe66u | valid |
| 29 | 2026-12-16T07:42:48Z | smp | 2 | on | sram | -O2 | 200,000 | 0xf3aa12e2u / 0x7eacdea2u | valid |
| 30 | 2026-12-16T07:43:16Z | smp-block | 0 | on | sram | -O2 | 300,000 | 0xa224c8c0u / 0x36be5a2fu | valid |
| 31 | 2026-12-16T07:43:34Z | smp-block | 1 | on | sram | -O2 | 300,000 | 0xd8963a9bu / 0x906d01a7u | valid |
| 32 | 2026-12-16T07:43:51Z | dma | 1 | on | sram | -O2 | 300,000 | 0xeeef2258u / 0x08273987u | valid |
| 33 | 2026-12-16T07:44:11Z | sweep-smp-block | - | on | sram | -O2 | 256 | 0x6372bd96u / 0x65d67fefu | valid |
