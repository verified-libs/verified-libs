# Stress campaign overnight-20261222T225453Z-micoring-pico2-micoring-spsc-mode_micoring-spsc-padded-mode_micoring-spsc-padded-shadow-mode_micoring-spsc-shadow-mode-224512-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| micoring SPSC padded + shadow mode (C) | 11 | 5,800,061 | 12,987,006 | 0 | 0 | 0 | 11 / 10 | 10 / 11 |
| micoring SPSC padded + shadow mode (C) [sweep] | 6 | 26,732,649 | 4,308,062 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-22T22:54:53Z | single | 0 | on | flash | -O2 | 300,000 | 0x3814b1eau / 0x26c32ab3u | valid |
| 1 | 2026-12-22T22:56:34Z | block | 0 | on | flash | -O2 | 300,000 | 0x9dc57546u / 0xfe329cacu | valid |
| 2 | 2026-12-22T22:57:13Z | single | 2 | on | flash | -O2 | 200,000 | 0x022e06f8u / 0x73143129u | valid |
| 3 | 2026-12-22T22:58:24Z | sweep | - | on | flash | -O2 | 256 | 0x1e75fcedu / 0x4e3a6022u | valid |
| 4 | 2026-12-22T22:59:01Z | sweep | - | on | flash | -O2 | 256 | 0x5d795598u / 0xed13eceeu | valid |
| 5 | 2026-12-22T22:59:38Z | block | 1 | on | flash | -O2 | 300,000 | 0xe628a179u / 0xb6dbcdc5u | valid |
| 6 | 2026-12-22T23:00:21Z | single | 2 | on | flash | -O2 | 200,000 | 0x1a582b38u / 0x8bdeb1fbu | valid |
| 7 | 2026-12-22T23:01:32Z | sweep-block | - | on | flash | -O2 | 256 | 0x8554b7f9u / 0x79bbd79du | valid |
| 8 | 2026-12-22T23:02:49Z | sweep-block | - | on | flash | -O2 | 256 | 0x1a166507u / 0x67b3dd7fu | valid |
| 9 | 2026-12-22T23:04:05Z | dma | 0 | on | flash | -O2 | 300,000 | 0x013348b1u / 0x3d71bc7au | valid |
| 10 | 2026-12-22T23:04:50Z | dma | 2 | on | flash | -O2 | 200,000 | 0x2e4255b5u / 0xd1d29b0fu | valid |
| 11 | 2026-12-22T23:05:26Z | sweep-dma | - | on | flash | -O2 | 256 | 0x38efc47du / 0xa0040d06u | valid |
| 12 | 2026-12-22T23:07:53Z | single | 2 | on | sram | -O2 | 200,000 | 0x4177a30bu / 0x935149e2u | valid |
| 13 | 2026-12-22T23:10:38Z | block | 0 | on | sram | -O2 | 300,000 | 0x711dfe2eu / 0x38de4f24u | valid |
| 14 | 2026-12-22T23:11:17Z | block | 1 | on | sram | -O2 | 300,000 | 0x398ec354u / 0x71ca3a6du | valid |
| 15 | 2026-12-22T23:11:55Z | dma | 1 | on | sram | -O2 | 300,000 | 0x5368822cu / 0xe4a722a8u | valid |
| 16 | 2026-12-22T23:12:35Z | sweep-block | - | on | sram | -O2 | 256 | 0x72173b27u / 0x7bd81200u | valid |
