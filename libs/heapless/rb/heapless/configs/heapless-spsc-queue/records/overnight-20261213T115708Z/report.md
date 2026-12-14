# Stress campaign overnight-20261213T115708Z

Runs started: 13; valid: 13; no record (run failed on the board): 0; invalid (control not caught, or harness fault): 0. Retries after a failed run: 0; runs preceded by a power cycle: 0.

**No errors in any real library across all valid runs.**

## Per library (valid runs)

| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |
|---|---|---|---|---|---|---|---|---|
| ETL queue_spsc_atomic (C++) | 8 | 4,200,040 | 21,136,706 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| diffstorm cb (C) | 8 | 4,200,059 | 35,271,108 | 0 | 0 | 0 | 8 / 3 | 8 / 8 |
| rigtorp SPSCQueue (C++) | 8 | 4,200,041 | 23,591,152 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| polycratia spscring (C++) | 8 | 4,200,048 | 19,682,626 | 0 | 0 | 0 | 8 / 6 | 8 / 8 |
| DNedic lockfree spsc::RingBuf (C++) | 8 | 4,200,040 | 26,059,662 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| moodycamel ReaderWriterQueue (C++) | 8 | 4,200,043 | 27,350,885 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| heapless spsc::Queue (Rust) | 8 | 4,200,050 | 24,106,918 | 0 | 0 | 0 | 8 / 5 | 8 / 8 |
| ETL queue_spsc_atomic (C++) [sweep] | 5 | 43,709,242 | 6,258,349 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| diffstorm cb (C) [sweep] | 5 | 91,410,294 | 12,387,699 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| rigtorp SPSCQueue (C++) [sweep] | 5 | 60,017,016 | 8,308,249 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| polycratia spscring (C++) [sweep] | 5 | 28,563,316 | 4,414,054 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| DNedic lockfree spsc::RingBuf (C++) [sweep] | 5 | 33,761,096 | 5,661,535 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| moodycamel ReaderWriterQueue (C++) [sweep] | 5 | 65,722,110 | 9,109,987 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |
| heapless spsc::Queue (Rust) [sweep] | 5 | 63,966,877 | 8,785,752 | 0 | 0 | 0 | 5 / 5 | 5 / 5 |

## Runs

Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; 'Bytes/lib/dir' in the run table is the number of start positions.

| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-13T11:57:08Z | single | 0 | on | flash | -O2 | 300,000 | 0x4ff52a39u / 0x916c6b30u | valid |
| 1 | 2026-12-13T12:14:58Z | block | 0 | on | flash | -O2 | 300,000 | 0x9e830b61u / 0x77f8922cu | valid |
| 2 | 2026-12-13T12:19:03Z | single | 2 | on | flash | -O2 | 200,000 | 0x81170920u / 0x8073fa07u | valid |
| 3 | 2026-12-13T12:24:00Z | sweep | - | off | flash | -O2 | 256 | 0x1627c1f1u / 0x87a8c46eu | valid |
| 4 | 2026-12-13T12:26:46Z | sweep | - | on | flash | -O2 | 256 | 0x5a891c9fu / 0xeab9edd1u | valid |
| 5 | 2026-12-13T12:29:13Z | block | 1 | on | flash | -O2 | 300,000 | 0xdba405b3u / 0x26ab6f2cu | valid |
| 6 | 2026-12-13T12:31:02Z | single | 2 | off | flash | -O2 | 200,000 | 0xa1bd0604u / 0x15cc10d2u | valid |
| 7 | 2026-12-13T12:37:30Z | sweep-block | - | on | flash | -O2 | 256 | 0xff2b04f5u / 0x5815f08cu | valid |
| 8 | 2026-12-13T12:56:18Z | single | 2 | on | flash | -O2 | 200,000 | 0x95c38978u / 0xbec1158bu | valid |
| 9 | 2026-12-13T13:01:16Z | block | 0 | on | flash | -O2 | 300,000 | 0xc235a4bdu / 0xfa905e5bu | valid |
| 10 | 2026-12-13T13:05:20Z | sweep-block | - | off | flash | -O2 | 256 | 0x822b6488u / 0xe386e2efu | valid |
| 11 | 2026-12-13T13:30:30Z | block | 1 | on | flash | -O2 | 300,000 | 0x15740f72u / 0xfc10a6d5u | valid |
| 12 | 2026-12-13T13:32:19Z | sweep-block | - | on | flash | -O2 | 256 | 0x29898efdu / 0xf1a66009u | valid |
