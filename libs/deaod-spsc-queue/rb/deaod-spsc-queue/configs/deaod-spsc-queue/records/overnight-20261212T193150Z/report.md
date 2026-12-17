# Stress campaign overnight-20261212T193150Z

Runs started: 26; valid: 26; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| deaod spsc_queue (C++) | 8 | 4,200,026 | 10,068,453 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| deaod spsc_queue (C++) [sweep] | 5 | 19,102,361 | 2,807,272 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| deaod spsc_queue (C++) [SMP, single-core design] | 8 | 4,200,034 | 14,482,317 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| deaod spsc_queue (C++) [sweep, SMP, single-core design] | 5 | 42,950,059 | 8,173,287 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T19:31:50Z | single | 0 | on | flash | -O2 | 300,000 | 0xfe0cfc8cu / 0x5add0259u | valid |
| 1 | 2026-12-12T19:33:34Z | block | 0 | on | flash | -O2 | 300,000 | 0x7099aa3bu / 0xb92a6cb6u | valid |
| 2 | 2026-12-12T19:33:56Z | single | 2 | on | flash | -O2 | 200,000 | 0x23af9ed7u / 0x60f90086u | valid |
| 3 | 2026-12-12T19:34:28Z | sweep | - | on | flash | -O2 | 256 | 0xa5cac020u / 0x0d0e83c8u | valid |
| 4 | 2026-12-12T19:34:46Z | sweep | - | on | flash | -O2 | 256 | 0xb7d3d3d1u / 0x3689a0c9u | valid |
| 5 | 2026-12-12T19:35:03Z | block | 1 | on | flash | -O2 | 300,000 | 0x72c8d6e1u / 0x7d03e857u | valid |
| 6 | 2026-12-12T19:35:22Z | single | 2 | on | flash | -O2 | 200,000 | 0x1c74fbb2u / 0x27f49f9au | valid |
| 7 | 2026-12-12T19:35:55Z | sweep-block | - | on | flash | -O2 | 256 | 0x8bb8b5a7u / 0x5dcc5059u | valid |
| 8 | 2026-12-12T19:36:24Z | sweep-block | - | on | flash | -O2 | 256 | 0x4981171bu / 0xfb00d014u | valid |
| 9 | 2026-12-12T19:36:53Z | smp | 0 | on | flash | -O2 | 300,000 | 0x90ceb243u / 0x9dae84cdu | valid |
| 10 | 2026-12-12T19:37:29Z | smp-block | 0 | on | flash | -O2 | 300,000 | 0x42ec922eu / 0x88dc94d1u | valid |
| 11 | 2026-12-12T19:37:47Z | smp | 2 | on | flash | -O2 | 200,000 | 0x193f0945u / 0x6c4d8e95u | valid |
| 12 | 2026-12-12T19:38:16Z | sweep-smp | - | on | flash | -O2 | 256 | 0x053edae3u / 0x4e23dc0au | valid |
| 13 | 2026-12-12T19:38:46Z | sweep-smp | - | on | flash | -O2 | 256 | 0x6fc2803eu / 0x30f7ae00u | valid |
| 14 | 2026-12-12T19:39:16Z | smp-block | 1 | on | flash | -O2 | 300,000 | 0xfeb7f4b7u / 0xa22817ddu | valid |
| 15 | 2026-12-12T19:39:34Z | smp | 2 | on | flash | -O2 | 200,000 | 0x98c1bd91u / 0x9dd27df5u | valid |
| 16 | 2026-12-12T19:40:03Z | sweep-smp-block | - | on | flash | -O2 | 256 | 0x38588cecu / 0x4ed4d699u | valid |
| 17 | 2026-12-12T19:41:04Z | sweep-smp-block | - | on | flash | -O2 | 256 | 0x2119aa18u / 0xd96f042au | valid |
| 18 | 2026-12-12T19:42:06Z | single | 2 | on | sram | -O2 | 200,000 | 0xb7dcabebu / 0x125dad01u | valid |
| 19 | 2026-12-12T19:43:39Z | block | 0 | on | sram | -O2 | 300,000 | 0xe66e2396u / 0xb078b189u | valid |
| 20 | 2026-12-12T19:44:01Z | block | 1 | on | sram | -O2 | 300,000 | 0xa4e6658du / 0x0f1caf3eu | valid |
| 21 | 2026-12-12T19:44:20Z | sweep-block | - | on | sram | -O2 | 256 | 0x7cc048e7u / 0xe904683eu | valid |
| 22 | 2026-12-12T19:44:49Z | smp | 2 | on | sram | -O2 | 200,000 | 0x6cde9f8fu / 0xc6062bc0u | valid |
| 23 | 2026-12-12T19:45:17Z | smp-block | 0 | on | sram | -O2 | 300,000 | 0xd10ef9a8u / 0x6c7ab6b9u | valid |
| 24 | 2026-12-12T19:45:35Z | smp-block | 1 | on | sram | -O2 | 300,000 | 0x1cb2b2edu / 0x0bc148c0u | valid |
| 25 | 2026-12-12T19:45:53Z | sweep-smp-block | - | on | sram | -O2 | 256 | 0x921a453eu / 0x70d434b0u | valid |
