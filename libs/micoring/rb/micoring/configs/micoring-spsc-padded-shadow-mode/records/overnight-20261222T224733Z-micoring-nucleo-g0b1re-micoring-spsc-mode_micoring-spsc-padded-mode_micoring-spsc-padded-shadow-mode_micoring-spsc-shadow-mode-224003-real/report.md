# Stress campaign overnight-20261222T224733Z-micoring-nucleo-g0b1re-micoring-spsc-mode_micoring-spsc-padded-mode_micoring-spsc-padded-shadow-mode_micoring-spsc-shadow-mode-224003-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| micoring SPSC padded + shadow mode (C) | 11 | 5,800,047 | 29,741,276 | 0 | 0 | 0 | 11 / 6 | 11 / 11 |
| micoring SPSC padded + shadow mode (C) [sweep] | 6 | 49,334,555 | 8,279,317 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-22T22:47:33Z | single | 0 | on | flash | -O2 | 300,000 | 0xeece1842u / 0xc21e735fu | valid |
| 1 | 2026-12-22T22:54:08Z | block | 0 | on | flash | -O2 | 300,000 | 0x0b178f09u / 0x3ba30238u | valid |
| 2 | 2026-12-22T22:56:13Z | single | 2 | on | flash | -O2 | 200,000 | 0x7e8ad5dcu / 0xf1cdde35u | valid |
| 3 | 2026-12-22T22:58:38Z | sweep | - | off | flash | -O2 | 256 | 0xcfc2a99fu / 0x5d66eb36u | valid |
| 4 | 2026-12-22T23:00:29Z | sweep | - | on | flash | -O2 | 256 | 0x06303d62u / 0x066f4847u | valid |
| 5 | 2026-12-22T23:01:56Z | block | 1 | on | flash | -O2 | 300,000 | 0x4ec70b78u / 0x2c59f956u | valid |
| 6 | 2026-12-22T23:02:54Z | single | 2 | off | flash | -O2 | 200,000 | 0x0454f13du / 0x9eec9106u | valid |
| 7 | 2026-12-22T23:06:29Z | sweep-block | - | on | flash | -O2 | 256 | 0x667a2503u / 0xd9723a4au | valid |
| 8 | 2026-12-22T23:13:33Z | sweep-block | - | off | flash | -O2 | 256 | 0xcf7e1781u / 0xd40f048bu | valid |
| 9 | 2026-12-22T23:24:20Z | dma | 0 | on | flash | -O2 | 300,000 | 0x1b416e3du / 0xf7000d64u | valid |
| 10 | 2026-12-22T23:27:38Z | dma | 2 | on | flash | -O2 | 200,000 | 0x98aeefa8u / 0x6b63aee9u | valid |
| 11 | 2026-12-22T23:28:27Z | sweep-dma | - | on | flash | -O2 | 256 | 0xc96f71dfu / 0xe0e8ea3bu | valid |
| 12 | 2026-12-22T23:42:33Z | single | 2 | on | sram | -O2 | 200,000 | 0x777bbc7eu / 0x9cb8c182u | valid |
| 13 | 2026-12-22T23:45:08Z | block | 0 | on | sram | -O2 | 300,000 | 0x16dc807fu / 0xc85034adu | valid |
| 14 | 2026-12-22T23:46:27Z | block | 1 | on | sram | -O2 | 300,000 | 0x880ba04fu / 0xe81fb133u | valid |
| 15 | 2026-12-22T23:47:20Z | dma | 1 | on | sram | -O2 | 300,000 | 0x047bab1du / 0x3a283d12u | valid |
| 16 | 2026-12-22T23:48:23Z | sweep-block | - | on | sram | -O2 | 256 | 0x21ebf7fcu / 0x16f16612u | valid |
