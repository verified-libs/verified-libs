# The cryptographic-primitives kind's reference vectors

## NIST CAVP, SHA-256 (byte-oriented)

SHA256ShortMsg.rsp, SHA256LongMsg.rsp and SHA256Monte.rsp, unchanged, from the NIST Cryptographic Algorithm Validation
Program's SHA test vectors for byte-oriented implementations: shabytetestvectors.zip, fetched 2026-12-21 from
https://csrc.nist.gov/CSRC/media/Projects/Cryptographic-Algorithm-Validation-Program/documents/shs/shabytetestvectors.zip
(sha256 929ef80b7b3418aca026643f6f248815913b60e01741a44bba9e118067f4c9b8). The files' own headers: "CAVS 11.0" /
"CAVS 11.1", generated 2011.

| File | sha256 | Vectors |
|---|---|---|
| SHA256ShortMsg.rsp | 75e1cb83994638481808e225b9eb0c1ebd0c232d952ac42b61abce6363be283c | 65 messages of 0 to 64 bytes |
| SHA256LongMsg.rsp | 6fac36f37360bcf74ffcf4465c18e30d6d5a04cc90885b901fc3130c16060974 | 64 messages of 163 to 6400 bytes |
| SHA256Monte.rsp | 29ea30c6bb4b84e425fb8c1d731c6bb852dac935825f2bd1143e5d3c4f10bfb9 | a seed and 100 checkpoints (Monte Carlo test, SHAVS) |

These test vectors are a work of the United States Government (NIST) and, as such, are not subject to copyright
protection within the United States. They are provided by NIST as is, without warranty of any kind; we attribute them
to the National Institute of Standards and Technology, Cryptographic Algorithm Validation Program.

## NIST CAVP, AES-GCM

nist/gcmtestvectors.zip is not in the repository, for its size (9.2 MB): "fetch.sh --vectors" fetches it for the host test
and checks its sha256 (vectors.lock). It is used unchanged, from the same program, fetched 2026-12-21 from
https://csrc.nist.gov/CSRC/media/Projects/Cryptographic-Algorithm-Validation-Program/documents/mac/gcmtestvectors.zip
(sha256 f9fc479e134cde2980b3bb7cddbcb567b2cd96fd753835243ed067699f26a023). "CAVS 14.0", generated 2012. Six files, one
to encrypt and one to decrypt per key of 128, 192 and 256 bits, 7,875 cases each: nonces of 1, 12 and 128 bytes, tags of
4 to 16 bytes, messages of up to 51 bytes and additional data of up to 90; 11,908 of the cases to decrypt must be refused. The terms are
the ones above. The host test runs them all.

## NIST CAVP, AES-CCM

nist/ccmtestvectors.zip is fetched in the same way, from the same program, fetched 2026-12-26 from
https://csrc.nist.gov/CSRC/media/Projects/Cryptographic-Algorithm-Validation-Program/documents/mac/ccmtestvectors.zip
(sha256 0e3c96761bd8f1a0b4dfe666146c32f7d367a49968375ff091b8da9ecaa673aa). "CAVS 11.0", generated 2011. Used: the .rsp files of its five
tests (VADT, VNT, VPT and VTT to encrypt, DVPT to decrypt) for keys of 128, 192 and 256 bits, 2,880 cases: nonces of 7 to 13
bytes, tags of 4 to 16, messages of up to 24 bytes and additional data of up to 32; 480 of the 720 cases to decrypt must be
refused. The terms are the ones above. The host test runs them all.

## Wycheproof, ChaCha20-Poly1305, AES-GCM and AES-CCM

wycheproof/chacha20_poly1305_test.json, wycheproof/chacha20_counter_test.json, wycheproof/aes_gcm_test.json, wycheproof/aes_ccm_test.json and
wycheproof/LICENSE, unchanged, from Project Wycheproof (https://github.com/C2SP/wycheproof, testvectors_v1/, commit
cb2308fa39a7451e03405ef4796d62dc9924d82d, fetched 2026-12-22, aes_ccm_test.json 2026-12-26). Apache License 2.0, wycheproof/LICENSE.

| File | sha256 | Cases |
|---|---|---|
| chacha20_poly1305_test.json | fe61d25f90e1bde4461d00eafe61049e5f29bd999f36b766df9cda90906ad53d | 325: 256 valid, 60 with a changed tag, 9 with a nonce length the algorithm does not have |
| chacha20_counter_test.json | 9d6f49de8bbcd75f97c41911f8132a44b8b968fcf50129ee7fada261b6f75f01 | 42 of the bare cipher near the end of its block counter; used: the 14 with the 96-bit nonce |
| aes_gcm_test.json | 985e5ecc172e181eaf49e89508b9470dcf478002eb7e8559c707eb42dc97dfe7 | 316: 229 valid, 81 with a changed tag, 6 with a nonce without a byte, which AES-GCM does not have |
| aes_ccm_test.json | e713a981df1f261098245f4a1031a34a611df93e0d83f4a6a2c1a13e9ba62d7b | 552: 405 valid, 81 with a changed tag, 66 with a nonce or tag length AES-CCM does not have |
| LICENSE | 58d1e17ffe5109a7ae296caafcadfdbe6a7d176f0bc4ab01e12a689b0499d8bd | |

The boards run ChaCha20-Poly1305's 135 valid cases that Wycheproof marks as edge cases, and AES-GCM's 75 valid ones with
a 128- or 256-bit key that are not in its Pseudorandom group, and of AES-CCM's one case for each of the 26 combinations of key
(128, 256 bits), nonce and tag length (bench/gen-aead.py); the host test runs all of them.

## RFC 8439

rfc8439.txt, the whole document, unchanged, from https://www.rfc-editor.org/rfc/rfc8439.txt (fetched 2026-12-22, sha256
25bef70fbf7a07ff45c2fe4cb7c6ce954eac687413d8610603268b4e4415324c): Y. Nir and A. Langley, "ChaCha20 and Poly1305 for
IETF Protocols", June 2018. Copyright (c) 2018 IETF Trust and the persons identified as the document authors; the IETF
Trust's Legal Provisions (https://trustee.ietf.org/license-info) allow copies in full and without modification, so it is
kept whole. bench/gen-aead.py reads its two AEAD examples out of it: section 2.8.2 (encryption; also Wycheproof's case
1) and appendix A.5 (decryption).

## Ours: generated lengths

The kind's own vectors (bench/gen-vectors.py): messages of a fixed pattern (byte i is (i * 167 + 13) mod 256, xor
(i >> 8) mod 256) at the lengths the host test and the board images use, with their digests from the toolchain
image's Python hashlib (OpenSSL), checked against the CAVP files through our reference (ref_sha256.c) before use.
They are generated at build time, not stored.

The AEAD primitives' generated cases (bench/gen-aead.py) use the same pattern for key, nonce, additional data and
message. We have no AEAD of our own: their answers come from the toolchain image's OpenSSL, which the generator first
checks against every valid published case above.

## Ours: AES-GCM's counter wrap

bench/gcm_wrap_vectors.py: GCM counts blocks in 32 bits, and the count starts at a value the nonce decides unless the
nonce has 12 bytes. Wycheproof's cases in which the count wraps are 40 bytes long. These 279 are messages of up to 8,208 bytes; in 189
the count wraps inside the message. The program chooses the starting value and solves for the nonce that gives it. It has an
AES and a GCM of its own, in plain Python, so the answers do not rest on OpenSSL; the generator
compares them with OpenSSL's, and its own with every valid case of Wycheproof's.
