# Stress campaign overnight-20261230T130545Z-lockfree-dnedic-nucleo-g0b1re-dnedic-lockfree-spsc-bipartitebuf-130149-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::BipartiteBuf (C++) | 11 | 5,800,081 | 23,023,676 | 0 | 0 | 0 | 11 / 8 | 11 / 11 |
| DNedic lockfree spsc::BipartiteBuf (C++) [sweep] | 6 | 39,879,616 | 6,468,260 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T13:05:45Z | single | 0 | on | flash | -O2 | 300,000 | 0x66b36f75u / 0x62484f36u | valid |
| 1 | 2026-12-30T13:08:25Z | block | 0 | on | flash | -O2 | 300,000 | 0x534fd2a8u / 0x3a8cabffu | valid |
| 2 | 2026-12-30T13:09:01Z | single | 2 | on | flash | -O2 | 200,000 | 0x7b1ad472u / 0x6f905628u | valid |
| 3 | 2026-12-30T13:10:02Z | sweep | - | off | flash | -O2 | 256 | 0xaefe99f9u / 0xfe5508a1u | valid |
| 4 | 2026-12-30T13:10:46Z | sweep | - | on | flash | -O2 | 256 | 0x21d70eadu / 0x07fc913bu | valid |
| 5 | 2026-12-30T13:11:23Z | block | 1 | on | flash | -O2 | 300,000 | 0x2e3e9a1eu / 0x0b5fa4c2u | valid |
| 6 | 2026-12-30T13:11:47Z | single | 2 | off | flash | -O2 | 200,000 | 0x132cc472u / 0xe9a8023fu | valid |
| 7 | 2026-12-30T13:13:06Z | sweep-block | - | on | flash | -O2 | 256 | 0xbaf04788u / 0xc07901c4u | valid |
| 8 | 2026-12-30T13:15:04Z | sweep-block | - | off | flash | -O2 | 256 | 0xec2a75b0u / 0x3c1710c3u | valid |
| 9 | 2026-12-30T13:18:00Z | dma | 0 | on | flash | -O2 | 300,000 | 0xe333e386u / 0x00be110fu | valid |
| 10 | 2026-12-30T13:18:36Z | dma | 2 | on | flash | -O2 | 200,000 | 0x37266abeu / 0x9d6e6578u | valid |
| 11 | 2026-12-30T13:18:57Z | sweep-dma | - | on | flash | -O2 | 256 | 0x89c141bfu / 0x3082cd0du | valid |
| 12 | 2026-12-30T13:20:27Z | single | 2 | on | sram | -O2 | 200,000 | 0x7bf3b437u / 0xe7913a29u | valid |
| 13 | 2026-12-30T13:21:35Z | block | 0 | on | sram | -O2 | 300,000 | 0x7f79f083u / 0x1c06ab8au | valid |
| 14 | 2026-12-30T13:22:02Z | block | 1 | on | sram | -O2 | 300,000 | 0x6f9275d6u / 0x452155d6u | valid |
| 15 | 2026-12-30T13:22:25Z | dma | 1 | on | sram | -O2 | 300,000 | 0x6ddf4a1cu / 0x3e159233u | valid |
| 16 | 2026-12-30T13:22:50Z | sweep-block | - | on | sram | -O2 | 256 | 0x145ce484u / 0x1023f64fu | valid |
