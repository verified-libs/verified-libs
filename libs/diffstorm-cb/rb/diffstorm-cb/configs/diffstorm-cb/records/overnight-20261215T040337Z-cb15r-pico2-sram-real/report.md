# Stress campaign overnight-20261215T040337Z-cb15r-pico2-sram-real

Runs started: 8; valid: 8; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| diffstorm cb (C) | 3 | 1,600,029 | 2,203,693 | 0 | 0 | 0 | 3 / 3 | 3 / 3 |
| diffstorm cb (C) [sweep] | 1 | 6,590,988 | 879,532 | 0 | 0 | 0 | 1 / 1 | 1 / 1 |
| diffstorm cb (C) [SMP] | 3 | 1,600,026 | 3,613,079 | 0 | 0 | 0 | 3 / 3 | 3 / 3 |
| diffstorm cb (C) [sweep, SMP] | 1 | 14,172,265 | 2,058,612 | 0 | 0 | 0 | 1 / 1 | 1 / 1 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-15T04:03:37Z | single | 2 | on | sram | -O2 | 200,000 | 0xc4e62f64u / 0x0251dd42u | valid |
| 1 | 2026-12-15T04:04:09Z | block | 0 | on | sram | -O2 | 300,000 | 0x99ca82c9u / 0x3a0181dfu | valid |
| 2 | 2026-12-15T04:04:29Z | block | 1 | on | sram | -O2 | 300,000 | 0x46dc5c70u / 0x971281f8u | valid |
| 3 | 2026-12-15T04:04:48Z | sweep-block | - | on | sram | -O2 | 256 | 0xbbdb0eb8u / 0x97adf30cu | valid |
| 4 | 2026-12-15T04:05:19Z | smp | 2 | on | sram | -O2 | 200,000 | 0xa66b1cc2u / 0x40ef98b7u | valid |
| 5 | 2026-12-15T04:05:48Z | smp-block | 0 | on | sram | -O2 | 300,000 | 0x07e820d1u / 0x2120c09bu | valid |
| 6 | 2026-12-15T04:06:05Z | smp-block | 1 | on | sram | -O2 | 300,000 | 0x7ca0c902u / 0x952e48a9u | valid |
| 7 | 2026-12-15T04:06:23Z | sweep-smp-block | - | on | sram | -O2 | 256 | 0xbc48c294u / 0xf746ff76u | valid |
