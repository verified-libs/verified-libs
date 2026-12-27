# Stress campaign overnight-20261215T040213Z-cb15r-nucleo-g0b1re-sram-real

Runs started: 4; valid: 4; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| diffstorm cb (C) | 3 | 1,600,018 | 3,813,124 | 0 | 0 | 0 | 3 / 2 | 3 / 3 |
| diffstorm cb (C) [sweep] | 1 | 10,739,611 | 1,447,884 | 0 | 0 | 0 | 1 / 1 | 1 / 1 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-15T04:02:13Z | single | 2 | on | sram | -O2 | 200,000 | 0x1d093885u / 0xdb7e2097u | valid |
| 1 | 2026-12-15T04:03:12Z | block | 0 | on | sram | -O2 | 300,000 | 0x7263830bu / 0xb84f69f9u | valid |
| 2 | 2026-12-15T04:03:46Z | block | 1 | on | sram | -O2 | 300,000 | 0xab8a26cdu / 0x77e3ada9u | valid |
| 3 | 2026-12-15T04:04:11Z | sweep-block | - | on | sram | -O2 | 256 | 0x041ed0e8u / 0xc9428828u | valid |
