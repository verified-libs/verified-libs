# Stress campaign overnight-20261230T131153Z-lockfree-dnedic-nrf5340dk-dnedic-lockfree-spsc-bipartitebuf-130659-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::BipartiteBuf (C++) | 11 | 5,800,075 | 28,681,786 | 0 | 0 | 0 | 11 / 10 | 11 / 11 |
| DNedic lockfree spsc::BipartiteBuf (C++) [sweep] | 6 | 40,359,751 | 6,696,023 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T13:11:53Z | single | 0 | on | flash | -O2 | 300,000 | 0xda92f81bu / 0xf673e8a8u | valid |
| 1 | 2026-12-30T13:14:48Z | block | 0 | on | flash | -O2 | 300,000 | 0x1ebcdbc9u / 0xa930b8fau | valid |
| 2 | 2026-12-30T13:15:27Z | single | 2 | on | flash | -O2 | 200,000 | 0x13545c31u / 0x16093f9du | valid |
| 3 | 2026-12-30T13:16:49Z | sweep | - | off | flash | -O2 | 256 | 0x2e02e1b0u / 0x4e83b297u | valid |
| 4 | 2026-12-30T13:18:05Z | sweep | - | on | flash | -O2 | 256 | 0xa21dcc32u / 0xea8008f8u | valid |
| 5 | 2026-12-30T13:18:34Z | block | 1 | on | flash | -O2 | 300,000 | 0xd454cf41u / 0xd946ecceu | valid |
| 6 | 2026-12-30T13:19:06Z | single | 2 | off | flash | -O2 | 200,000 | 0x481de216u / 0xf0c43732u | valid |
| 7 | 2026-12-30T13:21:43Z | sweep-block | - | on | flash | -O2 | 256 | 0xfd1506c9u / 0xda677b7cu | valid |
| 8 | 2026-12-30T13:22:51Z | sweep-block | - | off | flash | -O2 | 256 | 0x383e7abau / 0x72cc82c1u | valid |
| 9 | 2026-12-30T13:28:34Z | dma | 0 | on | flash | -O2 | 300,000 | 0xcee88701u / 0x6ce67f82u | valid |
| 10 | 2026-12-30T13:29:16Z | dma | 2 | on | flash | -O2 | 200,000 | 0xaa005c99u / 0xb51b30f4u | valid |
| 11 | 2026-12-30T13:29:43Z | sweep-dma | - | on | flash | -O2 | 256 | 0xa5647dacu / 0x2405013eu | valid |
| 12 | 2026-12-30T13:30:45Z | single | 2 | on | sram | -O2 | 200,000 | 0xd7609bc9u / 0x57d3a720u | valid |
| 13 | 2026-12-30T13:32:31Z | block | 0 | on | sram | -O2 | 300,000 | 0xeed05f2eu / 0x8e8ff249u | valid |
| 14 | 2026-12-30T13:33:32Z | block | 1 | on | sram | -O2 | 300,000 | 0xe86e4e17u / 0x05936234u | valid |
| 15 | 2026-12-30T13:34:09Z | dma | 1 | on | sram | -O2 | 300,000 | 0x542c9dc7u / 0x6dd6f740u | valid |
| 16 | 2026-12-30T13:34:48Z | sweep-block | - | on | sram | -O2 | 256 | 0x40c91048u / 0x2db4421du | valid |
