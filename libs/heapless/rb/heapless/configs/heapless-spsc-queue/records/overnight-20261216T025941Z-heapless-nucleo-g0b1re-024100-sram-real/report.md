# Stress campaign overnight-20261216T025941Z-heapless-nucleo-g0b1re-024100-sram-real

Runs started: 4; valid: 4; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| heapless spsc::Queue (Rust) | 3 | 1,600,017 | 2,876,856 | 0 | 0 | 0 | 3 / 2 | 3 / 3 |
| heapless spsc::Queue (Rust) [sweep] | 1 | 16,871,670 | 2,089,198 | 0 | 0 | 0 | 1 / 1 | 1 / 1 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T03:00:34Z | single | 2 | on | sram | -O2 | 200,000 | 0x5cff5cf3u / 0x0bbcf943u | valid |
| 1 | 2026-12-16T03:01:33Z | block | 0 | on | sram | -O2 | 300,000 | 0x1fad5d64u / 0x6fe95c34u | valid |
| 2 | 2026-12-16T03:02:01Z | block | 1 | on | sram | -O2 | 300,000 | 0x347b1b50u / 0x23c035ddu | valid |
| 3 | 2026-12-16T03:02:24Z | sweep-block | - | on | sram | -O2 | 256 | 0xd0171003u / 0xf0f282b3u | valid |
