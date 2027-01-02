# Stress campaign overnight-20261222T225006Z-micoring-sam-d20-xpro-micoring-spsc-mode_micoring-spsc-padded-mode_micoring-spsc-padded-shadow-mode_micoring-spsc-shadow-mode-224136-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| micoring SPSC padded + shadow mode (C) | 11 | 5,800,054 | 51,124,623 | 0 | 0 | 0 | 11 / 6 | 11 / 11 |
| micoring SPSC padded + shadow mode (C) [sweep] | 6 | 49,996,338 | 8,356,678 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-22T22:50:07Z | single | 0 | on | flash | -O2 | 300,000 | 0xc2b798a1u / 0x595d6f77u | valid |
| 1 | 2026-12-22T23:01:13Z | block | 0 | on | flash | -O2 | 300,000 | 0xc2012696u / 0xb6fed8e9u | valid |
| 2 | 2026-12-22T23:05:53Z | single | 2 | on | flash | -O2 | 200,000 | 0x8a0823e9u / 0xd14fa0a1u | valid |
| 3 | 2026-12-22T23:09:26Z | sweep | - | off | flash | -O2 | 256 | 0xe00356b7u / 0x72a93932u | valid |
| 4 | 2026-12-22T23:11:34Z | sweep | - | on | flash | -O2 | 256 | 0xde6ac7e1u / 0x76bebc84u | valid |
| 5 | 2026-12-22T23:13:23Z | block | 1 | on | flash | -O2 | 300,000 | 0x312ed421u / 0x06ce374du | valid |
| 6 | 2026-12-22T23:14:39Z | single | 2 | off | flash | -O2 | 200,000 | 0x46bb0a18u / 0x09f7ae6cu | valid |
| 7 | 2026-12-22T23:18:47Z | sweep-block | - | on | flash | -O2 | 256 | 0x835846a6u / 0xda228be9u | valid |
| 8 | 2026-12-22T23:28:04Z | single | 2 | on | flash | -O2 | 200,000 | 0x686bd2a8u / 0x8e6a24acu | valid |
| 9 | 2026-12-22T23:31:15Z | block | 0 | on | flash | -O2 | 300,000 | 0xb21933e9u / 0x9331438au | valid |
| 10 | 2026-12-22T23:35:56Z | sweep-block | - | off | flash | -O2 | 256 | 0x6053b13au / 0x11b3848fu | valid |
| 11 | 2026-12-22T23:48:42Z | block | 1 | on | flash | -O2 | 300,000 | 0x59237416u / 0xb203ae8au | valid |
| 12 | 2026-12-22T23:49:59Z | dma | 0 | on | flash | -O2 | 300,000 | 0x9fe76640u / 0xd34cc42bu | valid |
| 13 | 2026-12-22T23:59:10Z | dma | 2 | on | flash | -O2 | 200,000 | 0xb2093d36u / 0x2492e75eu | valid |
| 14 | 2026-12-23T00:00:10Z | dma | 1 | on | flash | -O2 | 300,000 | 0xf7b224c7u / 0x61695542u | valid |
| 15 | 2026-12-23T00:01:52Z | sweep-dma | - | on | flash | -O2 | 256 | 0xa0107359u / 0x85e16e22u | valid |
| 16 | 2026-12-23T00:21:16Z | sweep-block | - | on | flash | -O2 | 256 | 0xdcb26448u / 0xbacdee4au | valid |
