# Stress campaign overnight-20261216T030155Z-heapless-pico2-025200-sram-real

Runs started: 4; valid: 4; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| heapless spsc::Queue (Rust) | 3 | 1,600,014 | 2,007,072 | 0 | 0 | 0 | 3 / 3 | 3 / 3 |
| heapless spsc::Queue (Rust) [sweep] | 1 | 9,650,610 | 1,182,530 | 0 | 0 | 0 | 1 / 1 | 1 / 1 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T03:01:55Z | single | 2 | on | sram | -O2 | 200,000 | 0x8c8c89c3u / 0x45e8a5b0u | valid |
| 1 | 2026-12-16T03:02:28Z | block | 0 | on | sram | -O2 | 300,000 | 0xd9bb417au / 0x77c39674u | valid |
| 2 | 2026-12-16T03:02:46Z | block | 1 | on | sram | -O2 | 300,000 | 0x0bcd1a52u / 0x06ae8b46u | valid |
| 3 | 2026-12-16T03:03:05Z | sweep-block | - | on | sram | -O2 | 256 | 0x7dc20adeu / 0x7f3c9a98u | valid |
