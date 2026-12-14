# Stress campaign overnight-20261213T164643Z

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState (C++) | 11 | 5,800,079 | 27,048,463 | 0 | 0 | 0 | 11 / 10 | 11 / 11 |
| Zephyr ring_buf (C) | 11 | 5,800,057 | 29,083,759 | 0 | 0 | 0 | 11 / 10 | 11 / 11 |
| embassy-sync Pipe (Rust) | 8 | 4,096,241 | 58,538,573 | 0 | 2 | 0 | 8 / 4 | 8 / 8 |
| pxq RingBuffer_PackedState (C++) [sweep] | 6 | 39,031,694 | 6,076,951 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| Zephyr ring_buf (C) [sweep] | 6 | 39,600,840 | 6,585,240 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| embassy-sync Pipe (Rust) [sweep] | 5 | 51,978,685 | 10,106,924 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T16:46:44Z | single | 0 | on | flash | -O2 | 300,000 | 0x28312901u / 0x99ceda01u | valid |
| 1 | 2026-12-13T16:55:47Z | block | 0 | on | flash | -O2 | 300,000 | 0xb349fc68u / 0x4aad2df4u | valid |
| 2 | 2026-12-13T16:57:38Z | single | 2 | on | flash | -O2 | 200,000 | 0x5182a3e5u / 0x718103e1u | valid |
| 3 | 2026-12-13T17:00:20Z | sweep | - | off | flash | -O2 | 256 | 0x010ff6b1u / 0xfe83e8f6u | valid |
| 4 | 2026-12-13T17:03:29Z | sweep | - | on | flash | -O2 | 256 | 0xa7906e07u / 0xf05c8ac1u | valid |
| 5 | 2026-12-13T17:04:39Z | block | 1 | on | flash | -O2 | 300,000 | 0xce496a0bu / 0x5a9179eeu | valid |
| 6 | 2026-12-13T17:05:40Z | single | 2 | off | flash | -O2 | 200,000 | 0xb8f7fa92u / 0x57421ee5u | valid |
| 7 | 2026-12-13T17:10:38Z | sweep-block | - | on | flash | -O2 | 256 | 0x203715e0u / 0x5c699f16u | valid |
| 8 | 2026-12-13T17:14:04Z | sweep-block | - | off | flash | -O2 | 256 | 0xbb89664au / 0x01fd8f2cu | valid |
| 9 | 2026-12-13T17:27:36Z | dma | 0 | on | flash | -O2 | 300,000 | 0xa52f584bu / 0x12c4de9du | valid |
| 10 | 2026-12-13T17:28:36Z | dma | 2 | on | flash | -O2 | 200,000 | 0x67d68ed1u / 0xcc744a83u | valid |
| 11 | 2026-12-13T17:29:17Z | sweep-dma | - | on | flash | -O2 | 256 | 0xcc3802aeu / 0xaf64b749u | valid |
| 12 | 2026-12-13T17:30:41Z | single | 2 | on | sram | -O2 | 200,000 | 0xc07625dau / 0xd516d6a2u | valid |
| 13 | 2026-12-13T17:34:08Z | block | 0 | on | sram | -O2 | 300,000 | 0xab79d136u / 0xe90656feu | valid |
| 14 | 2026-12-13T17:37:05Z | block | 1 | on | sram | -O2 | 300,000 | 0x331a18e9u / 0xb88247acu | valid |
| 15 | 2026-12-13T17:38:21Z | dma | 1 | on | sram | -O2 | 300,000 | 0x141383ffu / 0x204a65c9u | valid |
| 16 | 2026-12-13T17:39:17Z | sweep-block | - | on | sram | -O2 | 256 | 0xbfd494c8u / 0x85b95471u | valid |
