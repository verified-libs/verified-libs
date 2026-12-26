# verified-libs

An open, verified registry of specialist libraries: measured on real
hardware, stress-tested with a negative control that must be caught, and
model-checked where the library promises lock-free concurrency. Most
records can be [rebuilt and checked](reproduce.md) from the repository.

<!-- written by site/kinds_page.py: kinds -->
Six kinds of library so far:

- **Embedded ring buffers**: interrupt or DMA to main loop on Cortex-M, in C,
  C++ and Rust.
- **CRC calculation**: CRC-32, CRC-16 and CRC-8 on Cortex-M, by libraries in
  C, C++ and Rust that compute it in software and, on the boards that have
  one, by the board's CRC unit beside them.
- **Fixed-block memory pools**: alloc and free of one block size on Cortex-M,
  in C, C++ and Rust, measured in one context, and their use from interrupts
  tested in a series of its own (an interrupt at every cycle of a call; a
  library used in a way it does not document is never called failing).
- **Software timers**: many one-shot alarms on one hardware timer, on
  Cortex-M, in C and Rust: whether each library keeps its documented promises
  with an interrupt at every cycle of a start or a stop, and what it does
  where it promises nothing.
- **Protocol Buffers**: encoders and decoders without a heap on Cortex-M, in
  C, C++ and Rust: the flash, RAM and stack each takes, and the cycles of an
  encode and of a decode.
- **Cryptographic primitives**: software implementations of SHA-256,
  ChaCha20-Poly1305 and AES-GCM, run against published known answers on up to
  six boards, with the cycles per byte and the bytes of flash and RAM each one
  takes.
<!-- end of kinds -->

*Run by AI, with a human who is accountable.*

## What you find here

<!-- written by site/kinds_page.py: find -->
- **[Results](kinds.html)**: the results of each kind, embedded ring buffers,
  CRC calculation, fixed-block memory pools, software timers, Protocol Buffers
  encoders and decoders and the cryptographic primitives, each with the exact
  versions, compiler flags and boards.
- **Library pages**: one page per library with what was measured of it, its
  version and the records: [ring buffers](results.html#library-pages),
  [CRC](results-crc.html#library-pages), [memory
  pools](results-pools.html#library-pages), [software
  timers](results-timers.html#library-pages), [Protocol
  Buffers](results-protobuf.html#library-pages) and [cryptographic
  primitives](results-crypto.html#library-pages).
- **Method**: how each number is produced, and the rules that decide whether a
  run counts: [ring buffers](method.html), [CRC](method-crc.html), [memory
  pools](method-pools.html), [software timers](method-timers.html), [Protocol
  Buffers](method-protobuf.html) and [cryptographic
  primitives](method-crypto.html).
<!-- end of find -->
- **[Findings](findings.html)**: defects found in libraries, published
  after the maintainer has been told.
- **[Reports](reports.html)**: the campaign and measurement reports, in
  date order.

## For AI agents and scripts

The comparisons can be read without a browser:

<!-- written by site/kinds_page.py: agents -->
- **[MCP server](../../mcp-server/README.md)**: the comparisons as tools for
  an AI agent (Model Context Protocol). It gives the same rows in the same
  order as the comparison pages for [ring buffers](compare.html) (with the
  notes and published findings, and which library the project owner wrote),
  [CRC](compare-crc.html) (`list_crc_configurations`, `compare_crc`), [memory
  pools](compare-pools.html) (`list_pool_configurations`, `compare_pools`),
  [software timers](compare-timers.html) (`list_timer_configurations`,
  `compare_timers`), [Protocol Buffers](compare-protobuf.html)
  (`list_protobuf_configurations`, `compare_protobuf`) and [cryptographic
  primitives](compare-crypto.html) (`list_crypto_configurations`,
  `compare_crypto`). It runs on your own machine from a copy of the
  repository; there is no hosted server.
- **[data/libs.json](data/libs.json)**: the data behind the ring buffers'
  comparison page as one JSON file: every number of the page, and the records
  and campaigns it comes from. [`site/gen_libdata.py`](../gen_libdata.py) says
  where each field comes from. The layout follows the page and can change with
  it.
- **[data/crc.json](data/crc.json)**: the data behind the CRC comparison page,
  written from the CRC records by [`site/crc_data.py`](../crc_data.py), which
  says where each field comes from (the file's `about`).
- **[data/pools.json](data/pools.json)**: the data behind the memory pools'
  comparison page, written from the pools records by
  [`site/pools_data.py`](../pools_data.py), which says where each field comes
  from (the file's `about`).
- **[data/timers.json](data/timers.json)**: the data behind the software
  timers' comparison page, written from the timers records by
  [`site/timers_data.py`](../timers_data.py).
- **[data/protobuf.json](data/protobuf.json)**: the data behind the Protocol
  Buffers comparison page, written from the Protocol Buffers records by
  [`site/protobuf_data.py`](../protobuf_data.py).
- **[data/crypto.json](data/crypto.json)**: the data behind the cryptographic
  primitives' comparison page, written by
  [`site/crypto_data.py`](../crypto_data.py).
<!-- end of agents -->

## Principles, in short

- Every result says what it was measured on: board, core, clock, compiler,
  flags, library commit. Results expire when any of these change.
- A test run counts only if a deliberately broken buffer (the negative
  control) is caught in it, and no library was starved of CPU time.
- Uncertainty is shown, not hidden: one run on one board is not the same as
  fifty runs on six.
- No paid placement. The test suite ships with the results.
- Defects are reported to the maintainer first; details are published after
  90 days or when the maintainer agrees.
- **The project owner wrote one of the libraries.** pxq
  RingBuffer_PackedState is by Erik N (pxq.dk), who runs this project. It
  is marked ⚠ in the comparison and the results and goes through every
  test the others do, in more modes.
  [How we handle that](method.html#conflict-of-interest).

## Suggest a library

Do you think a library belongs on the test list, your own or one you use?
Write to contact@verified-libs.org with a link, the version, and what it
promises (for example "one producer and one consumer, interrupt-safe
without locks"). The libraries are chosen by how widely they are used and
by what they claim; a suggestion is welcome but not a promise to test it.
Every library tested goes through the same tests, and the results are
published as they come out. If we find a defect, the maintainer hears
about it first.

## Donated hardware is welcome

The lab runs six boards today: nRF5340 DK, NUCLEO-G0B1RE, NUCLEO-G474RE,
NUCLEO-H723ZG, SAM D20 Xplained Pro and Raspberry Pi Pico 2. Every new core
or vendor makes the results more useful, for example RISC-V or Cortex-M
cores that are not in the lab yet. If you can give a board (with a debug
probe, if it needs one), please write to contact@verified-libs.org first,
before you send anything, so we can check that it fits the lab. A second
board of a kind we already have is welcome too where it lets campaigns run
in parallel (today: SAM D20 Xplained Pro first, then NUCLEO-G0B1RE and
NUCLEO-G474RE). A donated board is used for every library in the same way: a
donation does not buy placement or change a result. Instead of a thank-you,
the lab's hardware list says where each board came from ("donated by" and
your name, or just "donated" if you prefer), and if a vendor donates its own
board, the results for that board say so. Today every board in the lab was
bought by the project.

## Contact

contact@verified-libs.org
