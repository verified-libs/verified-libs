# Stress campaign overnight-20261212T181843Z

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| deaod spsc_queue (C++) | 8 | 4,200,036 | 14,544,375 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| deaod spsc_queue (C++) [sweep] | 5 | 35,080,998 | 5,457,350 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T18:18:43Z | single | 0 | on | flash | -O2 | 300,000 | 0x01ad2300u / 0xaed22252u | valid |
| 1 | 2026-12-12T18:19:32Z | block | 0 | on | flash | -O2 | 300,000 | 0x81e2c2cfu / 0x75ea232au | valid |
| 2 | 2026-12-12T18:19:52Z | single | 2 | on | flash | -O2 | 200,000 | 0x172c7d0au / 0x96062cf2u | valid |
| 3 | 2026-12-12T18:20:25Z | sweep | - | off | flash | -O2 | 256 | 0xac906032u / 0x142837d8u | valid |
| 4 | 2026-12-12T18:20:50Z | sweep | - | on | flash | -O2 | 256 | 0x1524a9a4u / 0xfa58fbceu | valid |
| 5 | 2026-12-12T18:21:10Z | block | 1 | on | flash | -O2 | 300,000 | 0xde02a0fau / 0x8d16b9c3u | valid |
| 6 | 2026-12-12T18:21:29Z | single | 2 | off | flash | -O2 | 200,000 | 0x0564a9d7u / 0x918d7918u | valid |
| 7 | 2026-12-12T18:22:14Z | sweep-block | - | on | flash | -O2 | 256 | 0x44a13218u / 0xb30bf5a9u | valid |
| 8 | 2026-12-12T18:22:58Z | sweep-block | - | off | flash | -O2 | 256 | 0xd269b605u / 0xe77b5499u | valid |
| 9 | 2026-12-12T18:24:27Z | single | 2 | on | sram | -O2 | 200,000 | 0xf702de3fu / 0x2fc0aa26u | valid |
| 10 | 2026-12-12T18:25:11Z | block | 0 | on | sram | -O2 | 300,000 | 0xb3110428u / 0x17c41529u | valid |
| 11 | 2026-12-12T18:25:33Z | block | 1 | on | sram | -O2 | 300,000 | 0x7fc99eacu / 0xdcc4f468u | valid |
| 12 | 2026-12-12T18:25:53Z | sweep-block | - | on | sram | -O2 | 256 | 0x9d794fa4u / 0x527b1e28u | valid |
