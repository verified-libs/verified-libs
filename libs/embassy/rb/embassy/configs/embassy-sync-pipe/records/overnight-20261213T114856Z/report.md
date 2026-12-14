# Stress campaign overnight-20261213T114856Z

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState (C++) | 11 | 5,800,058 | 11,941,002 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| Zephyr ring_buf (C) | 11 | 5,800,066 | 10,652,438 | 0 | 0 | 0 | 10 / 11 | 11 / 11 |
| embassy-sync Pipe (Rust) | 8 | 4,200,041 | 13,124,956 | 0 | 0 | 0 | 8 / 7 | 8 / 8 |
| pxq RingBuffer_PackedState (C++) [sweep] | 6 | 31,263,779 | 4,694,742 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| Zephyr ring_buf (C) [sweep] | 6 | 29,125,943 | 4,949,985 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| embassy-sync Pipe (Rust) [sweep] | 5 | 38,592,436 | 7,528,705 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T11:48:57Z | single | 0 | on | flash | -O2 | 300,000 | 0x8cc7497cu / 0x02313992u | valid |
| 1 | 2026-12-13T11:49:41Z | block | 0 | on | flash | -O2 | 300,000 | 0x8be6e4e1u / 0xafd9f3aau | valid |
| 2 | 2026-12-13T11:49:59Z | single | 2 | on | flash | -O2 | 200,000 | 0xe69ff416u / 0x69121f34u | valid |
| 3 | 2026-12-13T11:50:24Z | sweep | - | off | flash | -O2 | 256 | 0x24e4eea5u / 0xf746c195u | valid |
| 4 | 2026-12-13T11:50:58Z | sweep | - | on | flash | -O2 | 256 | 0x54033ffau / 0x02205cb9u | valid |
| 5 | 2026-12-13T11:51:15Z | block | 1 | on | flash | -O2 | 300,000 | 0x338fa7fcu / 0x69c29b54u | valid |
| 6 | 2026-12-13T11:51:33Z | single | 2 | off | flash | -O2 | 200,000 | 0xcf9668e3u / 0x5108a955u | valid |
| 7 | 2026-12-13T11:52:11Z | sweep-block | - | on | flash | -O2 | 256 | 0x2a0ae0c5u / 0xf2af953eu | valid |
| 8 | 2026-12-13T11:52:34Z | sweep-block | - | off | flash | -O2 | 256 | 0xfddbe567u / 0x0e683ae7u | valid |
| 9 | 2026-12-13T11:54:23Z | dma | 0 | on | flash | -O2 | 300,000 | 0xabf20c7du / 0x21914158u | valid |
| 10 | 2026-12-13T11:54:40Z | dma | 2 | on | flash | -O2 | 200,000 | 0xd5297815u / 0x4b7d1e5bu | valid |
| 11 | 2026-12-13T11:54:57Z | sweep-dma | - | on | flash | -O2 | 256 | 0x64d75107u / 0x415b0a53u | valid |
| 12 | 2026-12-13T11:55:14Z | single | 2 | on | sram | -O2 | 200,000 | 0x107a1654u / 0x4c606402u | valid |
| 13 | 2026-12-13T11:55:51Z | block | 0 | on | sram | -O2 | 300,000 | 0x9647b7f4u / 0x24f0109au | valid |
| 14 | 2026-12-13T11:56:09Z | block | 1 | on | sram | -O2 | 300,000 | 0x15619becu / 0xe2f86776u | valid |
| 15 | 2026-12-13T11:56:26Z | dma | 1 | on | sram | -O2 | 300,000 | 0x7c9353d1u / 0x0854b2aau | valid |
| 16 | 2026-12-13T11:56:43Z | sweep-block | - | on | sram | -O2 | 256 | 0x3a155b10u / 0xfe7e8a84u | valid |
