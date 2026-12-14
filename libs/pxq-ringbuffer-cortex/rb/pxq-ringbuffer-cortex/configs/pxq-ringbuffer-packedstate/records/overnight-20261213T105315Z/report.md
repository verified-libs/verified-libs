# Stress campaign overnight-20261213T105315Z

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| pxq RingBuffer_PackedState (C++) | 11 | 5,800,049 | 17,709,335 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| Zephyr ring_buf (C) | 11 | 5,800,073 | 22,078,244 | 0 | 0 | 0 | 11 / 9 | 11 / 11 |
| embassy-sync Pipe (Rust) | 8 | 3,940,405 | 56,045,576 | 0 | 2 | 0 | 8 / 5 | 8 / 8 |
| pxq RingBuffer_PackedState (C++) [sweep] | 6 | 35,366,497 | 5,401,005 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| Zephyr ring_buf (C) [sweep] | 6 | 39,421,951 | 6,279,179 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| embassy-sync Pipe (Rust) [sweep] | 5 | 45,978,925 | 8,580,405 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T10:53:16Z | single | 0 | on | flash | -O2 | 300,000 | 0xca36c2deu / 0x76036fd2u | valid |
| 1 | 2026-12-13T11:01:31Z | block | 0 | on | flash | -O2 | 300,000 | 0x18f6ebf5u / 0x2f663f44u | valid |
| 2 | 2026-12-13T11:03:51Z | single | 2 | on | flash | -O2 | 200,000 | 0xe150edafu / 0x050d256bu | valid |
| 3 | 2026-12-13T11:05:49Z | sweep | - | off | flash | -O2 | 256 | 0x074a429fu / 0x8917dcccu | valid |
| 4 | 2026-12-13T11:07:36Z | sweep | - | on | flash | -O2 | 256 | 0x9b035ad9u / 0x635e9ab5u | valid |
| 5 | 2026-12-13T11:08:58Z | block | 1 | on | flash | -O2 | 300,000 | 0x9a151732u / 0xdb66c82au | valid |
| 6 | 2026-12-13T11:09:43Z | single | 2 | off | flash | -O2 | 200,000 | 0x95f747f6u / 0x594c8b2cu | valid |
| 7 | 2026-12-13T11:12:27Z | sweep-block | - | on | flash | -O2 | 256 | 0x6c61fc79u / 0xd3ef29d4u | valid |
| 8 | 2026-12-13T11:17:28Z | sweep-block | - | off | flash | -O2 | 256 | 0x811925c2u / 0x96247e9cu | valid |
| 9 | 2026-12-13T11:24:47Z | dma | 0 | on | flash | -O2 | 300,000 | 0x975189b9u / 0x19cdbef8u | valid |
| 10 | 2026-12-13T11:25:33Z | dma | 2 | on | flash | -O2 | 200,000 | 0x5af96ba0u / 0x068a626fu | valid |
| 11 | 2026-12-13T11:26:03Z | sweep-dma | - | on | flash | -O2 | 256 | 0x49714659u / 0x65d8f434u | valid |
| 12 | 2026-12-13T11:28:02Z | single | 2 | on | sram | -O2 | 200,000 | 0x86818382u / 0x341c7c5cu | valid |
| 13 | 2026-12-13T11:30:07Z | block | 0 | on | sram | -O2 | 300,000 | 0xe9e79248u / 0xfb580ea1u | valid |
| 14 | 2026-12-13T11:31:09Z | block | 1 | on | sram | -O2 | 300,000 | 0x96c1db4eu / 0x0cd562c7u | valid |
| 15 | 2026-12-13T11:31:50Z | dma | 1 | on | sram | -O2 | 300,000 | 0xf853db3du / 0x19019730u | valid |
| 16 | 2026-12-13T11:32:25Z | sweep-block | - | on | sram | -O2 | 256 | 0xb4d850f1u / 0x2b46870eu | valid |
