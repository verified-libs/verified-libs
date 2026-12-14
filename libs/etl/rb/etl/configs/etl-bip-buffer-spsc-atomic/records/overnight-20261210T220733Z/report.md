# Stress campaign overnight-20261210T220733Z

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::BipartiteBuf (C++) | 11 | 5,800,060 | 29,411,637 | 0 | 0 | 0 | 11 / 7 | 11 / 11 |
| ETL bip_buffer_spsc_atomic (C++) | 11 | 5,800,074 | 24,145,587 | 0 | 0 | 0 | 11 / 7 | 11 / 11 |
| DNedic lockfree spsc::BipartiteBuf (C++) [sweep] | 6 | 39,115,807 | 6,295,287 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| ETL bip_buffer_spsc_atomic (C++) [sweep] | 6 | 36,945,560 | 5,743,946 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-10T22:07:33Z | single | 0 | on | flash | -O2 | 300,000 | 0x5dc4613au / 0x79fc6a90u | valid |
| 1 | 2026-12-10T22:13:46Z | block | 0 | on | flash | -O2 | 300,000 | 0xc7e2bc6fu / 0xd19a9842u | valid |
| 2 | 2026-12-10T22:14:58Z | single | 2 | on | flash | -O2 | 200,000 | 0x079572fau / 0x9899b787u | valid |
| 3 | 2026-12-10T22:16:51Z | sweep | - | off | flash | -O2 | 256 | 0x7e0edcc1u / 0xdd0c8fb7u | valid |
| 4 | 2026-12-10T22:17:57Z | sweep | - | on | flash | -O2 | 256 | 0x74bd64efu / 0x5d7f30e1u | valid |
| 5 | 2026-12-10T22:18:55Z | block | 1 | on | flash | -O2 | 300,000 | 0xdd904179u / 0x2c49c91du | valid |
| 6 | 2026-12-10T22:19:35Z | single | 2 | off | flash | -O2 | 200,000 | 0x75c446dau / 0xa5cdc736u | valid |
| 7 | 2026-12-10T22:22:02Z | sweep-block | - | on | flash | -O2 | 256 | 0x8356c03fu / 0x67b2bf62u | valid |
| 8 | 2026-12-10T22:25:39Z | single | 2 | on | flash | -O2 | 200,000 | 0x215f1070u / 0xc7b8253fu | valid |
| 9 | 2026-12-10T22:27:32Z | block | 0 | on | flash | -O2 | 300,000 | 0x7f449513u / 0x050d0865u | valid |
| 10 | 2026-12-10T22:28:45Z | sweep-block | - | off | flash | -O2 | 256 | 0x757b49a6u / 0x0f045178u | valid |
| 11 | 2026-12-10T22:33:39Z | block | 1 | on | flash | -O2 | 300,000 | 0x8e099cb9u / 0x9d9a0c93u | valid |
| 12 | 2026-12-10T22:34:19Z | dma | 0 | on | flash | -O2 | 300,000 | 0x3c9dbbfeu / 0xdd24aaa8u | valid |
| 13 | 2026-12-10T22:35:33Z | dma | 2 | on | flash | -O2 | 200,000 | 0x05bc695au / 0x8db91460u | valid |
| 14 | 2026-12-10T22:36:04Z | dma | 1 | on | flash | -O2 | 300,000 | 0xb1084203u / 0xdde613bdu | valid |
| 15 | 2026-12-10T22:36:46Z | sweep-dma | - | on | flash | -O2 | 256 | 0x41cd261du / 0x54e05dceu | valid |
| 16 | 2026-12-10T22:39:35Z | sweep-block | - | on | flash | -O2 | 256 | 0xd7019f74u / 0x041e1a05u | valid |
