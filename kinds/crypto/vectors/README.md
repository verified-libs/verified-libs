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

## Ours: generated lengths

The kind's own vectors (bench/gen-vectors.py): messages of a fixed pattern (byte i is (i * 167 + 13) mod 256, xor
(i >> 8) mod 256) at the lengths the host test and the board images use, with their digests from the toolchain
image's Python hashlib (OpenSSL), checked against the CAVP files through our reference (ref_sha256.c) before use.
They are generated at build time, not stored.
