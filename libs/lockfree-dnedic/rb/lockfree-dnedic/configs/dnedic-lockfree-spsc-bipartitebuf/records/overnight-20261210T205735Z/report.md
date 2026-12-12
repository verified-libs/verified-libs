# Stress campaign overnight-20261210T205735Z

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::BipartiteBuf (C++) | 11 | 5,800,066 | 16,291,708 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| ETL bip_buffer_spsc_atomic (C++) | 11 | 5,800,068 | 15,548,283 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| DNedic lockfree spsc::BipartiteBuf (C++) [sweep] | 6 | 37,403,150 | 6,151,485 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| ETL bip_buffer_spsc_atomic (C++) [sweep] | 6 | 36,554,988 | 5,783,021 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-10T20:57:35Z | single | 0 | on | flash | -O2 | 300,000 | 0x47739814u / 0x1efa540eu | valid |
| 1 | 2026-12-10T20:58:45Z | block | 0 | on | flash | -O2 | 300,000 | 0x31666143u / 0xd360f032u | valid |
| 2 | 2026-12-10T20:59:11Z | single | 2 | on | flash | -O2 | 200,000 | 0x67d1f268u / 0xe25cb614u | valid |
| 3 | 2026-12-10T20:59:57Z | sweep | - | off | flash | -O2 | 256 | 0xd700d46eu / 0x9999d58eu | valid |
| 4 | 2026-12-10T21:00:34Z | sweep | - | on | flash | -O2 | 256 | 0x7d8e12c2u / 0xddcd81aau | valid |
| 5 | 2026-12-10T21:01:04Z | block | 1 | on | flash | -O2 | 300,000 | 0xb1a456c8u / 0xc159085du | valid |
| 6 | 2026-12-10T21:01:29Z | single | 2 | off | flash | -O2 | 200,000 | 0xaac51113u / 0x4529f284u | valid |
| 7 | 2026-12-10T21:02:32Z | sweep-block | - | on | flash | -O2 | 256 | 0x8ab74e81u / 0xdc1d0c8au | valid |
| 8 | 2026-12-10T21:03:33Z | sweep-block | - | off | flash | -O2 | 256 | 0x0d0f5a23u / 0xcdbb1048u | valid |
| 9 | 2026-12-10T21:05:43Z | dma | 0 | on | flash | -O2 | 300,000 | 0xa566058du / 0x2e24c3f1u | valid |
| 10 | 2026-12-10T21:06:10Z | dma | 2 | on | flash | -O2 | 200,000 | 0x910fc3f7u / 0x3b1408b9u | valid |
| 11 | 2026-12-10T21:06:33Z | sweep-dma | - | on | flash | -O2 | 256 | 0x8db05385u / 0x534a5f08u | valid |
| 12 | 2026-12-10T21:07:29Z | single | 2 | on | sram | -O2 | 200,000 | 0x8d834e4bu / 0x6cba2b6fu | valid |
| 13 | 2026-12-10T21:08:29Z | block | 0 | on | sram | -O2 | 300,000 | 0x7e59c3bfu / 0xd79071c1u | valid |
| 14 | 2026-12-10T21:08:57Z | block | 1 | on | sram | -O2 | 300,000 | 0xc2871186u / 0x947d15f8u | valid |
| 15 | 2026-12-10T21:09:23Z | dma | 1 | on | sram | -O2 | 300,000 | 0x75c4628au / 0xdaa828efu | valid |
| 16 | 2026-12-10T21:09:50Z | sweep-block | - | on | sram | -O2 | 256 | 0xf545b4aeu / 0x38bd0423u | valid |
