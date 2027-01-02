# Stress campaign overnight-20261230T133521Z-lockfree-dnedic-sam-d20-xpro-dnedic-lockfree-spsc-ringbuf-133227-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::RingBuf (C++) | 8 | 4,200,044 | 26,571,411 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) [sweep] | 5 | 34,107,031 | 5,738,340 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T13:35:21Z | single | 0 | on | flash | -O2 | 300,000 | 0xde37a258u / 0xb63bba5du | valid |
| 1 | 2026-12-30T13:39:57Z | block | 0 | on | flash | -O2 | 300,000 | 0x417c1cb2u / 0x226ff7bfu | valid |
| 2 | 2026-12-30T13:40:43Z | single | 2 | on | flash | -O2 | 200,000 | 0x3d4d8f41u / 0xf5656fb7u | valid |
| 3 | 2026-12-30T13:42:04Z | sweep | - | off | flash | -O2 | 256 | 0xf78d8dc4u / 0x8c99ac8bu | valid |
| 4 | 2026-12-30T13:42:56Z | sweep | - | on | flash | -O2 | 256 | 0x7ddefb8cu / 0x2db2ef36u | valid |
| 5 | 2026-12-30T13:43:44Z | block | 1 | on | flash | -O2 | 300,000 | 0x69ee0d8cu / 0x3f5164b2u | valid |
| 6 | 2026-12-30T13:44:15Z | single | 2 | off | flash | -O2 | 200,000 | 0x8cd0c248u / 0x34e0dc0eu | valid |
| 7 | 2026-12-30T13:45:58Z | sweep-block | - | on | flash | -O2 | 256 | 0xe48f62e0u / 0x8cf46cc2u | valid |
| 8 | 2026-12-30T13:48:34Z | single | 2 | on | flash | -O2 | 200,000 | 0x4a3419d0u / 0x15af98d6u | valid |
| 9 | 2026-12-30T13:49:54Z | block | 0 | on | flash | -O2 | 300,000 | 0x451c49a9u / 0x0e042604u | valid |
| 10 | 2026-12-30T13:50:41Z | sweep-block | - | off | flash | -O2 | 256 | 0xb55090b9u / 0x5ab7869du | valid |
| 11 | 2026-12-30T13:54:13Z | block | 1 | on | flash | -O2 | 300,000 | 0x00cd71d9u / 0xfd645e23u | valid |
| 12 | 2026-12-30T13:54:43Z | sweep-block | - | on | flash | -O2 | 256 | 0x1c94589du / 0xaf0584dau | valid |
