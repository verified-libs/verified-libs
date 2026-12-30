# Stress campaign overnight-20261230T130907Z-lockfree-dnedic-nucleo-g474re-dnedic-lockfree-spsc-bipartitebuf-130433-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::BipartiteBuf (C++) | 11 | 5,800,048 | 16,281,692 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| DNedic lockfree spsc::BipartiteBuf (C++) [sweep] | 6 | 37,361,690 | 6,146,117 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T13:09:07Z | single | 0 | on | flash | -O2 | 300,000 | 0x9a661668u / 0x39831767u | valid |
| 1 | 2026-12-30T13:09:57Z | block | 0 | on | flash | -O2 | 300,000 | 0xfdf960afu / 0x53434f58u | valid |
| 2 | 2026-12-30T13:10:17Z | single | 2 | on | flash | -O2 | 200,000 | 0xc0ffa04fu / 0x0f85d4d0u | valid |
| 3 | 2026-12-30T13:10:50Z | sweep | - | off | flash | -O2 | 256 | 0xaf88aeb8u / 0xdb4a638du | valid |
| 4 | 2026-12-30T13:11:17Z | sweep | - | on | flash | -O2 | 256 | 0x584ef756u / 0xcf01df77u | valid |
| 5 | 2026-12-30T13:11:39Z | block | 1 | on | flash | -O2 | 300,000 | 0xabeac99au / 0x49bb7703u | valid |
| 6 | 2026-12-30T13:11:58Z | single | 2 | off | flash | -O2 | 200,000 | 0xde769773u / 0xcf3bcd3eu | valid |
| 7 | 2026-12-30T13:12:43Z | sweep-block | - | on | flash | -O2 | 256 | 0x4aa972ceu / 0x2735f41bu | valid |
| 8 | 2026-12-30T13:13:25Z | sweep-block | - | off | flash | -O2 | 256 | 0xe268b5beu / 0x76a981b3u | valid |
| 9 | 2026-12-30T13:14:54Z | dma | 0 | on | flash | -O2 | 300,000 | 0xef171bc2u / 0x7e5a1b07u | valid |
| 10 | 2026-12-30T13:15:14Z | dma | 2 | on | flash | -O2 | 200,000 | 0xd3e88224u / 0x6a799588u | valid |
| 11 | 2026-12-30T13:15:32Z | sweep-dma | - | on | flash | -O2 | 256 | 0xc823de0du / 0x3afdd2ecu | valid |
| 12 | 2026-12-30T13:16:10Z | single | 2 | on | sram | -O2 | 200,000 | 0xc0e6ebc1u / 0xd682e0a2u | valid |
| 13 | 2026-12-30T13:16:54Z | block | 0 | on | sram | -O2 | 300,000 | 0x62b49f94u / 0x16e82afdu | valid |
| 14 | 2026-12-30T13:17:16Z | block | 1 | on | sram | -O2 | 300,000 | 0x217a2142u / 0x2a047ba6u | valid |
| 15 | 2026-12-30T13:17:36Z | dma | 1 | on | sram | -O2 | 300,000 | 0x7f0919d2u / 0x589a8a3fu | valid |
| 16 | 2026-12-30T13:17:56Z | sweep-block | - | on | sram | -O2 | 256 | 0x461acb77u / 0x0ddef800u | valid |
