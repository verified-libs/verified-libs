# Stress campaign overnight-20261230T130737Z-lockfree-dnedic-sam-d20-xpro-dnedic-lockfree-spsc-bipartitebuf-130343-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::BipartiteBuf (C++) | 11 | 5,800,053 | 28,572,417 | 0 | 0 | 0 | 11 / 7 | 11 / 11 |
| DNedic lockfree spsc::BipartiteBuf (C++) [sweep] | 6 | 39,137,255 | 6,294,654 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T13:07:37Z | single | 0 | on | flash | -O2 | 300,000 | 0x1e23f2a8u / 0x40c3d9f4u | valid |
| 1 | 2026-12-30T13:11:52Z | block | 0 | on | flash | -O2 | 300,000 | 0x69a892bcu / 0x83f24795u | valid |
| 2 | 2026-12-30T13:12:44Z | single | 2 | on | flash | -O2 | 200,000 | 0x4a469283u / 0x00732801u | valid |
| 3 | 2026-12-30T13:14:04Z | sweep | - | off | flash | -O2 | 256 | 0xd735c929u / 0x1e770ce3u | valid |
| 4 | 2026-12-30T13:14:53Z | sweep | - | on | flash | -O2 | 256 | 0xdcf3fa13u / 0x1776f1a8u | valid |
| 5 | 2026-12-30T13:15:37Z | block | 1 | on | flash | -O2 | 300,000 | 0x1ac9f4b6u / 0x70c871f9u | valid |
| 6 | 2026-12-30T13:16:08Z | single | 2 | off | flash | -O2 | 200,000 | 0x68e66f42u / 0x1082e5b0u | valid |
| 7 | 2026-12-30T13:17:50Z | sweep-block | - | on | flash | -O2 | 256 | 0x9e78d38cu / 0x1fdb9019u | valid |
| 8 | 2026-12-30T13:20:17Z | single | 2 | on | flash | -O2 | 200,000 | 0xc27640b5u / 0xa84bfc44u | valid |
| 9 | 2026-12-30T13:21:37Z | block | 0 | on | flash | -O2 | 300,000 | 0x2a895924u / 0x5ce07981u | valid |
| 10 | 2026-12-30T13:22:30Z | sweep-block | - | off | flash | -O2 | 256 | 0x8bf135fau / 0xea18a681u | valid |
| 11 | 2026-12-30T13:25:49Z | block | 1 | on | flash | -O2 | 300,000 | 0xafc39616u / 0x8915f01cu | valid |
| 12 | 2026-12-30T13:26:20Z | dma | 0 | on | flash | -O2 | 300,000 | 0xdb7c3957u / 0x735da407u | valid |
| 13 | 2026-12-30T13:27:12Z | dma | 2 | on | flash | -O2 | 200,000 | 0x707965d4u / 0x3c8fd627u | valid |
| 14 | 2026-12-30T13:27:38Z | dma | 1 | on | flash | -O2 | 300,000 | 0x2a61d96cu / 0xf25b3148u | valid |
| 15 | 2026-12-30T13:28:11Z | sweep-dma | - | on | flash | -O2 | 256 | 0x327d22f1u / 0x204d6816u | valid |
| 16 | 2026-12-30T13:30:00Z | sweep-block | - | on | flash | -O2 | 256 | 0xde828428u / 0x9b94571cu | valid |
