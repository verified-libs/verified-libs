# Stress campaign overnight-20261226T055710Z-qp-lfrb-sam-d20-xpro-quantumleaps-lfrb-055505-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| QuantumLeaps LFRB (C) | 8 | 4,200,046 | 22,757,436 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| QuantumLeaps LFRB (C) [sweep] | 5 | 32,943,020 | 5,178,822 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-26T05:57:11Z | single | 0 | on | flash | -O2 | 300,000 | 0x7ed726f8u / 0xaa482beeu | valid |
| 1 | 2026-12-26T06:00:56Z | block | 0 | on | flash | -O2 | 300,000 | 0x7801c805u / 0xbd9c3eccu | valid |
| 2 | 2026-12-26T06:01:45Z | single | 2 | on | flash | -O2 | 200,000 | 0x1d3733d9u / 0x018aebb8u | valid |
| 3 | 2026-12-26T06:03:00Z | sweep | - | off | flash | -O2 | 256 | 0xa0768535u / 0xf3244a1cu | valid |
| 4 | 2026-12-26T06:03:38Z | sweep | - | on | flash | -O2 | 256 | 0xb09705c5u / 0x01c4aca5u | valid |
| 5 | 2026-12-26T06:04:12Z | block | 1 | on | flash | -O2 | 300,000 | 0x2ec80627u / 0x6eba62b6u | valid |
| 6 | 2026-12-26T06:04:39Z | single | 2 | off | flash | -O2 | 200,000 | 0x40a45310u / 0xafdd20e8u | valid |
| 7 | 2026-12-26T06:06:16Z | sweep-block | - | on | flash | -O2 | 256 | 0xbc29062bu / 0x69883e71u | valid |
| 8 | 2026-12-26T06:08:41Z | single | 2 | on | flash | -O2 | 200,000 | 0xefcdf70eu / 0x6b0f74fbu | valid |
| 9 | 2026-12-26T06:09:56Z | block | 0 | on | flash | -O2 | 300,000 | 0xc9cd2b2eu / 0xff7d0637u | valid |
| 10 | 2026-12-26T06:10:44Z | sweep-block | - | off | flash | -O2 | 256 | 0x1f40f830u / 0xe3e2e037u | valid |
| 11 | 2026-12-26T06:14:03Z | block | 1 | on | flash | -O2 | 300,000 | 0xa294ee8cu / 0xb73e2377u | valid |
| 12 | 2026-12-26T06:14:31Z | sweep-block | - | on | flash | -O2 | 256 | 0x4e0309e5u / 0x7e86afc8u | valid |
