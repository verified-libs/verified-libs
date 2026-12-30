# Stress campaign overnight-20261230T154810Z-lockfree-dnedic-pico2-dnedic-lockfree-spsc-ringbuf-153942-real

Runs started: 26; valid: 26; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| DNedic lockfree spsc::RingBuf (C++) | 8 | 4,200,064 | 10,497,707 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) [sweep] | 5 | 17,570,296 | 2,823,693 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| DNedic lockfree spsc::RingBuf (C++) [SMP] | 8 | 4,200,032 | 13,974,761 | 0 | 0 | 0 | 8 / 8 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) [sweep, SMP] | 5 | 40,487,445 | 8,170,786 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-30T15:48:10Z | single | 0 | on | flash | -O2 | 300,000 | 0xae06af81u / 0x68d3f721u | valid |
| 1 | 2026-12-30T15:48:54Z | block | 0 | on | flash | -O2 | 300,000 | 0x73db8c4eu / 0x6d9b0138u | valid |
| 2 | 2026-12-30T15:49:13Z | single | 2 | on | flash | -O2 | 200,000 | 0xcfec4791u / 0x3ecbfff6u | valid |
| 3 | 2026-12-30T15:49:46Z | sweep | - | on | flash | -O2 | 256 | 0x30942488u / 0x03e8c3a5u | valid |
| 4 | 2026-12-30T15:50:04Z | sweep | - | on | flash | -O2 | 256 | 0x413f0931u / 0x8f34d772u | valid |
| 5 | 2026-12-30T15:50:23Z | block | 1 | on | flash | -O2 | 300,000 | 0x2768f8a2u / 0x3d11aa1cu | valid |
| 6 | 2026-12-30T15:50:41Z | single | 2 | on | flash | -O2 | 200,000 | 0xefe2dce1u / 0xba129554u | valid |
| 7 | 2026-12-30T15:51:14Z | sweep-block | - | on | flash | -O2 | 256 | 0x7aaa9e8fu / 0x4fd391dfu | valid |
| 8 | 2026-12-30T15:51:43Z | sweep-block | - | on | flash | -O2 | 256 | 0xd2bbee8au / 0xef88ed5eu | valid |
| 9 | 2026-12-30T15:52:12Z | smp | 0 | on | flash | -O2 | 300,000 | 0x0bee7745u / 0xca3519beu | valid |
| 10 | 2026-12-30T15:52:48Z | smp-block | 0 | on | flash | -O2 | 300,000 | 0x6a47a575u / 0x87ba3fe6u | valid |
| 11 | 2026-12-30T15:53:05Z | smp | 2 | on | flash | -O2 | 200,000 | 0xb2a5ec22u / 0xc5b5e629u | valid |
| 12 | 2026-12-30T15:53:34Z | sweep-smp | - | on | flash | -O2 | 256 | 0xbd09a304u / 0xe12e45a7u | valid |
| 13 | 2026-12-30T15:54:06Z | sweep-smp | - | on | flash | -O2 | 256 | 0x8fdfc9e5u / 0xa26c9e7fu | valid |
| 14 | 2026-12-30T15:54:37Z | smp-block | 1 | on | flash | -O2 | 300,000 | 0xc9f297a9u / 0x1d20e184u | valid |
| 15 | 2026-12-30T15:54:55Z | smp | 2 | on | flash | -O2 | 200,000 | 0x272df9c4u / 0x5767a1d5u | valid |
| 16 | 2026-12-30T15:55:24Z | sweep-smp-block | - | on | flash | -O2 | 256 | 0x5e9055a9u / 0x330d5aa9u | valid |
| 17 | 2026-12-30T15:56:27Z | sweep-smp-block | - | on | flash | -O2 | 256 | 0x66f993a0u / 0xb63dfddcu | valid |
| 18 | 2026-12-30T15:57:30Z | single | 2 | on | sram | -O2 | 200,000 | 0xf775bc44u / 0x92350023u | valid |
| 19 | 2026-12-30T15:59:03Z | block | 0 | on | sram | -O2 | 300,000 | 0x7350a249u / 0xd8c3e00eu | valid |
| 20 | 2026-12-30T15:59:24Z | block | 1 | on | sram | -O2 | 300,000 | 0xa7551235u / 0xaedec8e4u | valid |
| 21 | 2026-12-30T15:59:43Z | sweep-block | - | on | sram | -O2 | 256 | 0xf9f6a36du / 0xe99cd32eu | valid |
| 22 | 2026-12-30T16:00:12Z | smp | 2 | on | sram | -O2 | 200,000 | 0x32d9b8d3u / 0xba5cef8du | valid |
| 23 | 2026-12-30T16:00:40Z | smp-block | 0 | on | sram | -O2 | 300,000 | 0xcf472ddcu / 0xa714fbeeu | valid |
| 24 | 2026-12-30T16:00:57Z | smp-block | 1 | on | sram | -O2 | 300,000 | 0x4b965adau / 0xe10c382eu | valid |
| 25 | 2026-12-30T16:01:15Z | sweep-smp-block | - | on | sram | -O2 | 256 | 0x3773c8a0u / 0x5436d7bcu | valid |
