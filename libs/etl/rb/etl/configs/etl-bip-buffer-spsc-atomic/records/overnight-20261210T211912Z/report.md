# Stress campaign overnight-20261210T211912Z

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::BipartiteBuf (C++) | 11 | 5,800,054 | 23,007,229 | 0 | 0 | 0 | 11 / 8 | 11 / 11 |
| ETL bip_buffer_spsc_atomic (C++) | 11 | 5,800,036 | 19,447,374 | 0 | 0 | 0 | 11 / 8 | 11 / 11 |
| DNedic lockfree spsc::BipartiteBuf (C++) [sweep] | 6 | 39,864,979 | 6,465,534 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| ETL bip_buffer_spsc_atomic (C++) [sweep] | 6 | 37,870,657 | 5,917,915 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-10T21:19:13Z | single | 0 | on | flash | -O2 | 300,000 | 0x997b2e69u / 0x4a418439u | valid |
| 1 | 2026-12-10T21:23:02Z | block | 0 | on | flash | -O2 | 300,000 | 0xa3726e56u / 0x5555135au | valid |
| 2 | 2026-12-10T21:23:51Z | single | 2 | on | flash | -O2 | 200,000 | 0xdb33cadau / 0x45f15a89u | valid |
| 3 | 2026-12-10T21:25:19Z | sweep | - | off | flash | -O2 | 256 | 0x306f08b7u / 0x8a8942ffu | valid |
| 4 | 2026-12-10T21:26:22Z | sweep | - | on | flash | -O2 | 256 | 0x86d9d78cu / 0xb947de33u | valid |
| 5 | 2026-12-10T21:27:13Z | block | 1 | on | flash | -O2 | 300,000 | 0x97c44350u / 0xed7a023au | valid |
| 6 | 2026-12-10T21:27:47Z | single | 2 | off | flash | -O2 | 200,000 | 0x149def68u / 0x102c3da4u | valid |
| 7 | 2026-12-10T21:29:41Z | sweep-block | - | on | flash | -O2 | 256 | 0x4b97d5f7u / 0x48be63b7u | valid |
| 8 | 2026-12-10T21:32:38Z | sweep-block | - | off | flash | -O2 | 256 | 0xa8cca397u / 0x3df98decu | valid |
| 9 | 2026-12-10T21:37:03Z | dma | 0 | on | flash | -O2 | 300,000 | 0xdb4290b6u / 0xfdbc8f0eu | valid |
| 10 | 2026-12-10T21:37:52Z | dma | 2 | on | flash | -O2 | 200,000 | 0x68199296u / 0x4edf206cu | valid |
| 11 | 2026-12-10T21:38:20Z | sweep-dma | - | on | flash | -O2 | 256 | 0xae7fc850u / 0x17315ff6u | valid |
| 12 | 2026-12-10T21:40:43Z | single | 2 | on | sram | -O2 | 200,000 | 0x12310bc5u / 0xfefea176u | valid |
| 13 | 2026-12-10T21:42:18Z | block | 0 | on | sram | -O2 | 300,000 | 0xc3779f06u / 0x810b56a2u | valid |
| 14 | 2026-12-10T21:42:55Z | block | 1 | on | sram | -O2 | 300,000 | 0xf2c00ce0u / 0x6620bfe1u | valid |
| 15 | 2026-12-10T21:43:27Z | dma | 1 | on | sram | -O2 | 300,000 | 0x9f96680eu / 0x33cfa25eu | valid |
| 16 | 2026-12-10T21:44:00Z | sweep-block | - | on | sram | -O2 | 256 | 0x4eb6eed5u / 0x82923fa1u | valid |
