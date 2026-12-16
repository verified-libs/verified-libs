# Stress campaign overnight-20261216T011021Z-heapless-nrf5340dk-004918-sram-real

Runs started: 4; valid: 4; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| heapless spsc::Queue (Rust) | 3 | 1,600,017 | 6,503,361 | 0 | 0 | 0 | 3 / 2 | 3 / 3 |
| heapless spsc::Queue (Rust) [sweep] | 1 | 20,779,244 | 2,618,725 | 0 | 0 | 0 | 1 / 1 | 1 / 1 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T01:10:21Z | single | 2 | on | sram | -O2 | 200,000 | 0xcdac2a63u / 0x41bd28f6u | valid |
| 1 | 2026-12-16T01:11:56Z | block | 0 | on | sram | -O2 | 300,000 | 0xbdda6344u / 0x274139e7u | valid |
| 2 | 2026-12-16T01:13:00Z | block | 1 | on | sram | -O2 | 300,000 | 0x72f5726au / 0x981fb8f5u | valid |
| 3 | 2026-12-16T01:13:36Z | sweep-block | - | on | sram | -O2 | 256 | 0x8ed5daeeu / 0x24c00d1eu | valid |
