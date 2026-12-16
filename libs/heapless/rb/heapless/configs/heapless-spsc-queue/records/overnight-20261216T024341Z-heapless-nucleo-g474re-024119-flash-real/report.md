# Stress campaign overnight-20261216T024341Z-heapless-nucleo-g474re-024119-flash-real

Runs started: 9; valid: 9; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| heapless spsc::Queue (Rust) | 5 | 2,600,032 | 11,026,986 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| heapless spsc::Queue (Rust) [sweep] | 4 | 38,375,360 | 5,602,913 | 0 | 0 | 0 | 4 / 4 | 4 / 4 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T02:43:41Z | single | 0 | on | flash | -O2 | 300,000 | 0x977e18c4u / 0x1c1289a2u | valid |
| 1 | 2026-12-16T02:44:32Z | block | 0 | on | flash | -O2 | 300,000 | 0x886d4104u / 0xc171797fu | valid |
| 2 | 2026-12-16T02:44:51Z | single | 2 | on | flash | -O2 | 200,000 | 0x676f8ffeu / 0xfa21cf09u | valid |
| 3 | 2026-12-16T02:46:03Z | sweep | - | off | flash | -O2 | 256 | 0x74fd173cu / 0x32be7644u | valid |
| 4 | 2026-12-16T02:47:20Z | sweep | - | on | flash | -O2 | 256 | 0x5d880154u / 0x34d5dc1bu | valid |
| 5 | 2026-12-16T02:47:41Z | block | 1 | on | flash | -O2 | 300,000 | 0x85bc821eu / 0x255694ecu | valid |
| 6 | 2026-12-16T02:48:00Z | single | 2 | off | flash | -O2 | 200,000 | 0x4d4b316eu / 0xaca9c7e2u | valid |
| 7 | 2026-12-16T02:48:43Z | sweep-block | - | on | flash | -O2 | 256 | 0x4895484bu / 0x213ba87du | valid |
| 8 | 2026-12-16T02:49:36Z | sweep-block | - | off | flash | -O2 | 256 | 0x1a5e0862u / 0xfcf67797u | valid |
