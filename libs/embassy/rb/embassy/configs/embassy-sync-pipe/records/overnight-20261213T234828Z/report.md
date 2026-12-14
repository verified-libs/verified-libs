# Stress campaign overnight-20261213T234828Z

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState (C++) | 11 | 5,800,051 | 11,000,224 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| Zephyr ring_buf (C) | 11 | 5,800,099 | 11,600,009 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| embassy-sync Pipe (Rust) | 8 | 4,200,040 | 19,975,126 | 0 | 0 | 0 | 8 / 5 | 6 / 8 |
| pxq RingBuffer_PackedState (C++) [sweep] | 6 | 20,474,640 | 2,937,654 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| Zephyr ring_buf (C) [sweep] | 6 | 21,616,107 | 3,269,959 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| embassy-sync Pipe (Rust) [sweep] | 5 | 28,125,622 | 5,245,449 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T23:48:28Z | single | 0 | on | flash | -O2 | 300,000 | 0x3f70323au / 0x08dc4e8du | valid |
| 1 | 2026-12-13T23:50:06Z | block | 0 | on | flash | -O2 | 300,000 | 0xe18cc2ddu / 0x8a98b433u | valid |
| 2 | 2026-12-13T23:50:40Z | single | 2 | on | flash | -O2 | 200,000 | 0x815833ebu / 0x7a1f8442u | valid |
| 3 | 2026-12-13T23:51:38Z | sweep | - | on | flash | -O2 | 256 | 0x7501aed1u / 0x77851092u | valid |
| 4 | 2026-12-13T23:52:11Z | sweep | - | on | flash | -O2 | 256 | 0x0329eb29u / 0x523ee4d7u | valid |
| 5 | 2026-12-13T23:52:43Z | block | 1 | on | flash | -O2 | 300,000 | 0x14f67924u / 0x00f4d791u | valid |
| 6 | 2026-12-13T23:53:14Z | single | 2 | on | flash | -O2 | 200,000 | 0x49a5aee3u / 0xad45b991u | valid |
| 7 | 2026-12-13T23:54:12Z | sweep-block | - | on | flash | -O2 | 256 | 0x4fbfd2f4u / 0x95084ce9u | valid |
| 8 | 2026-12-13T23:55:17Z | sweep-block | - | on | flash | -O2 | 256 | 0x9e51335cu / 0xe763e718u | valid |
| 9 | 2026-12-13T23:56:22Z | dma | 0 | on | flash | -O2 | 300,000 | 0xaa5c7ef7u / 0xbecca66du | valid |
| 10 | 2026-12-13T23:56:51Z | dma | 2 | on | flash | -O2 | 200,000 | 0x57beb059u / 0x8a9a75b9u | valid |
| 11 | 2026-12-13T23:57:17Z | sweep-dma | - | on | flash | -O2 | 256 | 0xafc9bc4bu / 0xfd8754f1u | valid |
| 12 | 2026-12-13T23:57:53Z | single | 2 | on | sram | -O2 | 200,000 | 0x79b91f19u / 0xf6da9892u | valid |
| 13 | 2026-12-14T00:00:24Z | block | 0 | on | sram | -O2 | 300,000 | 0x50ef402bu / 0xd8a6294au | valid |
| 14 | 2026-12-14T00:00:57Z | block | 1 | on | sram | -O2 | 300,000 | 0x9a3ed9d0u / 0x49df130du | valid |
| 15 | 2026-12-14T00:01:27Z | dma | 1 | on | sram | -O2 | 300,000 | 0xc67eb5a7u / 0xbcc1aa0au | valid |
| 16 | 2026-12-14T00:01:55Z | sweep-block | - | on | sram | -O2 | 256 | 0x759f6947u / 0x8b45745cu | valid |
