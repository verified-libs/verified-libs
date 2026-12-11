# Stress campaign overnight-20261210T231737Z

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::BipartiteBuf (C++) | 11 | 5,800,063 | 28,721,910 | 0 | 0 | 0 | 11 / 10 | 11 / 11 |
| ETL bip_buffer_spsc_atomic (C++) | 11 | 5,800,060 | 25,839,845 | 0 | 0 | 0 | 11 / 10 | 11 / 11 |
| DNedic lockfree spsc::BipartiteBuf (C++) [sweep] | 6 | 40,333,110 | 6,694,762 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |
| ETL bip_buffer_spsc_atomic (C++) [sweep] | 6 | 37,506,814 | 6,100,068 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-10T23:17:37Z | single | 0 | on | flash | -O2 | 300,000 | 0x4370bd02u / 0xe270be96u | valid |
| 1 | 2026-12-10T23:21:52Z | block | 0 | on | flash | -O2 | 300,000 | 0xc313c757u / 0x40be090eu | valid |
| 2 | 2026-12-10T23:22:46Z | single | 2 | on | flash | -O2 | 200,000 | 0x0c74e99cu / 0x833ffc08u | valid |
| 3 | 2026-12-10T23:24:45Z | sweep | - | off | flash | -O2 | 256 | 0x319af215u / 0x57869e26u | valid |
| 4 | 2026-12-10T23:26:34Z | sweep | - | on | flash | -O2 | 256 | 0x05d4a1deu / 0xc99088aau | valid |
| 5 | 2026-12-10T23:27:14Z | block | 1 | on | flash | -O2 | 300,000 | 0xf0047cc2u / 0x86421c4eu | valid |
| 6 | 2026-12-10T23:27:58Z | single | 2 | off | flash | -O2 | 200,000 | 0xece65c7fu / 0xae30e0efu | valid |
| 7 | 2026-12-10T23:31:33Z | sweep-block | - | on | flash | -O2 | 256 | 0x799c0281u / 0xb6ef9bc6u | valid |
| 8 | 2026-12-10T23:33:12Z | sweep-block | - | off | flash | -O2 | 256 | 0x7ba3c05au / 0x4c913c24u | valid |
| 9 | 2026-12-10T23:41:24Z | dma | 0 | on | flash | -O2 | 300,000 | 0x8ca7527du / 0xcec00d65u | valid |
| 10 | 2026-12-10T23:42:21Z | dma | 2 | on | flash | -O2 | 200,000 | 0x7bb9c7cdu / 0xb6e2a810u | valid |
| 11 | 2026-12-10T23:42:59Z | sweep-dma | - | on | flash | -O2 | 256 | 0xb5c4aa2cu / 0xc43e2dfcu | valid |
| 12 | 2026-12-10T23:44:31Z | single | 2 | on | sram | -O2 | 200,000 | 0x59f827b5u / 0xa4c16cc3u | valid |
| 13 | 2026-12-10T23:47:02Z | block | 0 | on | sram | -O2 | 300,000 | 0x86fd1c2cu / 0x09676991u | valid |
| 14 | 2026-12-10T23:48:29Z | block | 1 | on | sram | -O2 | 300,000 | 0xd10717d7u / 0x7116415du | valid |
| 15 | 2026-12-10T23:49:20Z | dma | 1 | on | sram | -O2 | 300,000 | 0x0956e09du / 0x3f5120f3u | valid |
| 16 | 2026-12-10T23:50:13Z | sweep-block | - | on | sram | -O2 | 256 | 0xf620d728u / 0x449a3a4du | valid |
