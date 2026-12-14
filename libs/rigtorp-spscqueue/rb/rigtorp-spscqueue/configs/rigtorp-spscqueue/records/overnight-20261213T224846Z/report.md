# Stress campaign overnight-20261213T224846Z

Runs started: 26; valid: 26; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| ETL queue_spsc_atomic (C++) | 8 | 4,200,027 | 9,668,675 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| diffstorm cb (C) | 8 | 4,200,034 | 10,925,751 | 0 | 0 | 0 | 8 / 6 | 7 / 8 |
| rigtorp SPSCQueue (C++) | 8 | 4,200,038 | 10,011,428 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| polycratia spscring (C++) | 8 | 4,200,044 | 9,554,717 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) | 8 | 4,200,057 | 10,412,078 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| moodycamel ReaderWriterQueue (C++) | 8 | 4,200,048 | 10,548,439 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| heapless spsc::Queue (Rust) | 8 | 4,200,044 | 9,824,277 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| ETL queue_spsc_atomic (C++) [sweep] | 5 | 25,126,630 | 3,411,185 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| diffstorm cb (C) [sweep] | 5 | 46,689,310 | 6,190,010 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| rigtorp SPSCQueue (C++) [sweep] | 5 | 31,521,965 | 4,218,955 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| polycratia spscring (C++) [sweep] | 5 | 17,663,539 | 2,498,087 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| DNedic lockfree spsc::RingBuf (C++) [sweep] | 5 | 17,481,844 | 2,800,614 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| moodycamel ReaderWriterQueue (C++) [sweep] | 5 | 38,068,622 | 5,114,590 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| heapless spsc::Queue (Rust) [sweep] | 5 | 30,248,258 | 4,041,350 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| ETL queue_spsc_atomic (C++) [SMP] | 8 | 4,200,054 | 15,057,174 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| diffstorm cb (C) [SMP] | 8 | 4,200,027 | 13,959,623 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| rigtorp SPSCQueue (C++) [SMP] | 8 | 4,200,041 | 14,624,494 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| polycratia spscring (C++) [SMP] | 8 | 4,200,047 | 15,024,902 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) [SMP] | 8 | 4,200,037 | 14,011,308 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| moodycamel ReaderWriterQueue (C++) [SMP] | 8 | 4,200,045 | 14,061,440 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| heapless spsc::Queue (Rust) [SMP] | 8 | 4,200,033 | 14,865,902 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| ETL queue_spsc_atomic (C++) [sweep, SMP] | 5 | 50,017,260 | 8,875,727 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| diffstorm cb (C) [sweep, SMP] | 5 | 76,356,908 | 12,270,914 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| rigtorp SPSCQueue (C++) [sweep, SMP] | 5 | 59,643,376 | 10,181,655 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| polycratia spscring (C++) [sweep, SMP] | 5 | 42,579,070 | 8,047,948 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| DNedic lockfree spsc::RingBuf (C++) [sweep, SMP] | 5 | 40,517,327 | 8,178,690 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| moodycamel ReaderWriterQueue (C++) [sweep, SMP] | 5 | 65,541,383 | 10,899,630 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| heapless spsc::Queue (Rust) [sweep, SMP] | 5 | 58,324,689 | 10,004,949 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T22:48:46Z | single | 0 | on | flash | -O2 | 300,000 | 0x116798afu / 0xec698b42u | valid |
| 1 | 2026-12-13T22:51:17Z | block | 0 | on | flash | -O2 | 300,000 | 0x00ba1d8fu / 0x77523b37u | valid |
| 2 | 2026-12-13T22:52:10Z | single | 2 | on | flash | -O2 | 200,000 | 0x17adcdc6u / 0xb31d2af0u | valid |
| 3 | 2026-12-13T22:53:55Z | sweep | - | on | flash | -O2 | 256 | 0xa0e98032u / 0x1b086115u | valid |
| 4 | 2026-12-13T22:54:42Z | sweep | - | on | flash | -O2 | 256 | 0xae652ff7u / 0xc45790fdu | valid |
| 5 | 2026-12-13T22:55:29Z | block | 1 | on | flash | -O2 | 300,000 | 0x760558a9u / 0x28421ed5u | valid |
| 6 | 2026-12-13T22:56:21Z | single | 2 | on | flash | -O2 | 200,000 | 0xc834e3cdu / 0x4ff74560u | valid |
| 7 | 2026-12-13T22:58:07Z | sweep-block | - | on | flash | -O2 | 256 | 0x0f8f7c59u / 0x1cc75e98u | valid |
| 8 | 2026-12-13T23:00:26Z | sweep-block | - | on | flash | -O2 | 256 | 0x768d4945u / 0xd3859ff5u | valid |
| 9 | 2026-12-13T23:02:46Z | smp | 0 | on | flash | -O2 | 300,000 | 0x97be85e8u / 0xc9b8e48au | valid |
| 10 | 2026-12-13T23:04:46Z | smp-block | 0 | on | flash | -O2 | 300,000 | 0x20e56c47u / 0xf4f7dc85u | valid |
| 11 | 2026-12-13T23:05:33Z | smp | 2 | on | flash | -O2 | 200,000 | 0x26b8177du / 0x52438cceu | valid |
| 12 | 2026-12-13T23:07:05Z | sweep-smp | - | on | flash | -O2 | 256 | 0x37c69395u / 0x560a1262u | valid |
| 13 | 2026-12-13T23:08:34Z | sweep-smp | - | on | flash | -O2 | 256 | 0x5a6bb9cdu / 0x2a40255eu | valid |
| 14 | 2026-12-13T23:10:03Z | smp-block | 1 | on | flash | -O2 | 300,000 | 0x5c06a288u / 0x215ec186u | valid |
| 15 | 2026-12-13T23:10:51Z | smp | 2 | on | flash | -O2 | 200,000 | 0xc5f67192u / 0xba7fb82eu | valid |
| 16 | 2026-12-13T23:12:22Z | sweep-smp-block | - | on | flash | -O2 | 256 | 0x57ccfe7bu / 0x9d053b82u | valid |
| 17 | 2026-12-13T23:16:50Z | sweep-smp-block | - | on | flash | -O2 | 256 | 0xaf5725f8u / 0x85329a1eu | valid |
| 18 | 2026-12-13T23:21:18Z | single | 2 | on | sram | -O2 | 200,000 | 0xe47505e1u / 0x57c6f422u | valid |
| 19 | 2026-12-13T23:24:43Z | block | 0 | on | sram | -O2 | 300,000 | 0xbba5ff59u / 0x06b83f76u | valid |
| 20 | 2026-12-13T23:25:37Z | block | 1 | on | sram | -O2 | 300,000 | 0x96f3199au / 0xf78cac5eu | valid |
| 21 | 2026-12-13T23:26:29Z | sweep-block | - | on | sram | -O2 | 256 | 0xdce5e03eu / 0x3392ecd7u | valid |
| 22 | 2026-12-13T23:28:48Z | smp | 2 | on | sram | -O2 | 200,000 | 0x0e6dabf1u / 0x80a1a95eu | valid |
| 23 | 2026-12-13T23:30:18Z | smp-block | 0 | on | sram | -O2 | 300,000 | 0x40ba640bu / 0xc846966fu | valid |
| 24 | 2026-12-13T23:31:05Z | smp-block | 1 | on | sram | -O2 | 300,000 | 0x138e27b5u / 0x7f8e983au | valid |
| 25 | 2026-12-13T23:31:53Z | sweep-smp-block | - | on | sram | -O2 | 256 | 0xd05607b6u / 0x45d83f34u | valid |
