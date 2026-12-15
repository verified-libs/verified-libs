# Stress campaign overnight-20261215T034659Z-cb15r-nrf5340dk-flash-real

Runs started: 9; valid: 9; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| diffstorm cb (C) | 5 | 2,600,018 | 22,619,417 | 0 | 0 | 0 | 5 / 4 | 5 / 5 |
| diffstorm cb (C) [sweep] | 4 | 28,800,590 | 5,109,902 | 0 | 0 | 0 | 4 / 4 | 4 / 4 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-15T03:46:59Z | single | 0 | on | flash | -O2 | 300,000 | 0xd3987b4au / 0x4e36739cu | valid |
| 1 | 2026-12-15T03:50:04Z | block | 0 | on | flash | -O2 | 300,000 | 0x85058277u / 0xe7d1ebb3u | valid |
| 2 | 2026-12-15T03:50:52Z | single | 2 | on | flash | -O2 | 200,000 | 0xfadd527fu / 0xfedec2afu | valid |
| 3 | 2026-12-15T03:52:14Z | sweep | - | off | flash | -O2 | 256 | 0x75a6324au / 0x2ae3cad6u | valid |
| 4 | 2026-12-15T03:53:24Z | sweep | - | on | flash | -O2 | 256 | 0xbd1de6aau / 0x241afc9du | valid |
| 5 | 2026-12-15T03:53:54Z | block | 1 | on | flash | -O2 | 300,000 | 0x7ac4e4b8u / 0x2eb430cdu | valid |
| 6 | 2026-12-15T03:54:26Z | single | 2 | off | flash | -O2 | 200,000 | 0xbb577728u / 0xc068fe2cu | valid |
| 7 | 2026-12-15T03:57:04Z | sweep-block | - | on | flash | -O2 | 256 | 0xb59d4748u / 0x89243ad9u | valid |
| 8 | 2026-12-15T03:58:35Z | sweep-block | - | off | flash | -O2 | 256 | 0x44fee12du / 0x63924b55u | valid |
