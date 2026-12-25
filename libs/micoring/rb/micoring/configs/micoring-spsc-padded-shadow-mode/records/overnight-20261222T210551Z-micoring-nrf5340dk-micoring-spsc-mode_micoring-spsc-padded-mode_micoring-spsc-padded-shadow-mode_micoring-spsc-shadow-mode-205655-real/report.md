# Stress campaign overnight-20261222T210551Z-micoring-nrf5340dk-micoring-spsc-mode_micoring-spsc-padded-mode_micoring-spsc-padded-shadow-mode_micoring-spsc-shadow-mode-205655-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| micoring SPSC padded + shadow mode (C) | 11 | 5,800,062 | 37,215,705 | 0 | 0 | 0 | 11 / 6 | 11 / 11 |
| micoring SPSC padded + shadow mode (C) [sweep] | 6 | 48,255,707 | 8,415,115 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-22T21:05:51Z | single | 0 | on | flash | -O2 | 300,000 | 0x788e921eu / 0x0c81b061u | valid |
| 1 | 2026-12-22T21:13:54Z | block | 0 | on | flash | -O2 | 300,000 | 0x685381e5u / 0xd50fe790u | valid |
| 2 | 2026-12-22T21:15:55Z | single | 2 | on | flash | -O2 | 200,000 | 0xdf89d0e2u / 0x7c57c4c1u | valid |
| 3 | 2026-12-22T21:19:12Z | sweep | - | off | flash | -O2 | 256 | 0xfba3bfdfu / 0xeae58905u | valid |
| 4 | 2026-12-22T21:22:31Z | sweep | - | on | flash | -O2 | 256 | 0x69d0090du / 0x325dba16u | valid |
| 5 | 2026-12-22T21:23:50Z | block | 1 | on | flash | -O2 | 300,000 | 0x9560e032u / 0xba7834f8u | valid |
| 6 | 2026-12-22T21:25:04Z | single | 2 | off | flash | -O2 | 200,000 | 0xe96d8c41u / 0x5efaa0cau | valid |
| 7 | 2026-12-22T21:30:30Z | sweep-block | - | on | flash | -O2 | 256 | 0x6e707dfeu / 0xc0288d33u | valid |
| 8 | 2026-12-22T21:34:37Z | sweep-block | - | off | flash | -O2 | 256 | 0x17439473u / 0x28e933f4u | valid |
| 9 | 2026-12-22T21:51:06Z | dma | 0 | on | flash | -O2 | 300,000 | 0x5f904778u / 0x10da3134u | valid |
| 10 | 2026-12-22T21:53:45Z | dma | 2 | on | flash | -O2 | 200,000 | 0xd3a90ce2u / 0x46e2f6f9u | valid |
| 11 | 2026-12-22T21:54:47Z | sweep-dma | - | on | flash | -O2 | 256 | 0x51bd1a5eu / 0x7804ba2au | valid |
| 12 | 2026-12-22T22:03:47Z | single | 2 | on | sram | -O2 | 200,000 | 0x549cf96bu / 0x0bb64dd1u | valid |
| 13 | 2026-12-22T22:07:55Z | block | 0 | on | sram | -O2 | 300,000 | 0xe802ec3bu / 0x774db846u | valid |
| 14 | 2026-12-22T22:11:44Z | block | 1 | on | sram | -O2 | 300,000 | 0xacbfec9au / 0xdcfae12fu | valid |
| 15 | 2026-12-22T22:13:16Z | dma | 1 | on | sram | -O2 | 300,000 | 0xccb1b73bu / 0xa7741692u | valid |
| 16 | 2026-12-22T22:15:20Z | sweep-block | - | on | sram | -O2 | 256 | 0x14b159b8u / 0x53420221u | valid |
