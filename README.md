# verified-libs / project

Embedded C, C++ and Rust libraries, benchmarked and compared side by side on six Cortex-M microcontroller boards, and
tested for errors. Every number has its record and its source.

**Website: [verified-libs.org](https://verified-libs.org)** ·
[all results](https://verified-libs.org/kinds.html) ·
[check a number yourself, with or without a board](site/content/reproduce.md)

<!-- written by site/kinds_page.py: kinds -->
Six kinds of library so far, all for microcontrollers on six boards:

- embedded ring buffer (FIFO) libraries: speed, code size, interrupt stress
  tests and model checks ([results](https://verified-libs.org/results.html) ·
  [method](https://verified-libs.org/method.html) · [compare the
  libraries](https://verified-libs.org/compare.html));
- CRC calculation, by libraries that compute a CRC in software and, where it
  was measured, the board's CRC unit beside them: cycles per call and per byte
  ([results](https://verified-libs.org/results-crc.html) ·
  [method](https://verified-libs.org/method-crc.html) · [compare the
  libraries](https://verified-libs.org/compare-crc.html));
- fixed-block memory pools: cycles per alloc and free, bytes, and their use
  from interrupts ([results](https://verified-libs.org/results-pools.html) ·
  [method](https://verified-libs.org/method-pools.html) · [compare the
  libraries](https://verified-libs.org/compare-pools.html));
- software timers: whether each library keeps its documented promises with an
  interrupt at every cycle of a start or a stop, and its bytes and cycles
  ([results](https://verified-libs.org/results-timers.html) ·
  [method](https://verified-libs.org/method-timers.html) · [compare the
  libraries](https://verified-libs.org/compare-timers.html));
- Protocol Buffers encoders and decoders without a heap: bytes, stack and
  cycles ([results](https://verified-libs.org/results-protobuf.html) ·
  [method](https://verified-libs.org/method-protobuf.html) · [compare the
  libraries](https://verified-libs.org/compare-protobuf.html));
- cryptographic primitives: software SHA-256, ChaCha20-Poly1305, AES-GCM and
  AES-CCM, known answers, cycles and bytes
  ([results](https://verified-libs.org/results-crypto.html) ·
  [method](https://verified-libs.org/method-crypto.html) · [compare the
  libraries](https://verified-libs.org/compare-crypto.html)).
<!-- end of kinds -->

## Contents

This repository holds what is needed to trace and repeat every number on the site. The numbers are cycle counts on the
boards, not timings of the Linux machine that drives them.

| Where | What |
|---|---|
| [`RESULTS.md`](RESULTS.md) | the ring buffers' results in one place: speed, interrupt stress, GenMC, findings |
| [`records/`](records/README.md) | the result records |
| [`reports/`](reports/) | the campaigns, by date |
| [`firmware/nrf5340-rb-bench/`](firmware/nrf5340-rb-bench/README.md) | ring buffer benchmark: push and pop cycles per library |
| [`firmware/nrf5340-rb-stress/`](firmware/nrf5340-rb-stress/README.md) | stress test between an interrupt and the main loop, with a negative control |
| [`verify/genmc/`](verify/genmc/README.md) | GenMC model checks with negative controls (lwrb, diffstorm) |
| [`verify/findings/`](verify/findings/) | defects found, each with reproducer and status (maintainer first) |
| [`toolchain/`](toolchain/README.md) | pinned container with GenMC, CBMC, clang, arm-none-eabi GCC, Rust and Miri |
| [`mcp-server/`](mcp-server/README.md) | MCP server: the comparison as tools for AI agents, the same answers as the website |

What changed in the method, and how it affects the numbers, is in the [change log](site/content/changes.md); the changes of
one kind alone are at the foot of its method page.

## <span id="suggest-a-library"></span>Want your library here?

Write to contact@verified-libs.org with a link to it. New and little-known
libraries are as welcome as well-known ones. It should fit one of the kinds
above. We look at every suggestion, but cannot promise to test each one. If we
find a defect, its author hears about it before we publish anything.

## Donated hardware is welcome

The lab runs six boards today: nRF5340 DK, NUCLEO-G0B1RE, NUCLEO-G474RE, NUCLEO-H723ZG, SAM D20 Xplained Pro and
Raspberry Pi Pico 2. More cores and vendors make the results more useful, for example RISC-V or Cortex-M cores that are
not in the lab yet.

If you can give a board (with a debug probe, if it needs one), please write to contact@verified-libs.org first, before you
send anything, so we can check that it fits the lab. A second board of a kind we already have is welcome where it lets
campaigns run in parallel (today: SAM D20 Xplained Pro first, then NUCLEO-G0B1RE and NUCLEO-G474RE).

A donated board is used for every library in the same way: a donation does not buy placement or change a result. Instead of
a thank-you, the hardware table of the [method page](site/content/method.md#hardware) says where each board came from
("donated by" and your name, or just "donated" if you prefer). If a vendor donates its own board, the results for that
board say so. Today every board in the lab was bought by the project.

## Licence

| What | Licence |
|---|---|
| Code: scripts, firmware harness, adapters, build and configuration files | [MIT](LICENSE) |
| Texts and results: the Markdown documents, the website's texts, `records/` and `site/data/` | [CC BY 4.0](LICENSE-docs): reuse and republish them, also commercially, if you credit verified-libs and link the licence |
| The libraries that are tested | their own; they are not in this repository |

The copyright is held by Erik N (pxq.dk) for the verified-libs project, to be moved to a verified-libs association or
company if one is set up. Contributions to the repository are accepted under the contributor agreement in
[CONTRIBUTING.md](CONTRIBUTING.md) (draft, not yet in use); contributors are named in [AUTHORS](AUTHORS).

Neither licence gives a right to use the name "verified-libs" to suggest that the project approves, certifies or recommends
a library or product. Citing our results with credit, as above, is welcome.
