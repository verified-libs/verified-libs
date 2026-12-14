# Stress campaign overnight-20261213T093105Z

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| ETL queue_spsc_atomic (C++) | 8 | 4,200,045 | 17,306,490 | 0 | 0 | 0 | 8 / 6 | 8 / 8 |
| diffstorm cb (C) | 8 | 4,200,039 | 26,951,620 | 0 | 0 | 0 | 8 / 4 | 8 / 8 |
| rigtorp SPSCQueue (C++) | 8 | 4,200,038 | 18,044,541 | 0 | 0 | 0 | 8 / 6 | 8 / 8 |
| polycratia spscring (C++) | 8 | 4,200,043 | 16,489,571 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) | 8 | 4,200,060 | 20,428,709 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| moodycamel ReaderWriterQueue (C++) | 8 | 4,200,043 | 21,201,991 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| heapless spsc::Queue (Rust) | 8 | 4,200,037 | 18,970,503 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| ETL queue_spsc_atomic (C++) [sweep] | 5 | 44,411,190 | 6,355,152 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| diffstorm cb (C) [sweep] | 5 | 90,823,006 | 12,352,619 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| rigtorp SPSCQueue (C++) [sweep] | 5 | 60,801,216 | 8,468,903 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| polycratia spscring (C++) [sweep] | 5 | 29,205,239 | 4,491,058 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| DNedic lockfree spsc::RingBuf (C++) [sweep] | 5 | 34,361,061 | 5,775,007 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| moodycamel ReaderWriterQueue (C++) [sweep] | 5 | 67,188,629 | 9,351,229 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| heapless spsc::Queue (Rust) [sweep] | 5 | 62,449,992 | 8,618,546 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T09:31:05Z | single | 0 | on | flash | -O2 | 300,000 | 0x062b5e8cu / 0x4a64c864u | valid |
| 1 | 2026-12-13T09:41:48Z | block | 0 | on | flash | -O2 | 300,000 | 0x6bb7a8b7u / 0x1df33412u | valid |
| 2 | 2026-12-13T09:44:16Z | single | 2 | on | flash | -O2 | 200,000 | 0xc5f5c00fu / 0x8be6c477u | valid |
| 3 | 2026-12-13T09:47:59Z | sweep | - | off | flash | -O2 | 256 | 0xd633a1ecu / 0xac13f363u | valid |
| 4 | 2026-12-13T09:50:26Z | sweep | - | on | flash | -O2 | 256 | 0x42b05f9du / 0x27374b7bu | valid |
| 5 | 2026-12-13T09:52:22Z | block | 1 | on | flash | -O2 | 300,000 | 0x961b7d4au / 0x8584531au | valid |
| 6 | 2026-12-13T09:53:44Z | single | 2 | off | flash | -O2 | 200,000 | 0x45e2f869u / 0xae318780u | valid |
| 7 | 2026-12-13T09:58:51Z | sweep-block | - | on | flash | -O2 | 256 | 0x7d4f44a6u / 0x3278fed5u | valid |
| 8 | 2026-12-13T10:14:16Z | sweep-block | - | off | flash | -O2 | 256 | 0x9ba8a7d8u / 0xee7e7d6cu | valid |
| 9 | 2026-12-13T10:36:11Z | single | 2 | on | sram | -O2 | 200,000 | 0xb06caae9u / 0x7300b068u | valid |
| 10 | 2026-12-13T10:40:05Z | block | 0 | on | sram | -O2 | 300,000 | 0x16551745u / 0x8c74562bu | valid |
| 11 | 2026-12-13T10:41:42Z | block | 1 | on | sram | -O2 | 300,000 | 0xbd7e40dbu / 0xae8e6bb9u | valid |
| 12 | 2026-12-13T10:42:57Z | sweep-block | - | on | sram | -O2 | 256 | 0x6a6466bcu / 0xc36bcefau | valid |
