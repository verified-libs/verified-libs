# Stress campaign overnight-20261230T131658Z-lockfree-dnedic-nucleo-h723zg-dnedic-lockfree-spsc-ringbuf-131419-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::RingBuf (C++) | 8 | 4,200,044 | 11,617,562 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) [sweep] | 5 | 30,806,018 | 5,404,400 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T13:16:59Z | single | 0 | on | flash | -O2 | 300,000 | 0x780da77bu / 0x761344bau | valid |
| 1 | 2026-12-30T13:17:17Z | block | 0 | on | flash | -O2 | 300,000 | 0x8c6e0543u / 0x464882d2u | valid |
| 2 | 2026-12-30T13:17:29Z | single | 2 | on | flash | -O2 | 200,000 | 0xae664a4fu / 0x61e4e0dau | valid |
| 3 | 2026-12-30T13:17:44Z | sweep | - | off | flash | -O2 | 256 | 0x44fd3a4au / 0x98c02d8au | valid |
| 4 | 2026-12-30T13:18:03Z | sweep | - | on | flash | -O2 | 256 | 0x2b026332u / 0x56504dedu | valid |
| 5 | 2026-12-30T13:18:14Z | block | 1 | on | flash | -O2 | 300,000 | 0xb99644d0u / 0x03e1c617u | valid |
| 6 | 2026-12-30T13:18:26Z | single | 2 | off | flash | -O2 | 200,000 | 0xae05faf5u / 0x14058c5du | valid |
| 7 | 2026-12-30T13:18:53Z | sweep-block | - | on | flash | -O2 | 256 | 0x9f1c9c7du / 0x0a136e18u | valid |
| 8 | 2026-12-30T13:19:06Z | sweep-block | - | off | flash | -O2 | 256 | 0x29e906c8u / 0x4049660au | valid |
| 9 | 2026-12-30T13:19:59Z | single | 2 | on | sram | -O2 | 200,000 | 0xbcee61b1u / 0x42e90a1au | valid |
| 10 | 2026-12-30T13:20:24Z | block | 0 | on | sram | -O2 | 300,000 | 0x267bf647u / 0x80cf4cd1u | valid |
| 11 | 2026-12-30T13:20:36Z | block | 1 | on | sram | -O2 | 300,000 | 0x00d88690u / 0xf901025cu | valid |
| 12 | 2026-12-30T13:20:48Z | sweep-block | - | on | sram | -O2 | 256 | 0x9ae6711eu / 0x97822431u | valid |
