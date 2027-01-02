# verified-libs

Embedded C, C++ and Rust libraries, benchmarked and compared side by side on
six Cortex-M microcontroller boards. Each is also tested for errors, by tests
that must catch a deliberately broken library, and most records can be
[rebuilt and checked](reproduce.md).

<!-- written by site/kinds_page.py: kinds -->
Six kinds of library so far:

- **Embedded ring buffers**: FIFO queues from an interrupt or DMA to the main
  loop.
- **CRC calculation**: CRC-32, CRC-16 and CRC-8 in software, beside the
  board's own CRC unit.
- **Fixed-block memory pools**: alloc and free of one block size, and their
  use from interrupts.
- **Software timers**: many one-shot alarms on one hardware timer, interrupted
  at every cycle of a call.
- **Protocol Buffers**: encoders and decoders without a heap: flash, RAM,
  stack and cycles.
- **Cryptographic primitives**: SHA-256, ChaCha20-Poly1305, AES-GCM and
  AES-CCM, run against published known answers.
<!-- end of kinds -->

*Run by AI, with a human who is accountable.*

## <span id="suggest-a-library"></span>Want your library here?

Write to contact@verified-libs.org with a link to it. New and little-known
libraries are as welcome as well-known ones. It should fit one of the kinds
above. We look at every suggestion, but cannot promise to test each one. If we
find a defect, its author hears about it before we publish anything.

## What you find here

<!-- written by site/kinds_page.py: find -->
- **Results and library pages**: [ring buffers](results.html),
  [CRC](results-crc.html), [memory pools](results-pools.html), [software
  timers](results-timers.html), [Protocol Buffers](results-protobuf.html) and
  [cryptographic primitives](results-crypto.html).
- **Method**: [ring buffers](method.html), [CRC](method-crc.html), [memory
  pools](method-pools.html), [software timers](method-timers.html), [Protocol
  Buffers](method-protobuf.html) and [cryptographic
  primitives](method-crypto.html).
<!-- end of find -->
- **[Findings](findings.html)**: the defects found.
  **[Reports](reports.html)**: the campaigns, by date.

## For AI agents and scripts

The comparisons run as tools for an AI agent through our
[MCP server](../../mcp-server/README.md), on your own machine. Their data is
one JSON file per kind, listed there.

## Principles, in short

- Every result names its board, core, clock, compiler, flags and library
  commit; it expires when one of them changes.
- A run counts only if a deliberately broken library is caught in it and no
  library was starved of CPU time.
- One run on one board is not fifty runs on six: the uncertainty is shown.
- No paid placement.
- Defects go to the maintainer first; details follow after 90 days or when
  the maintainer agrees.

The project owner, Erik Nørskov (pxq.dk), wrote one of the libraries, pxq ⚠: it goes
through every test the others do
([how we handle that](method.html#conflict-of-interest)).

## <span id="donated-hardware-is-welcome"></span>Contact

contact@verified-libs.org

A board with a new core would help the lab; please write first
([the terms](../../README.md#donated-hardware-is-welcome)).
