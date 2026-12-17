# Stress campaign overnight-20261215T034638Z-cb15r-nucleo-g474re-flash-real

Runs started: 9; valid: 9; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| diffstorm cb (C) | 5 | 2,600,005 | 12,693,486 | 0 | 0 | 0 | 5 / 4 | 5 / 5 |
| diffstorm cb (C) [sweep] | 4 | 27,011,507 | 4,707,490 | 0 | 0 | 0 | 4 / 4 | 4 / 4 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-15T03:46:39Z | single | 0 | on | flash | -O2 | 300,000 | 0x55ad7e28u / 0xe2cb8fb8u | valid |
| 1 | 2026-12-15T03:47:29Z | block | 0 | on | flash | -O2 | 300,000 | 0x0ec0ec59u / 0x6716e537u | valid |
| 2 | 2026-12-15T03:47:50Z | single | 2 | on | flash | -O2 | 200,000 | 0xa0ec5268u / 0x38a2c1d6u | valid |
| 3 | 2026-12-15T03:48:23Z | sweep | - | off | flash | -O2 | 256 | 0x9cd00799u / 0xd3c9e7d8u | valid |
| 4 | 2026-12-15T03:48:48Z | sweep | - | on | flash | -O2 | 256 | 0x56a8bcbeu / 0xc86887fbu | valid |
| 5 | 2026-12-15T03:49:10Z | block | 1 | on | flash | -O2 | 300,000 | 0x3c29a829u / 0x63891ed0u | valid |
| 6 | 2026-12-15T03:49:29Z | single | 2 | off | flash | -O2 | 200,000 | 0x4d66eae3u / 0xaffdf788u | valid |
| 7 | 2026-12-15T03:50:15Z | sweep-block | - | on | flash | -O2 | 256 | 0x6f06306cu / 0x2efd23e9u | valid |
| 8 | 2026-12-15T03:51:04Z | sweep-block | - | off | flash | -O2 | 256 | 0x54d0d543u / 0xd34bc753u | valid |
