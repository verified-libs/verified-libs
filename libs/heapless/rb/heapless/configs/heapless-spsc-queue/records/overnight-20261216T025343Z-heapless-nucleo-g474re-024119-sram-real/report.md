# Stress campaign overnight-20261216T025343Z-heapless-nucleo-g474re-024119-sram-real

Runs started: 4; valid: 4; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| heapless spsc::Queue (Rust) | 3 | 1,600,029 | 3,158,840 | 0 | 0 | 0 | 3 / 2 | 3 / 3 |
| heapless spsc::Queue (Rust) [sweep] | 1 | 15,802,583 | 1,984,458 | 0 | 0 | 0 | 1 / 1 | 1 / 1 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T02:53:43Z | single | 2 | on | sram | -O2 | 200,000 | 0x33cb67ddu / 0x20ec1c28u | valid |
| 1 | 2026-12-16T02:54:18Z | block | 0 | on | sram | -O2 | 300,000 | 0x169edf7fu / 0x2ea131c8u | valid |
| 2 | 2026-12-16T02:54:40Z | block | 1 | on | sram | -O2 | 300,000 | 0x70b792dcu / 0x08cb43e7u | valid |
| 3 | 2026-12-16T02:54:59Z | sweep-block | - | on | sram | -O2 | 256 | 0x32470bb0u / 0xc2b8947bu | valid |
