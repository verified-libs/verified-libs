# Stress campaign overnight-20261212T222511Z

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| deaod spsc_queue (C++) | 8 | 4,200,022 | 24,823,139 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| deaod spsc_queue (C++) [sweep] | 5 | 32,179,500 | 5,088,298 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-12T22:25:11Z | single | 0 | on | flash | -O2 | 300,000 | 0xfd50dce0u / 0x15dd8569u | valid |
| 1 | 2026-12-12T22:28:58Z | block | 0 | on | flash | -O2 | 300,000 | 0x603c9131u / 0x8250cf54u | valid |
| 2 | 2026-12-12T22:29:57Z | single | 2 | on | flash | -O2 | 200,000 | 0x8f4f2960u / 0x7c53533bu | valid |
| 3 | 2026-12-12T22:31:12Z | sweep | - | off | flash | -O2 | 256 | 0x76daabf3u / 0x43f0e134u | valid |
| 4 | 2026-12-12T22:31:49Z | sweep | - | on | flash | -O2 | 256 | 0x15d04960u / 0x20900b45u | valid |
| 5 | 2026-12-12T22:32:22Z | block | 1 | on | flash | -O2 | 300,000 | 0xd049d73fu / 0xd3e2774au | valid |
| 6 | 2026-12-12T22:32:50Z | single | 2 | off | flash | -O2 | 200,000 | 0xcec5d0b5u / 0x95ca1bf6u | valid |
| 7 | 2026-12-12T22:34:27Z | sweep-block | - | on | flash | -O2 | 256 | 0x5fe303a8u / 0xf07427e2u | valid |
| 8 | 2026-12-12T22:36:41Z | single | 2 | on | flash | -O2 | 200,000 | 0xf3f6ee05u / 0xce09e558u | valid |
| 9 | 2026-12-12T22:37:56Z | block | 0 | on | flash | -O2 | 300,000 | 0x67851617u / 0x6cf39f5du | valid |
| 10 | 2026-12-12T22:38:55Z | sweep-block | - | off | flash | -O2 | 256 | 0xb4ae6adbu / 0xf77be575u | valid |
| 11 | 2026-12-12T22:41:57Z | block | 1 | on | flash | -O2 | 300,000 | 0xd58664c0u / 0x81e9d31eu | valid |
| 12 | 2026-12-12T22:42:24Z | sweep-block | - | on | flash | -O2 | 256 | 0xb83c4159u / 0xcec44d1cu | valid |
