<!-- vl-note 000030 N3 -->
- **[N3]** diffstorm up to `547d0812` had two defects, found by GenMC and a host
  reproducer: the 1-byte overwrite flag was accessed with 32-bit loads/stores,
  so uninitialised padding could turn overwrite mode on (silent data loss),
  and the consumer lacked acquire ordering (matters across cores). The stress
  test passed only because the test object is in zeroed memory. Reported on
  2026-11-08; the maintainer fixed both the same day (`91ae20b`). The row is
  `3a3df1c6` (v1.5): GenMC passes (624), the reproducer gives the correct
  result, and the board stress (single and block, flash and SRAM,
  2026-12-15) has 0 errors.
  The maintainer agreed on 2026-11-09 to publication before the 90 days were
  over.
  See [the finding](verify/findings/diffstorm-cb-overwrite-padding/README.md).
