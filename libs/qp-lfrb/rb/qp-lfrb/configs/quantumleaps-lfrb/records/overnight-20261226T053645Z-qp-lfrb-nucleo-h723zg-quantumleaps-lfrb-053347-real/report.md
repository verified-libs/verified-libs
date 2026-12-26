# Stress campaign overnight-20261226T053645Z-qp-lfrb-nucleo-h723zg-quantumleaps-lfrb-053347-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| QuantumLeaps LFRB (C) | 8 | 4,200,036 | 11,287,729 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| QuantumLeaps LFRB (C) [sweep] | 5 | 29,378,427 | 4,780,133 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-26T05:36:46Z | single | 0 | on | flash | -O2 | 300,000 | 0x5604d6a9u / 0xed32bb53u | valid |
| 1 | 2026-12-26T05:37:04Z | block | 0 | on | flash | -O2 | 300,000 | 0xb29be76eu / 0xeaae6c5du | valid |
| 2 | 2026-12-26T05:37:17Z | single | 2 | on | flash | -O2 | 200,000 | 0x7b2ae30eu / 0x6a7ba8bbu | valid |
| 3 | 2026-12-26T05:37:32Z | sweep | - | off | flash | -O2 | 256 | 0x01934783u / 0x1072bdbbu | valid |
| 4 | 2026-12-26T05:37:48Z | sweep | - | on | flash | -O2 | 256 | 0xb231d181u / 0x1a9f231fu | valid |
| 5 | 2026-12-26T05:38:00Z | block | 1 | on | flash | -O2 | 300,000 | 0xcc674106u / 0x293935feu | valid |
| 6 | 2026-12-26T05:38:12Z | single | 2 | off | flash | -O2 | 200,000 | 0x64027454u / 0xe718ed1du | valid |
| 7 | 2026-12-26T05:38:39Z | sweep-block | - | on | flash | -O2 | 256 | 0xf2aa62c8u / 0x025f7b98u | valid |
| 8 | 2026-12-26T05:38:53Z | sweep-block | - | off | flash | -O2 | 256 | 0x68c04cb6u / 0xa259487cu | valid |
| 9 | 2026-12-26T05:39:43Z | single | 2 | on | sram | -O2 | 200,000 | 0xed285094u / 0x5ad1eff9u | valid |
| 10 | 2026-12-26T05:40:09Z | block | 0 | on | sram | -O2 | 300,000 | 0xee4934b9u / 0x3f9b4ec9u | valid |
| 11 | 2026-12-26T05:40:22Z | block | 1 | on | sram | -O2 | 300,000 | 0x8132fd95u / 0xa76f3935u | valid |
| 12 | 2026-12-26T05:40:34Z | sweep-block | - | on | sram | -O2 | 256 | 0x5ca5884au / 0xfb609254u | valid |
