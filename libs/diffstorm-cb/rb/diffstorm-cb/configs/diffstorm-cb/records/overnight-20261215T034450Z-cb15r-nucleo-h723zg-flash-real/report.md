# Stress campaign overnight-20261215T034450Z-cb15r-nucleo-h723zg-flash-real

Runs started: 9; valid: 9; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| diffstorm cb (C) | 5 | 2,600,018 | 9,923,132 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| diffstorm cb (C) [sweep] | 4 | 28,420,087 | 5,006,733 | 0 | 0 | 0 | 4 / 4 | 4 / 4 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-15T03:44:50Z | single | 0 | on | flash | -O2 | 300,000 | 0x1eb4ea68u / 0x40b9f1acu | valid |
| 1 | 2026-12-15T03:46:15Z | block | 0 | on | flash | -O2 | 300,000 | 0x4fcdb5beu / 0x3e0968d6u | valid |
| 2 | 2026-12-15T03:46:35Z | single | 2 | on | flash | -O2 | 200,000 | 0x39d136ddu / 0x077ee760u | valid |
| 3 | 2026-12-15T03:46:51Z | sweep | - | off | flash | -O2 | 256 | 0x25ee6f92u / 0xb4c751a1u | valid |
| 4 | 2026-12-15T03:47:07Z | sweep | - | on | flash | -O2 | 256 | 0x4401dddbu / 0x4e54b0eeu | valid |
| 5 | 2026-12-15T03:47:19Z | block | 1 | on | flash | -O2 | 300,000 | 0x1637be73u / 0xbdd4fc03u | valid |
| 6 | 2026-12-15T03:47:31Z | single | 2 | off | flash | -O2 | 200,000 | 0xa66a8d45u / 0xe202a96eu | valid |
| 7 | 2026-12-15T03:47:58Z | sweep-block | - | on | flash | -O2 | 256 | 0xb281a40eu / 0xe18aae13u | valid |
| 8 | 2026-12-15T03:48:12Z | sweep-block | - | off | flash | -O2 | 256 | 0xa5bd96e6u / 0xb8371c30u | valid |
