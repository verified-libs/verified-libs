# Stress campaign overnight-20261222T225008Z-micoring-nucleo-g474re-micoring-spsc-mode_micoring-spsc-padded-mode_micoring-spsc-padded-shadow-mode_micoring-spsc-shadow-mode-224013-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| micoring SPSC padded + shadow mode (C) | 11 | 5,800,052 | 20,017,597 | 0 | 0 | 0 | 11 / 7 | 11 / 11 |
| micoring SPSC padded + shadow mode (C) [sweep] | 6 | 47,136,183 | 8,071,714 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-22T22:50:08Z | single | 0 | on | flash | -O2 | 300,000 | 0xd6c9b433u / 0xd1c59f23u | valid |
| 1 | 2026-12-22T22:52:06Z | block | 0 | on | flash | -O2 | 300,000 | 0xc6d61df9u / 0x1e37c7f7u | valid |
| 2 | 2026-12-22T22:52:49Z | single | 2 | on | flash | -O2 | 200,000 | 0x06c89cf6u / 0x5aea754cu | valid |
| 3 | 2026-12-22T22:54:02Z | sweep | - | off | flash | -O2 | 256 | 0x6ff3243au / 0x1e2b2fe4u | valid |
| 4 | 2026-12-22T22:55:03Z | sweep | - | on | flash | -O2 | 256 | 0x9ddc20a2u / 0x0d62af11u | valid |
| 5 | 2026-12-22T22:55:51Z | block | 1 | on | flash | -O2 | 300,000 | 0xaf2f88aeu / 0x7ce49027u | valid |
| 6 | 2026-12-22T22:56:29Z | single | 2 | off | flash | -O2 | 200,000 | 0x302da5fau / 0x46441f4fu | valid |
| 7 | 2026-12-22T22:58:09Z | sweep-block | - | on | flash | -O2 | 256 | 0xb59246ceu / 0xe217c462u | valid |
| 8 | 2026-12-22T23:00:21Z | sweep-block | - | off | flash | -O2 | 256 | 0x471d4369u / 0x26b6087bu | valid |
| 9 | 2026-12-22T23:04:52Z | dma | 0 | on | flash | -O2 | 300,000 | 0x8ee5465au / 0xb106a9b5u | valid |
| 10 | 2026-12-22T23:05:46Z | dma | 2 | on | flash | -O2 | 200,000 | 0xa2349b9du / 0xa90a6498u | valid |
| 11 | 2026-12-22T23:06:30Z | sweep-dma | - | on | flash | -O2 | 256 | 0xfd1c7419u / 0x863ff373u | valid |
| 12 | 2026-12-22T23:11:48Z | single | 2 | on | sram | -O2 | 200,000 | 0x97b8a3abu / 0xc1b5a97bu | valid |
| 13 | 2026-12-22T23:13:20Z | block | 0 | on | sram | -O2 | 300,000 | 0xcf256661u / 0x5bea9136u | valid |
| 14 | 2026-12-22T23:14:11Z | block | 1 | on | sram | -O2 | 300,000 | 0xcb3f390au / 0xb3f6df41u | valid |
| 15 | 2026-12-22T23:14:50Z | dma | 1 | on | sram | -O2 | 300,000 | 0xeb0923ffu / 0x1fdae034u | valid |
| 16 | 2026-12-22T23:15:35Z | sweep-block | - | on | sram | -O2 | 256 | 0x0e95734eu / 0xf99f214au | valid |
