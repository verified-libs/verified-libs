# Method: how the cryptographic primitives are tested

<!-- written by site/kinds_page.py: opening -->
<!-- end of opening -->

The jobs of this kind are SHA-256, ChaCha20-Poly1305, AES-GCM and AES-CCM: software implementations, each built with
one set of its own options per configuration, run against published known answers on the host and on up to six boards, with the cycles and the
bytes each takes. The numbers are on the [results page](results-crypto.md). What follows is about SHA-256; what is
different for [ChaCha20-Poly1305](#chacha20-poly1305), for [AES-GCM](#aes-gcm) and for [AES-CCM](#aes-ccm) has a section of
its own.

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

## Compiler flags

All C code is compiled with `-O2`. In our tools from v1.21.41 on, the libraries' C code and our adapters are compiled without
`-ffreestanding`; in earlier versions with it. A row's record names the commit of our tools that it was measured with.
The version at the row can be a newer one: it is the one its library last passed our checks with. On the two
Cortex-M0+ boards, the NUCLEO-G0B1RE and the SAM D20 Xplained Pro, the C rows of SHA-256, ChaCha20-Poly1305 and AES-GCM are
from builds with the flag, except tiny-crypto-c's. Those two rows, the C rows of AES-CCM, and every C row on the four other
boards are from builds without it. With the flag GCC calls `memcpy` even for a copy of a few bytes, where a
build without it uses single loads and stores on a core that can read an unaligned word. That cost Mbed TLS most. The
rest of the test program, the timer included, is compiled with the flag on every board, and Rust code without it on every
board.

The comparison and the results tables show one board at a time, so the C rows beside each other are built the same way, except
tiny-crypto-c's AES-GCM rows on the two Cortex-M0+ boards. They were measured there both ways, and no timed operation moved by
more than 0.2 %. A library's own page has all its boards in one table, where the two kinds of build can stand beside each
other.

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
Where a library's code uses C in a way the standard does not define and every answer is right, that is noted at the
library; it does not count against the known answers.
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

Every image is run twice. On five of the six boards both runs give the same numbers. On the Pico 2, 554 of the
libraries' 1,728 means differ between the runs, all of them with the cache on, by at most 2.4 %; the tables show the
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

## ChaCha20-Poly1305

A library seals a message, which is to encrypt it and make a tag over it and the additional data, and opens it, which is
to check the tag and decrypt. The rules above hold: configurations, placements, two runs of every image, the first
run's numbers, bytes and context. This section says what is different.

**Known answers.** Published ones are the examples of RFC 8439 and the test vectors of Project Wycheproof (Apache-2.0),
valid messages and messages with a changed tag. Beside them, our own generated messages, with answers from OpenSSL,
which was first checked against every valid published case that it takes. On the host: messages and additional data of
every length from 0 to 200 bytes and a message of 4096 bytes; in place and in separate buffers, where the library
documents both; in pieces, where it has a streamed form; after a change of each bit of the tag, and of one bit in every
byte of the ciphertext, the additional data, the nonce and the key; with shorter tags, where the library takes them;
and, for a call that takes ciphertext and tag as one input, with inputs of 0 to 15 bytes, shorter than the tag.
Beside these, Wycheproof's 14 cases near the end of the 32-bit block counter, run through the library's own ChaCha20
where it has a call that takes a start counter; and a set of our own, "pointer offsets and repeated calls": every pointer
moved by 1 to 3 bytes, several messages on one key setup with a refused one between them, and no pointer for an empty
message or empty additional data where the library documents that. Where a library documents opening in place but not
sealing, only the opening is tested, on the host, as "in place, opened".

On the boards, in the image that is timed: Wycheproof's 135 edge cases; generated messages of 0 to 80,
256 and 1024 bytes and additional data of 0 to 80, in place and in separate buffers as above; the messages of 0 to 80
bytes also sealed in pieces; and a change of each of the tag's 128 bits, each refused, after which the right tag must
be accepted. A set, or cases of one, that a library does not take by its own
documentation is named under the host's table and is in no count. Where a library runs other code on the host than on
the boards, its record says so; the boards' own known answers are then what checks that code. The host test cannot see a
fault of the compiler that builds the boards' images; the known answers on each board can, and one configuration showed
such a fault (Mbed TLS with MBEDTLS_NO_64BIT_MULTIPLICATION,
[GCC PR 119417](https://gcc.gnu.org/bugzilla/show_bug.cgi?id=119417)).

**A refused tag.** A changed message must be refused. What then stands in the output is recorded: the buffer as it was,
zeros, the decrypted text, or something else. Where the library documents what is left there, the case passes only if
that is what we see; where it says nothing, what we saw is shown and not judged. Refusing is not timed.

**Who compares the tag.** Most libraries do it themselves. Where a library leaves it to the caller, our adapter compares
all 16 bytes, without stopping at the first that differs, and that comparison is inside the time of opening.

**Cycles.** Sealing and opening a message of 0, 64, 1024 and 4096 bytes, and sealing 4096 bytes in pieces of 64 where
the library has a streamed form; a nonce of 12 bytes, 12 bytes of additional data, a tag of 16 bytes. A library's own
key setup is timed apart, and is then not in the other times; where a library takes the key in each call, the key setup
is in them. In separate buffers where the library documents that, else in place; the copy a message in place needs is
outside the time. Messages above 64 bytes are timed over 8 calls instead of 32.

**The two runs.** With the cache off, and on five of the six boards with it on too, both runs give the same numbers. On
the Pico 2 with the cache on, 843 of the 1,088 means differ between the runs: by at most 11.4 % for a library's own key
setup, the shortest call that is timed, by at most 2.9 % for messages of 0 and 64 bytes, and by at most 0.7 % for 1024
and 4096 bytes. The record holds both runs.

**Text strings.** Left out of the bytes as above. The image's strings are 5,281 bytes with orion, 3,635 with
kevy-crypto, 3,619 with rust-bitcoin's chacha20-poly1305, 3,550 with RustCrypto's chacha20poly1305, and at most 73 with
any other, the same on every board.

**Stack.** 8192 bytes are painted instead of 4096.

**What each library says.** Quoted as the libraries say it, with the place.

<!-- table:crypto-words-chacha20-poly1305 -->
<!-- /table:crypto-words-chacha20-poly1305 -->

**Each library's own words on timing.** As for SHA-256: quoted, with the place; none of it was tested by this series.

<!-- table:crypto-timing-chacha20-poly1305 -->
<!-- /table:crypto-timing-chacha20-poly1305 -->

## AES-GCM

AES-GCM seals and opens a message as ChaCha20-Poly1305 does, and it is checked, timed and shown in the same way: a refused
tag, who compares the tag, the cycles, the stack and what each library says are as in the section above. This section
says what is different.

**Known answers.** The published ones are the test vectors of NIST's validation program (CAVP) for AES-GCM and those
of Project Wycheproof (Apache-2.0). Wycheproof's also have nonces for which the counter wraps, short and long
nonces, and changed tags. On the host both are run with every key length the configuration has as it is built for
the boards: 128, 192 and 256 bits, or fewer. Beside them, our own generated messages for keys of 128 and 256 bits,
with answers from OpenSSL, which was first checked against every valid published case that it takes. Also ours, on the
host only: 279 messages around the wrap of the 32-bit block counter, for keys of 128, 192 and 256 bits, with answers
from a second implementation of our own that agrees with OpenSSL (the counter wraps in 189 of them); and a message of
1,048,584 bytes for keys of 128 and 256 bits. On the boards, in the image that is timed: Wycheproof's 75 cases for keys
of 128 and 256 bits that are not its random ones, our generated messages, and a change of each of the tag's 128 bits. A
key, nonce or tag length that a library does not take by its own documentation is named under the host's table and is in
no count.

**Keys.** The cycles are those of a 128-bit key. Sealing and opening 4096 bytes is timed with a 256-bit key too, where the
library takes one. The key setup is timed for both. A configuration's flash is that of a build that takes both lengths,
unless the configuration has 128 bits only.

**Tables.** Many AES implementations read tables while they work. Where the tables lie is a choice of the library or of
its options, and it changes the bytes and the cycles. Tables in flash are counted as flash, and are read from flash while
the code runs, so the cache can change their time. Tables in RAM are counted as RAM, or as context where every key has its
own. A library that makes its tables at the start does so once, before anything is timed. Each row says where its tables
are.

**GHASH.** The tag's calculation, GHASH, is a second part with options of its own in several libraries. A configuration
names both choices.

**Software only.** One of the six boards, the nRF5340 DK, has a unit that computes AES-GCM. It is not used here: every row
is a library's own code on the processor core.

**Long calls.** On a small core some of these configurations take long: Cifra seals 4096 bytes on the SAM D20 in about 187
million cycles with the cache on, 3.9 seconds. So three things are done differently here than in the sections above.
The two Cortex-M0+ boards count with a counter of 24 bits, which starts again after 16,777,216 cycles. Its interrupt counts how
often it did, and is on only while a call is timed. Each time adds 31 to 34 cycles to the call, about 0.0002 %.
A message above 64 bytes whose first call takes more than 16,777,216 cycles is timed over 2 calls instead of 8, on every board.
A call that may be longer than 4,294,967,295 cycles, the most our program can count, is not timed. That is calculated from the
time of a shorter message, before the call, and the cell says "not timed".

We tried this counting on both boards with a loop of known length, at 1,120 lengths on each, around the first and the
second time the counter starts again: none was counted wrong. In the sections above no call on these boards was longer than 2,713,920
cycles, so none of their numbers is affected.

**The two runs.** On five of the six boards both runs give the same numbers. On the Pico 2 with the cache on, 1,289 of the
1,376 means differ between the runs: by at most 7.5 % for a key setup, by at most 3.0 % for messages of 0 and 64 bytes, and
by at most 0.4 % for longer ones. The record holds both runs.

**Text strings.** Left out of the bytes as above. The image's strings are 3,657 and 3,683 bytes with RustCrypto
aes-gcm's two configurations, and at most 86 with any other.

**What each library says.** Quoted as the libraries say it, with the place.

<!-- table:crypto-words-aes-gcm -->
<!-- /table:crypto-words-aes-gcm -->

**Each library's own words on timing.** As for SHA-256: quoted, with the place; none of it was tested by this series.

<!-- table:crypto-timing-aes-gcm -->
<!-- /table:crypto-timing-aes-gcm -->

## AES-CCM

AES-CCM is built on AES, as AES-GCM is, and is checked, timed and shown in the same way. This section says what is different.

**The message's length comes first.** AES-CCM puts the lengths of the message, of the additional data and of the tag into
its calculation before the first byte. So a streamed form is given them at the start, where one of AES-GCM can take a
message whose length is not known yet. AES-CCM also runs AES twice for each block of the message, once for the tag and once to
encrypt; it has no GHASH.

**The nonce** is 7 to 13 bytes. The longer it is, the shorter the longest message: with 13 bytes a message can have at most
65,535 bytes. The cycles are those of a nonce of 13 bytes, a tag of 16 and 12 bytes of additional data.

**Known answers.** The published ones are NIST's five files for AES-CCM from the same program (CAVP) and those of Project
Wycheproof, with tags of 4 to 16 bytes and nonces of 7 to 13. Beside them, on the host, our own generated messages for keys of
128 and 256 bits, with answers from OpenSSL, which was first checked against every valid published case; among them
messages up to the longest that a nonce of 13 bytes allows, and additional data around 65,280 bytes, where the way its
length is written changes. On the boards, in the image that is timed: one case for each of the 26 combinations of key
length (128 and 256 bits), nonce length and tag length that Wycheproof has, our generated messages, and a change of each of the
tag's 128 bits. A length of the key, the nonce, the tag, the message or the additional data that a library does not take by its own
documentation, or that the build of it does not have, is named under the host's table and is in no count. RustCrypto's ccm
fixes the nonce's and the tag's length in the type; the one built here has 13 and 16 bytes.

**One configuration of each library** shown here is timed: the library's default or, where a library leaves the choice to the
caller, the one that its own protocol layer takes. The library's other options for AES, such as smaller tables or
assembly, are shown as "supported, not tested". Where a library has AES-GCM rows too, both modes use the same AES in it, and
those rows show what such an option costs; where a row there changes GHASH too, the difference holds both.

**Long calls** are counted and timed as for AES-GCM. Cifra takes the longest: on the SAM D20 with the cache on it seals 4,096 bytes
in 359 to 369 million cycles with a 128-bit key, 7.5 to 7.7 seconds, and in 502 to 516 million with a 256-bit key, 10.5 to 10.8
seconds. On the Pico 2 with the cache off its messages of 4,096 bytes could take more
than 4,294,967,295 cycles, so those cells say "not timed".

**The two runs.** On five of the six boards both runs give the same numbers. On the Pico 2 with the cache on, 557 of the
592 means differ between the runs: by at most 4.7 % for a key setup, by at most 2.3 % for messages of 0 and 64 bytes, and
by at most 0.6 % for longer ones. The record holds both runs.

**Text strings.** Left out of the bytes as above. The image's strings are 3,678 bytes with RustCrypto ccm, and at most 37
with any other.

**What each library says.** Quoted as the libraries say it, with the place.

<!-- table:crypto-words-aes-ccm -->
<!-- /table:crypto-words-aes-ccm -->

**Each library's own words on timing.** As for SHA-256: quoted, with the place; none of it was tested by this series.

<!-- table:crypto-timing-aes-ccm -->
<!-- /table:crypto-timing-aes-ccm -->

## Each library's own words on timing

Quoted as the libraries say it, with the place; none of it was tested by this series.

<!-- table:crypto-timing -->
<!-- /table:crypto-timing -->

## Change log

<details id="change-log" markdown="1">
<summary><strong>Change log</strong>: what changed in this kind's method, newest first; the changes that concern every kind are on the <a href="method.html#change-log">ring buffers' method page</a></summary>

- <span id="log-2026-12-27-aes-ccm"></span>**2026-12-27, AES-CCM beside the three others.** By the rules in the [section on AES-CCM](#aes-ccm):
  one configuration of each of seven libraries, with a nonce of 13 bytes, the cycles with a 128-bit key and, at one length,
  with a 256-bit key where the library takes one. TinyCrypt, from Zephyr's fork, is new in this kind. Five options
  of the libraries' AES are shown as "supported, not tested"; the AES-GCM rows show what they cost. Each measured
  configuration gives every known answer on the boards it is measured on and on the host. No number of the three other jobs
  moved because of it.
- <span id="log-2026-12-27-tiny-crypto-c"></span>**2026-12-27, tiny-crypto-c 3.0.0 to 3.0.1.** Its code is the same in what we build. Its two
  AES-GCM configurations were measured again on the NUCLEO-G0B1RE and the SAM D20 Xplained Pro, now built without
  `-ffreestanding` as on the four other boards ([compiler flags](#compiler-flags)). No timed operation moved by more than 0.2 %; the
  flash is 76 to 84 bytes larger and the stack 8 bytes. Sealing 4,096 bytes with the cache on, lowest to highest over the
  eight placements, old and new:
    - NUCLEO-G0B1RE, default: 91,572,990 to 94,690,014 cycles, now 91,574,995 to 94,687,960; the fast options: 5,781,655 to
      5,783,919, now 5,780,589 to 5,784,926.
    - SAM D20 Xplained Pro, default: 86,800,510 to 86,927,474 cycles, now 86,802,269 to 86,926,178; the fast options: 6,012,662 to
      6,030,143, now 6,012,870 to 6,029,886.
- <span id="log-2026-12-25-aes-gcm"></span>**2026-12-25, AES-GCM beside the two others.** By the rules in the [section on AES-GCM](#aes-gcm):
  known answers for keys of 128, 192 and 256 bits, the cycles with a 128-bit key and, at one length, with a 256-bit key, and
  where each configuration keeps its AES tables, as a column and a filter. Each configuration is measured on all six boards
  but for two: wolfCrypt's Thumb-2 assembly on the four boards whose core has those instructions; Mbed TLS with its tables in
  RAM on five, and its note says why. Each gives every known answer on the boards it is measured on and, but for the
  assembly, on the host. No number of SHA-256 or ChaCha20-Poly1305 moved because of it.
- <span id="log-2026-12-25-measured-again"></span>**2026-12-25, SHA-256 and ChaCha20-Poly1305 measured again on four boards.** The C
  configurations' cycles and bytes on the NUCLEO-G474RE, the NUCLEO-H723ZG, the nRF5340 DK and the Pico 2 are from new
  builds, in which the libraries' C code and our adapters are compiled without `-ffreestanding`. With that flag a copy of a
  few bytes is a call of `memcpy` ([compiler flags](#compiler-flags)). What moved, from the old build to the new, is
  given here for 4,096 bytes on the four boards, with the cache on and off: the mean over the eight placements, new against old.
    - Mbed TLS: ChaCha20-Poly1305 takes 41 to 68 % fewer cycles to seal; SHA-256 2 to 34 % fewer with
      `MBEDTLS_SHA256_SMALLER`, and 3 to 25 % fewer without it. Its flash is 96 to 496 bytes smaller.
    - The other C configurations: from 9 % fewer to 10 % more cycles to hash or to seal, and from 240 bytes smaller to 72 bytes
      larger in flash. Two take over 2 % more, both on the NUCLEO-H723ZG with the cache on: wolfCrypt with
      `USE_SLOW_SHA256` alone 10 %, and BearSSL's ChaCha20-Poly1305 with `br_poly1305_ctmul` 6 %.
    - Not measured again, and unchanged: the Rust configurations, and every configuration on the two Cortex-M0+ boards.
    - The largest text strings of a ChaCha20-Poly1305 image, outside the four Rust libraries named in its section, are now given
      as 73 bytes (Monocypher); the page said 69.

  Every known answer is given, as before. The note on the flag at Mbed TLS's rows is gone.
- <span id="log-2026-12-24-freestanding"></span>**2026-12-24, The compiler flags are described.** The C code is compiled with
  `-O2 -ffreestanding`. With that flag GCC calls `memcpy` even for a copy of four bytes, and Mbed TLS copies its words
  this way on the Cortex-M4, M7 and M33, so its code there is larger than in a build without the flag, and its cycle
  counts can be higher. The [section on compiler flags](#compiler-flags) says so, and so does a note at Mbed TLS's rows.
  No number changed.
- <span id="log-2026-12-23-chacha20-poly1305"></span>**2026-12-23, ChaCha20-Poly1305 beside SHA-256.** 17 configurations of 11
  libraries, by the rules in the [section on ChaCha20-Poly1305](#chacha20-poly1305). 15 are measured on all six boards;
  wolfCrypt's Thumb-2 assembly on the four boards whose core has those instructions; Mbed TLS with
  MBEDTLS_NO_64BIT_MULTIPLICATION on the two Cortex-M0+ boards, and its note says why. Each gives every known answer on
  the boards it is measured on and, but for the assembly, on the host. The results page and the comparison show the two
  jobs apart, and sealing apart from opening; a configuration's notes stand at its row where it has any. No number of
  SHA-256 moved.
- <span id="log-2026-12-23-built-and-timed"></span>**2026-12-23, What was built and timed is shown for every
  configuration.** The notes in the configurations' own files, for instance which options are off, what was left out and
  what a timed call does not include, now stand on the [results page](results-crypto.md) under "What was built and timed",
  and folded at each row of the comparison. No number moved.
- <span id="log-2026-12-22-first-series"></span>**2026-12-22, The first series.**
    - SHA-256: 18 configurations of 8 libraries on six boards (16 on the two Cortex-M0+), each against the known
      answers on the boards and, but for wolfCrypt's two assembly configurations, on the host.

</details>
