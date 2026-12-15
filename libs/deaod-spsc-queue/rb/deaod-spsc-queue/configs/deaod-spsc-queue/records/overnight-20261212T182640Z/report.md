# Stress campaign overnight-20261212T182640Z

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| deaod spsc_queue (C++) | 8 | 4,200,028 | 18,284,136 | 0 | 0 | 0 | 8 / 7 | 8 / 8 |
| deaod spsc_queue (C++) [sweep] | 5 | 32,687,195 | 5,180,153 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T18:26:40Z | single | 0 | on | flash | -O2 | 300,000 | 0xcc9f686bu / 0xa8924a00u | valid |
| 1 | 2026-12-12T18:29:08Z | block | 0 | on | flash | -O2 | 300,000 | 0x9904fa56u / 0x9223bd29u | valid |
| 2 | 2026-12-12T18:29:45Z | single | 2 | on | flash | -O2 | 200,000 | 0xfef7630au / 0x545e26d9u | valid |
| 3 | 2026-12-12T18:30:46Z | sweep | - | off | flash | -O2 | 256 | 0x3f06712fu / 0xa249751bu | valid |
| 4 | 2026-12-12T18:31:23Z | sweep | - | on | flash | -O2 | 256 | 0x8ceb680cu / 0xcb855289u | valid |
| 5 | 2026-12-12T18:31:54Z | block | 1 | on | flash | -O2 | 300,000 | 0x22a55167u / 0xfc8faadeu | valid |
| 6 | 2026-12-12T18:32:20Z | single | 2 | off | flash | -O2 | 200,000 | 0xe2c8b8c6u / 0x0310cb6bu | valid |
| 7 | 2026-12-12T18:33:37Z | sweep-block | - | on | flash | -O2 | 256 | 0xeb3249d6u / 0x0ed50de9u | valid |
| 8 | 2026-12-12T18:35:28Z | sweep-block | - | off | flash | -O2 | 256 | 0x732bc41fu / 0x5c5bd968u | valid |
| 9 | 2026-12-12T18:38:14Z | single | 2 | on | sram | -O2 | 200,000 | 0x23dd5b38u / 0x57adaf99u | valid |
| 10 | 2026-12-12T18:39:21Z | block | 0 | on | sram | -O2 | 300,000 | 0x9382ddddu / 0xc6a5a5f8u | valid |
| 11 | 2026-12-12T18:39:49Z | block | 1 | on | sram | -O2 | 300,000 | 0x15a30770u / 0x01b04c91u | valid |
| 12 | 2026-12-12T18:40:13Z | sweep-block | - | on | sram | -O2 | 256 | 0x7be1429bu / 0xbcdcc4f5u | valid |
