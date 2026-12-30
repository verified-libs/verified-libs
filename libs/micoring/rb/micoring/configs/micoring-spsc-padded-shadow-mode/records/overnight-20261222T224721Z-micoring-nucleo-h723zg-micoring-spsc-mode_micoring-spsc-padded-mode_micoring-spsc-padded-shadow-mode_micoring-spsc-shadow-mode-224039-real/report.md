# Stress campaign overnight-20261222T224721Z-micoring-nucleo-h723zg-micoring-spsc-mode_micoring-spsc-padded-mode_micoring-spsc-padded-shadow-mode_micoring-spsc-shadow-mode-224039-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| micoring SPSC padded + shadow mode (C) | 11 | 5,800,057 | 13,967,277 | 0 | 0 | 0 | 11 / 10 | 11 / 11 |
| micoring SPSC padded + shadow mode (C) [sweep] | 6 | 37,651,264 | 6,494,923 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-22T22:47:21Z | single | 0 | on | flash | -O2 | 300,000 | 0xa238e593u / 0x4aa403ddu | valid |
| 1 | 2026-12-22T22:47:59Z | block | 0 | on | flash | -O2 | 300,000 | 0x50de5d47u / 0x095c7363u | valid |
| 2 | 2026-12-22T22:48:21Z | single | 2 | on | flash | -O2 | 200,000 | 0x38a557c3u / 0x6a8c4c0bu | valid |
| 3 | 2026-12-22T22:49:41Z | sweep | - | off | flash | -O2 | 256 | 0x64d508edu / 0x7bcd6d3au | valid |
| 4 | 2026-12-22T22:50:19Z | sweep | - | on | flash | -O2 | 256 | 0x78b7c4dcu / 0x968fc713u | valid |
| 5 | 2026-12-22T22:50:40Z | block | 1 | on | flash | -O2 | 300,000 | 0x8423a4bcu / 0x2f17c931u | valid |
| 6 | 2026-12-22T22:51:01Z | single | 2 | off | flash | -O2 | 200,000 | 0xd1ab4b19u / 0xd173b4b7u | valid |
| 7 | 2026-12-22T22:52:05Z | sweep-block | - | on | flash | -O2 | 256 | 0x6a7355eeu / 0x9e890b51u | valid |
| 8 | 2026-12-22T22:52:34Z | sweep-block | - | off | flash | -O2 | 256 | 0x9aaba738u / 0xc6bc0cf7u | valid |
| 9 | 2026-12-22T22:54:49Z | dma | 0 | on | flash | -O2 | 300,000 | 0x7bcf80d3u / 0xfec8810eu | valid |
| 10 | 2026-12-22T22:55:12Z | dma | 2 | on | flash | -O2 | 200,000 | 0x8bb235a1u / 0xde04d217u | valid |
| 11 | 2026-12-22T22:55:33Z | sweep-dma | - | on | flash | -O2 | 256 | 0xf20aa4bcu / 0x967e8fd6u | valid |
| 12 | 2026-12-22T22:56:23Z | single | 2 | on | sram | -O2 | 200,000 | 0x5e9bccdau / 0x5376db4du | valid |
| 13 | 2026-12-22T22:57:09Z | block | 0 | on | sram | -O2 | 300,000 | 0x0b021e1fu / 0x83721a12u | valid |
| 14 | 2026-12-22T22:57:31Z | block | 1 | on | sram | -O2 | 300,000 | 0xac0752c2u / 0x183295e5u | valid |
| 15 | 2026-12-22T22:57:52Z | dma | 1 | on | sram | -O2 | 300,000 | 0x0437182cu / 0x869b46bau | valid |
| 16 | 2026-12-22T22:58:14Z | sweep-block | - | on | sram | -O2 | 256 | 0x3694f713u / 0x8cad8bc2u | valid |
