# Results

Benchmark and test results of embedded C, C++ and Rust libraries on Cortex-M
microcontroller boards. Six kinds of library so far; the numbers of one kind
are not compared with another's.

## Embedded ring buffers

- **Measured:** cycles per push, pop and block, and code size.
- **Tested:** by an interrupt stress test, and by model checks where a library
  promises lock-free concurrency.
- **Libraries:** 19 (counted by repository), in 58 configurations, on 6 boards.
- **Pages:** [comparison](compare.html), [results](../../RESULTS.md),
  [method](method.md), [`records/`](../../records/README.md),
  [how to repeat](reproduce.md).

## CRC calculation

- **Measured:** the cycles of one call, for messages of 1 to 1024 bytes, with
  the cache off and on; flash and RAM.
- **Tested:** every call's result against a reference.
- **Libraries:** 8, in 39 configurations, for 3 CRCs, on 6 boards.
- **The board's CRC unit:** on 4 boards, driven by our code (not a library).
- **Pages:** [comparison](compare-crc.html), [results](results-crc.md),
  [method](method-crc.md), [`records/crc`](../../records/README.md),
  [how to repeat](reproduce.md#the-crc-records).

## Fixed-block memory pools

- **Measured:** the cycles of alloc and free in six scenarios and of creating
  the pool (32 blocks of 32 bytes), in one context, with the cache off and
  on; flash and RAM.
- **Tested:** every call's result, and use from interrupts, with an interrupt
  at every cycle of a call.
- **Libraries:** 10, in 16 configurations, on 6 boards, and a row of ours (not a library).
- **Pages:** [comparison](compare-pools.html), [results](results-pools.md),
  [method](method-pools.md), [`records/pools`](../../records/README.md),
  [how to repeat](reproduce.md#the-pools-records).

## Software timers

- **Tested:** whether a library that keeps many one-shot alarms on one
  hardware timer keeps its documented promises when an interrupt comes at
  every cycle of a start or a stop. The time is virtual: nothing here says how
  accurate a timer is.
- **Measured:** the cycles of a call, flash and RAM.
- **Libraries:** 11, in 15 configurations, on 6 boards, and rows of ours (not libraries).
- **Pages:** [comparison](compare-timers.html), [results](results-timers.md),
  [method](method-timers.md), [`records/timers-isr`](../../records/README.md),
  [how to repeat](reproduce.md#the-timers-records).

## Protocol Buffers encoders and decoders

- **Measured:** without a heap, for five messages: flash, RAM and stack, and
  the cycles of an encode and of a decode followed by a read of every field,
  with the cache off and on.
- **Tested:** valid and malformed input, on the host and on the boards, with
  guard words around every buffer and a read check.
- **Libraries:** 4, on 6 boards, and a reference of ours (not a library).
- **Pages:** [comparison](compare-protobuf.html),
  [results](results-protobuf.md), [method](method-protobuf.md),
  [`records/protobuf`](../../records/README.md),
  [how to repeat](reproduce.md#the-protocol-buffers-records).

## Cryptographic primitives

- **Tested:** whether each implementation gives the published answers
  (known-answer test vectors).
- **Measured:** the cycles of a hash, or of sealing and opening a message, at
  several lengths; flash and RAM.
- **Not measured:** whether the time taken depends on the data or the key.
- **Libraries:** 21, in 57 configurations (SHA-256, ChaCha20-Poly1305, AES-GCM, AES-CCM), on 6 boards; 5 more are supported, not tested.
- **Pages:** [comparison](compare-crypto.html), [results](results-crypto.md),
  [method](method-crypto.md),
  [how to repeat](reproduce.md#the-cryptographic-primitives-records).
