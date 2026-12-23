# Stress campaign overnight-20261212T190844Z

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| deaod spsc_queue (C++) | 8 | 4,200,031 | 26,259,849 | 0 | 0 | 0 | 8 / 7 | 8 / 8 |
| deaod spsc_queue (C++) [sweep] | 5 | 39,789,812 | 6,238,146 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T19:08:44Z | single | 0 | on | flash | -O2 | 300,000 | 0xd89cb970u / 0xa634d70cu | valid |
| 1 | 2026-12-12T19:11:42Z | block | 0 | on | flash | -O2 | 300,000 | 0xd263c2f2u / 0x4d46f194u | valid |
| 2 | 2026-12-12T19:12:24Z | single | 2 | on | flash | -O2 | 200,000 | 0x8beafce1u / 0xcdc1a164u | valid |
| 3 | 2026-12-12T19:13:45Z | sweep | - | off | flash | -O2 | 256 | 0x1a266ecfu / 0xeb0459e5u | valid |
| 4 | 2026-12-12T19:14:47Z | sweep | - | on | flash | -O2 | 256 | 0xada1dd7eu / 0xe636c1d0u | valid |
| 5 | 2026-12-12T19:15:14Z | block | 1 | on | flash | -O2 | 300,000 | 0xf9aabcf1u / 0xd6a75334u | valid |
| 6 | 2026-12-12T19:15:46Z | single | 2 | off | flash | -O2 | 200,000 | 0xf30434ebu / 0xe4da5decu | valid |
| 7 | 2026-12-12T19:18:21Z | sweep-block | - | on | flash | -O2 | 256 | 0xdae06debu / 0xdc35c0f2u | valid |
| 8 | 2026-12-12T19:19:38Z | sweep-block | - | off | flash | -O2 | 256 | 0x8219fe1eu / 0x7ce64c32u | valid |
| 9 | 2026-12-12T19:25:25Z | single | 2 | on | sram | -O2 | 200,000 | 0x0dfbf673u / 0xfc6a1b9fu | valid |
| 10 | 2026-12-12T19:27:10Z | block | 0 | on | sram | -O2 | 300,000 | 0x0e27e7fbu / 0x00140f98u | valid |
| 11 | 2026-12-12T19:28:20Z | block | 1 | on | sram | -O2 | 300,000 | 0x256269ffu / 0xdabf8c69u | valid |
| 12 | 2026-12-12T19:28:57Z | sweep-block | - | on | sram | -O2 | 256 | 0x231c2d63u / 0x0237a40bu | valid |
