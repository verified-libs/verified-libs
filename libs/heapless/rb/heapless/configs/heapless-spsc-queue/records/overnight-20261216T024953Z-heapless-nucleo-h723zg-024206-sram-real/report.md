# Stress campaign overnight-20261216T024953Z-heapless-nucleo-h723zg-024206-sram-real

Runs started: 4; valid: 4; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| heapless spsc::Queue (Rust) | 3 | 1,600,017 | 1,900,908 | 0 | 0 | 0 | 3 / 3 | 3 / 3 |
| heapless spsc::Queue (Rust) [sweep] | 1 | 8,437,470 | 1,032,144 | 0 | 0 | 0 | 1 / 1 | 1 / 1 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T02:49:53Z | single | 2 | on | sram | -O2 | 200,000 | 0x30a032e7u / 0xa0f87157u | valid |
| 1 | 2026-12-16T02:50:09Z | block | 0 | on | sram | -O2 | 300,000 | 0x1d9985d1u / 0x8a68de2bu | valid |
| 2 | 2026-12-16T02:50:21Z | block | 1 | on | sram | -O2 | 300,000 | 0x57fd38dbu / 0x343c3e0cu | valid |
| 3 | 2026-12-16T02:50:34Z | sweep-block | - | on | sram | -O2 | 256 | 0x09939563u / 0x726d31fau | valid |
