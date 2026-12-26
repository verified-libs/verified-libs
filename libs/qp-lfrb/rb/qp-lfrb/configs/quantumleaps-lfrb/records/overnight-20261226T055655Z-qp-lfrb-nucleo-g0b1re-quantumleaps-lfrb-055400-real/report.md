# Stress campaign overnight-20261226T055655Z-qp-lfrb-nucleo-g0b1re-quantumleaps-lfrb-055400-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| QuantumLeaps LFRB (C) | 8 | 4,200,047 | 18,635,981 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| QuantumLeaps LFRB (C) [sweep] | 5 | 32,988,501 | 5,193,608 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-26T05:56:56Z | single | 0 | on | flash | -O2 | 300,000 | 0x3ef32467u / 0x502f2405u | valid |
| 1 | 2026-12-26T05:59:19Z | block | 0 | on | flash | -O2 | 300,000 | 0x7f810635u / 0xb91e3c71u | valid |
| 2 | 2026-12-26T05:59:54Z | single | 2 | on | flash | -O2 | 200,000 | 0x3db52765u / 0x6a925b2fu | valid |
| 3 | 2026-12-26T06:00:55Z | sweep | - | off | flash | -O2 | 256 | 0x5424c498u / 0xb0c35a2bu | valid |
| 4 | 2026-12-26T06:01:33Z | sweep | - | on | flash | -O2 | 256 | 0xe925e664u / 0xc42659e0u | valid |
| 5 | 2026-12-26T06:02:04Z | block | 1 | on | flash | -O2 | 300,000 | 0x387538bcu / 0xe0306752u | valid |
| 6 | 2026-12-26T06:02:29Z | single | 2 | off | flash | -O2 | 200,000 | 0x78d1e1c5u / 0x38a46d93u | valid |
| 7 | 2026-12-26T06:03:49Z | sweep-block | - | on | flash | -O2 | 256 | 0x3779050fu / 0xb1b56683u | valid |
| 8 | 2026-12-26T06:05:49Z | sweep-block | - | off | flash | -O2 | 256 | 0xffe72465u / 0xd0beb739u | valid |
| 9 | 2026-12-26T06:08:46Z | single | 2 | on | sram | -O2 | 200,000 | 0xb98cdb73u / 0xb1d207d3u | valid |
| 10 | 2026-12-26T06:09:53Z | block | 0 | on | sram | -O2 | 300,000 | 0x48a250a2u / 0x014cc543u | valid |
| 11 | 2026-12-26T06:10:20Z | block | 1 | on | sram | -O2 | 300,000 | 0x62c41b98u / 0xe0b63ffbu | valid |
| 12 | 2026-12-26T06:10:44Z | sweep-block | - | on | sram | -O2 | 256 | 0xa1d0352eu / 0xc4c48fd2u | valid |
