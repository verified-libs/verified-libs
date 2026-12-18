# Stress campaign overnight-20261216T071829Z-lwrb-nrf5340dk-lwrb-071237-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| lwrb (C) | 11 | 5,800,046 | 31,805,779 | 0 | 0 | 0 | 11 / 9 | 11 / 11 |
| lwrb (C) [sweep] | 6 | 46,826,584 | 7,461,471 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T07:18:29Z | single | 0 | on | flash | -O2 | 300,000 | 0x643613abu / 0x41e355b5u | valid |
| 1 | 2026-12-16T07:21:30Z | block | 0 | on | flash | -O2 | 300,000 | 0x51d03be8u / 0x79344bf0u | valid |
| 2 | 2026-12-16T07:22:16Z | single | 2 | on | flash | -O2 | 200,000 | 0xd79a6702u / 0x5c5b0596u | valid |
| 3 | 2026-12-16T07:24:39Z | sweep | - | off | flash | -O2 | 256 | 0xb41dc450u / 0x3a921275u | valid |
| 4 | 2026-12-16T07:25:44Z | sweep | - | on | flash | -O2 | 256 | 0xda97dcceu / 0x6fcc895au | valid |
| 5 | 2026-12-16T07:26:12Z | block | 1 | on | flash | -O2 | 300,000 | 0xfe1859bbu / 0xf5705ae6u | valid |
| 6 | 2026-12-16T07:26:45Z | single | 2 | off | flash | -O2 | 200,000 | 0xcfc414e7u / 0xb62f1b01u | valid |
| 7 | 2026-12-16T07:29:20Z | sweep-block | - | on | flash | -O2 | 256 | 0x36bb0769u / 0x5f479982u | valid |
| 8 | 2026-12-16T07:30:48Z | sweep-block | - | off | flash | -O2 | 256 | 0xd1880bb0u / 0x4acd72ceu | valid |
| 9 | 2026-12-16T07:37:15Z | dma | 0 | on | flash | -O2 | 300,000 | 0x1def9b47u / 0xffd8bd90u | valid |
| 10 | 2026-12-16T07:37:58Z | dma | 2 | on | flash | -O2 | 200,000 | 0x2a650504u / 0x4d00e7a5u | valid |
| 11 | 2026-12-16T07:38:26Z | sweep-dma | - | on | flash | -O2 | 256 | 0x943e117du / 0x968701b4u | valid |
| 12 | 2026-12-16T07:39:40Z | single | 2 | on | sram | -O2 | 200,000 | 0xc6004528u / 0xca5111ebu | valid |
| 13 | 2026-12-16T07:42:20Z | block | 0 | on | sram | -O2 | 300,000 | 0x44d2df91u / 0x2fd61dceu | valid |
| 14 | 2026-12-16T07:43:39Z | block | 1 | on | sram | -O2 | 300,000 | 0x0cc8335bu / 0xf42801bcu | valid |
| 15 | 2026-12-16T07:44:17Z | dma | 1 | on | sram | -O2 | 300,000 | 0xb5715838u / 0x8c3aa7edu | valid |
| 16 | 2026-12-16T07:44:57Z | sweep-block | - | on | sram | -O2 | 256 | 0xb70fc028u / 0x01822bd7u | valid |
