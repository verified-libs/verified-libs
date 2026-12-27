# Stress campaign overnight-20261215T034455Z-cb15r-nucleo-g0b1re-flash-real

Runs started: 9; valid: 9; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| diffstorm cb (C) | 5 | 2,600,026 | 26,322,141 | 0 | 0 | 0 | 5 / 3 | 5 / 5 |
| diffstorm cb (C) [sweep] | 4 | 31,087,963 | 5,345,990 | 0 | 0 | 0 | 4 / 4 | 4 / 4 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-15T03:45:56Z | single | 0 | on | flash | -O2 | 300,000 | 0xbd9fd350u / 0x2ba74df4u | valid |
| 1 | 2026-12-15T03:49:19Z | block | 0 | on | flash | -O2 | 300,000 | 0x25078373u / 0xd2a873f9u | valid |
| 2 | 2026-12-15T03:50:36Z | single | 2 | on | flash | -O2 | 200,000 | 0xacc63c51u / 0xe5a34006u | valid |
| 3 | 2026-12-15T03:51:37Z | sweep | - | off | flash | -O2 | 256 | 0x4c35d5c7u / 0x8a15602eu | valid |
| 4 | 2026-12-15T03:52:20Z | sweep | - | on | flash | -O2 | 256 | 0xbbeb3346u / 0x625ac27au | valid |
| 5 | 2026-12-15T03:52:55Z | block | 1 | on | flash | -O2 | 300,000 | 0xcb8b1fd0u / 0x182eb844u | valid |
| 6 | 2026-12-15T03:53:22Z | single | 2 | off | flash | -O2 | 200,000 | 0xe22c5d8cu / 0x7ba1cc56u | valid |
| 7 | 2026-12-15T03:54:44Z | sweep-block | - | on | flash | -O2 | 256 | 0xa6a62da4u / 0x3c99ae34u | valid |
| 8 | 2026-12-15T03:57:26Z | sweep-block | - | off | flash | -O2 | 256 | 0x73c4868au / 0x0f0d0775u | valid |
