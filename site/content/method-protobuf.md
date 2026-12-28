# Method: how Protocol Buffers encoders and decoders are measured

Protocol Buffers (protobuf) libraries for microcontrollers in C, C++ and Rust, without a heap, benchmarked on six
Cortex-M boards: cycles to encode and decode a message, flash, RAM and stack. Each is also tested against
Google's protobuf, with malformed input and by fuzzing.

<!-- written by site/kinds_page.py: opening -->
The method of one of the six kinds of library so far ([all kinds](kinds.md));
the other kinds': [embedded ring buffers](method.md), [CRC
calculation](method-crc.md), [fixed-block memory pools](method-pools.md),
[software timers](method-timers.md) and [the cryptographic
primitives](method-crypto.md).
<!-- end of opening -->

Numbers: [results](results-protobuf.md), [comparison](compare-protobuf.html). Code, options and generators:
[`kinds/protobuf`](../../kinds/protobuf/README.md); the board runs:
[`kinds/protobuf/bench`](../../kinds/protobuf/bench/README.md).

## <span id="what-is-compared"></span><span id="the-timed-value-sets"></span>What is measured

Each library's own generator makes code from the same `.proto` files, and one small adapter per library
(`kinds/protobuf/codec.h`) calls it. A library runs only the messages its documentation claims, and is never
scored down for one it does not claim.

| Message | What it holds | The timed values |
|---|---|---|
| M1 Reading | scalars of every wire type | all eight fields |
| M2 Config | a string, bytes, a repeated packed scalar, a repeated message | a 9-byte name, a 16-byte key, 8 levels of 1 to 3 bytes, 2 points |
| M3 Nested | three levels deep | both nested levels set |
| M4 Choice | a `oneof` | the string member |
| M5 Table | a map | 4 entries |
| M1b, M2b | M1 and M2 in proto2, for the libraries that claim it | every field |

The capacities are the same for every library, set in its own options: strings and bytes 32, repeated scalars 16,
repeated messages 4, map entries 8. A library's RAM follows them.

## <span id="what-is-timed"></span>Cycles

| Operation | What is inside the timed call |
|---|---|
| encode | from the library's own form, already filled |
| decode | the decode, then one read of every field. A library with views or lazy fields does its work when a field is read, one with structures in the decode |

Each runs 256 times per message, with the cache off and on. Each configuration has firmware images of its own, at
eight placements: its code moved by 0, 4 ... 28 bytes, at least 6 KB from its caller
([as for the ring buffers](method.md#benchmark)). Each image runs in two passes. A number on the pages is the mean
of the calls, less the counter's own overhead, as the range over the placements, first pass. Two rows differ only
where their ranges do not overlap.

Our reference, a plain C encoder and decoder with every length checked and no heap
(`kinds/protobuf/ref_codec.c`), is timed in every image. It is not a library.

**The two passes** must agree: each mean within 1 % or 0.05 cycles. On the
Raspberry Pi Pico 2 with the cache on, code runs through the XIP cache of the
QSPI flash, whose spread on single cells is about 1 to 2 %: there a mean
outside is judged by its fastest call, and where that is outside too the cell
is flagged in the record (`pass_agreement.outside`, both passes' means and
fastest calls). The pages show such a cell with a mark, ⚑, and both passes'
means of the placement. No run is chosen between, and none is made again to
replace one.

## <span id="bytes-and-stack"></span>Bytes

Read from each board's images, against a null image: the same program with a codec that does nothing.

- Flash: the library's code and constants, its generated code, our adapter, and what is pulled in from the Rust
  core and the toolchain's libraries. The templates of a header-only C++ library are counted with ours.
- Static RAM: the message structures and the library's own statics, not our guard words nor the input and output
  buffers.
- Stack: the stack is filled with a pattern before the call, and the deepest overwritten word gives the depth, less
  that of the null codec. For a view or callback library this is most of the RAM a decode costs. It follows
  inlining, which differs between C, C++ and Rust at the same optimisation level.

## <span id="the-build"></span>Compiler flags

| Language | Flags |
|---|---|
| C | `-O2` |
| C++ | `-O2 -fno-exceptions -fno-rtti -fno-threadsafe-statics` |
| Rust | `opt-level = 2`, `panic = "abort"` |

**C code is compiled with `-ffreestanding`** ([what the flag does](method.md#toolchain)). On 2026-12-24 we compiled every C
file both ways. nanopb's encoder and decoder came out the same; two small functions of its files differ, without a call more or
less. Our two control codecs have fewer calls without the flag.

**Soft float everywhere:** `-mfloat-abi=soft` for C and C++, `-C target-feature=-fpregs` for Rust on the cores with an
FPU (Cortex-M4F, M7, M33). The build refuses an image that holds a floating-point instruction (`vfp_check` in
`kinds/protobuf/bench/onepb.py`). So a float field costs the same software routines in every language, and no number
here uses the FPU.

The toolchain image is `verified-libs/toolchain:2026-11-29`: that of 2026-11-13 with protoc, the Python protobuf
packages and the fuzzer added. The generated code is made again at every build; its sha256 is in every record.

## What is checked, and what a pass means

### The host tests

On a PC (x86-64), with AddressSanitizer and UndefinedBehaviorSanitizer, judged against Google's protobuf for Python
(7.36.1, upb):

- 130 cases (`kinds/protobuf/host/cases.py`): valid messages, both ways and as a round trip; what every parser must
  accept (fields out of order or twice, packed and unpacked forms, unknown fields, an overlong varint); malformed
  input; input past a capacity.
- Fuzzing with libFuzzer of the decode of each message a library claims, 1200 seconds per library and message.
- The encoded bytes are compared and counted. They are judged only where a library promises the same bytes.

A result that differs from Google's is put in a class by the library's own documentation at its pin
(`host/differences.tsv`):

| Class | Meaning |
|---|---|
| passed | the library does what it documents, also where its documented rule differs from Google's |
| FAIL | it does not |
| observed | its documentation promises nothing on the point in the build tested; never a failure |
| not applicable | the point does not exist in the library, for example a capacity |
| not claimed | the case is of a message the library does not claim |

In the comparison page's cell the first verdict is the worst, the rest are counts.

### The checks on the boards

In the images that are timed:

- **Every timed call:** the error code, a checksum of the values read, and our reference's reading of the bytes
  written. A record needs all of them right.
- **The 130 cases** again: each must give the host's verdict.
- **Guard words**, 16 bytes before and after every buffer and message structure, checked after every call. They see
  writes only. On the valid cases they are judged for every library.
- **The read check:** the input's last string runs eight bytes past the declared end, into a marker of eight `X`. A
  decoder that keeps to the length refuses it. It is judged where the library promises not to read past its input,
  and also runs on the host.

| Control, our reference with one fault | Caught by |
|---|---|
| 1: the length check removed | the read check |
| 2: a fifth repeated message written past Config's storage | a guard word |
| 3: a varint of 11 bytes accepted | the malformed input |
| 4: a sign error in a decoded field | the valid messages |

All four must be caught on the host, 1 and 2 also on every board. A run in which a control is not caught gives no
record.

<!-- table:protobuf-method-notes -->

**Per library**, from its own documentation at the pin:

- **MicroPB 0.9.2:** MicroPB refuses a known field with an unexpected wire type (WIRE_TYPE_MISMATCH) and a varint outside its member's range (OUT_OF_RANGE), as its DETAILS.md says since 0.8.0. It is proto3 only, so it runs M1 to M5.
- **nanopb 0.4.9.3:** nanopb checks UTF-8 in strings only with `PB_VALIDATE_UTF8`, which our build does not set (its `docs/reference.md`); its decode does no such check here.
- **pbview b03fbf6:** pbview takes the last of a singular message field that occurs more than once instead of merging the two (its README, a documented deviation): its own rule, never a failure here.

<!-- /table:protobuf-method-notes -->

## What differs per board

- On the Pico 2 with the cache on, two passes can differ, and a cell can carry the mark ⚑ ([above](#what-is-timed)).
- What the cache switch covers and the flash wait states: [the CRC method](method-crc.md#what-differs-per-board).

## <span id="what-does-not-compare-fairly"></span><span id="not-covered-yet"></span>What is not measured

- **Features differ.** `oneof`, maps, proto2 and UTF-8 validation are not in every library, and validation costs cycles
  that a library without it does not pay. So everything is per message, never one number.
- **Encoders may write different valid bytes** (packing, field order). The encoded size of each library is on the
  results page.
- **Capacities** other than those above: larger ones cost more RAM.
- **Languages:** a Rust row includes what `core` pulls in, a C++ row its template instantiations.
- protobuf's conformance suite is not run: no library of the first series claims it.

## The comparison page's score

For each value with a weight, a row gets the smallest value shown divided by its own; the score is the weighted
mean of these, times 100, to one decimal. The cycles are ranges, so the score is one too: its low end uses the
row's upper ends, its high end the row's lower ends, both against the smallest lower end shown. Bytes are exact.
The rows are ordered by the high end, ties by name. "Overlaps above" marks a score not told apart from the one
above it.

The five values are flash, static RAM, the stack (the plain mean of the encode's and the decode's), and the cycles of
the encode and of the decode for the message and cache chosen. Our reference has no score, and no score is taken
against it. The checks, the licence, the language, the API, and which messages and features a library claims are not
in it.

## Change log

<details id="change-log" markdown="1">
<summary><strong>Change log</strong>: what changed in this kind's method, newest first; the changes that concern every kind are in the <a href="changes.html">change log</a></summary>

- <span id="log-2026-12-15-reference"></span>**2026-12-15**: our reference's range is made from the records of the configurations shown. On the Pico 2
  with the cache on, four of its cells move by 1 to 4 cycles; elsewhere no cell changes.
- <span id="log-2026-12-14-micropb-092"></span>**2026-12-14**: MicroPB 0.5.2 to 0.9.2 (C++23). Flash 9056–10128 → 8108–9268 bytes, static RAM 640 as before,
  cycles 2.8 to 6.4 % fewer (median per board). It now refuses a negative int32 written as 5 bytes and a known field
  with an unexpected wire type, as it documents. nanopb and pbview, measured again on the Pico 2: −0.7 to +0.7 %.
- <span id="log-2026-12-12-documented"></span>**2026-12-12**: what each library documents of each point of the host tests is shown on the results and
  comparison pages. No number changes.
- <span id="log-2026-12-12-own-files"></span>**2026-12-12**: each configuration's licence, repository, read-check class, notes and results are read from its
  own files. No number changes.
- <span id="log-2026-12-03-roo-pb"></span>**2026-12-03**: roo_pb 1.0.1, which fixes the finding of 1.0.0, a `float` or `double` of -0.0 not written
  ([findings](findings.html)). Measured on the six boards; six cells of our reference widen by 1 to 5 cycles.
- <span id="log-2026-12-01-samd20"></span>**2026-12-01**: the SAM D20 Xplained Pro as the sixth board, same method and configurations.
- <span id="log-2026-11-30-first-series"></span>**2026-11-30**: first series, on five boards, under method version 3.

</details>
