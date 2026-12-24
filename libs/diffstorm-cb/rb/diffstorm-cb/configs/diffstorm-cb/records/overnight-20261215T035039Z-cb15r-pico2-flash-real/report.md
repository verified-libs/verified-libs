# Stress campaign overnight-20261215T035039Z-cb15r-pico2-flash-real

Runs started: 18; valid: 18; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| diffstorm cb (C) | 5 | 2,600,024 | 8,634,860 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| diffstorm cb (C) [sweep] | 4 | 14,773,821 | 2,415,546 | 0 | 0 | 0 | 4 / 4 | 4 / 4 |
| diffstorm cb (C) [SMP] | 5 | 2,600,016 | 10,167,434 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| diffstorm cb (C) [sweep, SMP] | 4 | 31,021,833 | 6,637,619 | 0 | 0 | 0 | 4 / 4 | 4 / 4 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-15T03:50:39Z | single | 0 | on | flash | -O2 | 300,000 | 0xb94bfb82u / 0xc54b68a3u | valid |
| 1 | 2026-12-15T03:51:23Z | block | 0 | on | flash | -O2 | 300,000 | 0x5659d5cdu / 0x8b101cb8u | valid |
| 2 | 2026-12-15T03:51:42Z | single | 2 | on | flash | -O2 | 200,000 | 0x986c34c7u / 0x00d1a1ebu | valid |
| 3 | 2026-12-15T03:52:15Z | sweep | - | on | flash | -O2 | 256 | 0xebbb50fbu / 0xaf9bff8cu | valid |
| 4 | 2026-12-15T03:52:33Z | sweep | - | on | flash | -O2 | 256 | 0x82ad83aau / 0xc678e6d0u | valid |
| 5 | 2026-12-15T03:52:51Z | block | 1 | on | flash | -O2 | 300,000 | 0x2d38d9cbu / 0x48afecd5u | valid |
| 6 | 2026-12-15T03:53:09Z | single | 2 | on | flash | -O2 | 200,000 | 0x511d7707u / 0x2c53004au | valid |
| 7 | 2026-12-15T03:53:42Z | sweep-block | - | on | flash | -O2 | 256 | 0xd79ce4e1u / 0x35703a31u | valid |
| 8 | 2026-12-15T03:54:14Z | sweep-block | - | on | flash | -O2 | 256 | 0x61618dc2u / 0x99a8a0bau | valid |
| 9 | 2026-12-15T03:54:45Z | smp | 0 | on | flash | -O2 | 300,000 | 0xf37f860du / 0x2f918b3fu | valid |
| 10 | 2026-12-15T03:55:21Z | smp-block | 0 | on | flash | -O2 | 300,000 | 0x4be0cc33u / 0x8be5bedfu | valid |
| 11 | 2026-12-15T03:55:39Z | smp | 2 | on | flash | -O2 | 200,000 | 0x7c4ec898u / 0x79f52ef0u | valid |
| 12 | 2026-12-15T03:56:08Z | sweep-smp | - | on | flash | -O2 | 256 | 0xa95f36a4u / 0xfceced26u | valid |
| 13 | 2026-12-15T03:56:38Z | sweep-smp | - | on | flash | -O2 | 256 | 0x2d27d752u / 0xa6757703u | valid |
| 14 | 2026-12-15T03:57:09Z | smp-block | 1 | on | flash | -O2 | 300,000 | 0x09abbcb3u / 0x13e68986u | valid |
| 15 | 2026-12-15T03:57:27Z | smp | 2 | on | flash | -O2 | 200,000 | 0x9c16d0ecu / 0x1077e60bu | valid |
| 16 | 2026-12-15T03:57:55Z | sweep-smp-block | - | on | flash | -O2 | 256 | 0x6744fcf6u / 0x60245916u | valid |
| 17 | 2026-12-15T03:59:02Z | sweep-smp-block | - | on | flash | -O2 | 256 | 0xcd5ba366u / 0xba649182u | valid |
