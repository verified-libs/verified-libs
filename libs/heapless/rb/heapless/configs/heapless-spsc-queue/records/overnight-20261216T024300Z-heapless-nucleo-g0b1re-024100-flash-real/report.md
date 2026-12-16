# Stress campaign overnight-20261216T024300Z-heapless-nucleo-g0b1re-024100-flash-real

Runs started: 9; valid: 9; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| heapless spsc::Queue (Rust) | 5 | 2,600,014 | 16,090,876 | 0 | 0 | 0 | 5 / 3 | 5 / 5 |
| heapless spsc::Queue (Rust) [sweep] | 4 | 45,458,773 | 6,519,877 | 0 | 0 | 0 | 4 / 4 | 4 / 4 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T02:43:00Z | single | 0 | on | flash | -O2 | 300,000 | 0x0bc1a1a8u / 0x70836b57u | valid |
| 1 | 2026-12-16T02:46:03Z | block | 0 | on | flash | -O2 | 300,000 | 0x2f928f37u / 0x9b20400cu | valid |
| 2 | 2026-12-16T02:47:20Z | single | 2 | on | flash | -O2 | 200,000 | 0x7b370f9du / 0x05b5e939u | valid |
| 3 | 2026-12-16T02:48:21Z | sweep | - | off | flash | -O2 | 256 | 0xdc692c77u / 0x6b07c275u | valid |
| 4 | 2026-12-16T02:48:59Z | sweep | - | on | flash | -O2 | 256 | 0x77094994u / 0x76224c45u | valid |
| 5 | 2026-12-16T02:49:29Z | block | 1 | on | flash | -O2 | 300,000 | 0xd7ff9538u / 0x49468809u | valid |
| 6 | 2026-12-16T02:49:54Z | single | 2 | off | flash | -O2 | 200,000 | 0xfc4497eeu / 0x6f7093fdu | valid |
| 7 | 2026-12-16T02:51:15Z | sweep-block | - | on | flash | -O2 | 256 | 0xccc8f59cu / 0x0f5d7429u | valid |
| 8 | 2026-12-16T02:54:14Z | sweep-block | - | off | flash | -O2 | 256 | 0x8e4b984bu / 0xead22584u | valid |
