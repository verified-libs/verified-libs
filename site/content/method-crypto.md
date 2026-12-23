# Method: how the cryptographic primitives are tested

<!-- written by site/kinds_page.py: opening -->
The method of one of the six kinds of library so far ([all kinds](kinds.md));
the other kinds': [embedded ring buffers](method.md), [CRC
calculation](method-crc.md), [fixed-block memory pools](method-pools.md),
[software timers](method-timers.md) and [Protocol Buffers encoders and
decoders](method-protobuf.md).
<!-- end of opening -->

The first job of this kind is SHA-256: software implementations of it, each built with one set of its own options per
configuration, run against published known answers on the host and on six boards, with the cycles of a hash and the
bytes it takes. The numbers are on the [results page](results-crypto.md).

## What is not measured

This series does not measure whether the time taken depends on the data or the key; where a library says something
about its timing, its own words are quoted with their source.

These results say whether each implementation gives the published answers, and what it costs in cycles and bytes on
these boards. They are not a review of a library's security, and not a recommendation to use it.

Side channels, key handling and the use of a primitive in a protocol are not measured either.

## The libraries and configurations

A configuration is one library at the version named, built with one set of its own options, each named as the library
names it (for example Mbed TLS's MBEDTLS_SHA256_SMALLER, or RustCrypto sha2's compact soft backend). The options that
choose between a library's SHA-256 implementations on these cores are configurations of their own; an option that
exists only for some cores (wolfCrypt's Thumb-2 assembly, not on the Cortex-M0+) is declared for those boards only. Of
the options we found that the libraries permit on these boards, two are not measured: wolfCrypt's WOLFSSL_SMALL_STACK,
which moves working memory from the stack to the heap, and RustCrypto sha2's feature zeroize, which is off by default.
A configuration its use file declares for a board but that has no result there yet is shown as "supported, not tested".

## Known answers

The published answers are NIST's SHA-256 test vectors from the Cryptographic Algorithm Validation Program: the short
messages (65 vectors, 0 to 64 bytes), the long messages (64 vectors, up to 6.4 KB) and the Monte Carlo test (100
checkpoints of 1000 iterations each), used as published with NIST's attribution. Beside them, our own generated
messages, their digests from Python's hashlib: every length from 0 to 1024 bytes, then 4096 and 65536 bytes and 1 MiB.

On the host every configuration that can run there gets all of these in a 64-bit build and in a 64-bit build with the
address and undefined-behaviour sanitizers, and the C libraries in a 32-bit build too. For the Rust libraries the
sanitizers cover our test code and the C side of the call, not the library's own code. On the boards the short
messages, the first 10 Monte Carlo checkpoints and our messages from 0 to 200 bytes and at 1000, 4096 and 65536 bytes
run in the same image that is timed, so at the compiler and optimisation level of the numbers. The long messages do not
fit an image; our long lengths stand for them there.

Also checked, on the host and the boards: the same message fed in pieces (on the boards every length from 0 to 130
bytes in pieces of 1, 55, 56, 63, 64 and 65 bytes, and every two-piece split of 55, 56, 64, 119, 120 and 128 bytes)
gives the one-shot digest; an empty message, with a null pointer where the library documents that as allowed; a second
message on the same context, initialised again unless the library documents that it need not be; the message and the
digest at offsets 1, 2 and 3 from a word boundary. On the 64-bit host only, eight lengths from 2^29 bytes to 5 GiB,
where a message's length in bits or in bytes passes 32 bits, each in one call and in pieces of 1 MiB.

A configuration passes when every vector gives its digest; the count is shown per board, and for the host set by set.
The host's count is over seven sets: the three of NIST's, our generated lengths, the messages fed in pieces, the edge
cases and the large lengths (16 cases; 10 for WjCryptLib and wolfCrypt, whose calls take a 32-bit length, so that the
six lengths from 2^32 bytes up are given to them in pieces only). wolfCrypt's two Thumb-2 assembly configurations have
no count for the host: that code runs on the boards only, so its known answers are the boards' sets, a smaller set than
the host's, without the long messages and with nothing above 65536 bytes.

## Cycles

A hash of 0, 64, 1024 and 4096 bytes in one call, and of 4096 bytes fed in pieces of 64 bytes and of 1 byte, timed with
the cache off and on at eight placements of the code, as the other kinds are. At each placement an operation is called
32 times, a byte of the message changed between the calls, and the figure is the mean of the 32, less the cost of
reading the counter; each number is the range of these means over the placements. Cycles per byte is the difference
between a 4096-byte and a 64-byte hash, divided by the 4032 bytes between them, so that the fixed cost of starting and
finishing a hash is left out; taken at each placement, shown as the range over them.

Every image is run twice. On five of the six boards both runs give the same numbers. On the Pico 2, 568 of the
libraries' 1,728 means differ between the runs, all of them with the cache on, by at most 2.0 %; the tables show the
first run's, and the record holds both.

A library's constant table whose own section asks for an alignment stays on that boundary while the code moves with the
placement; here that is wolfCrypt's table of round constants on the STM32G0B1 and the SAM D20, in its six C
configurations, where it lies up to 28 bytes from where it would be had it moved with the code (its boundary is 32
bytes).

A hash fed in pieces is timed from the library's init call through its updates to its final call. A separate call that
clears or frees the context afterwards is not in it: `mbedtls_sha256_free` in Mbed TLS and `wc_Sha256Free` in
wolfCrypt. Both libraries' one-call functions make that call themselves, so there it is inside the time. orion clears
its context when the context is dropped. Its one-call function does that before it returns, and our streamed form drops
the context in the final call, so there it is inside the time in both forms. amosnier/sha-2 writes the digest to an
array named at its init call; our streamed form copies it from there in the final call, and that copy is inside the
time.

## Bytes

Flash and RAM are the bytes of the library and of our adapter for it in the image that is timed, counted from the
linker's list of what went into it: functions and constant tables in flash, objects in RAM, with the padding inside
them. Three things are left out:

- The C library's own functions, such as memcpy. Every image of a board holds the same ones, whichever library is in
  it.
- The adapter's table of its functions (40 bytes), which only the test program needs.
- Text strings. The linker merges those of the whole image, so they cannot be counted per library. On every board the
  image's strings are 5,289 bytes with orion, 3,554 and 3,564 with hmac-sha256's two configurations, and at most 88
  with any other.

The context is the size of the library's own context type. amosnier/sha-2 also needs a 32-byte array for the result,
which the caller names at `sha_256_init` and must keep until `sha_256_close`; it is not in the context's size.

The stack is the deepest a hash goes: 4096 bytes of the stack are painted before each timed operation is called once
more, and what is still painted after it was not used. The largest figure of the operations is shown, and "not
measured" where one goes at least that deep. A hash in one call has the library's context on the stack, so the context
is in the figure too. So are our own functions between the timer and the library: for amosnier/sha-2 on the nRF5340
they are 8 bytes of 336. BearSSL has no one-call function for SHA-256; ours calls its init, update and out functions
and holds its context.

## Each library's own words on timing

Quoted as the libraries say it, with the place; none of it was tested by this series.

<!-- table:crypto-timing -->
| Library | Its own words | Where |
|---|---|---|
| amosnier/sha-2 | nothing found | 3 files searched, listed below |
| BearSSL | "BearSSL aims for constant-time implementations for all algorithms, or at least all implementations used by default." | https://www.bearssl.org/constanttime.html, read 2026-12-21 (the project's website, not a file at the pin) |
| hmac-sha256 | "Constant-time verification to prevent timing attacks" (about HMAC verification (HMAC::verify), not SHA-256) | README.md:11 (hmac-sha256 1.1.17) |
| Mbed TLS | "Mbed TLS provides limited protection against timing attacks. ... We are only aiming to provide protection against publicly documented attack techniques. ... Mbed TLS is moving towards a model of fully timing-invariant code, but has not reached this point yet." | SECURITY.md:57-65 at v3.6.8 |
| orion | "Constant-time execution tests can be found at orion-dudect and orion-sidefuzz. The generated machine code is verified constant-time in CI with cargo-checkct on a set of targets." (about the crate, not SHA-256 alone; the CI targets are x86_64-unknown-linux-gnu, aarch64-unknown-none and thumbv7em-none-eabihf ("supported"), and thumbv7m-none-eabi, thumbv6m-none-eabi and riscv32imac-unknown-none-elf ("best-effort": a failure does not stop the CI job); its cargo-checkct drivers name no SHA-2 function) | README.md:70 (orion 0.18.2) |
| RustCrypto sha2 | nothing found | 9 files searched, listed below |
| WjCryptLib | nothing found | 4 files searched, listed below |
| wolfCrypt | "CI server was expanded with a very “quiet” machine that can support multiple ContantTime tests ensuring ongoing mitigation against side-channel timing based attacks. Algorithms being assessed on this machine are: AES-CBC, AES-GCM, CHACHA20, ECC, POLY1305, RSA, SHA256, SHA512, CURVE25519." (from the release notes of 5.3.0 (May 2022), about the project's own tests; the SHA-256 sources and headers say nothing on timing) | ChangeLog.md:3514 at v5.9.6-stable |

What was searched, in the version tested:

- amosnier/sha-2, at 565f650, for "timing", "constant-time", "constant time", "side-channel", "side channel": `README.md`, `sha-256.c`, `sha-256.h`
- RustCrypto sha2, sha2 0.11.3, for "timing", "constant-time", "constant time", "side-channel", "side channel": `README.md`, `CHANGELOG.md`, `src/lib.rs`, `src/block_api.rs`, `src/consts.rs`, `src/sha256.rs`, `src/sha256/soft.rs`, `src/sha256/soft/unroll.rs`, `src/sha256/soft/compact.rs`
- WjCryptLib, at ea5d188 (Version_3.1.0), for "timing", "constant-time", "constant time", "side-channel", "side channel": `ReadMe.md`, `ChangeLog.md`, `lib/WjCryptLib_Sha256.c`, `lib/WjCryptLib_Sha256.h`
<!-- /table:crypto-timing -->

## Change log

<details id="change-log" markdown="1">
<summary><strong>Change log</strong>: what changed in this kind's method, newest first; the changes that concern every kind are on the <a href="method.html#change-log">ring buffers' method page</a></summary>

- <span id="log-2026-12-23-built-and-timed"></span>**2026-12-23, What was built and timed is shown for every
  configuration.** The notes in the configurations' own files, for instance which options are off, what was left out and
  what a timed call does not include, now stand on the [results page](results-crypto.md) under "What was built and timed",
  and folded at each row of the comparison. No number moved.
- <span id="log-2026-12-22-first-series"></span>**2026-12-22, The first series.**
    - SHA-256: 18 configurations of 8 libraries on six boards (16 on the two Cortex-M0+), each against the known
      answers on the boards and, but for wolfCrypt's two assembly configurations, on the host.

</details>
