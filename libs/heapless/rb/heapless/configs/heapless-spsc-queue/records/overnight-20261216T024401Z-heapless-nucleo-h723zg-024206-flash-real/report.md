# Stress campaign overnight-20261216T024401Z-heapless-nucleo-h723zg-024206-flash-real

Runs started: 9; valid: 9; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| heapless spsc::Queue (Rust) | 5 | 2,600,034 | 7,688,507 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| heapless spsc::Queue (Rust) [sweep] | 4 | 29,518,941 | 4,568,810 | 0 | 0 | 0 | 4 / 4 | 4 / 4 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-16T02:44:01Z | single | 0 | on | flash | -O2 | 300,000 | 0xe357b956u / 0x0580f8d9u | valid |
| 1 | 2026-12-16T02:44:20Z | block | 0 | on | flash | -O2 | 300,000 | 0x6b473771u / 0xda4ab06fu | valid |
| 2 | 2026-12-16T02:44:33Z | single | 2 | on | flash | -O2 | 200,000 | 0x4d8453f0u / 0x43b0a788u | valid |
| 3 | 2026-12-16T02:44:49Z | sweep | - | off | flash | -O2 | 256 | 0xc433eba5u / 0x748db686u | valid |
| 4 | 2026-12-16T02:46:03Z | sweep | - | on | flash | -O2 | 256 | 0xea533b3cu / 0xd949adb5u | valid |
| 5 | 2026-12-16T02:46:15Z | block | 1 | on | flash | -O2 | 300,000 | 0xc187c902u / 0x295e854au | valid |
| 6 | 2026-12-16T02:47:32Z | single | 2 | off | flash | -O2 | 200,000 | 0x5109a0aeu / 0xd04cc87au | valid |
| 7 | 2026-12-16T02:47:54Z | sweep-block | - | on | flash | -O2 | 256 | 0xeb14e9f2u / 0xaa4d6d95u | valid |
| 8 | 2026-12-16T02:48:09Z | sweep-block | - | off | flash | -O2 | 256 | 0xc94764c1u / 0x4943c289u | valid |
