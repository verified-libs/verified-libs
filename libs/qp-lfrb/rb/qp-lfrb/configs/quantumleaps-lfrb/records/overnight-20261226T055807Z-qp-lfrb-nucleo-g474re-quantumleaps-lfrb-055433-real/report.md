# Stress campaign overnight-20261226T055807Z-qp-lfrb-nucleo-g474re-quantumleaps-lfrb-055433-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| QuantumLeaps LFRB (C) | 8 | 4,200,036 | 14,224,911 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| QuantumLeaps LFRB (C) [sweep] | 5 | 31,198,091 | 5,066,133 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-26T05:58:07Z | single | 0 | on | flash | -O2 | 300,000 | 0x1552f0b2u / 0x16c5f847u | valid |
| 1 | 2026-12-26T05:58:55Z | block | 0 | on | flash | -O2 | 300,000 | 0x2cb932b5u / 0xc7069292u | valid |
| 2 | 2026-12-26T05:59:15Z | single | 2 | on | flash | -O2 | 200,000 | 0x9cb150d6u / 0xe3c9d267u | valid |
| 3 | 2026-12-26T05:59:48Z | sweep | - | off | flash | -O2 | 256 | 0x661480fau / 0x95c11947u | valid |
| 4 | 2026-12-26T06:00:13Z | sweep | - | on | flash | -O2 | 256 | 0x7ffb5831u / 0x36db11f9u | valid |
| 5 | 2026-12-26T06:00:34Z | block | 1 | on | flash | -O2 | 300,000 | 0xc9fa535au / 0xff1589d0u | valid |
| 6 | 2026-12-26T06:00:53Z | single | 2 | off | flash | -O2 | 200,000 | 0xf0adedf2u / 0x027e102au | valid |
| 7 | 2026-12-26T06:01:38Z | sweep-block | - | on | flash | -O2 | 256 | 0x25353d2bu / 0x23d19e67u | valid |
| 8 | 2026-12-26T06:02:21Z | sweep-block | - | off | flash | -O2 | 256 | 0xb7518e48u / 0x1e5bd4b1u | valid |
| 9 | 2026-12-26T06:03:49Z | single | 2 | on | sram | -O2 | 200,000 | 0xbbba9eeeu / 0xe28e0732u | valid |
| 10 | 2026-12-26T06:04:33Z | block | 0 | on | sram | -O2 | 300,000 | 0x17ec4838u / 0x85f7071fu | valid |
| 11 | 2026-12-26T06:04:54Z | block | 1 | on | sram | -O2 | 300,000 | 0xd4416d42u / 0x2341d372u | valid |
| 12 | 2026-12-26T06:05:14Z | sweep-block | - | on | sram | -O2 | 256 | 0xfb10a19eu / 0xc4cdc39fu | valid |
