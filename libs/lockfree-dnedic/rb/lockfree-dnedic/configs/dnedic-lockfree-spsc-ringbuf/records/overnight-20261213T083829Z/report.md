# Stress campaign overnight-20261213T083829Z

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::RingBuf (C++) | 8 | 4,200,041 | 15,019,457 | 0 | 0 | 0 | 8 / 7 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) [sweep] | 5 | 31,891,105 | 5,548,944 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T08:38:29Z | single | 0 | on | flash | -O2 | 300,000 | 0x320150ecu / 0xbd9287acu | valid |
| 1 | 2026-12-13T08:41:44Z | block | 0 | on | flash | -O2 | 300,000 | 0x134f1154u / 0x1323a138u | valid |
| 2 | 2026-12-13T08:42:40Z | single | 2 | on | flash | -O2 | 200,000 | 0xc0224127u / 0x9bbcbca9u | valid |
| 3 | 2026-12-13T08:44:29Z | sweep | - | off | flash | -O2 | 256 | 0x44d0b4a7u / 0x13922028u | valid |
| 4 | 2026-12-13T08:45:47Z | sweep | - | on | flash | -O2 | 256 | 0x7a888564u / 0xa7bdb425u | valid |
| 5 | 2026-12-13T08:46:49Z | block | 1 | on | flash | -O2 | 300,000 | 0xdb1c32f4u / 0x8815053du | valid |
| 6 | 2026-12-13T08:47:41Z | single | 2 | off | flash | -O2 | 200,000 | 0x693199fdu / 0x96725914u | valid |
| 7 | 2026-12-13T08:50:14Z | sweep-block | - | on | flash | -O2 | 256 | 0x4aa6ae13u / 0x3024be37u | valid |
| 8 | 2026-12-13T08:54:05Z | sweep-block | - | off | flash | -O2 | 256 | 0xcdbe39c2u / 0x4f92dd49u | valid |
| 9 | 2026-12-13T09:03:06Z | single | 2 | on | sram | -O2 | 200,000 | 0x1feb0c7bu / 0x42c2f6d3u | valid |
| 10 | 2026-12-13T09:05:21Z | block | 0 | on | sram | -O2 | 300,000 | 0x9203e457u / 0x42197489u | valid |
| 11 | 2026-12-13T09:06:26Z | block | 1 | on | sram | -O2 | 300,000 | 0xa4c6440eu / 0xaa0af220u | valid |
| 12 | 2026-12-13T09:07:21Z | sweep-block | - | on | sram | -O2 | 256 | 0x82d75267u / 0x66e85585u | valid |
