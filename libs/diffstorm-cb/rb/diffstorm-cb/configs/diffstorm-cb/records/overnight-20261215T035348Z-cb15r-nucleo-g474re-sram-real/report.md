# Stress campaign overnight-20261215T035348Z-cb15r-nucleo-g474re-sram-real

Runs started: 4; valid: 4; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| diffstorm cb (C) | 3 | 1,600,008 | 3,842,357 | 0 | 0 | 0 | 3 / 2 | 3 / 3 |
| diffstorm cb (C) [sweep] | 1 | 10,005,222 | 1,369,335 | 0 | 0 | 0 | 1 / 1 | 1 / 1 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-15T03:53:48Z | single | 2 | on | sram | -O2 | 200,000 | 0xa291ae27u / 0x3e81a872u | valid |
| 1 | 2026-12-15T03:54:23Z | block | 0 | on | sram | -O2 | 300,000 | 0xf9563c24u / 0x91927a98u | valid |
| 2 | 2026-12-15T03:54:46Z | block | 1 | on | sram | -O2 | 300,000 | 0x37b5975bu / 0x732b90ccu | valid |
| 3 | 2026-12-15T03:55:06Z | sweep-block | - | on | sram | -O2 | 256 | 0x91bb2b5au / 0x81f4afb6u | valid |
