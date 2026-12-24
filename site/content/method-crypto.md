# Method: how the cryptographic primitives are tested

<!-- written by site/kinds_page.py: opening -->
The method of one of the six kinds of library so far ([all kinds](kinds.md));
the other kinds': [embedded ring buffers](method.md), [CRC
calculation](method-crc.md), [fixed-block memory pools](method-pools.md),
[software timers](method-timers.md) and [Protocol Buffers encoders and
decoders](method-protobuf.md).
<!-- end of opening -->

The jobs of this kind are SHA-256 and ChaCha20-Poly1305: software implementations, each built with one set of its own
options per configuration, run against published known answers on the host and on up to six boards, with the cycles and the
bytes each takes. The numbers are on the [results page](results-crypto.md). What follows is about SHA-256; what is
different for ChaCha20-Poly1305 has a [section of its own](#chacha20-poly1305).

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

The C code is compiled with `-O2 -ffreestanding`. With `-ffreestanding` GCC calls `memcpy` even for a copy of four
bytes, where a build without it uses a single load or store on a core that can read an unaligned word. Mbed TLS copies
its words this way on the Cortex-M4, M7 and M33, so its code there is larger than in a build without the flag, and its
cycle counts can be higher. In a trial without the flag on the NUCLEO-G474RE, Mbed TLS's ChaCha20-Poly1305 took about
half the cycles for 4,096 bytes. Its SHA-256 took 23 to 34 % fewer with `MBEDTLS_SHA256_SMALLER`. Without that option
it took 15 % fewer with the cache off, and with the cache on from 8 % fewer to 15 % more, depending on the placement of
the code.

The other C libraries' code changes without the flag too. Of those, wolfCrypt's two Thumb-2 forms of SHA-256 were in the
trial: they took up to 3 % fewer cycles for 4,096 bytes and up to 6 % fewer for an empty message. Rust code is compiled
without the flag.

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
the Pico 2 with the cache on, 829 of the 1,088 means differ between the runs: by at most 11.9 % for a library's own key
setup, the shortest call that is timed, by at most 2.6 % for messages of 0 and 64 bytes, and by at most 0.5 % for 1024
and 4096 bytes. The record holds both runs.

**Text strings.** Left out of the bytes as above. The image's strings are 5,281 bytes with orion, 3,635 with
kevy-crypto, 3,619 with rust-bitcoin's chacha20-poly1305, 3,550 with RustCrypto's chacha20poly1305, and at most 69 with
any other, the same on every board.

**Stack.** 8192 bytes are painted instead of 4096.

**What each library says.** Quoted as the libraries say it, with the place.

<!-- table:crypto-words-chacha20-poly1305 -->
| Library | Who compares the tag | The output after a refused tag | One buffer for input and output | Beside the library's calls, inside the time |
|---|---|---|---|---|
| BearSSL | "After decryption, the caller is responsible for checking that the computed tag matches the expected value." (inc/bearssl_block.h:2500-2501 at 7bea48e5) | nothing is said of the output after a refused tag; the text is decrypted before the caller can compare the tag (inc/bearssl_block.h at 7bea48e5) | "data to encrypt or decrypt." (inc/bearssl_block.h:558 at 7bea48e5) | in open: the comparison of the 16 bytes of the tag, all of them, with no early exit (aead_tag_differs) (kinds/crypto/aead_kind.h, kinds/crypto/adapter_bearssl_chachapoly.c) |
| chachapoly | "CHACHAPOLY_INVALID_MAC if auth failed when decrypting" (chachapoly.h:64-65 at ec7d8e03) | nothing is said of the output after a refused tag (chachapoly.h at ec7d8e03) | nothing is said of input and output being one buffer; in place is supported by no word of the library, so not tested (chachapoly.h at ec7d8e03) | nothing beside the library's call (kinds/crypto/adapter_chachapoly.c) |
| ChaChaSlide | "CCS_VERIFICATION_FAILED if tag verification fails" (include/ccs_chacha_poly1305.h:112 at 4c50f35a) | nothing is said of the output after a refused tag (include/ccs_chacha_poly1305.h at 4c50f35a) | nothing is said of input and output being one buffer; in place is supported by no word of the library, so not tested (include/ccs_chacha_poly1305.h at 4c50f35a) | nothing beside the library's call (kinds/crypto/adapter_chachaslide_chachapoly.c) |
| Cifra | "0 on success, non-zero on error. Plaintext is zeroed on error." (src/chacha20poly1305.h:55 at 90f76314) | "Plaintext is zeroed on error." (src/chacha20poly1305.h:55 at 90f76314) | nothing is said of input and output being one buffer; in place is supported by no word of the library, so not tested (src/chacha20poly1305.h at 90f76314) | nothing beside the library's call; on the boards also abort, which the library requires and a board without an operating system does not have (kinds/crypto/adapter_cifra_chachapoly.c) |
| kevy-crypto | "Verify tag over aad and the ciphertext in buf, then decrypt buf in place. On a mismatch nothing is decrypted." (src/aead.rs:67-68 (kevy-crypto 7.0.0)) | "The tag did not verify; the buffer was left as it arrived." (src/aead.rs:11 (kevy-crypto 7.0.0)) | "Encrypt buf in place and return the 16-byte tag over aad and the ciphertext." (src/aead.rs:46-47 (kevy-crypto 7.0.0)) | the tag is copied out (kinds/crypto/rust/kevy_crypto/src/lib.rs) |
| Mbed TLS | "MBEDTLS_ERR_CHACHAPOLY_AUTH_FAILED ... if the data was not authentic" (include/mbedtls/chachapoly.h:321-322 at v3.6.8) | nothing is said of the output after a refused tag (include/mbedtls/chachapoly.h at v3.6.8) | nothing is said of input and output being one buffer; in place is supported by no word of the library, so not tested (include/mbedtls/chachapoly.h at v3.6.8) | in the streamed operation: mbedtls_chachapoly_init and mbedtls_chachapoly_setkey, which its start needs; no mbedtls_chachapoly_free (kinds/crypto/adapter_mbedtls_chachapoly.c) |
| Monocypher | "crypto_aead_unlock first checks the integrity of an encrypted message. ... Just like crypto_aead_unlock, crypto_aead_read first checks the integrity of the encrypted chunk, then returns -1 immediately if it has been corrupted." (doc/crypto_aead_lock.3monocypher at 4.0.3) | "If it has been corrupted, crypto_aead_unlock does nothing and returns -1 immediately. ... plain_text does not need to be wiped if the decryption fails." (doc/crypto_aead_lock.3monocypher at 4.0.3) | "The cipher_text and plain_text arguments may point to the same buffer for in-place encryption. Otherwise, the buffers they point to must not overlap." (doc/crypto_aead_lock.3monocypher at 4.0.3) | crypto_aead_init_ietf before and crypto_wipe of the context after each message, as the library's own crypto_aead_lock does (kinds/crypto/adapter_monocypher_chachapoly.c) |
| orion | "Verify authenticity of tag and decrypt bytes in-place if successful." (src/hazardous/aead/chacha20poly1305.rs:271-272 (orion 0.18.2)) | "Verify authenticity of tag and decrypt bytes in-place if successful." (src/hazardous/aead/chacha20poly1305.rs:271-272 (orion 0.18.2)) | "Encrypt bytes in-place and return the authentication Tag." (src/hazardous/aead/chacha20poly1305.rs:201 (orion 0.18.2)) | the crate's own types for key, nonce and tag are made from the bytes in each call, and the tag is copied out (kinds/crypto/rust/orion_aead/src/lib.rs) |
| rust-bitcoin chacha20-poly1305 | "Decrypt the ciphertext in place if authentication tag is correct." (src/lib.rs:88 (chacha20-poly1305 0.3.0)) | "Decrypt the ciphertext in place if authentication tag is correct." (src/lib.rs:88 (chacha20-poly1305 0.3.0)) | "Encrypt content in place and return the Poly1305 16-byte authentication tag." (src/lib.rs:46 (chacha20-poly1305 0.3.0)) | the crate's own types for key and nonce are made from the bytes in each call, and the tag is copied out (kinds/crypto/rust/bitcoin_chacha20_poly1305/src/lib.rs) |
| RustCrypto chacha20poly1305 | "returning an error in the event the provided authentication tag is invalid for the given ciphertext" (src/lib.rs:232-233 (aead 0.6.1)) | nothing is said of the output after a refused tag (src/lib.rs (aead 0.6.1)) | "Custom reference types for code generic over in-place and buffer-to-buffer modes of operation." (README.md:10 (inout 0.2.6)) | the crate's own types for nonce and tag are made from the bytes in each call, and the tag is copied out (kinds/crypto/rust/rustcrypto_chacha20poly1305/src/lib.rs) |
| wolfCrypt | "On tag mismatch it returns MAC_CMP_FAILED_E and zeroizes the output buffer, so no unauthenticated plaintext is released." (doc/dox_comments/header_files/chacha20_poly1305.h:191-192 at v5.9.6-stable) | "On tag mismatch it returns MAC_CMP_FAILED_E and zeroizes the output buffer" (doc/dox_comments/header_files/chacha20_poly1305.h:191-192 at v5.9.6-stable) | "out may alias in (in-place decryption is supported)" (doc/dox_comments/header_files/chacha20_poly1305.h:194-195 at v5.9.6-stable) | nothing beside the library's calls; opened in the streamed form, which is not timed, the adapter calls wc_ChaCha20Poly1305_CheckTag (kinds/crypto/adapter_wolfssl_chachapoly.c) |
<!-- /table:crypto-words-chacha20-poly1305 -->

**Each library's own words on timing.** As for SHA-256: quoted, with the place; none of it was tested by this series.

<!-- table:crypto-timing-chacha20-poly1305 -->
| Library | Its own words | Where |
|---|---|---|
| BearSSL | "chacha20_ct is a straightforward implementation of ChaCha20 in plain C; it is constant-time, small, and reasonably fast." | inc/bearssl_block.h:362-363 at 7bea48e5 |
| chachapoly | "Constant-time memory compare. This should help to protect against side-channel attacks." (of the comparison of the tag alone) | chachapoly.c:33-34 at ec7d8e03 |
| ChaChaSlide | "All functions are constant time (on tested platforms with GCC), with the exception of Poly1305, which depends on the selected multiply implementation and CPU architecture (read below)." | readme.md:250 at 4c50f35a |
| Cifra | "Where a side-channel free option is cheap or free (like checking a MAC) this is always done in a side-channel free way. ... The default is on for all available protections." | src/cf_config.h:27-31 at 90f76314 |
| kevy-crypto | "No branch and no memory index depends on a key, a scalar or a tag. That is how the code is written, and statistical timing checks on x86_64 and aarch64 found no dependence; a compiler does not promise it, and the crate has not been audited by a third party." | src/lib.rs:6-9 (kevy-crypto 7.0.0) |
| Mbed TLS | "Mbed TLS provides limited protection against timing attacks. ... We are only aiming to provide protection against publicly documented attack techniques. ... Mbed TLS is moving towards a model of fully timing-invariant code, but has not reached this point yet." | SECURITY.md:57-65 at v3.6.8 |
| Monocypher | "Monocypher runs in “constant time”. There is no flow from secrets to timings. ... The Poly1305 authenticator, X25519, and EdDSA use multiplication. Some older processors do not multiply in constant time. ... In particular, ARM Cortex-M CPUs may lack constant-time multiplication." | doc/intro.3monocypher:246-268 at 4.0.3 |
| orion | "CI checks the release machine code of Orion with ... to ensure no variable-time code is introduced in secret-dependent code. The following targets fail CI when a leak is found." (the targets named there are x86_64-unknown-linux-gnu, aarch64-unknown-none and thumbv7em-none-eabihf (Cortex-M4/M7); Cortex-M0+ is checked for information only, Cortex-M33 is not named) | SECURITY.md:25 (orion 0.18.2) |
| rust-bitcoin chacha20-poly1305 | "Performs a constant-time equality check between two 16-byte arrays. ... ensuring that the comparison time does not leak information about the contents." (of the comparison of the tag alone) | src/lib.rs:144-145 (chacha20-poly1305 0.3.0) |
| RustCrypto chacha20poly1305 | "All implementations contained in the crate are designed to execute in constant time, either by relying on hardware intrinsics (i.e. AVX2 on x86/x86_64), or using a portable implementation which is only constant time on processors which implement constant-time multiplication." | README.md:38-41 (chacha20poly1305 0.11.0) |
| wolfCrypt | "CI server was expanded with a very “quiet” machine that can support multiple ContantTime tests ensuring ongoing mitigation against side-channel timing based attacks. Algorithms being assessed on this machine are: AES-CBC, AES-GCM, CHACHA20, ECC, POLY1305, RSA, SHA256, SHA512, CURVE25519." (from the release notes of 5.3.0 (May 2022), about the project's own tests) | ChangeLog.md:3514 at v5.9.6-stable |
<!-- /table:crypto-timing-chacha20-poly1305 -->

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
