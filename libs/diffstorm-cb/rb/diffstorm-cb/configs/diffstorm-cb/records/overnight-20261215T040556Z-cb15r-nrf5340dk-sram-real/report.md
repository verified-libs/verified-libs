# Stress campaign overnight-20261215T040556Z-cb15r-nrf5340dk-sram-real

Runs started: 4; valid: 4; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| diffstorm cb (C) | 3 | 1,600,023 | 8,467,497 | 0 | 0 | 0 | 3 / 2 | 3 / 3 |
| diffstorm cb (C) [sweep] | 1 | 13,513,464 | 1,879,348 | 0 | 0 | 0 | 1 / 1 | 1 / 1 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-15T04:05:57Z | single | 2 | on | sram | -O2 | 200,000 | 0x6d285523u / 0x6d1806cfu | valid |
| 1 | 2026-12-15T04:07:33Z | block | 0 | on | sram | -O2 | 300,000 | 0x8eebe9aeu / 0xc243d4a6u | valid |
| 2 | 2026-12-15T04:08:55Z | block | 1 | on | sram | -O2 | 300,000 | 0x7d33d3c9u / 0x50a7756bu | valid |
| 3 | 2026-12-15T04:09:34Z | sweep-block | - | on | sram | -O2 | 256 | 0x595395e7u / 0x7ccd365eu | valid |
