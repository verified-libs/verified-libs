# Stress campaign overnight-20261230T132706Z-lockfree-dnedic-nucleo-g0b1re-dnedic-lockfree-spsc-ringbuf-132415-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::RingBuf (C++) | 8 | 4,200,026 | 20,890,834 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) [sweep] | 5 | 34,617,164 | 5,852,083 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T13:27:06Z | single | 0 | on | flash | -O2 | 300,000 | 0x96424170u / 0xcfa6665bu | valid |
| 1 | 2026-12-30T13:29:49Z | block | 0 | on | flash | -O2 | 300,000 | 0xe4a4a0d6u / 0xcff714bau | valid |
| 2 | 2026-12-30T13:30:20Z | single | 2 | on | flash | -O2 | 200,000 | 0x44ad9d68u / 0x5d7289e3u | valid |
| 3 | 2026-12-30T13:31:21Z | sweep | - | off | flash | -O2 | 256 | 0xb5c74f7du / 0x36c99864u | valid |
| 4 | 2026-12-30T13:32:08Z | sweep | - | on | flash | -O2 | 256 | 0x043b7ec8u / 0x7d13cc0cu | valid |
| 5 | 2026-12-30T13:32:47Z | block | 1 | on | flash | -O2 | 300,000 | 0x91c2e481u / 0x5f67123au | valid |
| 6 | 2026-12-30T13:33:11Z | single | 2 | off | flash | -O2 | 200,000 | 0x2283262eu / 0x5dd9c2abu | valid |
| 7 | 2026-12-30T13:34:28Z | sweep-block | - | on | flash | -O2 | 256 | 0xff866ee5u / 0x0f35cd3eu | valid |
| 8 | 2026-12-30T13:36:33Z | sweep-block | - | off | flash | -O2 | 256 | 0x7f5692cau / 0xf135e29fu | valid |
| 9 | 2026-12-30T13:39:41Z | single | 2 | on | sram | -O2 | 200,000 | 0x2e9cc0cbu / 0x7514064au | valid |
| 10 | 2026-12-30T13:40:49Z | block | 0 | on | sram | -O2 | 300,000 | 0x559286a3u / 0xe78b80acu | valid |
| 11 | 2026-12-30T13:41:15Z | block | 1 | on | sram | -O2 | 300,000 | 0x2ff1f96bu / 0xcfa200ccu | valid |
| 12 | 2026-12-30T13:41:38Z | sweep-block | - | on | sram | -O2 | 256 | 0x9afa9740u / 0xb31d2d65u | valid |
