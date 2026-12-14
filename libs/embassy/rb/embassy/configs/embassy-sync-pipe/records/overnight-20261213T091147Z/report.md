# Stress campaign overnight-20261213T091147Z

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState (C++) | 11 | 5,800,054 | 15,264,403 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| Zephyr ring_buf (C) | 11 | 5,800,064 | 16,698,330 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| embassy-sync Pipe (Rust) | 8 | 4,200,030 | 33,710,613 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| pxq RingBuffer_PackedState (C++) [sweep] | 6 | 36,462,904 | 5,574,803 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| Zephyr ring_buf (C) [sweep] | 6 | 38,803,727 | 6,404,709 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| embassy-sync Pipe (Rust) [sweep] | 5 | 45,349,962 | 8,761,955 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T09:11:47Z | single | 0 | on | flash | -O2 | 300,000 | 0x234a4dd3u / 0x29414dc8u | valid |
| 1 | 2026-12-13T09:14:00Z | block | 0 | on | flash | -O2 | 300,000 | 0x6c68190cu / 0xdb14ebdbu | valid |
| 2 | 2026-12-13T09:14:37Z | single | 2 | on | flash | -O2 | 200,000 | 0xe320bd45u / 0x4bd1552cu | valid |
| 3 | 2026-12-13T09:15:37Z | sweep | - | off | flash | -O2 | 256 | 0x5667137bu / 0x4a12b0b1u | valid |
| 4 | 2026-12-13T09:16:33Z | sweep | - | on | flash | -O2 | 256 | 0x9674f054u / 0xfe4d58fbu | valid |
| 5 | 2026-12-13T09:17:18Z | block | 1 | on | flash | -O2 | 300,000 | 0x818be989u / 0x616ac73du | valid |
| 6 | 2026-12-13T09:17:48Z | single | 2 | off | flash | -O2 | 200,000 | 0x5583b9feu / 0x214cc243u | valid |
| 7 | 2026-12-13T09:19:12Z | sweep-block | - | on | flash | -O2 | 256 | 0xa2a173a9u / 0x8749dbb9u | valid |
| 8 | 2026-12-13T09:20:59Z | sweep-block | - | off | flash | -O2 | 256 | 0xf32fa4b0u / 0x1b5567eeu | valid |
| 9 | 2026-12-13T09:24:30Z | dma | 0 | on | flash | -O2 | 300,000 | 0x3c7154f5u / 0xd64d5178u | valid |
| 10 | 2026-12-13T09:24:59Z | dma | 2 | on | flash | -O2 | 200,000 | 0xded3aa8du / 0x4d7e143eu | valid |
| 11 | 2026-12-13T09:25:25Z | sweep-dma | - | on | flash | -O2 | 256 | 0x028dc974u / 0x5821911fu | valid |
| 12 | 2026-12-13T09:26:17Z | single | 2 | on | sram | -O2 | 200,000 | 0x79bf00d3u / 0x59797976u | valid |
| 13 | 2026-12-13T09:27:32Z | block | 0 | on | sram | -O2 | 300,000 | 0xa915e403u / 0xbcac4e41u | valid |
| 14 | 2026-12-13T09:28:19Z | block | 1 | on | sram | -O2 | 300,000 | 0x8c859129u / 0x1ca67377u | valid |
| 15 | 2026-12-13T09:28:51Z | dma | 1 | on | sram | -O2 | 300,000 | 0xb51194ffu / 0x7b9bc1f3u | valid |
| 16 | 2026-12-13T09:29:20Z | sweep-block | - | on | sram | -O2 | 256 | 0xdba33b35u / 0xc241a88cu | valid |
