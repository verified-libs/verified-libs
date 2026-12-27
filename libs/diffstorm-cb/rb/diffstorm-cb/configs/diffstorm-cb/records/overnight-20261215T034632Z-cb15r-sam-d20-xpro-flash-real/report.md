# Stress campaign overnight-20261215T034632Z-cb15r-sam-d20-xpro-flash-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| diffstorm cb (C) | 8 | 4,200,040 | 42,999,095 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| diffstorm cb (C) [sweep] | 5 | 41,578,379 | 6,712,065 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-15T03:46:32Z | single | 0 | on | flash | -O2 | 300,000 | 0xb1ecc8e9u / 0xb3a53e27u | valid |
| 1 | 2026-12-15T03:51:12Z | block | 0 | on | flash | -O2 | 300,000 | 0xe1310df6u / 0xce51643du | valid |
| 2 | 2026-12-15T03:53:16Z | single | 2 | on | flash | -O2 | 200,000 | 0x733134d5u / 0xfa07a1e5u | valid |
| 3 | 2026-12-15T03:54:32Z | sweep | - | off | flash | -O2 | 256 | 0x196bbbe8u / 0xf5e9c386u | valid |
| 4 | 2026-12-15T03:55:15Z | sweep | - | on | flash | -O2 | 256 | 0x9c39c6f0u / 0xa6f798fbu | valid |
| 5 | 2026-12-15T03:55:54Z | block | 1 | on | flash | -O2 | 300,000 | 0x63c363c9u / 0x38b5f3d7u | valid |
| 6 | 2026-12-15T03:56:23Z | single | 2 | off | flash | -O2 | 200,000 | 0xcd1b3ca7u / 0xab5270cbu | valid |
| 7 | 2026-12-15T03:58:02Z | sweep-block | - | on | flash | -O2 | 256 | 0x24a3da5du / 0x77b5bd2du | valid |
| 8 | 2026-12-15T04:01:18Z | single | 2 | on | flash | -O2 | 200,000 | 0x8f5980dbu / 0xd111b316u | valid |
| 9 | 2026-12-15T04:02:34Z | block | 0 | on | flash | -O2 | 300,000 | 0xf52afc68u / 0x6778dd39u | valid |
| 10 | 2026-12-15T04:04:38Z | sweep-block | - | off | flash | -O2 | 256 | 0xe5e99cd0u / 0xa482d963u | valid |
| 11 | 2026-12-15T04:08:50Z | block | 1 | on | flash | -O2 | 300,000 | 0xeafc2fdbu / 0xb1cde584u | valid |
| 12 | 2026-12-15T04:09:20Z | sweep-block | - | on | flash | -O2 | 256 | 0x447eec98u / 0x13e497a1u | valid |
