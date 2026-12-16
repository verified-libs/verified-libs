# Stress campaign overnight-20261216T025517Z-heapless-pico2-025200-flash-real

Runs started: 9; valid: 9; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| heapless spsc::Queue (Rust) | 5 | 2,600,023 | 7,814,978 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| heapless spsc::Queue (Rust) [sweep] | 4 | 20,642,387 | 2,868,089 | 0 | 0 | 0 | 4 / 4 | 4 / 4 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T02:55:18Z | single | 0 | on | flash | -O2 | 300,000 | 0x4914fabau / 0xb7172aadu | valid |
| 1 | 2026-12-16T02:56:00Z | block | 0 | on | flash | -O2 | 300,000 | 0xc3cb3831u / 0x108a6f1au | valid |
| 2 | 2026-12-16T02:56:19Z | single | 2 | on | flash | -O2 | 200,000 | 0xa5ac3940u / 0x02a464f8u | valid |
| 3 | 2026-12-16T02:56:51Z | sweep | - | on | flash | -O2 | 256 | 0x938fde59u / 0x9f9e1932u | valid |
| 4 | 2026-12-16T02:57:08Z | sweep | - | on | flash | -O2 | 256 | 0x9a505b0bu / 0x4f1e96c8u | valid |
| 5 | 2026-12-16T02:57:25Z | block | 1 | on | flash | -O2 | 300,000 | 0x07d0adf2u / 0x0e45815bu | valid |
| 6 | 2026-12-16T02:57:44Z | single | 2 | on | flash | -O2 | 200,000 | 0xe3ec11d3u / 0x115138acu | valid |
| 7 | 2026-12-16T02:58:16Z | sweep-block | - | on | flash | -O2 | 256 | 0x4029ff23u / 0x8dc047b0u | valid |
| 8 | 2026-12-16T02:58:51Z | sweep-block | - | on | flash | -O2 | 256 | 0xf4b6acecu / 0x6229522eu | valid |
