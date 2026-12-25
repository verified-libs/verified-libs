# Stress campaign overnight-20261212T184134Z

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| deaod spsc_queue (C++) | 8 | 4,200,038 | 11,154,920 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| deaod spsc_queue (C++) [sweep] | 5 | 31,429,350 | 4,873,084 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T18:41:34Z | single | 0 | on | flash | -O2 | 300,000 | 0xa9ac586du / 0x1f5066e4u | valid |
| 1 | 2026-12-12T18:42:02Z | block | 0 | on | flash | -O2 | 300,000 | 0x9c5de9cdu / 0xa4914038u | valid |
| 2 | 2026-12-12T18:42:15Z | single | 2 | on | flash | -O2 | 200,000 | 0x47bc9f75u / 0xa2323ce9u | valid |
| 3 | 2026-12-12T18:42:31Z | sweep | - | off | flash | -O2 | 256 | 0x2ec1d0ddu / 0xbb9bff00u | valid |
| 4 | 2026-12-12T18:42:46Z | sweep | - | on | flash | -O2 | 256 | 0xd9fa02a3u / 0x5e0be93bu | valid |
| 5 | 2026-12-12T18:42:58Z | block | 1 | on | flash | -O2 | 300,000 | 0xbfa0678eu / 0x7d960644u | valid |
| 6 | 2026-12-12T18:43:10Z | single | 2 | off | flash | -O2 | 200,000 | 0xacab613du / 0xb1998ba8u | valid |
| 7 | 2026-12-12T18:43:38Z | sweep-block | - | on | flash | -O2 | 256 | 0x9f31c338u / 0x8a5e489bu | valid |
| 8 | 2026-12-12T18:43:51Z | sweep-block | - | off | flash | -O2 | 256 | 0x53e20bc4u / 0x048243f6u | valid |
| 9 | 2026-12-12T18:44:41Z | single | 2 | on | sram | -O2 | 200,000 | 0x2195ec5du / 0x01a3aeb4u | valid |
| 10 | 2026-12-12T18:45:07Z | block | 0 | on | sram | -O2 | 300,000 | 0x5f57f8c5u / 0xd970c864u | valid |
| 11 | 2026-12-12T18:45:19Z | block | 1 | on | sram | -O2 | 300,000 | 0xd4ace034u / 0xa3659ed5u | valid |
| 12 | 2026-12-12T18:45:32Z | sweep-block | - | on | sram | -O2 | 256 | 0x0b388694u / 0x18a01850u | valid |
