# Method: how the cryptographic primitives are tested

SHA-256, ChaCha20-Poly1305, AES-GCM and AES-CCM libraries in C and Rust, run against published test vectors on the host
and on up to six Cortex-M microcontroller boards, with the cycles, flash, RAM and stack each takes.

This series does not measure whether the time taken depends on the data or the key; where a library says something
about its timing, its own words are quoted with their source.

These results say whether each implementation gives the published answers, and what it costs in cycles and bytes on
these boards. They are not a review of a library's security, and not a recommendation to use it.

<!-- written by site/kinds_page.py: opening -->
The method of one of the six kinds of library so far ([all kinds](kinds.md));
the other kinds': [embedded ring buffers](method.md), [CRC
calculation](method-crc.md), [fixed-block memory pools](method-pools.md),
[software timers](method-timers.md) and [Protocol Buffers encoders and
decoders](method-protobuf.md).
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

| | SHA-256 | ChaCha20-Poly1305 | AES-GCM | AES-CCM |
|---|---|---|---|---|
| Timed in one call | a hash of 0, 64, 1024 and 4096 bytes | sealing and opening 0, 64, 1024 and 4096 bytes | the same with a 128-bit key; 4096 bytes also with a 256-bit key, where the library takes one | as AES-GCM |
| Timed in pieces | 4096 bytes in pieces of 64 bytes and of 1 | sealing 4096 bytes in pieces of 64, where the library has a streamed form | the same | the same |
| Fixed | | nonce 12 bytes, additional data 12, tag 16 | the same | nonce 13 bytes, additional data 12, tag 16 |
| Key setup | | timed apart where the library has one of its own, else in each call | the same, for both key lengths | as AES-GCM |
| Calls per figure | 32 | 32; above 64 bytes 8 | the same; 2 where the first call takes more than 16,777,216 cycles | as AES-GCM |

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
| AES-CCM | 557 of 592 | 4.7 % for a key setup, 2.3 % for 0 and 64 bytes, 0.6 % for longer messages |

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
| AES-CCM | RustCrypto ccm 3,678 | 37 |

The context is the size of the library's own context type. amosnier/sha-2 also needs a 32-byte array of the caller's.

The stack is the deepest an operation goes: 4096 bytes (SHA-256) or 8192 (the others) are painted before the call, and
what is still painted after it was not used. The largest figure is shown, or "not measured" where one goes at least that
deep. A context the call holds is in it, and so are our own functions before the library (8 bytes of 336 for
amosnier/sha-2 on the nRF5340 DK).

## Compiler flags

All C code is compiled with `-O2`; the libraries' and our adapters' without `-ffreestanding` in our tools from v1.21.41 on,
and with it before ([what the flag does](method.md#toolchain)). Rust code never has it, the rest of the test program
always. The flag cost Mbed TLS most.

On the NUCLEO-G0B1RE and the SAM D20 Xplained Pro, the two Cortex-M0+ boards, the C rows of SHA-256, ChaCha20-Poly1305 and
AES-GCM are from builds with the flag, except tiny-crypto-c's. Those two rows, the C rows of AES-CCM and every C row on the
four other boards are from builds without it. tiny-crypto-c was measured both ways on the two boards: no timed operation moved
by more than 0.2 %. A library's own page can show both kinds of build in one table.

## <span id="known-answers"></span>What is checked, and what a pass means

| | Published answers | Our own messages, answers from |
|---|---|---|
| SHA-256 | NIST's Cryptographic Algorithm Validation Program (CAVP), used as published: 65 short messages (0 to 64 bytes), 64 long ones (up to 6.4 KB), the Monte Carlo test (100 checkpoints of 1000 iterations) | Python's hashlib |
| ChaCha20-Poly1305 | the examples of RFC 8439, Project Wycheproof (Apache-2.0) | OpenSSL, first checked against every valid published case it takes |
| AES-GCM | NIST CAVP, Project Wycheproof | OpenSSL, checked in the same way |
| AES-CCM | NIST CAVP (five files), Project Wycheproof | OpenSSL, first checked against every valid published case |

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

Each library's own words on timing; none of it was tested by this series:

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
counted wrong. No call of SHA-256 or ChaCha20-Poly1305 there was longer than 2,713,920 cycles. A call that may pass 4,294,967,295
cycles, the most our program can count, says "not timed".

What each library says, with the place:

<!-- table:crypto-words-aes-gcm -->
| Library | Nonce and tag | Who compares the tag | The output after a refused tag | One buffer for input and output | Beside the library's calls, inside the time |
|---|---|---|---|---|---|
| aes_dust | "One-shot AEAD with a 16-byte tag. ... The IV must contain at least one byte." (include/aes128_gcm.h:36-39 at 5f792230) | "Decryption authenticates first and leaves output unchanged on tag failure." (include/aes128_gcm.h:42 at 5f792230) | "Decryption authenticates first and leaves output unchanged on tag failure." (include/aes128_gcm.h:42 at 5f792230) | "Message input/output may be identical or disjoint; partial overlap is unsupported." (include/aes128_gcm.h:36-37 at 5f792230) | nothing beside the library's call (kinds/crypto/adapter_aes_dust_gcm.c) |
| BearSSL | "IV can have arbitrary length (up to 2^64-1 bits), but the "normal" length is 96 bits (12 bytes)." (inc/bearssl_aead.h:399-401 at 7bea48e5); "The intended tag length is provided as `len` (in bytes); it MUST be no more than 16, but it may be smaller." (inc/bearssl_aead.h:494-496 at 7bea48e5) | "When decrypting, the tag value must be recomputed and compared with the received tag ... As an alternative to this function, the `br_gcm_check_tag()` function can be used to compute and check the tag value." (inc/bearssl_aead.h:462-467 at 7bea48e5) | nothing is said of the output after a refused tag; the text is decrypted before the caller can check the tag (inc/bearssl_aead.h at 7bea48e5) | "the provided data shall be plaintext, and it is encrypted in place. Otherwise, the data shall be ciphertext, and it is decrypted in place." (inc/bearssl_aead.h:440-442 at 7bea48e5) | nothing beside the library's calls; in open the adapter calls br_gcm_check_tag_trunc, after the text has been decrypted, and its time is inside opening (kinds/crypto/adapter_bearssl_gcm.c) |
| Cifra | "The nonce can be any length, but 12 bytes is strongly recommended." (src/modes.h:399 at 90f76314); "authentication tag length. This must be non-zero and no greater than `prp->blocksz`." (src/modes.h:402 at 90f76314) | "0 on success, non-zero on error. Nothing is written to plain on error." (src/modes.h:416 at 90f76314) | "Nothing is written to plain on error." (src/modes.h:416 at 90f76314) | nothing is said of input and output being one buffer; in place is supported by no word of the library, so not tested (src/modes.h at 90f76314) | nothing beside the library's call; on the boards also abort, which the library requires and a board without an operating system does not have (kinds/crypto/adapter_cifra_gcm.c) |
| Mbed TLS | "The tag can have a maximum length of 16 Bytes. ... This must be at least four." (include/mbedtls/gcm.h:328-334 at v3.6.8) | "#MBEDTLS_ERR_GCM_AUTH_FAILED if the tag does not match." (include/mbedtls/gcm.h:207 at v3.6.8) | nothing is said of the output after a refused tag (include/mbedtls/gcm.h at v3.6.8) | "The output buffer \p output can be the same as the input buffer \p input. If \p output is greater than \p input, they cannot overlap." (include/mbedtls/gcm.h:181-183 at v3.6.8) | in the streamed operation: mbedtls_gcm_init and mbedtls_gcm_setkey, which its start needs; no mbedtls_gcm_free. Opened in the streamed form, which is not timed, the adapter compares the tag (kinds/crypto/adapter_mbedtls_gcm.c) |
| microcrypt | "Only 96-bit (12-byte) nonces and 128-bit (16-byte) tags are supported." (SECURITY.md:29 at a492e7ea) | "Decryption does not release plaintext before tag verification succeeds." (SECURITY.md:29 at a492e7ea) | "Output buffers are cleared on failure when the output size is known and the pointer is non-null." (docs/API.md:49 at a492e7ea) | "Exact payload in-place operation is supported. The nonce, AAD, tag, and payload buffers must otherwise be disjoint." (docs/COOKBOOK.md:102 at a492e7ea) | nothing beside the library's calls (kinds/crypto/adapter_microcrypt_gcm.c) |
| RustCrypto aes-gcm | "AES-GCM with a 128-bit key and 96-bit nonce." (src/lib.rs:145 (aes-gcm 0.11.1)); other nonce and tag sizes are type parameters of the crate, not in this build (src/lib.rs (aes-gcm 0.11.1)) | "returning an error in the event the provided authentication tag is invalid for the given ciphertext" (src/lib.rs:232-233 (aead 0.6.1)) | nothing is said of the output after a refused tag (src/lib.rs (aead 0.6.1)) | "Custom reference types for code generic over in-place and buffer-to-buffer modes of operation." (README.md:10 (inout 0.2.6)) | the crate's own types for nonce and tag are made from the bytes in each call, and the tag is copied out (kinds/crypto/rust/rustcrypto_aes_gcm/src/lib.rs) |
| tiny-crypto-c | "12..16 ... 4 or 8 (SP 800-38D appendix C)" (docs/api.md:468 at 5ac55ab2) | "A tag that fails to verify returns `TC_MISMATCH`" (docs/api.md:421-422 at 5ac55ab2) | "After the argument checks, every failure wipes the text output, separate or in place." (docs/api.md:421 at 5ac55ab2) | "Text input and output are the same buffer or fully disjoint." (docs/api.md:407 at 5ac55ab2) | nothing beside the library's calls when sealing or opening; in the streamed form, which works in place, each piece is copied to the output first (kinds/crypto/adapter_tiny_crypto_c_gcm.c) |
| wolfCrypt | "GCM_NONCE_MAX_SZ = 16, ... wolfCrypt's maximum nonce size allowed. ... GCM_NONCE_MIN_SZ = 8, ... wolfCrypt's minimum nonce size allowed." (wolfssl/wolfcrypt/aes.h:339-341 at v5.9.6-stable); "Default AES minimum auth tag sz, allow user to override ... #define WOLFSSL_MIN_AUTH_TAG_SZ 12" (wolfssl/wolfcrypt/settings.h:4246-4248 at v5.9.6-stable) | "AES_GCM_AUTH_E If the authentication tag does not match the supplied authentication code vector, authTag." (doc/dox_comments/header_files/aes.h:543-544 at v5.9.6-stable) | "If a nonzero error code is returned, the output data is undefined. However, callers must unconditionally zeroize the output buffer to guard against leakage of cleartext data." (doc/dox_comments/header_files/aes.h:522-532 at v5.9.6-stable) | nothing is said of input and output being one buffer; in place is supported by no word of the library, so not tested (doc/dox_comments/header_files/aes.h at v5.9.6-stable) | nothing beside the library's calls. After a refused tag the library asks the caller to clear the output; our adapter does not, so that the page can say what stood there (kinds/crypto/adapter_wolfssl_gcm.c) |
<!-- /table:crypto-words-aes-gcm -->

Each library's own words on timing; none of it was tested by this series:

<!-- table:crypto-timing-aes-gcm -->
| Library | Its own words | Where |
|---|---|---|
| aes_dust | "The implementation is tuned for minimal size rather than constant-time behaviour. Evaluate side-channel resistance for your threat model before deploying the code in high-assurance environments." | README.md:302 at 5f792230 |
| BearSSL br_gcm, aes_ct, ghash_ctmul (C); BearSSL br_gcm, aes_ct, ghash_ctmul32 (C) | "`aes_ct` is a constant-time implementation of AES; its code is about as big as that of `aes_big`, while its performance is comparable to that of `aes_small`." | inc/bearssl_block.h:319-321 at 7bea48e5 |
| BearSSL br_gcm, aes_small, ghash_ctmul32 (C) | "`aes_small` is an AES implementation optimized for code size. It is substantially slower than `aes_big`; it is not constant-time either." | inc/bearssl_block.h:315-317 at 7bea48e5 |
| Cifra | "These implementations are constant time, but relatively slow." (said of the arithmetic for GHASH; of the AES tables its configuration file says: "Define this as 1 if you need cache side channel protection. ... The default is on. This will have some performance impact, especially on AES.") | src/gf128.h:24 at 90f76314 |
| Mbed TLS | "The pure software implementation in Mbed TLS implementation uses lookup tables, which are vulnerable to timing attacks. ... The pure software implementation of GCM also uses lookup tables for GHASH multiplication. Its table accesses depend on data derived from the key and processed message, and are vulnerable to timing attacks even if the block cipher implementation itself does not use lookup tables." | SECURITY.md:127-133 at v3.6.8 |
| microcrypt | "AES uses lookup tables for S-box and inverse S-box operations. ... That design is not constant-time on cache-visible or memory-observable platforms." | docs/SIDE_CHANNELS.md:7-8 at a492e7ea |
| RustCrypto aes-gcm | "All implementations contained in the crate are designed to execute in constant time, either by relying on hardware intrinsics (i.e. AES-NI and CLMUL on x86/x86_64), or using a portable implementation which is only constant time on processors which implement constant-time multiplication." | README.md:20-23 (aes-gcm 0.11.1) |
| tiny-crypto-c | "AES and DES default to constant-time S-boxes. The optional `fast` mode uses secret-indexed table lookups." | docs/README-C.md:28-29 at 5ac55ab2 |
| wolfCrypt wc_AesGcm (C) | "GCM_INT_MUL is only as constant time as the CPU multiply" (said of the GHASH that the default build takes on these boards) | wolfssl/wolfcrypt/settings.h:6793 at v5.9.6-stable |
| wolfCrypt wc_AesGcm, GCM_SMALL, WOLFSSL_AES_SMALL_TABLES, WOLFSSL_AES_NO_UNROLL (C) | "GCM_INT_MUL is only as constant time as the CPU multiply" (said of the GHASH that the default build takes on these boards; this build has GCM_SMALL instead, "which uses no multiplies or tables") | wolfssl/wolfcrypt/settings.h:6793 at v5.9.6-stable |
| wolfCrypt wc_AesGcm, Thumb-2 assembly (C, asm) | "GCM_INT_MUL is only as constant time as the CPU multiply" (said of the GHASH that the default build takes on these boards; this build has GHASH in assembly) | wolfssl/wolfcrypt/settings.h:6793 at v5.9.6-stable |
<!-- /table:crypto-timing-aes-gcm -->

## AES-CCM

AES-CCM is built on AES, as AES-GCM is, and is checked, timed and shown in the same way, but for this:

- **The message's length comes first.** It is part of the calculation, with the lengths of the additional data and the tag, so
  a streamed form is given them at the start. AES-GCM can take a message whose length is not known yet.
- **AES runs twice** for each block of the message, once for the tag and once to encrypt. There is no GHASH.
- **The nonce** is 7 to 13 bytes. The longer it is, the shorter the longest message: with 13 bytes, at most 65,535 bytes.

<details id="the-sets-aes-ccm" markdown="1">
<summary><strong>AES-CCM, set by set</strong>: the messages, key, nonce and tag lengths on the host and on the boards</summary>

| Set | Host | Boards |
|---|---|---|
| published | CAVP and Wycheproof: tags of 4 to 16 bytes, nonces of 7 to 13 | one case for each of Wycheproof's 26 combinations of key length (128 and 256 bits), nonce length and tag length |
| our messages | keys of 128 and 256 bits; messages up to the longest a nonce of 13 bytes allows; additional data around 65,280 bytes, where the way its length is written changes | our generated messages |
| changes | as for ChaCha20-Poly1305 | each of the tag's 128 bits |

</details>

A length that a library does not take by its own documentation, or that the build of it does not have, is named under the
host's table and is in no count. That goes for the key, the nonce, the tag, the message and the additional data. RustCrypto's
ccm fixes the nonce's and the tag's length in the type; the one built here has 13 and 16 bytes.

**One configuration of each library** shown is timed: the library's default or, where a library leaves the choice to the
caller, the one its own protocol layer takes. Its other options for AES, such as smaller tables or assembly, say "supported,
not tested". Where it has AES-GCM rows, both modes use the same AES, and those rows show what an option costs; where a row
there changes GHASH too, the difference holds both.

**Long calls** are counted as for AES-GCM. Cifra takes the longest. On the SAM D20 with the cache on it seals 4,096 bytes in 359
to 369 million cycles with a 128-bit key (7.5 to 7.7 seconds), and in 502 to 516 million with a 256-bit key (10.5 to 10.8
seconds). On the Pico 2 with the cache off its messages of 4,096 bytes could pass 4,294,967,295 cycles: "not timed".

What each library says, with the place:

<!-- table:crypto-words-aes-ccm -->
| Library | Nonce and tag | Who compares the tag | The output after a refused tag | One buffer for input and output | Beside the library's calls, inside the time |
|---|---|---|---|---|---|
| aes_dust | "tests every supported CCM nonce/tag-length combination" (README.md:175 at 5f792230) | "Tampered tag and ciphertext rejected; plaintext zeroed on failure" (README.md:134 at 5f792230) | "EAX, CCM, and GCM-SIV zero the output." (README.md:142 at 5f792230) | "All four AEAD modes also exercise in-place encryption and decryption" (README.md:139 at 5f792230) | nothing beside the library's call (kinds/crypto/adapter_aes_dust_ccm.c) |
| BearSSL | "The nonce length (`nonce_len`), in bytes, must be in the 7..13 range (inclusive). ... The tag length (`tag_len`), in bytes, must be in the 4..16 range, and be an even integer." (inc/bearssl_aead.h:940-944 at 7bea48e5) | "When decrypting, the tag value must be recomputed and compared with the received tag ... As an alternative to this function, the `br_ccm_check_tag()` function can be used to compute and check the tag value." (inc/bearssl_aead.h:1027-1031 at 7bea48e5) | nothing is said of the output after a refused tag; the text is decrypted before the caller can check the tag (inc/bearssl_aead.h at 7bea48e5) | "the provided data shall be plaintext, and it is encrypted in place. Otherwise, the data shall be ciphertext, and it is decrypted in place." (inc/bearssl_aead.h:999-1001 at 7bea48e5) | nothing beside the library's calls; in open the adapter calls br_ccm_check_tag, after the text has been decrypted, and its time is inside opening (kinds/crypto/adapter_bearssl_ccm.c) |
| Cifra | "Must be exactly `15 - L` bytes for a 128-bit block cipher. ... This must be 4, 6, 8, 10, 12, 14 or 16." (src/modes.h:465-468 at 90f76314) | "0 on success, non-zero on error. Plain is cleared on error." (src/modes.h:480 at 90f76314) | "Plain is cleared on error." (src/modes.h:480 at 90f76314) | nothing is said of input and output being one buffer; in place is supported by no word of the library, so not tested (src/modes.h at 90f76314) | nothing beside the library's call; on the boards also abort, which the library requires and a board without an operating system does not have (kinds/crypto/adapter_cifra_ccm.c) |
| RustCrypto ccm | "`M`: size of MAC tag in bytes, valid values: ... `N`: size of nonce, valid values:" (src/lib.rs:136-143 (ccm 0.6.1)); a nonce of 13 and a tag of 16 bytes in this build; the other sizes are type parameters of the crate (src/lib.rs:136-143 (ccm 0.6.1)) | "returning an error in the event the provided authentication tag is invalid for the given ciphertext" (src/lib.rs:232-233 (aead 0.6.1)) | nothing is said of the output after a refused tag (src/lib.rs (aead 0.6.1)) | "Custom reference types for code generic over in-place and buffer-to-buffer modes of operation." (README.md:10 (inout 0.2.6)) | the crate's own types for nonce and tag are made from the bytes in each call, and the tag is copied out (kinds/crypto/rust/rustcrypto_ccm/src/lib.rs) |
| tiny-crypto-c | "The nonce is 7..13 bytes (Appendix A.1). CCM tags have an even length of 4..16 bytes. The default entry points take those of at least TC_MIN_TAG_LEN (8, 10, 12, 14 or 16 by default). The _short_tag forms take those below it (4 or 6 by default)." (src/tiny_crypto/aes.h:351-355 at 5ac55ab2) | "A tag that fails to verify returns `TC_MISMATCH`" (docs/api.md:421-422 at 5ac55ab2) | "After the argument checks, every failure wipes the text output, separate or in place." (docs/api.md:421 at 5ac55ab2) | "Text input and output are the same buffer or fully disjoint." (docs/api.md:407 at 5ac55ab2) | nothing beside the library's calls; tags of 4 and 6 bytes go to its _short_tag calls (kinds/crypto/adapter_tiny_crypto_c_ccm.c) |
| TinyCrypt (Zephyr's fork) | "nonce is 13 bytes long" (lib/include/tinycrypt/ccm_mode.h:139 at 1012a3eb); "TinyCrypt CCM implementation accepts any even integer between 4 and 16, as suggested in SP 800-38C." (lib/include/tinycrypt/ccm_mode.h:55-57 at 1012a3eb) | "CCM decryption and tag verification procedure" (lib/include/tinycrypt/ccm_mode.h:162 at 1012a3eb) | nothing is said of the output after a refused tag (lib/include/tinycrypt/ccm_mode.h:161-190 at 1012a3eb) | nothing is said of input and output being one buffer; in place is supported by no word of the library, so not tested (lib/include/tinycrypt/ccm_mode.h at 1012a3eb) | the library keeps the tag right behind the text in one buffer; our program keeps them apart, so the adapter copies the text and the tag once per call, and that time is inside sealing and opening (kinds/crypto/adapter_tinycrypt_ccm.c) |
| wolfCrypt | "CCM_NONCE_MIN_SZ = 7, CCM_NONCE_MAX_SZ = 13," (wolfssl/wolfcrypt/aes.h:342-343 at v5.9.6-stable); "length of the authentication tag: 4, 6, 8, 10, 12, 14 or 16 bytes (RFC 3610, SP 800-38C). This function does not check WOLFSSL_MIN_AUTH_TAG_SZ." (doc/dox_comments/header_files/aes.h:701-703 at v5.9.6-stable) | "AES_CCM_AUTH_E If the authentication tag does not match the supplied authentication code vector, authTag." (doc/dox_comments/header_files/aes.h:745-746 at v5.9.6-stable) | "If a nonzero error code is returned, the output data is undefined. However, callers must unconditionally zeroize the output buffer to guard against leakage of cleartext data." (doc/dox_comments/header_files/aes.h:740-742 at v5.9.6-stable) | nothing is said of input and output being one buffer; in place is supported by no word of the library, so not tested (doc/dox_comments/header_files/aes.h at v5.9.6-stable) | nothing beside the library's calls. After a refused tag the library asks the caller to clear the output; our adapter does not, so that the page can say what stood there (kinds/crypto/adapter_wolfssl_ccm.c) |
<!-- /table:crypto-words-aes-ccm -->

Each library's own words on timing; none of it was tested by this series:

<!-- table:crypto-timing-aes-ccm -->
| Library | Its own words | Where |
|---|---|---|
| aes_dust | "The implementation is tuned for minimal size rather than constant-time behaviour. Evaluate side-channel resistance for your threat model before deploying the code in high-assurance environments." | README.md:302 at 5f792230 |
| BearSSL br_ccm, aes_ct (C) | "`aes_ct` is a constant-time implementation of AES; its code is about as big as that of `aes_big`, while its performance is comparable to that of `aes_small`." | inc/bearssl_block.h:319-321 at 7bea48e5 |
| BearSSL br_ccm, aes_small (C) | "`aes_small` is an AES implementation optimized for code size. It is substantially slower than `aes_big`; it is not constant-time either." | inc/bearssl_block.h:315-317 at 7bea48e5 |
| Cifra | "Define this as 1 if you need cache side channel protection. ... The default is on. This will have some performance impact, especially on AES." (said in its configuration file of the AES tables) | src/cf_config.h:47-53 at 90f76314 |
| RustCrypto ccm | "No security audits of this crate have ever been performed, and it has not been thoroughly assessed to ensure its operation is constant-time on common CPU architectures." | README.md:21-23 (ccm 0.6.1) |
| tiny-crypto-c | "AES and DES default to constant-time S-boxes. The optional `fast` mode uses secret-indexed table lookups." | docs/README-C.md:28-29 at 5ac55ab2 |
| TinyCrypt (Zephyr's fork) | "Constant-time algorithm to compare if two sequences of bytes are equal" (said of the comparison of the tags) | lib/include/tinycrypt/utils.h:108 at 1012a3eb |
| wolfCrypt | "Touch every AES table cache line per lookup for cache-timing resistance (default: enabled on RISC-V, disabled elsewhere)" | configure.ac:3763 at v5.9.6-stable |
<!-- /table:crypto-timing-aes-ccm -->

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
<summary><strong>Change log</strong>: what changed in this kind's method, newest first; the changes that concern every kind are in the <a href="changes.html">change log</a></summary>

- <span id="log-2026-12-29-tiny-crypto-c"></span>**2026-12-29**: tiny-crypto-c 3.0.1 to 4.0.0, the same code in what we build: every image is the same byte for byte, so
  its records stand. Every known answer is given again on the host.
- <span id="log-2026-12-27-aes-ccm"></span>**2026-12-27**: [AES-CCM](#aes-ccm) beside the three others: one configuration of each of seven libraries. TinyCrypt,
  from Zephyr's fork, is new in this kind. Five options of the libraries' AES are "supported, not tested". Every known answer
  is given, on the boards measured and on the host. No number of the three other jobs moved because of it.
- <span id="log-2026-12-27-tiny-crypto-c"></span>**2026-12-27**: tiny-crypto-c 3.0.0 to 3.0.1, the same code in what we build. Its two AES-GCM configurations measured again
  on the two Cortex-M0+ boards, now without `-ffreestanding` ([compiler flags](#compiler-flags)). No timed operation moved by
  more than 0.2 %; flash 76 to 84 bytes larger, stack 8 bytes. Sealing 4,096 bytes, cache on, lowest to highest over the
  eight placements, in cycles:

    | | Old | New |
    |---|---|---|
    | NUCLEO-G0B1RE, default | 91,572,990 to 94,690,014 | 91,574,995 to 94,687,960 |
    | NUCLEO-G0B1RE, the fast options | 5,781,655 to 5,783,919 | 5,780,589 to 5,784,926 |
    | SAM D20 Xplained Pro, default | 86,800,510 to 86,927,474 | 86,802,269 to 86,926,178 |
    | SAM D20 Xplained Pro, the fast options | 6,012,662 to 6,030,143 | 6,012,870 to 6,029,886 |

- <span id="log-2026-12-25-aes-gcm"></span>**2026-12-25**: [AES-GCM](#aes-gcm) beside the two others, on all six boards but for wolfCrypt's Thumb-2 assembly
  (four) and Mbed TLS with its tables in RAM (five). Every known answer is given, the assembly's on the boards only. No number of SHA-256 or ChaCha20-Poly1305
  moved because of it.
- <span id="log-2026-12-25-measured-again"></span>**2026-12-25**: SHA-256 and ChaCha20-Poly1305 in C measured again without `-ffreestanding` on the four boards that
  are not Cortex-M0+. Mbed TLS (4,096 bytes): 41 to 68 % fewer cycles to seal, 2 to 34 % fewer to hash, flash 96 to 496
  bytes smaller. The others: from 9 % fewer to 10 % more cycles, flash from 240 bytes smaller to 72 larger.
- <span id="log-2026-12-24-freestanding"></span>**2026-12-24**: the compiler flag `-ffreestanding` is described ([compiler flags](#compiler-flags)). No number changed.
- <span id="log-2026-12-23-chacha20-poly1305"></span>**2026-12-23**: [ChaCha20-Poly1305](#chacha20-poly1305), 17 configurations of 11 libraries, 15 of them on all six
  boards. Every known answer is given, the assembly's on the boards only. No number of SHA-256 moved.
- <span id="log-2026-12-23-built-and-timed"></span>**2026-12-23**: what was built and timed is shown for every configuration, on the results page and at each row of the
  comparison. No number moved.
- <span id="log-2026-12-22-first-series"></span>**2026-12-22**: the first series: SHA-256, 18 configurations of 8 libraries on six boards (16 on the two Cortex-M0+).

</details>
