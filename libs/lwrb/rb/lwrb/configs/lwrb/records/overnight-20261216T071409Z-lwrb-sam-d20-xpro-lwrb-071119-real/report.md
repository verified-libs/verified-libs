# Stress campaign overnight-20261216T071409Z-lwrb-sam-d20-xpro-lwrb-071119-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| lwrb (C) | 11 | 5,800,065 | 32,173,410 | 0 | 0 | 0 | 11 / 7 | 11 / 11 |
| lwrb (C) [sweep] | 6 | 46,338,436 | 7,139,028 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T07:14:09Z | single | 0 | on | flash | -O2 | 300,000 | 0x1de2758au / 0xbb8a6c3fu | valid |
| 1 | 2026-12-16T07:17:54Z | block | 0 | on | flash | -O2 | 300,000 | 0x48714183u / 0x84e1f455u | valid |
| 2 | 2026-12-16T07:19:11Z | single | 2 | on | flash | -O2 | 200,000 | 0x4628a06bu / 0x8347bf6au | valid |
| 3 | 2026-12-16T07:20:25Z | sweep | - | off | flash | -O2 | 256 | 0xd91d94d5u / 0x5234f756u | valid |
| 4 | 2026-12-16T07:21:03Z | sweep | - | on | flash | -O2 | 256 | 0x8b6f21cbu / 0x1606033bu | valid |
| 5 | 2026-12-16T07:21:37Z | block | 1 | on | flash | -O2 | 300,000 | 0xf1ab3db8u / 0xd570938au | valid |
| 6 | 2026-12-16T07:22:05Z | single | 2 | off | flash | -O2 | 200,000 | 0xde89241au / 0xd79c3877u | valid |
| 7 | 2026-12-16T07:24:39Z | sweep-block | - | on | flash | -O2 | 256 | 0xd5d77d7eu / 0x76a8d197u | valid |
| 8 | 2026-12-16T07:28:09Z | single | 2 | on | flash | -O2 | 200,000 | 0xe12e4b73u / 0x18a8d0e5u | valid |
| 9 | 2026-12-16T07:29:23Z | block | 0 | on | flash | -O2 | 300,000 | 0xa3578439u / 0x0e5ff9e3u | valid |
| 10 | 2026-12-16T07:30:40Z | sweep-block | - | off | flash | -O2 | 256 | 0xb6a14672u / 0x4b7db18du | valid |
| 11 | 2026-12-16T07:34:53Z | block | 1 | on | flash | -O2 | 300,000 | 0xa58d8d43u / 0x436c4238u | valid |
| 12 | 2026-12-16T07:35:21Z | dma | 0 | on | flash | -O2 | 300,000 | 0x0da82664u / 0xe19de164u | valid |
| 13 | 2026-12-16T07:36:16Z | dma | 2 | on | flash | -O2 | 200,000 | 0x68010e81u / 0x71ed80abu | valid |
| 14 | 2026-12-16T07:36:38Z | dma | 1 | on | flash | -O2 | 300,000 | 0xa35d325fu / 0xe93b9175u | valid |
| 15 | 2026-12-16T07:37:08Z | sweep-dma | - | on | flash | -O2 | 256 | 0x31cb2792u / 0x7c8168e0u | valid |
| 16 | 2026-12-16T07:39:19Z | sweep-block | - | on | flash | -O2 | 256 | 0x70826a79u / 0x264c0c7au | valid |
