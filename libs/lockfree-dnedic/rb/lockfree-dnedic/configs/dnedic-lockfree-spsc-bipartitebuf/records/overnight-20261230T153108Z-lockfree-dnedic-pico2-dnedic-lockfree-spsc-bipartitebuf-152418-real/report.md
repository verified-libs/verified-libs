# Stress campaign overnight-20261230T153108Z-lockfree-dnedic-pico2-dnedic-lockfree-spsc-bipartitebuf-152418-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::BipartiteBuf (C++) | 11 | 5,800,073 | 11,471,872 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| DNedic lockfree spsc::BipartiteBuf (C++) [sweep] | 6 | 20,966,200 | 3,151,965 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T15:31:09Z | single | 0 | on | flash | -O2 | 300,000 | 0x4ae3a997u / 0x9b19546cu | valid |
| 1 | 2026-12-30T15:31:52Z | block | 0 | on | flash | -O2 | 300,000 | 0xff41e94au / 0x7942fc35u | valid |
| 2 | 2026-12-30T15:32:11Z | single | 2 | on | flash | -O2 | 200,000 | 0x4a827cdfu / 0x9cfbd948u | valid |
| 3 | 2026-12-30T15:32:44Z | sweep | - | on | flash | -O2 | 256 | 0x8c2b8b97u / 0x7d0d711bu | valid |
| 4 | 2026-12-30T15:33:02Z | sweep | - | on | flash | -O2 | 256 | 0x579cfef4u / 0xcd6de951u | valid |
| 5 | 2026-12-30T15:33:20Z | block | 1 | on | flash | -O2 | 300,000 | 0x0fa6222eu / 0xaeff5a3cu | valid |
| 6 | 2026-12-30T15:33:39Z | single | 2 | on | flash | -O2 | 200,000 | 0xe7007749u / 0x451b3fccu | valid |
| 7 | 2026-12-30T15:34:11Z | sweep-block | - | on | flash | -O2 | 256 | 0xfb34f665u / 0x7a808471u | valid |
| 8 | 2026-12-30T15:34:40Z | sweep-block | - | on | flash | -O2 | 256 | 0x1f866676u / 0x2b325350u | valid |
| 9 | 2026-12-30T15:35:08Z | dma | 0 | on | flash | -O2 | 300,000 | 0xaac18ebeu / 0xba348ad1u | valid |
| 10 | 2026-12-30T15:35:28Z | dma | 2 | on | flash | -O2 | 200,000 | 0xe14dc371u / 0xfe917331u | valid |
| 11 | 2026-12-30T15:35:47Z | sweep-dma | - | on | flash | -O2 | 256 | 0x8a7a7ac3u / 0xc8e8cc92u | valid |
| 12 | 2026-12-30T15:36:12Z | single | 2 | on | sram | -O2 | 200,000 | 0x521b92eau / 0x4191c36fu | valid |
| 13 | 2026-12-30T15:38:15Z | block | 0 | on | sram | -O2 | 300,000 | 0x67c32a32u / 0xa2fde0e2u | valid |
| 14 | 2026-12-30T15:38:35Z | block | 1 | on | sram | -O2 | 300,000 | 0xd3b784f3u / 0x8d353d9du | valid |
| 15 | 2026-12-30T15:38:54Z | dma | 1 | on | sram | -O2 | 300,000 | 0x2e5784dau / 0x85a69132u | valid |
| 16 | 2026-12-30T15:39:13Z | sweep-block | - | on | sram | -O2 | 256 | 0x7aebecedu / 0x3ffd5e0fu | valid |
