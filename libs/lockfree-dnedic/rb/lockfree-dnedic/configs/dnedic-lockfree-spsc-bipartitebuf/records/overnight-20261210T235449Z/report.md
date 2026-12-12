# Stress campaign overnight-20261210T235449Z

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::BipartiteBuf (C++) | 11 | 5,800,075 | 11,465,983 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| ETL bip_buffer_spsc_atomic (C++) | 11 | 5,800,058 | 11,059,052 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| DNedic lockfree spsc::BipartiteBuf (C++) [sweep] | 6 | 20,988,748 | 3,154,968 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| ETL bip_buffer_spsc_atomic (C++) [sweep] | 6 | 20,510,520 | 2,986,540 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-10T23:54:50Z | single | 0 | on | flash | -O2 | 300,000 | 0xca9ca4fau / 0xdfa406fdu | valid |
| 1 | 2026-12-10T23:55:54Z | block | 0 | on | flash | -O2 | 300,000 | 0x7bdc5a6au / 0x57a318dcu | valid |
| 2 | 2026-12-10T23:56:19Z | single | 2 | on | flash | -O2 | 200,000 | 0x579695fau / 0x1bd8e827u | valid |
| 3 | 2026-12-10T23:57:04Z | sweep | - | on | flash | -O2 | 256 | 0x71bc0408u / 0xe4c80f9eu | valid |
| 4 | 2026-12-10T23:57:27Z | sweep | - | on | flash | -O2 | 256 | 0x7019f1f6u / 0x9d447138u | valid |
| 5 | 2026-12-10T23:57:51Z | block | 1 | on | flash | -O2 | 300,000 | 0xf2e36e21u / 0xc22fd795u | valid |
| 6 | 2026-12-10T23:58:15Z | single | 2 | on | flash | -O2 | 200,000 | 0xf0b9fc96u / 0xd758e830u | valid |
| 7 | 2026-12-10T23:59:00Z | sweep-block | - | on | flash | -O2 | 256 | 0xe021616cu / 0x63180780u | valid |
| 8 | 2026-12-10T23:59:39Z | sweep-block | - | on | flash | -O2 | 256 | 0x136e6517u / 0xc7e05257u | valid |
| 9 | 2026-12-11T00:00:18Z | dma | 0 | on | flash | -O2 | 300,000 | 0xd8ad94f3u / 0xae7e597eu | valid |
| 10 | 2026-12-11T00:00:43Z | dma | 2 | on | flash | -O2 | 200,000 | 0x2e833d48u / 0xe05cb571u | valid |
| 11 | 2026-12-11T00:01:07Z | sweep-dma | - | on | flash | -O2 | 256 | 0x53562af1u / 0x4b196d13u | valid |
| 12 | 2026-12-11T00:01:42Z | single | 2 | on | sram | -O2 | 200,000 | 0xcc4a84fau / 0x77cec7f3u | valid |
| 13 | 2026-12-11T00:03:59Z | block | 0 | on | sram | -O2 | 300,000 | 0xa7f81db5u / 0x2009cc8au | valid |
| 14 | 2026-12-11T00:04:24Z | block | 1 | on | sram | -O2 | 300,000 | 0xb7dfdf3du / 0x381586f9u | valid |
| 15 | 2026-12-11T00:04:48Z | dma | 1 | on | sram | -O2 | 300,000 | 0xbd1834beu / 0x0511d85cu | valid |
| 16 | 2026-12-11T00:05:13Z | sweep-block | - | on | sram | -O2 | 256 | 0x51c2e568u / 0x31094d0fu | valid |
