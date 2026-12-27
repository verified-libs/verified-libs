# Stress campaign overnight-20261215T035005Z-cb15r-nucleo-h723zg-sram-real

Runs started: 4; valid: 4; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| diffstorm cb (C) | 3 | 1,600,016 | 1,989,795 | 0 | 0 | 0 | 3 / 3 | 3 / 3 |
| diffstorm cb (C) [sweep] | 1 | 6,397,550 | 847,226 | 0 | 0 | 0 | 1 / 1 | 1 / 1 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-15T03:50:05Z | single | 2 | on | sram | -O2 | 200,000 | 0x58ddd988u / 0xf058af05u | valid |
| 1 | 2026-12-15T03:50:21Z | block | 0 | on | sram | -O2 | 300,000 | 0x04c8e503u / 0x0467c859u | valid |
| 2 | 2026-12-15T03:50:33Z | block | 1 | on | sram | -O2 | 300,000 | 0x1a8d9bc4u / 0x359fd2ecu | valid |
| 3 | 2026-12-15T03:50:45Z | sweep-block | - | on | sram | -O2 | 256 | 0xc4e3f23cu / 0x9ec83522u | valid |
