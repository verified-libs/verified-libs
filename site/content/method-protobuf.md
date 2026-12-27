# Method: how Protocol Buffers encoders and decoders are measured

<!-- written by site/kinds_page.py: opening -->
The method of one of the six kinds of library so far ([all kinds](kinds.md));
the other kinds': [embedded ring buffers](method.md), [CRC
calculation](method-crc.md), [fixed-block memory pools](method-pools.md),
[software timers](method-timers.md) and [the cryptographic
primitives](method-crypto.md).
<!-- end of opening -->

The results are on the [results page](results-protobuf.md) and the
[comparison page](compare-protobuf.html). The code, the options of each library
and how its generator is run are in [`kinds/protobuf`](../../kinds/protobuf/README.md);
how the boards run it is in [`kinds/protobuf/bench`](../../kinds/protobuf/bench/README.md).

## What is compared

Libraries that encode and decode Protocol Buffers messages in C, C++ or Rust
without a heap: each library's own generator makes code for one set of
messages, and one adapter per library (`kinds/protobuf/codec.h`, the same
interface for all) calls it. A library is compared only on the messages its
documentation claims, and never scored down for one it does not claim.

- **The messages:** five a device would use, the same `.proto` files for every
  library (`kinds/protobuf/schema`): M1 Reading (scalars of every wire type),
  M2 Config (a string, bytes, a repeated packed scalar, a repeated message), M3
  Nested (three levels deep), M4 Choice (a `oneof`), M5 Table (a map); and M1
  and M2 in proto2 for the libraries that claim proto2.
- **The sizes:** the same for every library, each in its own options format:
  strings and bytes 32, repeated scalars 16, repeated messages 4, map entries 8.
  A library's RAM follows these sizes; larger ones cost more.
- **Our reference:** a plain C encoder and decoder of the five messages with
  every length checked and no heap (`kinds/protobuf/ref_codec.c`). It is timed in
  every image beside the configuration, as in the other kinds. It is not a
  library and has no score of its own.

## The timed value sets

One set of values per message, every field set, at typical sizes
(`kinds/protobuf/bench/vectors.py`):

| Message | The timed values |
|---|---|
| M1 Reading | all eight fields |
| M2 Config | a 9-byte name, a 16-byte key, 8 levels of 1 to 3 bytes, 2 points |
| M3 Nested | both nested levels set |
| M4 Choice | the string member |
| M5 Table | 4 entries |
| M1b, M2b (proto2) | every field |

The encoded size of each set per library is on the results page: two
libraries may write different valid bytes for the same values.

## What is timed

Two operations per message, each 256 calls with the cache off and on:

- **encode**, from the library's own form already filled (the copy from our
  values into that form is outside the timed call);
- **decode, then read every field once**, in one timed call. A library with
  views or lazy fields does its work when a field is read; a library with
  structures does it in the decode. Reading every field once makes the two
  the same work.

Every call's result is checked: the error code, a checksum of the values read
(the same for every library), and our reference's reading of the bytes the
library wrote. A wrong result is a problem of the run, and a record needs none.

A number on the pages is the mean of a message's 256 calls as the range over
**eight placements** of the code (the same configuration built eight times with
its code moved by 0, 4 ... 28 bytes), first pass, with the counter's own
overhead subtracted. Each image runs in two passes. Two rows differ only where
their ranges do not overlap. As in every kind since benchmark version 2, the
library lies at least 6 KB from the code that calls it (a far call).

**The two passes** must agree: each mean within 1 % or 0.05 cycles. On the
Raspberry Pi Pico 2 with the cache on, code runs through the XIP cache of the
QSPI flash, whose spread on single cells is about 1 to 2 %: there a mean
outside is judged by its fastest call, and where that is outside too the cell
is flagged in the record (`pass_agreement.outside`, both passes' means and
fastest calls). The pages show such a cell with a mark, ⚑, and both passes'
means of the placement. No run is chosen between, and none is made again to
replace one.

## The build

The same for every library on a board, in the toolchain image
`verified-libs/toolchain:2026-11-29` (the image of 2026-11-13 with one layer:
protoc, the Python protobuf packages, the fuzzer and sanitizer runtime):

- C at `-O2`; C++ at `-O2` with `-fno-exceptions -fno-rtti
  -fno-threadsafe-statics`; Rust at `opt-level = 2` with `panic = "abort"`.
- **Soft float everywhere.** No board's start-up enables the FPU, and the C and
  C++ code is built with `-mfloat-abi=soft`. Rust's `eabi` targets use the
  soft-float ABI, but rustc's `-C target-cpu=<core>` turns on the FPU for code
  generation on the cores that have one (Cortex-M4F, M7, M33), so a function
  may still hold floating-point instructions (rustc's platform documentation,
  "arm-none-eabi"). On those cores the crates are built with `-C
  target-cpu=<core> -C target-feature=-fpregs`, as that documentation says to
  turn the feature off. The build disassembles every object and library of an
  image and refuses one that holds a floating-point instruction
  (`kinds/protobuf/bench/onepb.py`, `vfp_check`). So a float field costs the
  same software routines in every language, and no number here uses the FPU.
- Each generator runs offline in the image; the generated code is never
  committed: it is made again at every build, and its sha256 is in every record.

## Bytes and stack

**Bytes**, from each board's own images, never from a separate build: each
image's link map against a null image (the same harness and reference with a
codec that does nothing). What is counted is the input sections, by object,
that the configuration's image has and the null image has not:

- *flash:* the library's code and constants; its generated code; ours (the
  adapter); the Rust core and the toolchain's libraries a configuration pulls
  in. For a header-only C++ library, its templates are instantiated in the
  adapter and the generated code, so library and generated code are one
  number, given as ours.
- *static RAM:* the message structures and the library's own statics; not our
  guard words and not the input and output buffers.

**Stack**, by stack painting: before the call, the stack below the harness's
frame is filled with a pattern down to a limit; after it, the deepest
overwritten word gives the depth. The null codec's depth for the same call is
subtracted, so the number is the library's and its generated code's own. On a
view or callback library the stack is most of the RAM a decode costs. Stack
depth follows inlining, which differs between C, C++ and Rust at the same
optimisation level.

## The host tests

Before the boards, on a PC (x86-64), offline, in the toolchain image
`verified-libs/toolchain:2026-11-29` with its clang, every library and our
reference codec built with AddressSanitizer and UndefinedBehaviorSanitizer,
judged against Google's protobuf for Python (7.36.1, upb, with modules made by
the image's protoc), the reference here:

- **The cases** (`kinds/protobuf/host/cases.py` through `host/harness.c`, 130
  cases, the same as on the boards): valid messages (the reference's bytes
  decoded, the library's bytes decoded by the reference, and a round trip),
  what every parser must accept, malformed input, and input past a capacity.
  Each library's result is set beside the reference's. A case of a
  message the library does not claim is counted as not claimed.
- **Where a result differs** from the reference's, the case is in a class, from
  the library's own documentation at the pin (`host/differences.tsv`, with the
  documentation's words in each record): passed where the library does what it
  documents, also where its documented rule differs from ours; FAIL where it
  does not; observed where its documentation promises nothing on the point in
  the build tested; not applicable where the point does not exist in the
  library (a library without capacities and input past one). A difference
  without a class stops the records tool.
- **The encoding's bytes** are compared with the reference's and counted; they
  are judged only where a library promises the same bytes.
- **The read check** (below) also runs on the host: the board's harness
  (`bench/hostrun.py`) built with each library under both sanitizers. Its
  result is the one each board run must then give.
- **Fuzzing:** libFuzzer on the decode of each message a library claims, under
  both sanitizers, a fixed budget of 1200 seconds per library and message (the
  records hold the time measured), seeded with the
  inputs of the four sets, the corpus kept (its sha256 in the record). A Rust
  library gets libFuzzer's coverage from rustc's sanitizer-coverage passes
  (`host/fuzz.sh`). Coverage is libFuzzer's count of points reached at the end.
- **Four controls,** builds of our reference with one fault, must be caught:
  controls 1 and 2 (also run on the boards, below), control 3 accepts a varint
  of 11 bytes, control 4 has a sign error in a decoded field.

The records: `records/protobuf/host/<configuration>.json`, written by
`kinds/protobuf/host/hostrecords.py`, with each configuration's own pins and a
sha256 of its generated code.

## The checks on the boards

In the same images as the cycles, for each configuration and our reference:

- **The host tests' cases** (`kinds/protobuf/host/cases.py`, 130 cases): valid
  messages, what every parser must accept (fields out of order, a field twice,
  packed and unpacked forms, unknown fields, an overlong varint), malformed
  input, and input past a capacity. One bit per case; the records tool requires
  each library's verdicts on the board to be those of its host run, case for
  case.
- **Guard words:** 16 bytes before and after every buffer and message
  structure, made by the linker, checked after every call. They see writes
  only.
- **The read check:** an input whose last string runs eight bytes past the
  input's declared end, into a marker of eight `X`. A decoder that keeps to the
  length refuses it; one that reads past it either gives a string ending in the
  marker, which the checksum shows, or fails differently.
- **Two controls,** each a build of our reference with one fault, must be
  caught on every board: control 1 has the length check removed and must be
  caught by the read check (not by the guard words, which cannot see a read);
  control 2 writes a fifth repeated message past Config's storage and must
  break a guard word. A run in which a control is not caught gives no record.

**Classes.** A point a library documents is judged against its own words: it
passes or FAILs. A point it says nothing about is observed: reported, never
called failing. What each library promises about malformed input is taken
from its own documentation at the pin. The guard words on the valid cases are
judged for every library; the read check is judged where the library promises
not to read past its input.

<!-- table:protobuf-method-notes -->

**Per library**, from its own documentation at the pin:

- **MicroPB 0.9.2:** MicroPB refuses a known field with an unexpected wire type (WIRE_TYPE_MISMATCH) and a varint outside its member's range (OUT_OF_RANGE), as its DETAILS.md says since 0.8.0. It is proto3 only, so it runs M1 to M5.
- **nanopb 0.4.9.3:** nanopb checks UTF-8 in strings only with `PB_VALIDATE_UTF8`, which our build does not set (its `docs/reference.md`); its decode does no such check here.
- **pbview b03fbf6:** pbview takes the last of a singular message field that occurs more than once instead of merging the two (its README, a documented deviation): its own rule, never a failure here.

<!-- /table:protobuf-method-notes -->

## What does not compare fairly

- **Different work at different moments:** static structures, views and lazy
  decoders do their work at different calls; that is why the timed operation is
  "decode, then read every field once".
- **A library's sizes are its options:** the set fixes one size per field for
  all.
- **Features are not universal:** `oneof`, maps, proto2 and UTF-8 validation
  differ between libraries, and validation costs cycles a library skipping it
  does not pay. Everything is per message, never folded into one number.
- **Encoders may write different valid bytes** (packing, field order): the
  encoded size is reported per library.
- **Language settings** are fixed and stated above. A Rust row includes what
  `core` pulls in, a C++ row its template instantiations.

## Not covered yet

- No first-series library claims protobuf's conformance suite, so it is not run.

## Change log

<details id="change-log" markdown="1">
<summary><strong>Change log</strong>: what changed in this kind's method, newest first; the changes that concern every kind are on the <a href="method.html#change-log">ring buffers' method page</a></summary>

- <span id="log-2026-12-15-reference"></span>**2026-12-15, Our reference made from the records shown.**
    - Our reference is timed inside every configuration's images. Its range was written once, by the tools on 2026-12-12,
      and was not written again when MicroPB moved to 0.9.2 and nanopb and pbview were measured again on
      the Raspberry Pi Pico 2 H. So its range there was still that of the older records.
    - It is now made when the pages are built, from the records of the configurations shown, so it follows the
      libraries shown.
    - On the Raspberry Pi Pico 2 H, with the cache on, four of its cells move (encode / decode, cycles per call):

      | Message | Before | Now |
      |---|---|---|
      | M2 Config | 1431–1432 / 1883–1891 | 1431–1432 / 1882–1887 |
      | M3 Nested | 402–407 / 1199–1203 | 402–407 / 1200–1204 |
      | M5 Table (map) | 981 / 2290–2293 | 981–982 / 2290–2294 |
      | M2b Config, proto2 | 353–356 / 1107–1110 | 354–356 / 1107–1111 |

    - Nothing else on the pages moves. On the nRF5340 DK, for the same reason, values in the data file move by at
      most 0.1 cycle, and no cell the pages show changes.
- <span id="log-2026-12-14-micropb-092"></span>**2026-12-14, MicroPB 0.9.2.**
    - MicroPB (C++) moves from 0.5.2 to 0.9.2 (commit 335441064aa7) and is now named "MicroPB 0.9.2 (C++23)".
    - **What it refuses.**
        - It refuses a negative int32 written as 5 bytes (a truncated sign extension) with `OUT_OF_RANGE`, as its
          documentation says (DETAILS.md:80). 0.5.2 accepted it. The host tests count this as passed by a rule of
          its own documentation.
        - It refuses a known field with an unexpected wire type with `WIRE_TYPE_MISMATCH`, a new error.
    - **Read again at the new pin.** Its claims. Its feature sets are listed under "also offers", not tested.
    - **Numbers that move with the new code.**
        - Flash 8108–9268 bytes, from 9056–10128; static RAM 640, the same.
        - Encode stack smaller, decode stack a little larger.
        - Cycles, median per board: G474 −2.8 %, G0B1 −4.4 %, H723 −4.7 %, SAM D20 −4.3 %, nRF5340 −6.4 %,
          Pico 2 −3.6 %.
        - Its host tests and fuzzing were run again.
    - **Measured again in the same runs (tools v1.18.1).** nanopb and pbview on the Pico 2: −0.7 to +0.7 %. Beside
      such a board's record link, the page now shows that record's own date and tools. The row's tools stays its
      library's last passed check.
- <span id="log-2026-12-12-documented"></span>**2026-12-12, What each library documents.**
    - What each library documents of each point of the host tests, and the
      class that gives the point, is now read from its configuration's own
      files: the library's own words in quotation marks with where, or our
      note where it states nothing. It is shown on the results page under
      the libraries, and on the comparison page under each library's name.
    - No number changes.
- <span id="log-2026-12-12-own-files"></span>**2026-12-12, Each configuration from its own files.**
    - Each configuration's licence, repository, read-check class, notes and
      results are now read from its own files on its library's branch, and
      our reference and controls from ours, by the same rule as the ring
      buffers'. The rows are the libraries by name. A held library's files
      are in no release.
    - No number changes.
- <span id="log-2026-12-03-roo-pb"></span>**2026-12-03, roo_pb 1.0.1.**
    - roo_pb is shown at its 1.0.1 pin, which fixes the finding
      of 1.0.0 (the [findings overview](findings.html)): a `float` or `double`
      of -0.0 was not written. Its verdicts are those
      of 1.0.1, from step A's host tests at that pin, and its records are of
      a series on the six boards at 1.0.1.
      Every other configuration's verdicts and numbers are unchanged.
    - Our reference is timed in every image, so its ranges now take in
      roo_pb's images too: on the Pico 2 and the NUCLEO-H723ZG with the cache
      on, six of its cells widen by 1 to 5 cycles.
    - roo_pb 1.0.0's records are kept beside the finding page
      (`verify/findings/roo-pb-float-zero/records-1.0.0/`) and are no longer
      under `records/`.
    - The adapter's name string in the images of this series still reads
      1.0.0; the library built is the 1.0.1 pin (`libs.lock`, the image
      ledger), and the string is corrected with the configuration's next
      series.
- <span id="log-2026-12-01-samd20"></span>**2026-12-01, The SAM D20 Xplained Pro.**
    - The first series on a sixth board, the SAM D20 Xplained Pro (Cortex-M0+,
      48 MHz), with the same method and the same configurations; its cache is
      the NVM controller's, as in the other kinds.
- <span id="log-2026-11-30-first-series"></span>**2026-11-30, The first series.**
    - The kind's first series on five boards (the NUCLEO-G474RE, NUCLEO-G0B1RE,
      NUCLEO-H723ZG, nRF5340 DK and Raspberry Pi Pico 2), under method version 3.
    - Soft float in every language, Rust included ([above](#the-build)).
    - On the Pico 2 with the cache on, a cell whose two passes differ is
      flagged and shown with both, not measured again ([above](#what-is-timed)).
    - The host tests and the fuzzing, each library's case by case with every
      difference in its class ([above](#the-host-tests)).

</details>
