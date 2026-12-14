# Stress campaign overnight-20261213T135109Z

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState (C++) | 11 | 5,800,083 | 22,776,134 | 0 | 0 | 0 | 11 / 8 | 11 / 11 |
| Zephyr ring_buf (C) | 11 | 5,800,058 | 27,551,192 | 0 | 0 | 0 | 11 / 7 | 11 / 11 |
| embassy-sync Pipe (Rust) | 8 | 3,817,215 | 79,228,041 | 0 | 2 | 0 | 8 / 5 | 8 / 8 |
| pxq RingBuffer_PackedState (C++) [sweep] | 6 | 34,376,908 | 5,221,541 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| Zephyr ring_buf (C) [sweep] | 6 | 38,819,570 | 6,178,221 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| embassy-sync Pipe (Rust) [sweep] | 5 | 45,879,596 | 8,563,901 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T13:51:10Z | single | 0 | on | flash | -O2 | 300,000 | 0x68b0da77u / 0xf0849ae1u | valid |
| 1 | 2026-12-13T14:03:35Z | block | 0 | on | flash | -O2 | 300,000 | 0xa3b27fbdu / 0x71951228u | valid |
| 2 | 2026-12-13T14:08:17Z | single | 2 | on | flash | -O2 | 200,000 | 0xd7a4aa30u / 0xb980d221u | valid |
| 3 | 2026-12-13T14:10:53Z | sweep | - | off | flash | -O2 | 256 | 0xbf09f1afu / 0xb70a2c32u | valid |
| 4 | 2026-12-13T14:12:52Z | sweep | - | on | flash | -O2 | 256 | 0xa2ac1640u / 0xfeff4373u | valid |
| 5 | 2026-12-13T14:14:34Z | block | 1 | on | flash | -O2 | 300,000 | 0x8e6481b4u / 0x240d5379u | valid |
| 6 | 2026-12-13T14:15:31Z | single | 2 | off | flash | -O2 | 200,000 | 0xf3d1064bu / 0xa6ddd983u | valid |
| 7 | 2026-12-13T14:18:55Z | sweep-block | - | on | flash | -O2 | 256 | 0xa21655ebu / 0x9abd6aceu | valid |
| 8 | 2026-12-13T14:25:08Z | single | 2 | on | flash | -O2 | 200,000 | 0x67cf2f40u / 0xb38edb96u | valid |
| 9 | 2026-12-13T14:27:44Z | block | 0 | on | flash | -O2 | 300,000 | 0xdc7148bfu / 0xf31f0134u | valid |
| 10 | 2026-12-13T14:32:25Z | sweep-block | - | off | flash | -O2 | 256 | 0xb819d295u / 0x357fd928u | valid |
| 11 | 2026-12-13T14:40:49Z | block | 1 | on | flash | -O2 | 300,000 | 0xf8933f2cu / 0xc2908923u | valid |
| 12 | 2026-12-13T14:41:46Z | dma | 0 | on | flash | -O2 | 300,000 | 0xde674937u / 0xc091cdd7u | valid |
| 13 | 2026-12-13T14:42:55Z | dma | 2 | on | flash | -O2 | 200,000 | 0xe64c0532u / 0x9231cd94u | valid |
| 14 | 2026-12-13T14:43:30Z | dma | 1 | on | flash | -O2 | 300,000 | 0x5091d273u / 0x5935b4b0u | valid |
| 15 | 2026-12-13T14:44:14Z | sweep-dma | - | on | flash | -O2 | 256 | 0x9a91ce93u / 0x2b363b3cu | valid |
| 16 | 2026-12-13T14:46:35Z | sweep-block | - | on | flash | -O2 | 256 | 0xee380e9bu / 0xcff051a7u | valid |
