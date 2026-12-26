# Results: embedded ring buffers

The results of one of the kinds of library ([all kinds](site/content/kinds.md)).

Speed, interrupt stress tests, model checks and contract checks of the ring
buffer libraries on six boards; every number comes from a record. Every
speed is one placement of the code: two numbers within each other's
placement range are not told apart (the ranges are on the comparison page).

**[Compare them on your board, with your own weights →](site/content/compare.html)**

Each part below opens with a click.

<details id="speed-on-six-boards" markdown="1">
<summary><strong>Speed on six boards</strong>: 48 configurations, one byte 16 to 373 cycles per push or pop, 64-byte blocks 1.4 to 227.6 cycles per byte (code in flash, cache on)</summary>

Cells: mean cycles per call, 1-byte push / pop · 64-byte block, cycles per
byte (mean of write and read); code in flash, cache or flash accelerator on,
gcc -O2 (benchmark version 2, 2026-11-23; the commits, and each board's
method version and clock, are listed under the table). Each
configuration is measured in a firmware image of its own, so no number
depends on which other libraries were built with it. Clocks: nRF5340 64 MHz,
Pico 2 150 MHz, G474 170 MHz, H723 520 MHz (method version 3), G0B1 64 MHz, SAM D20 48 MHz.
Cycles, not time. With the cache on the clock hardly matters; from flash,
wait states and the memory system do (on the H723 the flash bus runs at half
the core clock: [method](site/content/method-crc.md#the-nucleo-h723zg-at-520-mhz)). The second column is the version tested: the release, where the
library has releases, and the first eight digits of the commit it is pinned
to in [`libs.lock`](firmware/nrf5340-rb-bench/libs.lock). Sorted by name;
there is no ranking of ours. ⚠ marks the project owner's own library.

<!-- table:speed -->
| Library | Version · commit | Tools | nRF5340 M33 | Pico 2 M33 | G474 M4 | H723 M7 | G0B1 M0+ | SAM D20 M0+ |
|---|---|---|---|---|---|---|---|---|
| *AndersKaloer Ring-Buffer (C)* ² | `8de8fff5` | tools v1.20.0 | 57 / 40 · 16.7 | 44 / 31 · 16.4 | 57 / 41 · 20.1 | 33 / 27 · 9.3 | 73 / 50 · 27.3 | 72 / 48 · 24.4 |
| *Arduino RingBufferN as shipped (C++)* ¹ | `cd91833d` | tools v1.20.0 | 37 / 46 · 48.1 | 33 / 36 · 40.8 | 42 / 39 · 48.4 | 30 / 27 · 26.8 | 81 / 91 · 100.9 | 77 / 86 · 89.0 |
| Arduino SafeRingBufferN (C++) | `424e86ef` | tools v1.20.0 | 52 / 54 · 59.6 | 44 / 44 · 50.3 | 56 / 48 · 60.4 | 53 / 51 · 50.3 | 99 / 113 · 120.9 | 98 / 112 · 115.5 |
| bbqueue (Rust) | 0.7.0 · `f212a93f` | tools v1.20.0 | 175 / 157 · 5.9 | 121 / 105 · 4.3 | 161 / 139 · 6.9 | 155 / 123 · 5.9 | 270 / 229 · 15.2 | 284 / 240 · 15.4 |
| Contiki-NG ringbuf (C) | `a3c71199` | tools v1.20.0 | 40 / 42 · 46.6 | 33 / 32 · 38.8 | 45 / 42 · 51.9 | 33 / 27 · 28.8 | 61 / 53 · 71.9 | 60 / 51 · 64.0 |
| deaod spsc_queue (C++) | `16aaae9f` | tools v1.19.0 | 27 / 32 · 7.7 | 23 / 31 · 6.6 | 33 / 34 · 7.5 | 29 / 35 · 3.9 | 47 / 65 · 10.6 | 49 / 66 · 10.5 |
| diffstorm cb (C) | v1.5 · `3a3df1c6` | tools v1.20.0 | 81 / 70 · 4.0 | 58 / 54 · 3.1 | 73 / 66 · 4.2 | 57 / 58 · 3.5 | 124 / 124 · 13.2 | 116 / 118 · 13.0 |
| DNedic lockfree spsc::BipartiteBuf (C++) | 3.0.1 · `ae6c4df1` | tools v1.20.0 | 74 / 73 · 2.2 | 64 / 55 · 1.9 | 69 / 75 · 2.1 | 59 / 50 · 1.4 | 140 / 114 · 4.8 | 139 / 108 · 4.7 |
| DNedic lockfree spsc::RingBuf (C++) | 3.0.1 · `ae6c4df1` | tools v1.20.0 | 128 / 129 · 3.5 | 84 / 83 · 2.8 | 98 / 88 · 3.5 | 69 / 67 · 3.1 | 165 / 157 · 12.4 | 167 / 159 · 12.4 |
| embassy-sync Pipe (Rust) | embassy-sync 0.9.0 · `5b9fb268` | tools v1.20.0 | 332 / 322 · 8.7 | 257 / 238 · 6.7 | 332 / 296 · 9.1 | 173 / 166 · 5.4 | 363 / 334 · 15.6 | 372 / 342 · 15.7 |
| EmbeddedArtistry cbuf basic, single-context (C) | `9733be2e` | tools v1.20.0 | 38 / 37 · 44.1 | 35 / 32 · 39.8 | 40 / 36 · 43.9 | 28 / 26 · 24.8 | 87 / 80 · 98.4 | 84 / 76 · 91.0 |
| EmbeddedArtistry cbuf threadsafe (C) | `9733be2e` | tools v1.20.0 | 54 / 44 · 54.6 | 41 / 34 · 43.8 | 56 / 46 · 58.4 | 37 / 33 · 31.8 | 74 / 60 · 81.9 | 75 / 59 · 75.0 |
| ETL bip_buffer_spsc_atomic (C++) | 20.49.0 · `7d604f2e` | tools v1.20.0 | 52 / 44 · 2.0 | 48 / 38 · 1.7 | 59 / 51 · 1.9 | 54 / 44 · 1.6 | 94 / 74 · 4.2 | 91 / 78 · 4.2 |
| ETL etl::queue, single-context (C++) | 20.49.0 · `7d604f2e` | tools v1.20.0 | 25 / 29 · 33.6 | 26 / 28 · 33.3 | 32 / 34 · 38.9 | 22 / 21 · 19.3 | 46 / 47 · 61.4 | 47 / 48 · 54.5 |
| ETL queue_lockable + PRIMASK lock (C++) | 20.49.0 · `7d604f2e` | tools v1.20.0 | 73 / 74 · 41.0 | 53 / 51 · 39.5 | 69 / 69 · 47.6 | 50 / 47 · 37.1 | 100 / 99 · 73.6 | 101 / 100 · 74.6 |
| ETL queue_mpmc_mutex (C++) | 20.49.0 · `7d604f2e` | tools v1.20.0 | 52 / 55 · 37.2 | 44 / 46 · 36.8 | 52 / 57 · 40.5 | 45 / 43 · 38.5 | – | – |
| ETL queue_spsc_atomic (C++) | 20.49.0 · `7d604f2e` | tools v1.20.0 | 24 / 31 · 22.6 | 25 / 26 · 22.3 | 30 / 27 · 23.9 | 33 / 32 · 26.1 | 54 / 51 · 40.0 | 57 / 53 · 37.6 |
| ETL queue_spsc_isr (C++) | 20.49.0 · `7d604f2e` | tools v1.20.0 | 33 / 38 · 27.6 | 34 / 32 · 27.3 | 40 / 45 · 31.9 | 39 / 40 · 28.4 | 73 / 68 · 53.6 | 73 / 68 · 53.2 |
| ETL queue_spsc_locked (C++) | 20.49.0 · `7d604f2e` | tools v1.20.0 | 80 / 80 · 51.7 | 63 / 61 · 50.9 | 79 / 80 · 61.5 | 74 / 71 · 60.4 | 115 / 110 · 92.5 | 108 / 104 · 89.1 |
| FreeRTOS stream buffer (C) | `89592801` | tools v1.20.0 | 307 / 257 · 5.4 | 210 / 171 · 4.0 | 325 / 273 · 6.5 | 224 / 172 · 4.6 | 373 / 325 · 13.2 | 359 / 322 · 13.0 |
| heapless spsc::Queue (Rust) | 0.9.4 · `e1b4a3f3` | tools v1.21.1 | 32 / 36 · 39.7 | 24 / 26 · 31.4 | 36 / 36 · 43.0 | 35 / 29 · 28.4 | 62 / 64 · 74.0 | 67 / 69 · 77.0 |
| kostyk348 lf_spsc (C) | `38649b8f` | tools v1.20.0 | 79 / 73 · 84.5 | 59 / 55 · 65.3 | 72 / 67 · 79.4 | 55 / 50 · 51.7 | 161 / 156 · 214.6 | 164 / 162 · 227.6 |
| lwrb (C) | v3.4.0 · `b8534fd1` | tools v1.21.2 | 55 / 58 · 4.5 | 40 / 42 · 3.5 | 54 / 57 · 5.0 | 47 / 43 · 4.0 | 65 / 67 · 13.6 | 65 / 69 · 13.7 |
| Mbed CE CircularBuffer (C++) | `a4c70564` | tools v1.20.0 | 69 / 58 · 8.4 | 66 / 53 · 7.5 | 79 / 69 · 8.9 | 61 / 58 · 4.8 | 120 / 103 · 12.2 | 121 / 108 · 12.3 |
| micoring default, single-context (C) | v1.0.1 · `253fd7a7` | tools v1.21.42 | 70 / 98 · 4.3 | 54 / 60 · 3.4 | 66 / 75 · 4.9 | 32 / 39 · 3.6 | 93 / 99 · 13.3 | 95 / 99 · 13.6 |
| micoring SPSC mode (C) | v1.0.1 · `253fd7a7` | tools v1.21.42 | 123 / 126 · 4.4 | 75 / 77 · 3.5 | 97 / 97 · 4.9 | 78 / 71 · 3.9 | 127 / 132 · 13.4 | 128 / 131 · 13.6 |
| micoring SPSC padded + shadow mode (C) | v1.0.1 · `253fd7a7` | tools v1.21.42 | 117 / 131 · 4.8 | 74 / 85 · 3.8 | 95 / 105 · 5.9 | 73 / 74 · 4.3 | 124 / 150 · 13.9 | 124 / 147 · 14.2 |
| micoring SPSC padded mode (C) | v1.0.1 · `253fd7a7` | tools v1.21.42 | 120 / 124 · 4.4 | 74 / 77 · 3.5 | 97 / 97 · 4.9 | 78 / 72 · 3.7 | 129 / 135 · 13.4 | 130 / 136 · 13.7 |
| micoring SPSC shadow mode (C) | v1.0.1 · `253fd7a7` | tools v1.21.42 | 117 / 130 · 4.8 | 74 / 84 · 3.8 | 95 / 105 · 5.8 | 72 / 74 · 4.4 | 124 / 144 · 13.8 | 124 / 141 · 14.1 |
| moodycamel ReaderWriterQueue (C++) | v1.0.7 · `8b217669` | tools v1.20.0 | 51 / 66 · 61.2 | 39 / 47 · 46.0 | 53 / 64 · 62.5 | 48 / 49 · 44.4 | 77 / 81 · 88.6 | 77 / 82 · 82.2 |
| polycratia spscring (C++) | `f6e9d97b` | tools v1.20.0 | 19 / 24 · 8.6 | 19 / 22 · 8.4 | 24 / 28 · 9.6 | 32 / 29 · 5.1 | 39 / 46 · 11.8 | 39 / 49 · 11.9 |
| pxq RingBuffer_PackedState (C++) ⚠ | 1.7.0 · `6cd6a76f` | tools v1.20.0 | 17 / 20 · 3.0 | 17 / 18 · 2.5 | 20 / 21 · 3.0 | 16 / 16 · 2.9 | 35 / 38 · 9.3 | 37 / 38 · 9.3 |
| pxq Topology::CrossCore (C++) ⚠ | 1.7.0 · `6cd6a76f` | tools v1.20.0 | 17 / 21 · 3.1 | 17 / 19 · 2.5 | 21 / 22 · 3.4 | 25 / 25 · 2.9 | 35 / 38 · 9.3 | 37 / 38 · 9.3 |
| pxq Topology::CrossCore MPMC, LDREX/STREX lock (C++) ⚠ | 1.7.0 · `6cd6a76f` | tools v1.20.0 | – | 40 / 42 · 2.8 | – | – | – | – |
| pxq Topology::CrossCore MPMC, SIO spinlock (C++) ⚠ | 1.7.0 · `6cd6a76f` | tools v1.20.0 | – | 34 / 37 · 2.8 | – | – | – | – |
| pxq Topology::CrossCore MPSC, LDREX/STREX lock (C++) ⚠ | 1.7.0 · `6cd6a76f` | tools v1.20.0 | – | 40 / 19 · 2.7 | – | – | – | – |
| pxq Topology::CrossCore MPSC, SIO spinlock (C++) ⚠ | 1.7.0 · `6cd6a76f` | tools v1.20.0 | – | 34 / 19 · 2.7 | – | – | – | – |
| pxq Topology::None, single-context (C++) ⚠ | 1.7.0 · `6cd6a76f` | tools v1.20.0 | 25 / 21 · 3.0 | 20 / 19 · 2.5 | 19 / 20 · 3.0 | 18 / 18 · 2.7 | 35 / 38 · 9.3 | 37 / 38 · 9.3 |
| QuantumLeaps LFRB (C) | 4.1.0 · `a31da4c7` | tools v1.21.44 | 50 / 46 · 3.5 | 39 / 36 · 2.8 | 46 / 46 · 3.2 | 47 / 42 · 3.3 | 69 / 61 · 12.2 | 70 / 63 · 12.2 |
| rigtorp SPSCQueue (C++) | v2.0.1 · `cd49c7cb` | tools v1.20.0 | 34 / 44 · 40.7 | 26 / 38 · 33.4 | 39 / 50 · 47.0 | 34 / 39 · 29.2 | 53 / 85 · 74.7 | 55 / 84 · 70.2 |
| RIOT tsrb (C) | `9c9a6abe` | tools v1.21.42 | 51 / 48 · 17.7 | 38 / 37 · 17.4 | 52 / 51 · 19.6 | 49 / 42 · 11.2 | 65 / 64 · 30.1 | 65 / 65 · 25.1 |
| rt-spsc (C++) | `5454de55` | tools v1.20.0 | 20 / 19 · 26.1 | 21 / 17 · 25.8 | 26 / 24 · 31.9 | 30 / 31 · 28.8 | 45 / 44 · 59.4 | 47 / 46 · 54.5 |
| RT-Thread rt_ringbuffer + interrupt lock (C) | `99428a1e` | tools v1.20.0 | 76 / 54 · 3.4 | 59 / 43 · 2.9 | 73 / 54 · 3.5 | 54 / 47 · 3.1 | 100 / 78 · 12.2 | 96 / 83 · 12.1 |
| *RT-Thread rt_ringbuffer, no lock (C)* ² | `99428a1e` | tools v1.20.0 | 57 / 36 · 3.1 | 48 / 33 · 2.7 | 57 / 39 · 3.2 | 39 / 33 · 2.9 | 94 / 70 · 12.1 | 88 / 74 · 12.0 |
| wizard97 + PRIMASK macros (C++) | `5cd8410c` | tools v1.20.0 | 37 / 27 · 38.6 | 30 / 26 · 34.3 | 40 / 32 · 43.9 | 48 / 44 · 43.8 | 57 / 61 · 73.9 | 61 / 65 · 71.0 |
| *wizard97 as shipped (C++)* ¹ | `5cd8410c` | tools v1.20.0 | 22 / 22 · 28.6 | 18 / 20 · 26.3 | 29 / 25 · 33.4 | 19 / 18 · 16.4 | 41 / 41 · 55.9 | 43 / 40 · 50.5 |
| Zephyr ring_buf (C) | v4.5.0 · `41d10b59` | tools v1.21.42 | 53 / 56 · 3.1 | 41 / 42 · 2.7 | 49 / 52 · 3.1 | 27 / 30 · 2.8 | 67 / 64 · 10.5 | 65 / 66 · 10.5 |
| Zephyr ring_buf, CONFIG_SMP (C) | v4.5.0 · `41d10b59` | tools v1.21.42 | 65 / 69 · 3.4 | 49 / 51 · 2.9 | 57 / 59 · 3.4 | 44 / 44 · 3.0 | 80 / 80 · 11.1 | 81 / 81 · 11.2 |

¹ Not interrupt-safe by its own documentation or maintainers; measured for comparison only.
² Its documentation makes no statement on concurrency; the stress and contract results are
observed, not verdicts.

Records: one per board and configuration in [`records/bench-v2/`](records/README.md), made at commit `055f55d4e232`, `23f53fa0a824`, `37da5e081418`, `4032f809fd8d`, `4f6e1f106f53`, `62ea8ce7a80e`, `69c80850e4bf`, `752f99ceb494`, `8e13759bd54f`, `90fa299ae7f6`, `a34514524e43`, `b578a70b435e`, `cd51695c5951`, `d06180e914ab`, `fbe87f85304d`.

The method version and the clock of each board's records ([method version 3](site/content/method.md#method-version-3), 2026-11-26):

- nRF5340 DK: Method version 3, at 64 MHz, with the board's option registers in every record. Before method version 3 this board's records were the archived series ["version 2, nRF5340 DK and NUCLEO-H723ZG (before method version 3)"](https://github.com/verified-libs/verified-libs/tree/be1da88cda418e07e5b503c2cc8c93b2cd019f5e/records/bench-v2/nrf5340) (public commit `be1da88`).
- Raspberry Pi Pico 2 H: Method version 3, at 150 MHz, with the board's option registers in every record.
- NUCLEO-G474RE: Method version 2, at 170 MHz. Method version 3 changed nothing on this board: its images are built byte for byte the same, so these records stand. The records of the configurations measured since, again after a library update or for the first time, are of method version 3, with the board's option registers: bbqueue (Rust), deaod spsc_queue (C++), diffstorm cb (C), DNedic lockfree spsc::BipartiteBuf (C++), embassy-sync Pipe (Rust), ETL bip_buffer_spsc_atomic (C++), ETL queue_lockable + PRIMASK lock (C++), ETL queue_mpmc_mutex (C++), FreeRTOS stream buffer in critical sections (C), heapless mpmc::Queue (Rust), heapless spsc::Queue (Rust), lwrb + PRIMASK lock (C), micoring default, single-context (C), micoring SPSC mode (C), micoring SPSC padded + shadow mode (C), micoring SPSC padded mode (C), micoring SPSC shadow mode (C), polycratia spscring (C++), pxq RingBuffer_PackedState (C++), pxq Topology::CrossCore (C++), pxq Topology::CrossCore MPSC, OneCoreLock (C++), pxq Topology::CrossCore SPMC, OneCoreLock (C++), pxq Topology::MPMC (C++), pxq Topology::MPSC (C++), pxq Topology::SPMC (C++), QuantumLeaps LFRB (C), rigtorp SPSCQueue (C++), rt-spsc (C++), wizard97 + PRIMASK macros (C++), Zephyr ring_buf (C), Zephyr ring_buf, CONFIG_SMP (C).
- NUCLEO-H723ZG: Method version 3, at 520 MHz, with the board's option registers in every record. Before method version 3 this board's records were the archived series ["version 2, nRF5340 DK and NUCLEO-H723ZG (before method version 3)"](https://github.com/verified-libs/verified-libs/tree/be1da88cda418e07e5b503c2cc8c93b2cd019f5e/records/bench-v2/stm32h723) (public commit `be1da88`).
- NUCLEO-G0B1RE: Method version 2, at 64 MHz. Method version 3 changed nothing on this board: its images are built byte for byte the same, so these records stand. The records of the configurations measured since, again after a library update or for the first time, are of method version 3, with the board's option registers: bbqueue (Rust), deaod spsc_queue (C++), diffstorm cb (C), DNedic lockfree spsc::BipartiteBuf (C++), embassy-sync Pipe (Rust), ETL bip_buffer_spsc_atomic (C++), ETL queue_lockable + PRIMASK lock (C++), ETL queue_mpmc_mutex (C++), FreeRTOS stream buffer in critical sections (C), heapless mpmc::Queue (Rust), heapless spsc::Queue (Rust), lwrb + PRIMASK lock (C), micoring default, single-context (C), micoring SPSC mode (C), micoring SPSC padded + shadow mode (C), micoring SPSC padded mode (C), micoring SPSC shadow mode (C), polycratia spscring (C++), pxq Topology::CrossCore (C++), pxq Topology::CrossCore MPSC, OneCoreLock (C++), pxq Topology::CrossCore SPMC, OneCoreLock (C++), QuantumLeaps LFRB (C), rigtorp SPSCQueue (C++), rt-spsc (C++), wizard97 + PRIMASK macros (C++), Zephyr ring_buf (C), Zephyr ring_buf, CONFIG_SMP (C).
- SAM D20 Xplained Pro: Method version 2, at 48 MHz. Method version 3 changed nothing on this board: its images are built byte for byte the same, so these records stand. The records of the configurations measured since, again after a library update or for the first time, are of method version 3, with the board's option registers: deaod spsc_queue (C++), diffstorm cb (C), DNedic lockfree spsc::BipartiteBuf (C++), embassy-sync Pipe (Rust), ETL bip_buffer_spsc_atomic (C++), ETL queue_lockable + PRIMASK lock (C++), ETL queue_mpmc_mutex (C++), FreeRTOS stream buffer in critical sections (C), heapless mpmc::Queue (Rust), heapless spsc::Queue (Rust), lwrb (C), lwrb + PRIMASK lock (C), micoring default, single-context (C), micoring SPSC mode (C), micoring SPSC padded + shadow mode (C), micoring SPSC padded mode (C), micoring SPSC shadow mode (C), polycratia spscring (C++), pxq Topology::CrossCore (C++), pxq Topology::CrossCore MPSC, OneCoreLock (C++), pxq Topology::CrossCore SPMC, OneCoreLock (C++), QuantumLeaps LFRB (C), rigtorp SPSCQueue (C++), wizard97 + PRIMASK macros (C++), Zephyr ring_buf (C), Zephyr ring_buf, CONFIG_SMP (C).
<!-- /table:speed -->

</details>

<details id="notes-on-the-speed-table" markdown="1">
<summary><strong>Notes on the speed table</strong>: where the code lies, the call to a library, version 1, the clocks, Rust's <code>memcpy</code>, single-context variants</summary>

- Where a library's code lies in flash can change a mean: every image is
  built at eight placements (moved by 0, 4 ... 28 bytes) and run twice. 743
  of the 1,007 numbers on the comparison page move by 0.05 % or less, the
  largest range is 14 % (FreeRTOS stream buffer, 1-byte push on the H723:
  197 to 225 cycles). The table shows the value at placement 0; the
  comparison page shows the range under each number. Two numbers within
  each other's range are not measurably different. A range is a lower
  bound: another build can land outside it.
- A library the compiler inlines into its caller pays no call; a library
  compiled on its own is called, and its code lies at least 6144 bytes
  from the caller, as it would in a firmware of some size. That distance
  costs nothing for a single byte on the G0B1 and the G474, -2 to +6
  cycles on the nRF5340 and the SAM D20, less than a cycle on the Pico 2
  and 3 to 15 cycles (median 6) on the H723
  ([report](reports/2026-11-23-bench-v2-far-call.md)). The single-byte
  numbers of pxq ⚠ contain no call (they are inlined); most others do.
- Before version 2 this table came from benchmark version 1, where all
  libraries were linked into one firmware and a library's number could move
  when another library's code changed
  ([2026-11-22 report](reports/2026-11-22-lwrb-v3.4.0-rerun.md)). Its
  records stay in [`records/bench/`](records/README.md) as an archived
  series and are no longer added to. What changed per board is on the
  [comparison page](site/content/compare.html): nearly nothing on the two
  Cortex-M0+ boards, a few numbers on the nRF5340, the Pico 2 and the G474,
  and most numbers on the H723, where placement decides most (single
  numbers from -23 % to +27 %, the median unchanged; counted at 64 MHz,
  before method version 3 moved the H723 to 520 MHz).
- The H723 runs at 520 MHz with 3 flash wait states, as ST's template for
  the board sets it (method version 3); the Pico 2 fetches code through its
  XIP cache from QSPI flash.
- The Cortex-M33 and M7 issue some instruction pairs together, so they can
  need fewer cycles than instructions (`firmware/counter-check`).
- The Rust libraries are linked into the same C firmware and use the C
  library's `memcpy`; with Rust's own memory functions bbqueue and
  embassy-sync Pipe are slower
  ([report](reports/2026-11-13-memcpy-rust.md)).
- The FreeRTOS stream buffer is measured without the scheduler; its cycles
  include the FromISR / task API choice the adapter makes (IPSR).
- "single-context" variants are the libraries' modes for use without an
  interrupt on the other side, measured for comparison; they are not
  interrupt-safe and not counted in the stress results.
- Cache-off numbers for every library are in the records; code-in-SRAM
  numbers are in the archived version 1 records only.

</details>

<details id="how-each-column-was-measured" markdown="1">
<summary><strong>How each column was measured, and where the numbers come from</strong>: status, versions, compiler, records</summary>

> **Status: published results.** Every number comes from a record under
> [records/](records/README.md) that can be rebuilt and repeated from this
> repository ([how](site/content/reproduce.md)). Numbers are facts
> about the pinned versions, configuration and board below, not general
> rankings. ⚠ marks the project owner's own library; under principle 6 it
> is tested with the same suite as every other library and more (every
> documented mode and topology), and like every result its numbers can be
> repeated outside the project. Defects are reported to
> maintainers first (principle 5) and stay unpublished for 90 days from
> sending.

Updated 2026-12-02. Six boards: nRF5340 DK (application core), Raspberry Pi
Pico 2 (RP2350), NUCLEO-G474RE, NUCLEO-H723ZG, NUCLEO-G0B1RE and SAM D20
Xplained Pro ([method](site/content/method.md)). Compiler:
arm-none-eabi-gcc 14.2.1, `-O2 -DNDEBUG`, newlib-nano; the Rust libraries
with rustc 1.99.1 at the same optimisation level; pinned
[toolchain image](toolchain/README.md). All libraries are fetched at the
commits in [`libs.lock`](firmware/nrf5340-rb-bench/libs.lock), never copied
into this repo. Every number below comes from a result record in
[`records/`](records/README.md); how to check one, with or without a board:
[Reproduce our results](site/content/reproduce.md). The interactive
[comparison](site/content/compare.html) shows the same records with filters,
code size and placement ranges.

| Column | Test | Details |
|---|---|---|
| Speed | cycle benchmark with the core's cycle counter, timing in assembly, 1024 calls per scenario, each configuration in a firmware image of its own, code in flash with the cache or flash accelerator on | [benchmark](firmware/nrf5340-rb-bench/README.md) |
| ISR stress | timer interrupt ↔ main loop on one core (and core 0 ↔ core 1 on the Pico 2), both directions, single bytes, blocks and zero-copy, random seeds and interrupt rates, and the interrupt sweep (one interrupt at every delay in a call); cache on/off, flash/SRAM; gcc -O2 in the runs shown (earlier campaigns also rotated five compiler flag sets); a run counts only if a deliberately broken control buffer is caught | [stress test](firmware/nrf5340-rb-stress/README.md), night reports below |
| GenMC | model check of all thread interleavings under the C11 memory model (RC11), single-byte push/pop between two threads; number of executions explored in brackets. "+ block" means the library's block and zero-copy APIs pass too. Every pass has negative controls (release and acquire made relaxed) that must fail, and do | [GenMC](verify/genmc/README.md) |

</details>

<details id="model-checking-genmc-c11-memory-model" markdown="1">
<summary><strong>Model checking</strong> (GenMC, C11 memory model): 19 configurations, all pass</summary>

<!-- table:genmc -->
Results of 2026-12-09 (DNedic lockfree mpmc::Queue (C++), MPSC, DNedic lockfree mpmc::Queue (C++), SPMC, DNedic lockfree spsc::RingBuf (C++), ETL queue_spsc_atomic (C++), pxq Topology::CrossCore (C++), two cores, rt-spsc (C++), Zephyr ring_buf, CONFIG_SMP (C)); 2026-12-10 (DNedic lockfree spsc::BipartiteBuf (C++), ETL bip_buffer_spsc_atomic (C++)); 2026-12-13 (kostyk348 lf_spsc (C), polycratia spscring (C++), rigtorp SPSCQueue (C++)); 2026-12-15 (diffstorm cb (C)); 2026-12-16 (lwrb (C)); 2026-12-23 (micoring SPSC mode (C), micoring SPSC padded + shadow mode (C), micoring SPSC padded mode (C), micoring SPSC shadow mode (C)); 2026-12-26 (QuantumLeaps LFRB (C)), each at the commit its row names. The count is the executions of the single-byte scenario; "also": the result's further scenarios, with their executions.

| Configuration | Version · commit | Tools | Result |
|---|---|---|---|
| diffstorm cb (C) | v1.5 · `3a3df1c6` | tools v1.19.2 | **pass (624)** [N3] |
| DNedic lockfree mpmc::Queue (C++), MPSC | 3.0.1 · `ae6c4df1` | tools v1.4.2 | **pass**; also 2 producers, 1 consumer (63488) |
| DNedic lockfree mpmc::Queue (C++), SPMC | 3.0.1 · `ae6c4df1` | tools v1.4.2 | **pass**; also 1 producer, 2 consumers (83968) |
| DNedic lockfree spsc::BipartiteBuf (C++) | 3.0.1 · `ae6c4df1` | tools v1.10 | **pass (11292)** |
| DNedic lockfree spsc::RingBuf (C++) | 3.0.1 · `ae6c4df1` | tools v1.4.2 | **pass (7118)**; also block (2663) |
| ETL bip_buffer_spsc_atomic (C++) | 20.49.0 · `7d604f2e` | tools v1.10 | **pass (81300)** |
| ETL queue_spsc_atomic (C++) | 20.49.0 · `7d604f2e` | tools v1.4.2 | **pass (6132)**; also empty() + front() + pop() (10820), front(value) + pop() (10820) |
| kostyk348 lf_spsc (C) | `38649b8f` | tools v1.18 | **pass (6132)** |
| lwrb (C) | v3.4.0 · `b8534fd1` | tools v1.21.2 | **pass (7118)**; also block (730), lwrb_write_byte/lwrb_read_byte (7118), zero-copy (8988) |
| micoring SPSC mode (C) | v1.0.1 · `253fd7a7` | tools v1.21.36 | **pass (6132)**; also block (58), peek + pop (10820), zero-copy (58) |
| micoring SPSC padded + shadow mode (C) | v1.0.1 · `253fd7a7` | tools v1.21.36 | **pass (1136)**; also block (30), peek + pop (2462), zero-copy (30) |
| micoring SPSC padded mode (C) | v1.0.1 · `253fd7a7` | tools v1.21.36 | **pass (6132)**; also block (58), peek + pop (10820), zero-copy (58) |
| micoring SPSC shadow mode (C) | v1.0.1 · `253fd7a7` | tools v1.21.36 | **pass (1136)**; also block (30), peek + pop (2462), zero-copy (30) |
| polycratia spscring (C++) | `f6e9d97b` | tools v1.18 | **pass (6132)**; also block (1124) |
| pxq Topology::CrossCore (C++), two cores | 1.7.0 · `6cd6a76f` | tools v1.4.2 | **pass (7118)**; also block (13448), block, without signal fences (13448), peek (10294), peek, without signal fences (10294), single, without signal fences (7118), zero-copy (8988), zero-copy, without signal fences (8988) [N1] [N7] [N10] |
| QuantumLeaps LFRB (C) | 4.1.0 · `a31da4c7` | tools v1.21.43 | **pass (7118)**; also block (730), put_block, single get (520), single put, get_block (2829) [N11] |
| rigtorp SPSCQueue (C++) | v2.0.1 · `cd49c7cb` | tools v1.18 | **pass (1136)** |
| rt-spsc (C++) | `5454de55` | tools v1.4.2 | **pass (6132)** |
| Zephyr ring_buf, CONFIG_SMP (C) | v4.5.0 · `41d10b59` | tools v1.4.2 | **pass (34927)**; also block (36790), zero-copy (10648) |
<!-- /table:genmc -->

Libraries without atomics (they rely on a single-core contract, such as
masking interrupts) cannot be judged by the plain C11 check; they are
covered by the one-core contract check.

</details>

<details id="one-core-contract-check" markdown="1">
<summary><strong>One-core contract check</strong>: <!-- v:contract-configurations -->41<!-- /v --> configurations; of the <!-- v:contract-verdict -->41<!-- /v --> with a verdict <!-- v:contract-pass -->38<!-- /v --> pass, <!-- v:contract-fail -->3<!-- /v --> fail (the variants their own projects do not call interrupt-safe); 2 observed</summary>

2026-12-06 (commit `e075234`; the first run 2026-11-16, `7ed89e4`), and 2026-12-09 for the four producer/consumer
modes measured on 2026-12-08/09 (commit `934fca3`): each library's own code, compiled for the
host, with the interrupt's call made at every instruction of the main
loop's call from every start state of a small buffer, and at every pair
of instructions (two interrupts in one call) from the start states at the
wrap; interrupt masking is modelled. The result of each trial is compared
with an ideal FIFO, for single bytes, blocks and zero-copy calls alike
(since 2026-12-06).
Method: [contract check](verify/contract/README.md).

<!-- v:contract-configurations -->41<!-- /v --> configurations, <!-- v:contract-trials -->8,791,711<!-- /v --> trials. Of the <!-- v:contract-verdict -->41<!-- /v --> given a verdict, **<!-- v:contract-pass -->38<!-- /v -->
pass, <!-- v:contract-fail -->3<!-- /v --> fail**: the two that fail are the variants their own projects do
not call interrupt-safe (wizard97 as shipped, Arduino `RingBufferN` as
shipped). Two more have a documentation without any statement on
concurrency, so their results are observed, not verdicts: AndersKaloer
passes, RT-Thread `rt_ringbuffer` without a lock fails (until 2026-12-01
this text counted the first among the passes and the second among the
variants not called interrupt-safe). The <!-- v:contract-pass -->38<!-- /v --> include pxq ⚠ in all four
topologies, with reserve/commit and in its two-core form `Topology::CrossCore`
(checked again at 1.7.0 on 2026-12-06), ETL `queue_lockable` with an
interrupt lock, the Rust libraries, and since 2026-12-09 `Topology::CrossCore`'s MPSC and
SPMC forms with `OneCoreLock`, lwrb with a PRIMASK lock and the FreeRTOS stream buffer in
critical sections (these two checked in MPMC). Per
configuration: the contract-check column of the
[comparison](site/content/compare.html).

</details>

<details id="notes-per-library" markdown="1">
<summary><strong>Notes per library</strong> [N1] to [N11] ([N6] is not in use)</summary>

- **[N1]** pxq up to 1.5.0 uses `volatile` for its documented contract (ISR ↔ main
  loop on one core). Under the C11 model that is a data race by definition, so
  it was checked against its contract (the one-core contract check), not with
  the plain C11 check. From 1.6.0 its shared indices are relaxed atomics on
  Thumb-2 (Cortex-M3/M4/M7/M33) and on hosts; `volatile` stays on
  Cortex-M0/M0+/M23 only (pxq's change log). The contract check builds the
  library for the lab host, where the default is the atomics build; on
  2026-12-01 every pxq configuration was checked at 1.7.0 in both builds
  (the volatile one with `RB_ATOMIC_INDEX=0`, the code of Cortex-M0/M0+/M23):
  pass, with the same trial counts. On the two Cortex-M0+ boards the
  volatile build is in the ISR stress test (at 1.7.0 since the campaign of
  2026-12-01/02).
  Since 2026-12-01 the atomics build of 1.7.0 is model-checked with GenMC as
  two cores, in the library's thread-analysis read mode (two 16-bit loads;
  GenMC cannot explore the default one-load read); the volatile build is not
  model-checked ([GenMC](verify/genmc/README.md)).
- **[N2]** AndersKaloer makes no statement on concurrency (its README and
  header only ask for a power-of-two size), so its results are observed, not
  verdicts. It uses plain variables; this build happens to keep a safe store
  order, which the language does not guarantee. Its queue function overwrites
  when full; the adapter checks for space first.
- **[N3]** diffstorm up to `547d0812` had two defects, found by GenMC and a host
  reproducer: the 1-byte overwrite flag was accessed with 32-bit loads/stores,
  so uninitialised padding could turn overwrite mode on (silent data loss),
  and the consumer lacked acquire ordering (matters across cores). The stress
  test passed only because the test object is in zeroed memory. Reported on
  2026-11-08; the maintainer fixed both the same day (`91ae20b`). The row is
  `3a3df1c6` (v1.5): GenMC passes (624), the reproducer gives the correct
  result, and the board stress (single and block, flash and SRAM,
  2026-12-15) has 0 errors.
  The maintainer agreed on 2026-11-09 to publication before the 90 days were
  over.
  See [the finding](verify/findings/diffstorm-cb-overwrite-padding/README.md).
- **[N4]** Without user-supplied `RB_ATOMIC_START/END` macros wizard97 is not
  ISR-safe, as its own header warns. With them: 0 errors (wizard97 + PRIMASK
  macros).
- **[N5]** pxq 1.4.0 copies blocks with an element loop instead of `memcpy`. That
  makes the single-byte pop faster (31 → 20 cycles) but 64-byte blocks about
  2.2× slower (3.1 → 6.8 cycles/byte with code in flash, about 3× slower from
  SRAM). The unreleased 1.4.1 (`fix/word-copy`, `01f54417`) uses the loop up
  to 8 bytes and `memcpy` above. It measured 17 / 20 for one byte and 3.0
  cycles/byte at 64 bytes. Which version is faster depends on the C library's
  `memcpy`: with ST's toolchain it is a byte loop. Linked against newlib's
  byte-loop `memcpy` stub (as ST ships it), 1.4.0 is the fastest of the three
  from 16 bytes up (64 bytes, flash -O2: 1.3.2 575 / 575, 1.4.0 465 / 402,
  1.4.1 566 / 564 cycles). See
  [the 2026-11-08 report](reports/2026-11-08-pxq-1.4-night-run.md).
- **[N7]** pxq ⚠: the configurations in the tables are its plain topologies
  (`Topology::SPSC<>`, and `MPSC<>`, `SPMC<>`, `MPMC<>`, which mask
  interrupts), which its documentation gives for one core. With the
  producers or consumers of the locking ones on the Pico 2's two cores they
  give errors, and reserve/commit starves (not counted: not a documented
  use; see
  [the validation report](reports/2026-11-17-mp-per-library-validation.md)).
  For two cores pxq documents `Topology::CrossCore<...>` since 1.7.0 (with
  a lock that excludes the other core where a side is locked). Its
  `CrossCore<SPSC<>>` form, one side on each of the Pico 2's cores, ran the
  ISR stress test's rotation on 2026-12-04 (34 runs, its own image): 0
  errors in 43,532,524 values in the two-core modes and 0 in 31,954,888 in
  the one-core modes; the control was caught in every run
  ([report](reports/2026-12-02-rb-campaign.md), records in
  [`records/stress/2026-12-03-two-core/`](records/stress/2026-12-03-two-core/)).
  The model check runs it as two threads. Its speed is timed in benchmark
  version 2 as a configuration of its own, `pxq Topology::CrossCore` (one
  caller at a time; the speed table above, and the comparison's two-core
  view).
  On the NUCLEO-H723ZG its indices share a cache line with its data; a DMA
  can only use it in non-cacheable memory
  ([DMA report](reports/2026-11-17-dma-producer.md)). That holds for the
  configurations of the tables (pxq's default layout). From 1.7.0 pxq
  documents a layout for DMA in cacheable memory, `Topology::CacheAligned`:
  with it the H723's cached DMA test gave 0 errors (2026-11-29, the report's
  dated note). The two-core runs and the two-interrupt rows in the tables
  are of 1.7.0 (the campaign of 2026-12-01/02).
- **[N8]** pxq ⚠, blocks: the benchmark links every library with
  newlib-nano, named on the linker's command line only
  (`--specs=nano.specs`). pxq's README says it recognises newlib-nano only
  when that option is on the compiler's command line too, and that
  `RB_COPY_LOOP_MAX` should otherwise be set to a large value; this build
  does neither. So on the Thumb-2 boards (nRF5340, G474, H723, Pico 2) its
  `push_n`/`pop_n` copy blocks of more than 8 elements with newlib-nano's
  `memcpy`, a byte loop behind a call, the same `memcpy` the other
  libraries get; on the Cortex-M0+ boards it always uses its element loop.
  pxq's own table (nRF5340, 64 one-byte elements, newlib-nano) gives 366
  cycles with the loop and 381 with `memcpy`, about 4 %. No number here is
  changed; the build is listed for the next method version.
- **[N9]** heapless `mpmc::Queue`, the type its MPSC, SPMC and MPMC rows
  use: from v0.9.2 (2025-11-12) heapless marks it deprecated, "due to not
  being truly lock-free": "If a thread is parked, or pre-empted for a long
  time by an higher-priority task during an `enqueue` or `dequeue`
  operation, it is possible that the queue ends-up in a state were no other
  task can successfully enqueue or dequeue items from it until the
  pre-empted task can finish its operation. In that case, `enqueue` and
  `dequeue` will return an error" (`src/mpmc.rs`, heapless issue #583). In
  the multi-producer stress test a refused push or pop is counted with the
  full and empty events and tried again (`firmware/rb-mp-stress/main.c`);
  the errors counted are values lost, repeated or out of order.
- **[N10]** The MPSC, SPMC and MPMC modes and the reserve/commit calls were also
  model-checked with GenMC (2026-12-13, two threads), with an ideal lock in place
  of the configuration's lock; a lock's own implementation is not model-checked.
- **[N11]** QuantumLeaps LFRB: block transfers use `RingBuf_put_block` and
  `RingBuf_get_block`, which are in a file of their own (`ring_buf_block.c`);
  the flash size includes it.

</details>

<details id="isr-stress-campaigns" markdown="1">
<summary><strong>ISR stress campaigns</strong>: no errors in any real library in any valid run, eight campaigns from 2026-11-11 to 2026-12-09</summary>

Every campaign so far: **no errors in any real library in any valid run**.
The errors are where they are expected: the variants their own projects do
not call interrupt-safe, RT-Thread `rt_ringbuffer` without a lock (its
documentation makes no statement on concurrency; its RT-Thread serial
driver locks around it), and on the Pico 2 in two-core mode the
single-core designs whose interrupt lock does nothing against the other
core. ("Real library" here: one given a verdict; AndersKaloer, whose
documentation makes no statement either, had 0 errors and is observed.)

Since 2026-11-15 the test runs each library from its own image after its
own reset, with the run's parameters set at run time. The comparison page
shows the campaign of 2026-12-01/02, the second below, and for the
configurations first tested on 2026-12-09 that night, the first below; the
records of 2026-12-01/02 are in
[`records/stress/2026-12-02/`](records/stress/2026-12-02/) and, per
configuration, in its records' `campaign-20261201/`. The records directly in
`records/stress/` and each configuration's `campaign-20261122/` are those of the
re-run with lwrb v3.4.0, the second campaign below, and stay as they are.
The publication re-run is the same method with lwrb v3.3.0; the campaigns
after that used the method before, at earlier commits.

pxq ⚠ is pinned at v1.7.0 since 2026-11-29. The campaign of 2026-12-01/02
tested 1.7.0, in the ISR and the two-interrupt stress test; in the
campaigns before it pxq was v1.5.0 (`eec68a93`).

### Lock forms and configurations new to the test (2026-12-09)
ETL `queue_lockable` + PRIMASK lock, and the lock forms of lwrb (a PRIMASK
lock around every write and read) and of the FreeRTOS stream buffer (every
send and receive inside a critical section), on all six boards, each from
its own image, one pass of the rotation: 13 runs per board in the single,
block and sweep modes, all valid, **0 errors**, the control caught in every
run; on the SAM D20 the FreeRTOS form starved in one run at the fastest
interrupt rate, which is not counted for it. They have no result in the zero-copy modes: each call is locked, and
a zero-copy transfer spans two calls (acquire, then commit), so these
forms have no zero-copy path and those runs went without them. Nordic
`nrf_ringbuf` on the nRF5340: 13 runs in the single, block and sweep
modes, all valid, 0 errors, observed (its documentation makes no
statement on concurrency). The comparison page shows ETL's and Nordic's counts on their
rows, and the two lock forms' in the MPSC and SPMC views of lwrb and the
FreeRTOS stream buffer, the configurations those views show. The runs'
records are not in this release: the counts per library, board and mode
are in the test's summaries
([records/campaign/2026-12-09](records/campaign/2026-12-09/)).

### Campaign at the updated pins (night 2026-12-01/02)
Every library at the pins of
[`libs.lock`](firmware/nrf5340-rb-bench/libs.lock) at commit
`3fd09d80f9c2`, among them QuantumLeaps LFRB 4.0.2, rigtorp SPSCQueue
v2.0.1, polycratia spscring `2cf940c7`, heapless 0.9.4, bbqueue 0.7.0 and
pxq 1.7.0. One full pass of the ISR stress test's rotation per board, gcc
-O2: 17 runs on each board. On the Pico 2 the rotation ran twice (34 runs),
the second pass with the two sides on its two cores. The SAM D20 ran in
three parts of 17 runs each, every library in one part. All runs valid,
**no errors in any real library**; the control was caught in every run.
Two runs at the fastest interrupt rate on the SAM D20 starved one library
(embassy-sync Pipe in one, the FreeRTOS stream buffer in the other); they
are not counted for that library.

After it, pxq's two-core form (`Topology::CrossCore<Topology::SPSC<>>`,
1.7.0) ran the same rotation, both passes, on the Pico 2 from its own image, 34
runs: 0 errors in the two-core and the one-core modes, the control caught
in every run ([N7]).

### Re-run with lwrb v3.4.0 (2026-11-21/22)
lwrb moved to v3.4.0, which adds functions for one byte, and every test
ran again at one commit (`a7a206190337`), as in the publication re-run:
five hours of the ISR stress test per board, gcc -O2, 108 runs on the six
boards, all valid, **no errors in any real library**. The runs per board
are the same as below (9, 9, 27, 13, 8 and 42), and so is what the five
hours did not reach (the zero-copy entries on the nRF5340, the G0B1 and
the SAM D20). The sweep caught every mutant in every sweep run. Three runs
at the fastest interrupt rate starved a slow library on the SAM D20 or
the G0B1, the same libraries as below. lwrb itself: 0 errors in its 108
runs (13 of them with the two sides on the Pico 2's two cores). Details,
the speed numbers against the earlier ones and the flash writes:
[reports/2026-11-22-lwrb-v3.4.0-rerun.md](reports/2026-11-22-lwrb-v3.4.0-rerun.md).

### Publication re-run (night 2026-11-19/20)
Every test again at one commit (`8d8880f4bf78`), five hours of the ISR
stress test per board, gcc -O2: 108 runs on the six boards, all valid,
**no errors in any real library**. 9 runs on the nRF5340 and the G0B1, 27
on the G474, 13 on the H723, 8 on the SAM D20 and 42 on the Pico 2 (13 of
them with the two sides on its two cores; this line said 15 until
2026-11-22, a counting error). The sweep caught every mutant
in every sweep run. Three runs at the fastest interrupt rate starved a
slow library on the SAM D20 or the G0B1 (among them the FreeRTOS stream
buffer and embassy-sync Pipe); such a run is reported and not counted
for that library. The five hours did not reach the zero-copy entries of
the rotation on the nRF5340, the G0B1 and the SAM D20, so the zero-copy
API has stress runs at this commit on the G474, the H723 and the Pico 2
only. Details, the speed numbers against the earlier ones and the flash
writes: [reports/2026-11-20-publication-rerun.md](reports/2026-11-20-publication-rerun.md).

### Five flag sets, Rust libraries, new layout (night 2026-11-13/14)
209 valid runs of 211 on the six boards: **no errors in any real library**,
with five compiler flag sets (`-Os`, `-O3`, `-O2` + LTO, `-O2` + clang and,
new, `-Os` + LTO) and the three Rust libraries (heapless spsc::Queue,
bbqueue, embassy-sync Pipe; 165 to 209 valid runs each, 0 errors). The one
run too slow for the time limit and the one probe failure (retried, passed)
are explained in
[reports/2026-11-14-night-flags-placement.md](reports/2026-11-14-night-flags-placement.md),
with the placement experiment for the Rust and multi-producer sets.

### Interrupt sweep, mutants and wave 4 (night 2026-11-12/13)
The second night on all six boards added three things to the stress test.

- **Interrupt sweep** (modes `sweep`, `sweep-block`, `sweep-dma`): instead of
  interrupts at random times, one interrupt per call at every delay from the
  start of the call, from five fill levels and 256 start positions, so every
  instruction boundary of a call is hit on purpose. After each sweep the
  buffer is drained and the byte count checked (bytes lost, bytes too many).
- **Mutants**: four ring buffers with one deliberate defect each, next to the
  negative control, to show which mode can find which kind of defect. The
  sweep caught every mutant in every run in the directions where its defect
  can show (55 of 55 and 70 of 70 runs). The random modes sometimes miss: one
  mutant was caught in 39 of 89 random single-byte runs, another in 67 of 84
  random block runs in one direction. Two mutants cannot fail in the
  main→interrupt direction on one core; on the Pico 2's two cores they are
  caught in both.
- **Wave 4**: Arduino RingBufferN as shipped (its maintainers
  call it not interrupt-safe; reported, not counted) and Arduino
  SafeRingBufferN: <!-- v:wave4-total -->24<!-- /v --> libraries and variants in all.

422 valid runs of 427: **no errors in any real library on any board**. The
errors are where they are expected: the two variants their own projects call
unsafe (wizard97 and Arduino RingBufferN as shipped), in every mode on every
board, and on the Pico 2 in two-core mode the single-core designs whose
interrupt lock does nothing against the other core. Four runs on the nRF5340
were too slow for the time limit (not hung) and one SAM D20 run was invalid
because its control was caught in one direction only. Details, the per-mode
tables and the choice of 256 start positions:
[reports/2026-11-13-night-sweep-mutants-wave4.md](reports/2026-11-13-night-sweep-mutants-wave4.md).

### Stress, first night on all six boards (2026-11-11/12)
502 valid stress runs across the six boards (59 of them SMP on the Pico 2),
4.0 G bytes and 12.6 G interrupts through the 20 pre-wave-3 libraries: **no
errors in any real library**. Only the expected failures showed: wizard97 as
shipped (not ISR-safe by its docs) everywhere, and the single-core designs in
SMP mode. Details, including the clang build failure on the M0+ boards (fixed)
and the configurations where the control is rarely caught on fast cores:
[reports/2026-11-12-night-six-boards.md](reports/2026-11-12-night-six-boards.md).

Earlier campaigns on the nRF5340 alone (2026-11-07 to 09: 101 valid runs,
0 errors in every real library):
[2026-11-07](reports/2026-11-07-overnight-campaign.md),
[2026-11-08](reports/2026-11-08-pxq-1.4-night-run.md).

### Compilers on the STM32 boards (2026-11-12)
The libraries built with Arm GCC 14.2, clang 21.1, and ST's two compilers
from STM32CubeCLT 1.22.0 (local image only, STM32 boards only). ST Arm Clang
generates byte-identical code to upstream clang for these libraries; GNU
Tools for STM32 14.3 measures the same as Arm GCC in all but two cells. ISR
stress with both ST compilers and the Omax preset (27 runs): 0 errors,
control caught. gcc and clang are
within ±4 % on the M4 and M7; on the M0+ clang is 24 % slower because it
turns every atomic load and store on ARMv6-M into a library call. ST's Omax
preset gains 2-6 % over clang `-O3`, still behind gcc `-O3`:
[reports/2026-11-12-compilers-stm32.md](reports/2026-11-12-compilers-stm32.md).
On all six boards (2026-11-16, adding Arm Toolchain for Embedded 23.1 and
the Zephyr SDK's GCC 14.3): Zephyr's GCC measures like Arm GCC, ATfE like
upstream clang, and clang-family code is 2-5 % slower for single bytes on
the M33/M4/M7 and 20-24 % slower on both M0+ boards (atomics as library
calls on ARMv6-M); 0 errors in every run:
[reports/2026-11-16-compilers-six-boards.md](reports/2026-11-16-compilers-six-boards.md).
Five C libraries' `memcpy`/`memmove`/`memset`/`memcmp` (2026-11-17): newlib,
newlib-nano and Zephyr's picolibc copy equally fast on the M33/M4/M7;
on the M0+ Zephyr's picolibc is up to 59 % slower for 64 bytes, LLVM libc
slightly faster, and ATfE's size-built picolibc 3-5 times slower; up to 17
library configurations' block numbers move by more than 5 %:
[reports/2026-11-17-c-libraries.md](reports/2026-11-17-c-libraries.md).

</details>

<details id="what-the-numbers-say" markdown="1">
<summary><strong>What the numbers say</strong>: single bytes, blocks, zero-copy, correctness</summary>

- **Single bytes:** on the nRF5340 one push or pop takes 17 to 307 cycles,
  depending on the library. The general stream APIs (FreeRTOS stream
  buffer, embassy-sync Pipe, bbqueue) need about 155–310 there, because one
  byte goes through several calls and `memcpy`. lwrb needed 218 / 215 there
  up to v3.3.0; v3.4.0 has functions for one byte (55 / 58).
- **Blocks:** the libraries that copy with `memcpy` (<!-- v:blocks -->Zephyr
  ring_buf, RT-Thread, DNedic lockfree, lwrb, the
  FreeRTOS stream buffer, Mbed CE, the Rust stream buffers<!-- /v -->) need 2.5–6
  cycles per byte at 64 bytes on the M4, M7 and M33, about 10–15 on the
  M0+; the ones that copy element by element 6–130.
- **Zero-copy (DMA):** <!-- v:zero-copy -->pxq, lwrb, Zephyr ring_buf and bbqueue<!-- /v --> have such an API. Its cost is fixed per transfer,
  independent of the number of bytes.
- **Correctness:** every library that is interrupt-safe in the configuration
  its documentation asks for showed 0 errors in the ISR stress test. The
  twelve atomics-based libraries checked with GenMC pass under the C11 memory
  model (diffstorm after its fix; pxq in its atomics build only), so they are
  also correct between two cores within the test's bounds.
  The diffstorm defects were found by GenMC and a targeted reproducer, not
  by SPSC stress testing, and reported to the maintainer on 2026-11-08.

</details>

<details id="concurrency-modes-what-each-library-promises" markdown="1">
<summary><strong>Concurrency modes</strong>: what each library promises for more than one producer or consumer, and the stress results</summary>

All results above are for one producer and one consumer (SPSC). From the
libraries' own documentation, read at their pins (2026-12-04; what each
reading means: [method](site/content/method.md#capabilities); the places,
file and line, in `page/capabilities.json` of each library under [`libs/`](libs/); library by library,
with overwrite, blocking calls, element types and zero-copy too: the
[capability matrix](https://verified-libs.org/capabilities.html)):

| Library | SPSC | More than one producer or consumer |
|---|---|---|
| pxq ⚠ | yes | `Topology::MPSC`, `SPMC`, `MPMC` (interrupts masked around push and/or pop; one core), producer reservations (1.5.0); for two cores `Topology::CrossCore<...>` with a lock that excludes the other core (1.7.0), its `CrossCore<SPSC<>>` form 0 errors on the Pico 2's two cores (2026-12-04) [N7], timed in benchmark version 2 as a configuration of its own (the speed table above); its MPSC and SPMC forms with `OneCoreLock` (the several producers, or consumers, on one core) timed as modes of that row, in the comparison page's MPSC and SPMC views |
| RIOT tsrb | yes | every operation disables interrupts, so several producers/consumers on one core |
| wizard97 + PRIMASK macros | yes | all public methods atomic (interrupts masked), one core |
| ETL | `queue_spsc_atomic`, `queue_spsc_isr`, `queue_spsc_locked`, `queue_lockable` (the user's lock; here interrupts off) | another configuration: `queue_mpmc_mutex`, for threads (a spin lock, so not for interrupts), a row of its own, timed in benchmark version 2 (one caller at a time) except on the Cortex-M0+, where its spin lock does not build. GenMC with 2 producers + 1 consumer and 1 producer + 2 consumers: **pass**, and a no-lock control fails ([GenMC](verify/genmc/README.md)) |
| FreeRTOS stream buffer | yes | no; its documentation: only with the application's own lock, each write or read inside a critical section with a block time of 0, "in single core or SMP kernel"; timed so, on one core, as its MPSC, SPMC and MPMC modes, in the comparison page's views of them |
| lwrb | yes | no; its documentation: only with the application's own lock (`docs/user-manual/thread-safety.rst:37-48`); timed so (a PRIMASK lock around every write and read, one core) as its MPSC, SPMC and MPMC modes, in the comparison page's views of them |
| Zephyr ring_buf | yes | no; its documentation: only with the application's own lock (a mutex around the calls) |
| DNedic lockfree, heapless | yes | another class or type, `mpmc::Queue`: in the table below |
| <!-- v:spsc-only -->QP LFRB, micoring, diffstorm, rigtorp, polycratia, rt-spsc, moodycamel, bbqueue<!-- /v --> | yes | no; several say explicitly that two producers corrupt them |
| Embedded Artistry | threadsafe: yes; basic: not stated | threadsafe: no (one producer and one consumer); basic: not stated |
| Contiki-NG ringbuf | put and get "safe to call ... from an interrupt" | not stated |
| Mbed CE CircularBuffer | "Interrupt safe" (every call in a critical section) | not stated |
| Arduino | RingBufferN as shipped: not for an interrupt and a task (ArduinoCore-API #195); SafeRingBufferN: its calls inside `synchronized` | not stated |
| embassy-sync Pipe | executors and interrupts (`CriticalSectionRawMutex`) | another class: `channel::Channel`, "an MPMC channel", not measured |
| AndersKaloer, RT-Thread, Nordic nrf_ringbuf | not stated | not stated |

Stress with several producers or consumers on one core
([`rb-mp-stress`](firmware/rb-mp-stress/)): two interrupts at different
priorities, where B preempts A, are the two producers (MPSC) or the two
consumers (SPMC), and the main loop is the other side. Each consumer
checks the order of the values it takes: in MPSC each producer's values in
their own sequence, exactly; in SPMC each next value 1 to 127 ahead of the
last, which does not see a reorder of more than 128 places
([change log](site/content/method.md#log-2026-12-09-spmc-order-check)).
After the run every value must have been taken exactly as often as it was
put. On 2026-12-01/02
on all six boards (the campaign at the updated pins, five hours per
board), up to 1 million values per library and run, four interrupt rates;
at the two slowest every run aims the interrupts at the push and pop and
records where they landed. A run is valid when the control was caught in
it: 464 of 466 runs (H723 196, G474 83, Pico 2 92, G0B1 43, nRF5340 23 of
25, SAM D20 27; [report](reports/2026-12-02-rb-campaign.md)). On
2026-11-22 (the re-run with lwrb v3.4.0) it was 322 of 324 runs
([report](reports/2026-11-22-lwrb-v3.4.0-rerun.md), with the coverage per
board), and the publication re-run of 2026-11-19/20 gave the same counts
with the same images
([report](reports/2026-11-20-publication-rerun.md)). The campaign before
it, 13 hours per board with half the slow-rate runs aimed, had 750 valid
runs of 850 and no errors either
([report](reports/2026-11-18-mp-campaign-coverage.md)).

The control was caught in every run with aimed interrupts (224 of 224) and
in 240 of 242 with random ones at the two faster rates; the two where it
was not caught (nRF5340, MPSC, the slower of those two rates, code in
flash) are not counted. The same two entries of the rotation missed it on
2026-11-22 (156 of 156 aimed, 166 of 168 random) and on 2026-11-19/20,
with other seeds. In the campaign of 2026-11-17/18 it was caught in 210 of 210
aimed runs and 540 of 640 random ones; the 100 where it was not caught
all had random interrupts at the slower rates, which is why those rates
are aimed now.

On 2026-12-09 the same test ran on all six boards with the lock forms of
lwrb (a PRIMASK lock around every write and read) and of the FreeRTOS
stream buffer (every send and receive inside a critical section), and on the Pico 2
with pxq's `Topology::CrossCore` with `OneCoreLock` (its two producers,
or two consumers, on one core, the other side on the other core). A run
is valid by the same rule, with the same order check. The runs' records
are not in this release:
the counts per library, board and mode are in the test's summaries
([records/campaign/mp-2026-12-09](records/campaign/mp-2026-12-09/)).
On the nRF5340 the FreeRTOS form had 3 order errors in SPMC in one run
with its code in SRAM, each a step of more than 127 values by the slower
consumer, with no value lost or duplicated: false errors of the earlier
order check, its limit. Run again the same evening under the exact check
(tools v1.4.1), with lwrb's lock form beside it, it had legal steps of up
to 237 values and 0 errors
([records/campaign/mp-2026-12-09-seq](records/campaign/mp-2026-12-09-seq/));
the table below and the comparison page count that run. Runs in which a library
starved at the fastest interrupt rate are not valid by the test's rule
(the FreeRTOS form: 4 on the SAM D20, 2 on the nRF5340).

Each configuration's results, the newest campaign per board and mode, added
up over the boards (per board on the comparison page):

<!-- table:mp -->
| Configuration | MPSC | SPMC | MPMC |
|---|---|---|---|
| DNedic lockfree mpmc::Queue | **0** errors | **0** errors | **0** errors |
| embassy-sync Channel | **0** errors | **0** errors | **0** errors |
| FreeRTOS stream buffer in critical sections | **0** errors | **0** errors | **0** errors |
| heapless mpmc::Queue | **0** errors | **0** errors | **0** errors |
| lwrb + PRIMASK lock | **0** errors | **0** errors | **0** errors |
| pxq Topology::CrossCore MPMC, LDREX/STREX lock | **0** errors (two cores) | **0** errors (two cores) | **0** errors (two cores) |
| pxq Topology::CrossCore MPMC, SIO spinlock | **0** errors (two cores) | **0** errors (two cores) | **0** errors (two cores) |
| pxq Topology::CrossCore MPSC reserve/commit, LDREX/STREX lock | **0** errors (two cores) | – | – |
| pxq Topology::CrossCore MPSC reserve/commit, SIO spinlock | **0** errors (two cores) | – | – |
| pxq Topology::CrossCore MPSC, LDREX/STREX lock | **0** errors (two cores) | – | – |
| pxq Topology::CrossCore MPSC, OneCoreLock | **0** errors (two cores) | – | – |
| pxq Topology::CrossCore MPSC, SIO spinlock | **0** errors (two cores) | – | – |
| pxq Topology::CrossCore SPMC, OneCoreLock | – | **0** errors (two cores) | – |
| pxq Topology::MPMC | **0** errors | **0** errors | **0** errors |
| pxq Topology::MPSC | **0** errors | – | – |
| pxq Topology::MPSC, reserve/commit | **0** errors | – | – |
| pxq Topology::SPMC | – | **0** errors | – |
| RIOT tsrb | **0** errors | **0** errors | – |
<!-- /table:mp -->

Each library is tested only in the modes it documents. ETL
`queue_mpmc_mutex` is not in this test: it locks with a spin lock
(`etl::mutex`, GCC `__sync` builtins), so an interrupt that tries to take
the lock while the code it preempted holds it waits forever on one core.
It is made for threads under an OS, not for interrupts.

</details>

<details id="building-bare-metal-first-try-usability" markdown="1">
<summary><strong>Building bare-metal</strong>: 8 of the first 19 configurations needed extra work</summary>

8 of the first 19 configurations needed extra work to build for a
bare-metal Cortex-M33: missing includes in headers, a CubeMX `main.h`, POSIX
`nanosleep`, exceptions required, heap via `operator new`, ISR safety only
via CMake or user macros. Details per library:
[benchmark README](firmware/nrf5340-rb-bench/README.md#building-each-library-bare-metal-first-try-usability).

</details>

<details id="first-results-outside-the-tables" markdown="1">
<summary><strong>First results outside the tables</strong>: two cores, DMA, C libraries, compilers, Nordic</summary>

Run once or on some of the boards; each report says what it covers.

- **Across the two cores of the nRF5340** (application ↔ network core):
  [report](reports/2026-11-17-nrf5340-cross-core.md).
- **DMA as the producer** through the zero-copy API, on the NUCLEO-G474RE
  and NUCLEO-H723ZG (with and without the data cache):
  [report](reports/2026-11-17-dma-producer.md).
- **Other C libraries** (`memcpy` from newlib, picolibc and LLVM libc) on
  all six boards: [report](reports/2026-11-17-c-libraries.md).
- **Four compilers** on all six boards:
  [report](reports/2026-11-16-compilers-six-boards.md).
- **Nordic `nrf_ringbuf`** (nRF5 SDK 17.1.1; its licence allows Nordic
  chips only, so nRF5340 only): on the comparison page.

</details>

<details id="not-covered-yet" markdown="1">
<summary><strong>Not covered yet</strong></summary>

- At the published commit: ISR stress runs of the zero-copy API on the
  nRF5340, the G0B1 and the SAM D20, and runs with the code in SRAM on the
  nRF5340 and the G0B1 (the five hours of the re-run did not reach them;
  earlier campaigns had them).
- DMA as the producer on the other four boards; vendor toolchains other
  than ST's.
- Model checking of heapless `mpmc` (Rust; heapless no longer calls it
  lock-free [N9]) between threads or cores. DNedic's `mpmc::Queue` is
  model-checked (2026-11-12, above); until 2026-12-01 this list named it.
- More ring-buffer libraries; a suggestion is welcome (see the
  [README](README.md#suggest-a-library)).
- Repetitions outside the project, of every library (the owner's pxq, ⚠,
  included).

</details>
