# Stress campaign overnight-20261226T060035Z-qp-lfrb-nrf5340dk-quantumleaps-lfrb-055649-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| QuantumLeaps LFRB (C) | 8 | 4,200,048 | 25,445,314 | 0 | 0 | 0 | 8 / 7 | 8 / 8 |
| QuantumLeaps LFRB (C) [sweep] | 5 | 35,428,968 | 5,780,418 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-26T06:00:35Z | single | 0 | on | flash | -O2 | 300,000 | 0xa926b1dau / 0xb16ae7d1u | valid |
| 1 | 2026-12-26T06:03:25Z | block | 0 | on | flash | -O2 | 300,000 | 0xc3ee0ef2u / 0xf8567491u | valid |
| 2 | 2026-12-26T06:04:06Z | single | 2 | on | flash | -O2 | 200,000 | 0x46d363d4u / 0x2b15b7f0u | valid |
| 3 | 2026-12-26T06:05:27Z | sweep | - | off | flash | -O2 | 256 | 0x80134aa9u / 0x27968fd4u | valid |
| 4 | 2026-12-26T06:06:32Z | sweep | - | on | flash | -O2 | 256 | 0x0db5a3a6u / 0x6360bb86u | valid |
| 5 | 2026-12-26T06:07:00Z | block | 1 | on | flash | -O2 | 300,000 | 0xc4ca4b52u / 0x042ac0ecu | valid |
| 6 | 2026-12-26T06:07:32Z | single | 2 | off | flash | -O2 | 200,000 | 0x4b6ee702u / 0xe3e379b7u | valid |
| 7 | 2026-12-26T06:10:07Z | sweep-block | - | on | flash | -O2 | 256 | 0xd6eb2925u / 0x73ea3465u | valid |
| 8 | 2026-12-26T06:11:21Z | sweep-block | - | off | flash | -O2 | 256 | 0x7f58f7bdu / 0x55093cedu | valid |
| 9 | 2026-12-26T06:16:54Z | single | 2 | on | sram | -O2 | 200,000 | 0x059f5558u / 0x90fa0016u | valid |
| 10 | 2026-12-26T06:18:38Z | block | 0 | on | sram | -O2 | 300,000 | 0x1a2c0c2cu / 0x58aecf0fu | valid |
| 11 | 2026-12-26T06:19:41Z | block | 1 | on | sram | -O2 | 300,000 | 0x29391995u / 0x6a434cffu | valid |
| 12 | 2026-12-26T06:20:18Z | sweep-block | - | on | sram | -O2 | 256 | 0x12d8be5au / 0x95a78c7du | valid |
