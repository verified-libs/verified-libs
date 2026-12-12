# Stress campaign overnight-20261210T214937Z

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::BipartiteBuf (C++) | 11 | 5,800,063 | 12,689,596 | 0 | 0 | 0 | 11 / 11 | 11 / 10 |
| ETL bip_buffer_spsc_atomic (C++) | 11 | 5,800,059 | 10,560,708 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| DNedic lockfree spsc::BipartiteBuf (C++) [sweep] | 6 | 34,067,029 | 5,680,159 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| ETL bip_buffer_spsc_atomic (C++) [sweep] | 6 | 28,591,580 | 4,548,603 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-10T21:49:37Z | single | 0 | on | flash | -O2 | 300,000 | 0xc5d0cb4cu / 0x9037c49au | valid |
| 1 | 2026-12-10T21:50:02Z | block | 0 | on | flash | -O2 | 300,000 | 0xe103be93u / 0x7a08bcfau | valid |
| 2 | 2026-12-10T21:50:17Z | single | 2 | on | flash | -O2 | 200,000 | 0x65a079b3u / 0x56859aaeu | valid |
| 3 | 2026-12-10T21:50:38Z | sweep | - | off | flash | -O2 | 256 | 0x11dc1822u / 0xa49ce429u | valid |
| 4 | 2026-12-10T21:51:00Z | sweep | - | on | flash | -O2 | 256 | 0xaf27b2dbu / 0xf0d40d79u | valid |
| 5 | 2026-12-10T21:51:15Z | block | 1 | on | flash | -O2 | 300,000 | 0x6d346603u / 0x3096fec8u | valid |
| 6 | 2026-12-10T21:51:30Z | single | 2 | off | flash | -O2 | 200,000 | 0x3e4ac45cu / 0x9a184f3au | valid |
| 7 | 2026-12-10T21:52:03Z | sweep-block | - | on | flash | -O2 | 256 | 0xf223f785u / 0xa738737cu | valid |
| 8 | 2026-12-10T21:52:20Z | sweep-block | - | off | flash | -O2 | 256 | 0x3f5da799u / 0x248908dcu | valid |
| 9 | 2026-12-10T21:53:35Z | dma | 0 | on | flash | -O2 | 300,000 | 0x8f6608eau / 0x26af93b0u | valid |
| 10 | 2026-12-10T21:53:50Z | dma | 2 | on | flash | -O2 | 200,000 | 0x5333fe78u / 0x4554e6ceu | valid |
| 11 | 2026-12-10T21:54:05Z | sweep-dma | - | on | flash | -O2 | 256 | 0x646143f6u / 0x546d455fu | valid |
| 12 | 2026-12-10T21:54:22Z | single | 2 | on | sram | -O2 | 200,000 | 0x3858b055u / 0xea1c2ea5u | valid |
| 13 | 2026-12-10T21:54:53Z | block | 0 | on | sram | -O2 | 300,000 | 0x020f3717u / 0xe7208a95u | valid |
| 14 | 2026-12-10T21:55:08Z | block | 1 | on | sram | -O2 | 300,000 | 0x08393ba1u / 0x26fd28f1u | valid |
| 15 | 2026-12-10T21:55:23Z | dma | 1 | on | sram | -O2 | 300,000 | 0x5a9660efu / 0x10d3ccb3u | valid |
| 16 | 2026-12-10T21:55:38Z | sweep-block | - | on | sram | -O2 | 256 | 0x97b977c6u / 0x06a46072u | valid |
