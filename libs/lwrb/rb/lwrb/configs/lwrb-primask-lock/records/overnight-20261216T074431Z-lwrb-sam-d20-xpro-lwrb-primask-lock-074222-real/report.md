# Stress campaign overnight-20261216T074431Z-lwrb-sam-d20-xpro-lwrb-primask-lock-074222-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| lwrb + PRIMASK lock (C) | 8 | 4,200,044 | 29,176,459 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| lwrb + PRIMASK lock (C) [sweep] | 5 | 38,176,143 | 6,068,098 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T07:44:31Z | single | 0 | on | flash | -O2 | 300,000 | 0xc54510efu / 0x08a5a8ecu | valid |
| 1 | 2026-12-16T07:48:24Z | block | 0 | on | flash | -O2 | 300,000 | 0xef911153u / 0xfee9cb9au | valid |
| 2 | 2026-12-16T07:49:41Z | single | 2 | on | flash | -O2 | 200,000 | 0xbae0cf9cu / 0xe2cff5aeu | valid |
| 3 | 2026-12-16T07:50:56Z | sweep | - | off | flash | -O2 | 256 | 0x1d5df0f9u / 0x070014c5u | valid |
| 4 | 2026-12-16T07:51:35Z | sweep | - | on | flash | -O2 | 256 | 0x7100de6cu / 0x34719074u | valid |
| 5 | 2026-12-16T07:52:09Z | block | 1 | on | flash | -O2 | 300,000 | 0x991b0d67u / 0xeebb42c7u | valid |
| 6 | 2026-12-16T07:52:38Z | single | 2 | off | flash | -O2 | 200,000 | 0xfead316au / 0x020c3c0du | valid |
| 7 | 2026-12-16T07:54:16Z | sweep-block | - | on | flash | -O2 | 256 | 0x2aecb07cu / 0x763ac43eu | valid |
| 8 | 2026-12-16T07:57:20Z | single | 2 | on | flash | -O2 | 200,000 | 0xef2f41cbu / 0xa4368e9bu | valid |
| 9 | 2026-12-16T07:58:35Z | block | 0 | on | flash | -O2 | 300,000 | 0x30b5f353u / 0xaf608cdeu | valid |
| 10 | 2026-12-16T07:59:53Z | sweep-block | - | off | flash | -O2 | 256 | 0xdfcbf1a9u / 0xe2e6eb2fu | valid |
| 11 | 2026-12-16T08:04:07Z | block | 1 | on | flash | -O2 | 300,000 | 0x93643515u / 0x0bf88406u | valid |
| 12 | 2026-12-16T08:04:36Z | sweep-block | - | on | flash | -O2 | 256 | 0x34c8ce4au / 0x389a9bdau | valid |
