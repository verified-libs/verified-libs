# Results

Six kinds of library are tested so far. Each has its own results, method
and records; the numbers of one kind are not compared with another's.
The kinds are in the order they were added.

## Embedded ring buffers

- **What is measured:** cycles per push and pop and per block, code size, an
  interrupt stress test in which a deliberately broken buffer must be
  caught, and model checks where a library promises lock-free concurrency.
- **Libraries:** 25 (counted by repository), in 101 configurations.
- **Boards:** 6.
- **Results:** [results page](../../RESULTS.md)
- **Method:** [method page](method.md)
- **Comparison page:** [Compare](compare.html)
- **Records:** [`records/`](../../records/README.md)
- **How to repeat:** [Reproduce](reproduce.md)

## CRC calculation

- **What is measured:** cycles of one call that computes a CRC, for messages
  of 1 to 1024 bytes, with the cache off and on, and the bytes of flash and
  RAM it takes; by libraries that compute the CRC in software and, on the
  boards that have one, by the board's CRC unit as a row beside them. Every
  call's result is checked against a reference.
- **Libraries:** 9, in 44 configurations, for 3 CRCs.
- **The board's CRC unit:** on 4 boards, driven by our code (not a library), a row beside the libraries.
- **Boards:** 6.
- **Results:** [results page](results-crc.md)
- **Method:** [method page](method-crc.md)
- **Comparison page:** [Compare](compare-crc.html)
- **Records:** [`records/crc`](../../records/README.md)
- **How to repeat:** [Reproduce, "The CRC records"](reproduce.md#the-crc-records)

## Fixed-block memory pools

- **What is measured:** cycles of alloc and free of one block size (32
  blocks of 32 bytes) in six scenarios and of creating the pool, with the
  cache off and on, and the bytes of flash and RAM it takes; every call is
  checked on the board. Measured in one context. Use from interrupts is
  tested in a series of its own, the concurrency series: an interrupt at
  every cycle of a call, with controls that must be caught.
- **Libraries:** 12, in 18 configurations, and a row of ours (not a library).
- **Boards:** 6.
- **Results:** [results page](results-pools.md)
- **Method:** [method page](method-pools.md)
- **Comparison page:** [Compare](compare-pools.html)
- **Records:** [`records/pools`](../../records/README.md)
- **How to repeat:** [Reproduce, "The pools records"](reproduce.md#the-pools-records)

## Software timers

- **What is checked:** whether a library that keeps many one-shot alarms
  on one hardware timer keeps its documented promises when an interrupt
  comes at every cycle of a start or a stop (the timer interrupt running
  the expiry, or starting and stopping alarms itself), and what it does
  where it promises nothing; every point is classed from the library's
  own documentation. Virtual time: nothing here says how accurate a timer
  is.
- **Libraries:** 9, in 9 configurations, and rows of ours (not libraries).
- **Boards:** 6.
- **Results:** [results page](results-timers.md)
- **Method:** [method page](method-timers.md)
- **Comparison page:** [Compare](compare-timers.html)
- **Records:** [`records/timers-isr`](../../records/README.md)
- **How to repeat:** [Reproduce, "The timers records"](reproduce.md#the-timers-records)

## Protocol Buffers encoders and decoders

- **What is measured:** for five messages a device would use, the flash,
  RAM and stack of libraries that encode and decode Protocol Buffers
  without a heap, and the cycles of an encode and of a decode followed by
  a read of every field, with the cache off and on; on the boards, the
  host tests' cases, guard words around every buffer and a read check,
  with two broken controls that must be caught.
- **Libraries:** 4, and a reference of ours (not a library).
- **Boards:** 6.
- **Results:** [results page](results-protobuf.md)
- **Method:** [method page](method-protobuf.md)
- **Comparison page:** [Compare](compare-protobuf.html)
- **Records:** [`records/protobuf`](../../records/README.md)
- **How to repeat:** [Reproduce, "The Protocol Buffers records"](reproduce.md#the-protocol-buffers-records)

## Cryptographic primitives

- **What is measured:** whether each implementation gives the published answers (known-answer test vectors), the
  cycles of a hash, or of sealing and opening a message, at several lengths, and the bytes of flash and RAM.
- **What is not measured:** whether the time taken depends on the data or the key.
- **Libraries:** 21, in 57 configurations (SHA-256, ChaCha20-Poly1305, AES-GCM, AES-CCM); 5 more are supported, not tested.
- **Boards:** 6.
- **Results:** [results page](results-crypto.md)
- **Method:** [method page](method-crypto.md)
- **Comparison page:** [Compare](compare-crypto.html)
- **How to repeat:** [Reproduce, "The cryptographic primitives' records"](reproduce.md#the-cryptographic-primitives-records)

The counts are written from the data by
[`site/kinds_page.py`](../kinds_page.py); the site is not built if this
page and the data disagree.
