# Results: cryptographic primitives

The results of one of the kinds of library ([all kinds](kinds.md)). Software implementations
of SHA-256 and of ChaCha20-Poly1305, run against published known answers on the host and on up to six boards, with the cycles
at several message lengths as the range over the placements of the code, cache on and off, and the bytes of flash and
RAM each takes; every number comes from a record.

This series does not measure whether the time taken depends on the data or the key; where a library says something
about its timing, its own words are quoted with their source.

These results say whether each implementation gives the published answers, and what it costs in cycles and bytes on
these boards. They are not a review of a library's security, and not a recommendation to use it.

Mbed TLS is built with `-ffreestanding`, which makes Mbed TLS's code larger on the Cortex-M4, M7 and
M33 and can cost it cycles ([see the method](method-crypto.md#compiler-flags)).

**[Compare them →](compare-crypto.html)**

<!-- table:crypto -->
<!-- /table:crypto -->
