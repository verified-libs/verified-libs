# Stress campaign overnight-20261230T130920Z-lockfree-dnedic-nucleo-h723zg-dnedic-lockfree-spsc-bipartitebuf-130548-real

Runs started: 17; valid: 17; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::BipartiteBuf (C++) | 11 | 5,800,065 | 12,694,104 | 0 | 0 | 0 | 11 / 11 | 11 / 10 |
| DNedic lockfree spsc::BipartiteBuf (C++) [sweep] | 6 | 34,107,730 | 5,683,951 | 0 | 0 | 0 | 6 / 6 | 6 / 6 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T13:09:21Z | single | 0 | on | flash | -O2 | 300,000 | 0x5662bb4cu / 0x9040c574u | valid |
| 1 | 2026-12-30T13:09:39Z | block | 0 | on | flash | -O2 | 300,000 | 0x74f2033bu / 0x03ad0cbeu | valid |
| 2 | 2026-12-30T13:09:52Z | single | 2 | on | flash | -O2 | 200,000 | 0x8e25b4cbu / 0x59615e68u | valid |
| 3 | 2026-12-30T13:10:08Z | sweep | - | off | flash | -O2 | 256 | 0x22cac3fcu / 0x114a12c7u | valid |
| 4 | 2026-12-30T13:10:25Z | sweep | - | on | flash | -O2 | 256 | 0xbde5f818u / 0x024df277u | valid |
| 5 | 2026-12-30T13:10:37Z | block | 1 | on | flash | -O2 | 300,000 | 0xff93f440u / 0x804e9641u | valid |
| 6 | 2026-12-30T13:10:49Z | single | 2 | off | flash | -O2 | 200,000 | 0x156f3f3fu / 0x51d4a997u | valid |
| 7 | 2026-12-30T13:11:16Z | sweep-block | - | on | flash | -O2 | 256 | 0xd4c6446eu / 0x0795745du | valid |
| 8 | 2026-12-30T13:11:30Z | sweep-block | - | off | flash | -O2 | 256 | 0x426b0aa7u / 0x98dfb37du | valid |
| 9 | 2026-12-30T13:12:26Z | dma | 0 | on | flash | -O2 | 300,000 | 0x5369a27eu / 0xbc0e52eeu | valid |
| 10 | 2026-12-30T13:12:38Z | dma | 2 | on | flash | -O2 | 200,000 | 0x2284c8a8u / 0x550f8b15u | valid |
| 11 | 2026-12-30T13:12:50Z | sweep-dma | - | on | flash | -O2 | 256 | 0x480aa02fu / 0x2a95b964u | valid |
| 12 | 2026-12-30T13:13:02Z | single | 2 | on | sram | -O2 | 200,000 | 0xed9a998au / 0x756f08ecu | valid |
| 13 | 2026-12-30T13:13:29Z | block | 0 | on | sram | -O2 | 300,000 | 0xae63632du / 0xcd8ef0fbu | valid |
| 14 | 2026-12-30T13:13:41Z | block | 1 | on | sram | -O2 | 300,000 | 0x23aadfd7u / 0x7d033fb8u | valid |
| 15 | 2026-12-30T13:13:53Z | dma | 1 | on | sram | -O2 | 300,000 | 0xef5c9207u / 0x63702e66u | valid |
| 16 | 2026-12-30T13:14:05Z | sweep-block | - | on | sram | -O2 | 256 | 0xb8e08d3au / 0x50568898u | valid |
