# Stress campaign overnight-20261230T132207Z-lockfree-dnedic-nucleo-g474re-dnedic-lockfree-spsc-ringbuf-131840-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::RingBuf (C++) | 8 | 4,200,045 | 15,218,132 | 0 | 0 | 0 | 8 / 6 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) [sweep] | 5 | 32,471,952 | 5,660,352 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T13:22:08Z | single | 0 | on | flash | -O2 | 300,000 | 0x4a81bc77u / 0x8e1530edu | valid |
| 1 | 2026-12-30T13:22:59Z | block | 0 | on | flash | -O2 | 300,000 | 0xc7572fb7u / 0x82bcf193u | valid |
| 2 | 2026-12-30T13:23:18Z | single | 2 | on | flash | -O2 | 200,000 | 0x0f13a914u / 0x76496d6eu | valid |
| 3 | 2026-12-30T13:23:51Z | sweep | - | off | flash | -O2 | 256 | 0x7438b6e5u / 0xd5180176u | valid |
| 4 | 2026-12-30T13:24:20Z | sweep | - | on | flash | -O2 | 256 | 0x653dc78au / 0x1165eb11u | valid |
| 5 | 2026-12-30T13:24:43Z | block | 1 | on | flash | -O2 | 300,000 | 0x61f96ddeu / 0x0ef5a8b0u | valid |
| 6 | 2026-12-30T13:25:02Z | single | 2 | off | flash | -O2 | 200,000 | 0x694f8286u / 0xb7a5029au | valid |
| 7 | 2026-12-30T13:25:46Z | sweep-block | - | on | flash | -O2 | 256 | 0x353bae92u / 0x0c0e52eau | valid |
| 8 | 2026-12-30T13:26:31Z | sweep-block | - | off | flash | -O2 | 256 | 0x49bb109au / 0x57207b59u | valid |
| 9 | 2026-12-30T13:28:00Z | single | 2 | on | sram | -O2 | 200,000 | 0x97bd73d1u / 0x510d94fbu | valid |
| 10 | 2026-12-30T13:28:45Z | block | 0 | on | sram | -O2 | 300,000 | 0x5b6e648cu / 0x95414573u | valid |
| 11 | 2026-12-30T13:29:05Z | block | 1 | on | sram | -O2 | 300,000 | 0x2accccd0u / 0x5a726496u | valid |
| 12 | 2026-12-30T13:29:25Z | sweep-block | - | on | sram | -O2 | 256 | 0x3457c210u / 0x72bbd524u | valid |
