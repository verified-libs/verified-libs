# Stress campaign overnight-20261213T145250Z

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::RingBuf (C++) | 8 | 4,200,061 | 28,574,750 | 0 | 0 | 0 | 8 / 6 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) [sweep] | 5 | 36,004,938 | 6,277,641 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T14:52:50Z | single | 0 | on | flash | -O2 | 300,000 | 0x6381dae9u / 0x5ad9853fu | valid |
| 1 | 2026-12-13T15:04:51Z | block | 0 | on | flash | -O2 | 300,000 | 0xf7e33f7fu / 0x25417170u | valid |
| 2 | 2026-12-13T15:07:16Z | single | 2 | on | flash | -O2 | 200,000 | 0xf408f07au / 0x60193e37u | valid |
| 3 | 2026-12-13T15:12:19Z | sweep | - | off | flash | -O2 | 256 | 0x6ebfe62au / 0x9cc77f3eu | valid |
| 4 | 2026-12-13T15:16:31Z | sweep | - | on | flash | -O2 | 256 | 0x7226abecu / 0x800f88e6u | valid |
| 5 | 2026-12-13T15:18:04Z | block | 1 | on | flash | -O2 | 300,000 | 0xe2e312bau / 0x64d640a1u | valid |
| 6 | 2026-12-13T15:19:49Z | single | 2 | off | flash | -O2 | 200,000 | 0x2413b97au / 0x68014d1bu | valid |
| 7 | 2026-12-13T15:28:56Z | sweep-block | - | on | flash | -O2 | 256 | 0x547e3dc9u / 0xd118a387u | valid |
| 8 | 2026-12-13T15:36:52Z | sweep-block | - | off | flash | -O2 | 256 | 0xbc8a7be9u / 0x30cf5b4fu | valid |
| 9 | 2026-12-13T16:13:11Z | single | 2 | on | sram | -O2 | 200,000 | 0x110e4ce5u / 0xf2f13713u | valid |
| 10 | 2026-12-13T16:19:32Z | block | 0 | on | sram | -O2 | 300,000 | 0x3e5c302au / 0x173236ccu | valid |
| 11 | 2026-12-13T16:23:58Z | block | 1 | on | sram | -O2 | 300,000 | 0x3f64305eu / 0x48fba27bu | valid |
| 12 | 2026-12-13T16:26:08Z | sweep-block | - | on | sram | -O2 | 256 | 0x2df572d1u / 0x3321b075u | valid |
