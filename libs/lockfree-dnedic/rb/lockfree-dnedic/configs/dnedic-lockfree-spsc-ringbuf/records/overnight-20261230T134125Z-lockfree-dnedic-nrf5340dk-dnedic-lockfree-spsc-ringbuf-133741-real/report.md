# Stress campaign overnight-20261230T134125Z-lockfree-dnedic-nrf5340dk-dnedic-lockfree-spsc-ringbuf-133741-real

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::RingBuf (C++) | 8 | 4,200,032 | 28,993,448 | 0 | 0 | 0 | 8 / 6 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) [sweep] | 5 | 36,578,635 | 6,382,796 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T13:41:26Z | single | 0 | on | flash | -O2 | 300,000 | 0x1027a21au / 0x3c48d1c1u | valid |
| 1 | 2026-12-30T13:44:46Z | block | 0 | on | flash | -O2 | 300,000 | 0x89bffedfu / 0x9031324eu | valid |
| 2 | 2026-12-30T13:45:22Z | single | 2 | on | flash | -O2 | 200,000 | 0x9c2fc500u / 0x1a6c926bu | valid |
| 3 | 2026-12-30T13:46:45Z | sweep | - | off | flash | -O2 | 256 | 0xfe1d7ab3u / 0xaaa45f13u | valid |
| 4 | 2026-12-30T13:48:07Z | sweep | - | on | flash | -O2 | 256 | 0xe7f93e64u / 0x80a32cffu | valid |
| 5 | 2026-12-30T13:48:39Z | block | 1 | on | flash | -O2 | 300,000 | 0xc679ceacu / 0x4927bfdeu | valid |
| 6 | 2026-12-30T13:49:10Z | single | 2 | off | flash | -O2 | 200,000 | 0xab797663u / 0xc39c7b6bu | valid |
| 7 | 2026-12-30T13:51:49Z | sweep-block | - | on | flash | -O2 | 256 | 0x90d58566u / 0xd387f4d9u | valid |
| 8 | 2026-12-30T13:53:03Z | sweep-block | - | off | flash | -O2 | 256 | 0x906b7405u / 0x23d0aaccu | valid |
| 9 | 2026-12-30T13:58:51Z | single | 2 | on | sram | -O2 | 200,000 | 0x2f0e48f0u / 0x212ca5c7u | valid |
| 10 | 2026-12-30T14:00:37Z | block | 0 | on | sram | -O2 | 300,000 | 0x6d2254abu / 0xd1c3d58cu | valid |
| 11 | 2026-12-30T14:01:33Z | block | 1 | on | sram | -O2 | 300,000 | 0x1482e4f3u / 0x01338153u | valid |
| 12 | 2026-12-30T14:02:08Z | sweep-block | - | on | sram | -O2 | 256 | 0x7119f766u / 0x8d3e83b3u | valid |
