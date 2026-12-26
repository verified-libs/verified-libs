# Stress campaign overnight-20261226T063410Z-qp-lfrb-pico2-quantumleaps-lfrb-062824-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| QuantumLeaps LFRB (C) | 8 | 4,200,032 | 10,018,022 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| QuantumLeaps LFRB (C) [sweep] | 5 | 17,438,415 | 2,646,886 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-26T06:34:10Z | single | 0 | on | flash | -O2 | 300,000 | 0x23d5c7b3u / 0x232ab5d3u | valid |
| 1 | 2026-12-26T06:34:53Z | block | 0 | on | flash | -O2 | 300,000 | 0xe38a61ceu / 0x1e0a9b7eu | valid |
| 2 | 2026-12-26T06:35:12Z | single | 2 | on | flash | -O2 | 200,000 | 0x51504539u / 0xd2110550u | valid |
| 3 | 2026-12-26T06:35:44Z | sweep | - | on | flash | -O2 | 256 | 0xf2a0c556u / 0x66909ef5u | valid |
| 4 | 2026-12-26T06:36:02Z | sweep | - | on | flash | -O2 | 256 | 0x0dd67068u / 0x5ff6e870u | valid |
| 5 | 2026-12-26T06:36:19Z | block | 1 | on | flash | -O2 | 300,000 | 0x29279c73u / 0xacdfe577u | valid |
| 6 | 2026-12-26T06:36:38Z | single | 2 | on | flash | -O2 | 200,000 | 0xdbf182eeu / 0x756114b5u | valid |
| 7 | 2026-12-26T06:37:11Z | sweep-block | - | on | flash | -O2 | 256 | 0x31c3d0afu / 0x8f3df4c5u | valid |
| 8 | 2026-12-26T06:37:40Z | sweep-block | - | on | flash | -O2 | 256 | 0xfa33114cu / 0xa7c5510bu | valid |
| 9 | 2026-12-26T06:38:09Z | single | 2 | on | sram | -O2 | 200,000 | 0x893d5053u / 0xaef30be2u | valid |
| 10 | 2026-12-26T06:40:12Z | block | 0 | on | sram | -O2 | 300,000 | 0xbc082c66u / 0x7aafa018u | valid |
| 11 | 2026-12-26T06:40:31Z | block | 1 | on | sram | -O2 | 300,000 | 0x633a52fbu / 0x7932291cu | valid |
| 12 | 2026-12-26T06:40:50Z | sweep-block | - | on | sram | -O2 | 256 | 0xf17579f3u / 0x2e16c6d7u | valid |
