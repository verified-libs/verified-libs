# Stress campaign overnight-20261216T024844Z-heapless-sam-d20-xpro-024429-flash-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| heapless spsc::Queue (Rust) | 8 | 4,200,040 | 24,107,779 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| heapless spsc::Queue (Rust) [sweep] | 5 | 64,014,965 | 8,793,121 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T02:48:44Z | single | 0 | on | flash | -O2 | 300,000 | 0xd5f40bb1u / 0xeb52ef39u | valid |
| 1 | 2026-12-16T02:53:10Z | block | 0 | on | flash | -O2 | 300,000 | 0xe9257f1fu / 0xed095a2au | valid |
| 2 | 2026-12-16T02:54:05Z | single | 2 | on | flash | -O2 | 200,000 | 0x192b137cu / 0xc0b1cdccu | valid |
| 3 | 2026-12-16T02:55:20Z | sweep | - | off | flash | -O2 | 256 | 0x308d80d8u / 0x71ca8fbbu | valid |
| 4 | 2026-12-16T02:55:58Z | sweep | - | on | flash | -O2 | 256 | 0xc2081288u / 0x8bb37662u | valid |
| 5 | 2026-12-16T02:56:32Z | block | 1 | on | flash | -O2 | 300,000 | 0xc6223b49u / 0x7def57eeu | valid |
| 6 | 2026-12-16T02:56:59Z | single | 2 | off | flash | -O2 | 200,000 | 0x42ccec9du / 0x4a7b2944u | valid |
| 7 | 2026-12-16T02:58:36Z | sweep-block | - | on | flash | -O2 | 256 | 0xa790d504u / 0xdda3c290u | valid |
| 8 | 2026-12-16T03:02:24Z | single | 2 | on | flash | -O2 | 200,000 | 0x934d50fbu / 0x7ade79c4u | valid |
| 9 | 2026-12-16T03:03:39Z | block | 0 | on | flash | -O2 | 300,000 | 0x46be6550u / 0x227fae04u | valid |
| 10 | 2026-12-16T03:04:48Z | sweep-block | - | off | flash | -O2 | 256 | 0x264262e5u / 0xc170f2d3u | valid |
| 11 | 2026-12-16T03:10:01Z | block | 1 | on | flash | -O2 | 300,000 | 0xc9bb39c8u / 0x6f1fd697u | valid |
| 12 | 2026-12-16T03:10:29Z | sweep-block | - | on | flash | -O2 | 256 | 0x89aa4e8au / 0xbc7eb870u | valid |
