# Stress campaign overnight-20261213T113558Z

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| ETL queue_spsc_atomic (C++) | 8 | 4,200,029 | 9,261,806 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| diffstorm cb (C) | 8 | 4,200,034 | 12,063,896 | 0 | 0 | 0 | 8 / 6 | 8 / 8 |
| rigtorp SPSCQueue (C++) | 8 | 4,200,044 | 11,119,573 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| polycratia spscring (C++) | 8 | 4,200,056 | 9,140,408 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) | 8 | 4,200,025 | 11,613,681 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| moodycamel ReaderWriterQueue (C++) | 8 | 4,200,037 | 9,856,558 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| heapless spsc::Queue (Rust) | 8 | 4,200,023 | 9,650,946 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| ETL queue_spsc_atomic (C++) [sweep] | 5 | 34,839,909 | 4,972,734 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| diffstorm cb (C) [sweep] | 5 | 73,135,008 | 10,214,934 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| rigtorp SPSCQueue (C++) [sweep] | 5 | 43,558,870 | 6,266,470 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| polycratia spscring (C++) [sweep] | 5 | 19,935,868 | 3,218,672 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| DNedic lockfree spsc::RingBuf (C++) [sweep] | 5 | 31,508,988 | 5,491,576 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| moodycamel ReaderWriterQueue (C++) [sweep] | 5 | 55,639,884 | 7,865,001 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| heapless spsc::Queue (Rust) [sweep] | 5 | 37,836,670 | 5,579,886 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T11:35:58Z | single | 0 | on | flash | -O2 | 300,000 | 0x6073c9ecu / 0xfb7436d9u | valid |
| 1 | 2026-12-13T11:37:11Z | block | 0 | on | flash | -O2 | 300,000 | 0x5fee6929u / 0x5db9c754u | valid |
| 2 | 2026-12-13T11:37:40Z | single | 2 | on | flash | -O2 | 200,000 | 0xbfedef32u / 0xfe4d95b6u | valid |
| 3 | 2026-12-13T11:38:23Z | sweep | - | off | flash | -O2 | 256 | 0xfcdbe495u / 0x5b2ad0bau | valid |
| 4 | 2026-12-13T11:39:12Z | sweep | - | on | flash | -O2 | 256 | 0xb0897af5u / 0x6a929793u | valid |
| 5 | 2026-12-13T11:39:38Z | block | 1 | on | flash | -O2 | 300,000 | 0x42910f22u / 0x05a8fa64u | valid |
| 6 | 2026-12-13T11:40:07Z | single | 2 | off | flash | -O2 | 200,000 | 0x23d44ee6u / 0x0234d752u | valid |
| 7 | 2026-12-13T11:41:16Z | sweep-block | - | on | flash | -O2 | 256 | 0x677d2c31u / 0x33e9a105u | valid |
| 8 | 2026-12-13T11:42:02Z | sweep-block | - | off | flash | -O2 | 256 | 0xc734dc98u / 0x5c37a0e0u | valid |
| 9 | 2026-12-13T11:46:11Z | single | 2 | on | sram | -O2 | 200,000 | 0xf921fee8u / 0xda83e8d1u | valid |
| 10 | 2026-12-13T11:47:12Z | block | 0 | on | sram | -O2 | 300,000 | 0x997ed329u / 0x010ad89eu | valid |
| 11 | 2026-12-13T11:47:41Z | block | 1 | on | sram | -O2 | 300,000 | 0x739799d8u / 0x6f439c4du | valid |
| 12 | 2026-12-13T11:48:09Z | sweep-block | - | on | sram | -O2 | 256 | 0xe40eb008u / 0xaf444c04u | valid |
