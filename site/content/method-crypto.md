# Method: how the cryptographic primitives are tested

SHA-256, ChaCha20-Poly1305 and AES-GCM libraries in C and Rust, run against published test vectors on the host and on
up to six Cortex-M microcontroller boards, with the cycles, flash, RAM and stack each takes.

This series does not measure whether the time taken depends on the data or the key; where a library says something
about its timing, its own words are quoted with their source.

These results say whether each implementation gives the published answers, and what it costs in cycles and bytes on
these boards. They are not a review of a library's security, and not a recommendation to use it.

<!-- written by site/kinds_page.py: opening -->
<!-- end of opening -->

Numbers: [results](results-crypto.md), [comparison](compare-crypto.html).

## <span id="the-libraries-and-configurations"></span>What is measured

A configuration is one library at the version named, built with one set of its own options, each named as the library
names it. An option that exists only for some cores (wolfCrypt's Thumb-2 assembly, not on the Cortex-M0+) is shown for
those boards only. "Supported, not tested": no result on that board yet. Every row is a library's own code on the
processor core; the AES-GCM unit of the nRF5340 is not used.

The comparison's filter "Build": "the library's default" is the library's own choice of code; "with options of its own"
has one or more of its options set, not counting one that only says which of its parts to build; "one of the library's
implementations" is a row of a library that has several and leaves the choice to the caller. A library that lets you
choose its licence stands under each of them in the filter "Licence".

| | SHA-256 | ChaCha20-Poly1305 | AES-GCM |
|---|---|---|---|
| Timed in one call | a hash of 0, 64, 1024 and 4096 bytes | sealing and opening 0, 64, 1024 and 4096 bytes | the same with a 128-bit key; 4096 bytes also with a 256-bit key, where the library takes one |
| Timed in pieces | 4096 bytes in pieces of 64 bytes and of 1 | sealing 4096 bytes in pieces of 64, where the library has a streamed form | the same |
| Fixed | | nonce 12 bytes, additional data 12, tag 16 | the same |
| Key setup | | timed apart where the library has one of its own, else in each call | the same, for both key lengths |
| Calls per figure | 32 | 32; above 64 bytes 8 | the same; 2 where the first call takes more than 16,777,216 cycles |

## Cycles

Each configuration has firmware images of its own, at eight placements of the code, with the cache off and on
([as for the ring buffers](method.md#benchmark)). A number on the pages is the range over the placements of the mean of
the calls, less the cost of reading the counter, from the first of two passes. A byte of the message changes between
calls. Cycles per byte is the difference between 4096 and 64 bytes, divided by 4032, which leaves out the fixed cost.

What is inside a timed call beside the library's own (a copy, a clearing of the context) is named per configuration on
the [results page](results-crypto.md), "What was built and timed". wolfCrypt's table of round constants keeps its 32-byte
boundary while the code moves: on the two Cortex-M0+ boards, in its six C configurations of SHA-256, it lies up to 28
bytes from where it would be had it moved too.

On five of the six boards both passes give the same numbers. On the Pico 2 they differ, with the cache on:

| Pico 2, cache on | Means that differ | By at most |
|---|---|---|
| SHA-256 | 554 of 1,728 (cache on and off) | 2.4 % |
| ChaCha20-Poly1305 | 843 of 1,088 | 11.4 % for a key setup, 2.9 % for 0 and 64 bytes, 0.7 % for 1024 and 4096 |
| AES-GCM | 1,289 of 1,376 | 7.5 % for a key setup, 3.0 % for 0 and 64 bytes, 0.4 % for longer messages |

## Bytes

Flash and RAM are the bytes of the library and of our adapter in the image that is timed, from the linker's list:
functions and constant tables in flash, objects in RAM, with the padding inside them. Left out are the C library's
functions, such as memcpy, the same in every image of a board; the adapter's table of its functions (40 bytes); and text
strings, which the linker merges for the whole image. The image's strings, in bytes:

| | Named libraries | Any other, at most |
|---|---|---:|
| SHA-256 | orion 5,289; hmac-sha256 3,554 and 3,564 | 88 |
| ChaCha20-Poly1305 | orion 5,281; kevy-crypto 3,635; rust-bitcoin 3,619; RustCrypto 3,550 | 73 |
| AES-GCM | RustCrypto aes-gcm 3,657 and 3,683 | 86 |

The context is the size of the library's own context type. amosnier/sha-2 also needs a 32-byte array of the caller's.

The stack is the deepest an operation goes: 4096 bytes (SHA-256) or 8192 (the two others) are painted before the call, and
what is still painted after it was not used. The largest figure is shown, or "not measured" where one goes at least that
deep. A context the call holds is in it, and so are our own functions before the library (8 bytes of 336 for
amosnier/sha-2 on the nRF5340 DK).

## Compiler flags

All C code is compiled with `-O2`; the libraries' and our adapters' without `-ffreestanding` in our tools from v1.21.41 on,
and with it before ([what the flag does](method.md#toolchain)). Rust code never has it, the rest of the test program
always. The flag cost Mbed TLS most.

On 2026-12-25 the C rows of the NUCLEO-G0B1RE and the SAM D20 Xplained Pro, the two Cortex-M0+ boards, are from builds with
the flag, those of the four other boards from builds without it. A library's own page shows both in one table.

## <span id="known-answers"></span>What is checked, and what a pass means

| | Published answers | Our own messages, answers from |
|---|---|---|
| SHA-256 | NIST's Cryptographic Algorithm Validation Program (CAVP), used as published: 65 short messages (0 to 64 bytes), 64 long ones (up to 6.4 KB), the Monte Carlo test (100 checkpoints of 1000 iterations) | Python's hashlib |
| ChaCha20-Poly1305 | the examples of RFC 8439, Project Wycheproof (Apache-2.0) | OpenSSL, first checked against every valid published case it takes |
| AES-GCM | NIST CAVP, Project Wycheproof | OpenSSL, checked in the same way |

A configuration passes when every vector gives its answer. What a library does not take by its own documentation is named
under the host's table and is in no count. C that the standard does not define is noted at the library; with every answer
right, it does not count against the known answers.

**On the host** each configuration runs in a 64-bit build, plain and with the address and undefined-behaviour sanitizers,
and the C libraries in a 32-bit build too. For Rust the sanitizers cover our test code and the C side of the call, not the
library's own code.

**On the boards** a smaller set runs in the image that is timed. It can see a fault of the compiler that the host cannot,
and once did: Mbed TLS with MBEDTLS_NO_64BIT_MULTIPLICATION
([GCC PR 119417](https://gcc.gnu.org/bugzilla/show_bug.cgi?id=119417)).

<details id="the-sets-sha-256" markdown="1">
<summary><strong>SHA-256, set by set</strong>: the lengths and pieces on the host and on the boards</summary>

| Set | Host | Boards |
|---|---|---|
| published | all | the short messages, the first 10 Monte Carlo checkpoints; the long ones do not fit an image |
| our lengths | 0 to 1024 bytes, 4096, 65536, 1 MiB | 0 to 200 bytes, 1000, 4096, 65536 |
| fed in pieces | gives the one-call digest | 0 to 130 bytes in pieces of 1, 55, 56, 63, 64 and 65; every two-piece split of 55, 56, 64, 119, 120 and 128 |
| edge cases | an empty message, with a null pointer where documented; a second message on the same context; message and digest 1, 2 and 3 bytes off a word boundary | the same |
| large lengths | eight from 2^29 bytes to 5 GiB, in one call and in pieces of 1 MiB: 16 cases, 64-bit build only | |

</details>

WjCryptLib and wolfCrypt take a 32-bit length, so they get the six lengths from 2^32 bytes up in pieces only: 10 large
cases, not 16. wolfCrypt's two Thumb-2 assembly configurations run on the boards only: no long messages, and nothing above
65536 bytes.

## ChaCha20-Poly1305

To seal is to encrypt a message and make a tag over it and the additional data; to open is to check the tag and decrypt.

<details id="the-sets-chacha20-poly1305" markdown="1">
<summary><strong>ChaCha20-Poly1305, set by set</strong>: the messages and changes on the host and on the boards</summary>

| Set | Host | Boards |
|---|---|---|
| published | RFC 8439's examples, Wycheproof; its 14 cases near the end of the 32-bit block counter where the library's ChaCha20 takes a start counter | Wycheproof's 135 edge cases |
| our messages | message and additional data of every length from 0 to 200 bytes, a message of 4096 | messages of 0 to 80, 256 and 1024 bytes, additional data of 0 to 80 |
| forms | in place, in separate buffers, in pieces, each where documented; "in place, opened" where only that is | the same; in pieces: sealed, 0 to 80 bytes |
| changed | each bit of the tag; one bit in every byte of the ciphertext, the additional data, the nonce and the key | each of the tag's 128 bits, each refused, after which the right tag must be accepted |
| lengths of the tag | shorter tags, where the library takes them; inputs of 0 to 15 bytes where a call takes ciphertext and tag as one | |
| pointer offsets and repeated calls | pointers moved by 1 to 3 bytes; several messages on one key setup with a refused one between; no pointer for an empty message or empty additional data, where documented | |

</details>

**A refused tag.** What then stands in the output is recorded. Where the library documents what is left there, the case
passes only if that is what we see; where it says nothing, what we saw is shown and not judged. Refusing is not timed.

**Who compares the tag.** Where a library leaves it to the caller, our adapter compares all 16 bytes, without stopping at
the first that differs, inside the time of opening.

**Buffers.** Timed in separate buffers where the library documents that, else in place; the copy that needs is outside
the time.

What each library says, with the place:

<!-- table:crypto-words-chacha20-poly1305 -->
<!-- /table:crypto-words-chacha20-poly1305 -->

Each library's own words on timing; none of it was tested by this series:

<!-- table:crypto-timing-chacha20-poly1305 -->
<!-- /table:crypto-timing-chacha20-poly1305 -->

## AES-GCM

A refused tag, who compares the tag and the buffers are as for ChaCha20-Poly1305.

<details id="the-sets-aes-gcm" markdown="1">
<summary><strong>AES-GCM, set by set</strong>: the messages and key lengths on the host and on the boards</summary>

| Set | Host | Boards |
|---|---|---|
| published | CAVP, and Wycheproof with nonces for which the counter wraps, short and long nonces and changed tags; every key length the configuration has as built: 128, 192 and 256 bits, or fewer | Wycheproof's 75 cases for keys of 128 and 256 bits that are not its random ones |
| our messages | keys of 128 and 256 bits; also a message of 1,048,584 bytes | keys of 128 and 256 bits |
| the 32-bit block counter | 279 messages around its wrap, keys of 128, 192 and 256 bits; it wraps in 189. Answers from a second implementation of ours that agrees with OpenSSL | |
| changes, shorter tags, pointer offsets, repeated calls | as for ChaCha20-Poly1305 | each of the tag's 128 bits |

</details>

**Tables.** Each row says where its AES tables lie. Tables in flash are read from there while the code runs, so the cache can
change their time. Tables in RAM count as RAM, or as context where every key has its own; those a library makes at the
start are made before anything is timed. A configuration also names its choice for GHASH, the tag's calculation. Its flash
is that of a build that takes 128- and 256-bit keys, unless it has 128 bits only.

**Long calls.** Cifra seals 4096 bytes on the SAM D20 in about 187 million cycles with the cache on, 3.9 seconds. The two
Cortex-M0+ boards count with 24 bits, up to 16,777,216 cycles. An interrupt counts how often the counter starts again; each
time adds 31 to 34 cycles, about 0.0002 %. We tried it with a loop of known length, at 1,120 lengths on each board: none was
counted wrong. No call of the two other jobs there was longer than 2,713,920 cycles. A call that may pass 4,294,967,295
cycles, the most our program can count, says "not timed".

What each library says, with the place:

<!-- table:crypto-words-aes-gcm -->
<!-- /table:crypto-words-aes-gcm -->

Each library's own words on timing; none of it was tested by this series:

<!-- table:crypto-timing-aes-gcm -->
<!-- /table:crypto-timing-aes-gcm -->

## What differs per board

- The Pico 2's two passes (above), and the counter of the two Cortex-M0+ boards ([long calls](#aes-gcm)).
- What the cache switch covers and the flash wait states: [the CRC method](method-crc.md#what-differs-per-board).

## What is not measured

- Whether the time taken depends on the data or the key.
- Side channels, key handling and the use of a primitive in a protocol.
- Two options the libraries permit on these boards: wolfCrypt's WOLFSSL_SMALL_STACK, which moves working memory from the
  stack to the heap, and RustCrypto sha2's feature zeroize, off by default.

## The comparison page's score

For each value with a weight, a row gets the smallest value shown divided by its own; the score is the weighted
mean of these, times 100, to one decimal. The cycles are ranges, so the score is one too: its low end uses the
row's upper ends, its high end the row's lower ends, both against the smallest lower end shown. Bytes are exact.
The rows are ordered by the high end, ties by name. "Overlaps above" marks a score not told apart from the one
above it, judged before rounding.

A row without results on the board has no score and stands last. The known answers, language, licence and the API are not
in it.

## Each library's own words on timing

For SHA-256, quoted as the libraries say it, with the place; none of it was tested by this series.

<!-- table:crypto-timing -->
<!-- /table:crypto-timing -->

## Change log

<details id="change-log" markdown="1">
<summary><strong>Change log</strong>: what changed in this kind's method, newest first; the changes that concern every kind are in the <a href="changes.html">change log</a></summary>

- <span id="log-2026-12-25-aes-gcm"></span>**2026-12-25**: [AES-GCM](#aes-gcm) beside the two others, on all six boards but for wolfCrypt's Thumb-2 assembly
  (four) and Mbed TLS with its tables in RAM (five). Every known answer is given. No other number moved.
- <span id="log-2026-12-25-measured-again"></span>**2026-12-25**: SHA-256 and ChaCha20-Poly1305 in C measured again without `-ffreestanding` on the four boards that
  are not Cortex-M0+. Mbed TLS (4,096 bytes): 41 to 68 % fewer cycles to seal, 2 to 34 % fewer to hash, flash 96 to 496
  bytes smaller. The others: from 9 % fewer to 10 % more cycles, flash from 240 bytes smaller to 72 larger.
- <span id="log-2026-12-24-freestanding"></span>**2026-12-24**: the compiler flag `-ffreestanding` is described ([compiler flags](#compiler-flags)). No number changed.
- <span id="log-2026-12-23-chacha20-poly1305"></span>**2026-12-23**: [ChaCha20-Poly1305](#chacha20-poly1305), 17 configurations of 11 libraries, 15 of them on all six
  boards. Every known answer is given. No number of SHA-256 moved.
- <span id="log-2026-12-23-built-and-timed"></span>**2026-12-23**: what was built and timed is shown for every configuration, on the results page and at each row of the
  comparison. No number moved.
- <span id="log-2026-12-22-first-series"></span>**2026-12-22**: the first series: SHA-256, 18 configurations of 8 libraries on six boards (16 on the two Cortex-M0+).

</details>
