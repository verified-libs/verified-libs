# Stress campaign overnight-20261216T005146Z-heapless-nrf5340dk-004918-flash-real

Runs started: 9; valid: 9; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| heapless spsc::Queue (Rust) | 5 | 2,600,003 | 17,563,036 | 0 | 0 | 0 | 5 / 4 | 5 / 5 |
| heapless spsc::Queue (Rust) [sweep] | 4 | 39,375,634 | 5,863,257 | 0 | 0 | 0 | 4 / 4 | 4 / 4 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T00:51:46Z | single | 0 | on | flash | -O2 | 300,000 | 0xfbfe5e13u / 0x9e0aa21cu | valid |
| 1 | 2026-12-16T00:54:31Z | block | 0 | on | flash | -O2 | 300,000 | 0x197024c4u / 0xee7d981eu | valid |
| 2 | 2026-12-16T00:55:11Z | single | 2 | on | flash | -O2 | 200,000 | 0x2331a365u / 0x53bd46feu | valid |
| 3 | 2026-12-16T00:56:32Z | sweep | - | off | flash | -O2 | 256 | 0x70946044u / 0x4abd2171u | valid |
| 4 | 2026-12-16T00:57:33Z | sweep | - | on | flash | -O2 | 256 | 0x5ed0a8d2u / 0x6e198dd0u | valid |
| 5 | 2026-12-16T00:58:00Z | block | 1 | on | flash | -O2 | 300,000 | 0x109608d9u / 0x552ef991u | valid |
| 6 | 2026-12-16T00:58:32Z | single | 2 | off | flash | -O2 | 200,000 | 0xee0b21cfu / 0xa68771ddu | valid |
| 7 | 2026-12-16T01:00:50Z | sweep-block | - | on | flash | -O2 | 256 | 0x37567b7du / 0xe1909987u | valid |
| 8 | 2026-12-16T01:02:27Z | sweep-block | - | off | flash | -O2 | 256 | 0x238d707bu / 0x3b32c173u | valid |
