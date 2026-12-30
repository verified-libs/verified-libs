# Results: Protocol Buffers encoders and decoders

The results of one of the kinds of library ([all kinds](kinds.md)).

Libraries that encode and decode Protocol Buffers messages without a heap, on six boards: the flash and RAM each
takes, the stack of each call, and the cycles of an encode and of a decode followed by a read of every field, for five
messages a device would use. On each board every call's result is checked, the cases of the host tests are run again
and must give the host's verdicts, guard words around every buffer must stay whole, and a decoder must not read past its
input. Every number comes from a record. The same rows by board, message and cache, with your own weights:

**[Compare them →](compare-protobuf.html)**

There is no ranking of ours. Each part below opens with a click.

<details id="what-was-tested" markdown="1">
<summary><strong>What was tested</strong>: the messages, the operations, the checks</summary>

Five messages, the same `.proto` files for every library
([`kinds/protobuf/schema`](../../kinds/protobuf/schema/vl.proto)), with the same sizes for all: strings and bytes 32,
repeated scalars 16, repeated messages 4, map entries 8.

| Message | What it holds |
|---|---|
| M1 Reading | scalars of every wire type: `int32` (negative), `sint32`, `uint64`, `fixed32`, `float`, `double`, `bool`, an enum |
| M2 Config | a string and bytes, a repeated packed scalar, a repeated message |
| M3 Nested | a message three levels deep |
| M4 Choice | a `oneof` of a scalar, a string and a message |
| M5 Table | a `map<uint32, string>` |
| M1b, M2b | M1 and M2 in proto2 (required fields, defaults), for the libraries that claim proto2 |

A library runs only the messages its documentation claims, and is never compared on one it does not claim.

Two operations, each timed 256 times per message, the cache off and on, at eight placements of the code, two passes:
**encode**, from the library's own form already filled; and **decode, then read every field once**, one timed call, as
a view or lazy library does its work when its fields are read. Our reference, a plain C codec with every length
checked, is timed in the same images.

On every board, in the same images: every timed call's result checked; the host tests' cases run again
(130 cases: valid messages, what every parser must accept, malformed input, input past a capacity), which must give
the host's verdict for each case; guard words around every buffer and message structure, checked after every call;
and a read check, an input whose last length runs past its end into a marker. Two controls, each a build of our
reference with one fault, must be caught. How: [method](method-protobuf.md).

</details>

<details id="the-libraries" markdown="1">
<summary><strong>The libraries</strong>: versions, licences, what they claim and document</summary>

<!-- table:protobuf-libs -->

| Library | Tools | Language | Licence | Name and version, commit | Messages it claims |
|---|---|---|---|---|---|
| [MicroPB](https://github.com/P-i-N/micropb) | tools v1.21.48 | C++ | BSD-3-Clause | MicroPB 0.9.2 (C++23), `335441064aa7` | M1 to M5 |
| [nanopb](https://github.com/nanopb/nanopb) | tools v1.21.48 | C | Zlib | nanopb 0.4.9.3 (C), `93550bb52a62` | M1 to M5, proto2 |
| [pbview](https://github.com/fughilli/pbview) | tools v1.21.48 | Rust | Apache-2.0 OR MIT | pbview b03fbf6 (Rust), `b03fbf6615e8` | M1 to M5 |
| [roo_pb](https://github.com/dejwk/roo_pb) | tools v1.21.48 | C++ | MIT | roo_pb 1.0.1 (C++17), `7b28c3a6c048` | M1 to M5, proto2 |

- MicroPB 0.9.2 (C++23): Also offers, not tested: feature sets (pb::feature_set: .fast, .reject_unknown, .copy_view) through pb::codec<F>, which strip or add codec paths at compile time; measured here is pb::default_features (the free pb::encode/pb::decode).

<!-- /table:protobuf-libs -->

The commits are in [`kinds/protobuf/libs.lock`](../../kinds/protobuf/libs.lock); our adapters, the options for the
set's sizes and how each generator is run are in [`kinds/protobuf`](../../kinds/protobuf/README.md).

**What each library documents** of each point of the host tests:

<!-- table:protobuf-claims -->

Each point of the host tests is judged where the library documents it, and otherwise observed and reported, never failed ([method](method-protobuf.md#the-host-tests)). The source of each row is at the pinned version; the library's own words are in quotation marks, ours are not.

| Configuration | Point | What it documents | Source | Class |
|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | valid messages: round trip, and decode and encode against the reference | a codec of the format: the minimum every codec claims | MicroPB README.md, DETAILS.md:78-79 at 335441064aa7 | judged |
| MicroPB 0.9.2 (C++23) | the same bytes as the reference's encoder | “Wire-identical to `protoc` & zero external dependencies: verified byte-for-byte against `protoc`”; ours: its README states the wire output identical to protoc's | README.md:134 at 335441064aa7 | judged |
| MicroPB 0.9.2 (C++23) | what every parser must accept | “Unknown field numbers are skipped, preserving forward compatibility. Known field numbers arriving with an unexpected wire type fail with `pb::error::WIRE_TYPE_MISMATCH`. ... Duplicate scalar fields keep the last value; duplicate nested messages merge; duplicate `oneof` fields keep the last alternative; repeated scalar fields accept packed, unpacked, or mixed encodings.” | DETAILS.md:78-79 at 335441064aa7 | judged |
| MicroPB 0.9.2 (C++23) | malformed input: refused or not, the error | TRUNCATED, INVALID_VARINT, INVALID_WIRE_TYPE, WIRE_TYPE_MISMATCH, INVALID_TAG (0 or above 2^29-1), CAPACITY_EXCEEDED, OUT_OF_RANGE | MicroPB DETAILS.md:249-256 at 335441064aa7 | judged |
| MicroPB 0.9.2 (C++23) | input past a capacity | CAPACITY_EXCEEDED | MicroPB DETAILS.md:254 at 335441064aa7 | judged |
| MicroPB 0.9.2 (C++23) | invalid UTF-8 in a proto3 string | nothing stated | its documentation at the pin | observed |
| MicroPB 0.9.2 (C++23) | proto2 (required fields, defaults) | “no proto2”; ours: not claimed | README.md:366 at 335441064aa7 | not applicable |
| nanopb 0.4.9.3 (C) | valid messages: round trip, and decode and encode against the reference | a codec of the format: the minimum every codec claims | nanopb docs at 93550bb52a62 | judged |
| nanopb 0.4.9.3 (C) | the same bytes as the reference's encoder | nothing stated | its documentation at the pin | observed |
| nanopb 0.4.9.3 (C) | what every parser must accept | nothing stated | its documentation at the pin | observed |
| nanopb 0.4.9.3 (C) | malformed input: memory safety, no panic | “Invalid/malicious data in these will cause "garbage in, garbage out" behaviour. It will not cause buffer overflows, information disclosure or other security problems”; ours: untrusted data gives "garbage in, garbage out", never an overflow | docs/security.md:34-37 at 93550bb52a62 | judged |
| nanopb 0.4.9.3 (C) | malformed input: refused or not, the error | nothing stated beyond the invariants | nanopb docs/security.md at 93550bb52a62 | observed |
| nanopb 0.4.9.3 (C) | input past a capacity | fixed sizes from .options; decode fails past them | nanopb docs/reference.md (max_size, max_count) at 93550bb52a62 | judged |
| nanopb 0.4.9.3 (C) | invalid UTF-8 in a proto3 string | “`PB_VALIDATE_UTF8`: Check whether incoming strings are valid UTF-8 sequences.”; ours: checked only with PB_VALIDATE_UTF8 (not set in our build) | docs/reference.md:23 at 93550bb52a62 | observed |
| nanopb 0.4.9.3 (C) | proto2 (required fields, defaults) | proto2 supported | nanopb docs at 93550bb52a62 | judged |
| pbview b03fbf6 (Rust) | valid messages: round trip, and decode and encode against the reference | a codec of the format: the minimum every codec claims | pbview README.md:32-40 at b03fbf6615e8 | judged |
| pbview b03fbf6 (Rust) | the same bytes as the reference's encoder | nothing stated | its documentation at the pin | observed |
| pbview b03fbf6 (Rust) | what every parser must accept | “last occurrence wins for singular scalars; packed and unpacked repeated encodings (and mixtures) are both accepted; unknown fields are skipped” | README.md:38-40 at b03fbf6615e8 | judged |
| pbview b03fbf6 (Rust) | a singular message field twice | “Deliberate deviation: a singular _message_ field that occurs more than once is not merged (protobuf merges); the last occurrence wins.”; ours: last wins, its own rule | README.md:57-58 at b03fbf6615e8 | judged (its own rule) |
| pbview b03fbf6 (Rust) | malformed input: memory safety, no panic | “`parse` validates once (framing, wire types per the schema, UTF-8, packed runs, nesting depth ≤ `DEFAULT_MAX_DEPTH`) ... Nothing panics on any input (fuzz-tested).” | README.md:32-36 at b03fbf6615e8 | judged |
| pbview b03fbf6 (Rust) | a field number above 2^29-1 | “Field number 0, or a group / reserved wire type.”; ours: nothing on numbers above the largest | pbview/src/lib.rs:40 at b03fbf6615e8 | observed |
| pbview b03fbf6 (Rust) | input past a capacity | “No capacity limits. There is nothing to size, so nothing truncates.”; ours: no capacities | README.md:37 at b03fbf6615e8 | not applicable |
| pbview b03fbf6 (Rust) | invalid UTF-8 in a proto3 string | “`parse` validates once (framing, wire types per the schema, UTF-8”; ours: parse validates UTF-8 | README.md:32 at b03fbf6615e8 | judged |
| pbview b03fbf6 (Rust) | proto2 (required fields, defaults) | not claimed | pbview: not generated here | not applicable |
| roo_pb 1.0.1 (C++17) | valid messages: round trip, and decode and encode against the reference | a codec of the format: the minimum every codec claims | roo_pb README.md:119, docs/validation.md:24-26 at 7b28c3a6c048 | judged |
| roo_pb 1.0.1 (C++17) | the same bytes as the reference's encoder | nothing stated | its documentation at the pin | observed |
| roo_pb 1.0.1 (C++17) | what every parser must accept | nothing stated | its documentation at the pin | observed |
| roo_pb 1.0.1 (C++17) | malformed input: refused or not, the error | “No hardware timing, flash-size parity or exhaustive protocol conformance claim”; ours: tests of malformed input, "No ... exhaustive protocol conformance claim" | README.md:119 at 7b28c3a6c048 | observed |
| roo_pb 1.0.1 (C++17) | input past a capacity | bounded inline storage (its compiler options); nothing stated on refusal | roo_pb docs at 7b28c3a6c048 | observed |
| roo_pb 1.0.1 (C++17) | invalid UTF-8 in a proto3 string | “Scalar extrema, wire-type encodings and reserved-value rejection, signed encodings, UTF-8”; ours: UTF-8 among what its tests cover | docs/validation.md:24-25 at 7b28c3a6c048 | observed |
| roo_pb 1.0.1 (C++17) | proto2 (required fields, defaults) | “defaults and explicit presence. ... Required-field merges”; ours: proto2 and explicit presence among what its tests cover | docs/validation.md:25-26 at 7b28c3a6c048 | judged |

<!-- /table:protobuf-claims -->

</details>

## Flash and RAM

The bytes a configuration adds to the board's image, read from that image: flash with the library, its generated
code, ours (the adapter, and for a header-only C++ library its templates as instantiated there, one number), the Rust
core and the toolchain's libraries apart where the objects allow it; static RAM with the message structures.

<!-- table:protobuf-sizes -->

<details id="nrf5340-dk-bytes" markdown="1">
<summary><strong>nRF5340 DK</strong>: flash and RAM<strong></strong></summary>

nRF5340 DK, application (Cortex-M33), at 64 MHz, built at -O2 (C, C++), opt-level 2 (Rust), soft float; the bytes are the configuration's own in its image, against a null image whose codec does nothing.

| Configuration | Tools | Licence | Flash (bytes) | Of which | Static RAM (bytes) |  |
|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | BSD-3-Clause | 8328 | ours 8328 | 640 | [record](../../records/protobuf/nrf5340/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | Zlib | 8990 | library 7056, generated 570, ours 1364 | 808 | [record](../../records/protobuf/nrf5340/pb_nanopb.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | Apache-2.0 OR MIT | 18753 | library 6922, our crate with its generated code 8241, ours 148, Rust core 3442 | 376 | [record](../../records/protobuf/nrf5340/pb_pbview.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | MIT | 10716 | library 1712, ours 8496, toolchain's libraries 508 | 824 | [record](../../records/protobuf/nrf5340/pb_roo_pb.json) |

</details>

<details id="raspberry-pi-pico-2-h-bytes" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: flash and RAM<strong></strong></summary>

Raspberry Pi Pico 2 H, RP2350 core 0 (Cortex-M33), at 150 MHz, built at -O2 (C, C++), opt-level 2 (Rust), soft float; the bytes are the configuration's own in its image, against a null image whose codec does nothing.

| Configuration | Tools | Licence | Flash (bytes) | Of which | Static RAM (bytes) |  |
|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | BSD-3-Clause | 8328 | ours 8328 | 640 | [record](../../records/protobuf/rp2350/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | Zlib | 8990 | library 7056, generated 570, ours 1364 | 808 | [record](../../libs/nanopb/protobuf/nanopb/configs/nanopb/records/protobuf-2026-12-13/rp2350.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | Apache-2.0 OR MIT | 18753 | library 6922, our crate with its generated code 8241, ours 148, Rust core 3442 | 376 | [record](../../libs/pbview/protobuf/pbview/configs/pbview/records/protobuf-2026-12-13/rp2350.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | MIT | 10716 | library 1712, ours 8496, toolchain's libraries 508 | 824 | [record](../../records/protobuf/rp2350/pb_roo_pb.json) |

</details>

<details id="nucleo-g474re-bytes" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: flash and RAM<strong></strong></summary>

NUCLEO-G474RE, Cortex-M4F, at 170 MHz, built at -O2 (C, C++), opt-level 2 (Rust), soft float; the bytes are the configuration's own in its image, against a null image whose codec does nothing.

| Configuration | Tools | Licence | Flash (bytes) | Of which | Static RAM (bytes) |  |
|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | BSD-3-Clause | 8388 | ours 8388 | 640 | [record](../../records/protobuf/stm32g474/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | Zlib | 8990 | library 7056, generated 570, ours 1364 | 808 | [record](../../records/protobuf/stm32g474/pb_nanopb.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | Apache-2.0 OR MIT | 18725 | library 6922, our crate with its generated code 8241, ours 148, Rust core 3414 | 376 | [record](../../records/protobuf/stm32g474/pb_pbview.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | MIT | 10660 | library 1684, ours 8468, toolchain's libraries 508 | 824 | [record](../../records/protobuf/stm32g474/pb_roo_pb.json) |

</details>

<details id="nucleo-h723zg-bytes" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>: flash and RAM<strong></strong></summary>

NUCLEO-H723ZG, Cortex-M7, at 520 MHz, built at -O2 (C, C++), opt-level 2 (Rust), soft float; the bytes are the configuration's own in its image, against a null image whose codec does nothing.

| Configuration | Tools | Licence | Flash (bytes) | Of which | Static RAM (bytes) |  |
|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | BSD-3-Clause | 8108 | ours 8108 | 640 | [record](../../records/protobuf/stm32h723/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | Zlib | 8846 | library 6920, generated 570, ours 1356 | 808 | [record](../../records/protobuf/stm32h723/pb_nanopb.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | Apache-2.0 OR MIT | 18791 | library 6798, our crate with its generated code 8435, ours 144, Rust core 3414 | 376 | [record](../../records/protobuf/stm32h723/pb_pbview.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | MIT | 10716 | library 1724, ours 8484, toolchain's libraries 508 | 824 | [record](../../records/protobuf/stm32h723/pb_roo_pb.json) |

</details>

<details id="nucleo-g0b1re-bytes" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>: flash and RAM<strong></strong></summary>

NUCLEO-G0B1RE, Cortex-M0+, at 64 MHz, built at -O2 (C, C++), opt-level 2 (Rust), soft float; the bytes are the configuration's own in its image, against a null image whose codec does nothing.

| Configuration | Tools | Licence | Flash (bytes) | Of which | Static RAM (bytes) |  |
|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | BSD-3-Clause | 9268 | ours 9268 | 640 | [record](../../records/protobuf/stm32g0b1/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | Zlib | 9498 | library 7516, generated 570, ours 1412 | 808 | [record](../../records/protobuf/stm32g0b1/pb_nanopb.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | Apache-2.0 OR MIT | 18869 | library 7004, our crate with its generated code 8041, ours 136, Rust core 3688 | 376 | [record](../../records/protobuf/stm32g0b1/pb_pbview.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | MIT | 11956 | library 1900, ours 8864, toolchain's libraries 1192 | 824 | [record](../../records/protobuf/stm32g0b1/pb_roo_pb.json) |

</details>

<details id="sam-d20-xplained-pro-bytes" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>: flash and RAM<strong></strong></summary>

SAM D20 Xplained Pro, Cortex-M0+, at 48 MHz, built at -O2 (C, C++), opt-level 2 (Rust), soft float; the bytes are the configuration's own in its image, against a null image whose codec does nothing.

| Configuration | Tools | Licence | Flash (bytes) | Of which | Static RAM (bytes) |  |
|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | BSD-3-Clause | 9268 | ours 9268 | 640 | [record](../../records/protobuf/samd20/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | Zlib | 9498 | library 7516, generated 570, ours 1412 | 808 | [record](../../records/protobuf/samd20/pb_nanopb.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | Apache-2.0 OR MIT | 18869 | library 7004, our crate with its generated code 8041, ours 136, Rust core 3688 | 376 | [record](../../records/protobuf/samd20/pb_pbview.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | MIT | 11956 | library 1900, ours 8864, toolchain's libraries 1192 | 824 | [record](../../records/protobuf/samd20/pb_roo_pb.json) |

</details>

<!-- /table:protobuf-sizes -->

## Cycles and stack per call

<!-- table:protobuf-cycles -->

<details id="nrf5340-dk-cycles" markdown="1">
<summary><strong>nRF5340 DK</strong>: cycles and stack per call<strong></strong></summary>

nRF5340 DK, application (Cortex-M33), at 64 MHz, code in flash. Each cell: encode / decode, then read every field once, in cycles per call: the range of the means over the eight placements, first pass. Two rows differ only where their ranges do not overlap. A message a library does not claim is "–". ⚑: the two passes differ by more than 1 % at one placement, in the mean and in the fastest call (both means are given).

Cache on:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 1901–1908 / 4060–4070 | 4948–4982 / 8489–8501 | 3235–3246 / 3616–3645 | 584–595 / 1360–1367 | 5018–5031 / 9979–10008 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 5931–5966 / 8487–8578 | 13230–13343 / 13593–13753 | 9936–10043 / 7405–7485 | 1700–1724 / 2472–2527 | 16168–16383 / 14067–14181 | 3171–3225 / 6638–6719 | 3504–3528 / 4776–4822 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 1087–1103 / 13143–13163 | 3015–3066 / 10908–10938 | 1263–1283 / 5426–5464 | 469–475 / 1627–1642 | 2674–2699 / 9929–9957 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 2023–2062 / 3315–3319 | 3665–3670 / 6571–6604 | 1794–1812 / 3355–3370 | 829–852 / 1447–1453 | 3949–4043 / 8135–8179 | 1046–1068 / 2280–2285 | 1530–1552 / 2808–2836 |
| our reference (C), timed in the same images | tools v1.2 | 576 / 1493 | 1968 / 2222 | 493 / 1437 | 388 / 1036 | 1304 / 2804 | 251 / 1009 | 546 / 1459 |

Cache off:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 3641–3729 / 9160–9865 | 10423–10797 / 18905–19528 | 6238–6396 / 7574–7777 | 1336–1373 / 2877–2945 | 9703–10064 / 19409–19853 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 11069–11774 / 16016–16732 | 24315–25433 / 25766–27276 | 18032–18857 / 13813–14510 | 3160–3219 / 4686–4909 | 29225–30676 / 25859–26816 | 5634–5887 / 12085–12676 | 6367–6581 / 8849–9281 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 1733–1766 / 20622–20991 | 5145–5316 / 17155–17709 | 2307–2353 / 8493–8710 | 990–1012 / 2901–2945 | 5039–5160 / 15559–15944 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 3766–3930 / 5379–5604 | 7501–7618 / 10926–11377 | 3579–3631 / 5551–5761 | 1731–1840 / 2762–2888 | 7650–7954 / 13913–14159 | 1871–1968 / 3719–3834 | 2871–2967 / 4959–5008 |
| our reference (C), timed in the same images | tools v1.2 | 1570 / 3559 | 3757 / 4968 | 1073 / 3049 | 702 / 2121 | 2580 / 5989 | 600 / 2321 | 993 / 2914 |

The stack of each call (bytes; encode / decode, then read), by stack painting, less the null codec's depth for the same call:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 144 / 316 | 328 / 644 | 384 / 668 | 144 / 316 | 328 / 1052 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 208 / 296 | 408 / 448 | 496 / 640 | 208 / 296 | 408 / 448 | 208 / 352 | 232 / 344 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 148 / 228 | 188 / 284 | 132 / 356 | 132 / 284 | 132 / 228 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 88 / 268 | 128 / 380 | 128 / 276 | 88 / 348 | 128 / 396 | 92 / 268 | 88 / 348 |
| our reference (C) | tools v1.2 | 44 / 140 | 76 / 160 | 68 / 160 | 68 / 160 | 68 / 160 | 20 / 140 | 76 / 160 |

</details>

<details id="raspberry-pi-pico-2-h-cycles" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: cycles and stack per call<strong></strong></summary>

Raspberry Pi Pico 2 H, RP2350 core 0 (Cortex-M33), at 150 MHz, code in flash. Each cell: encode / decode, then read every field once, in cycles per call: the range of the means over the eight placements, first pass. Two rows differ only where their ranges do not overlap. A message a library does not claim is "–". ⚑: the two passes differ by more than 1 % at one placement, in the mean and in the fastest call (both means are given).

Cache on:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 1268–1271 / 3053–3073 | 3354–3363 / 6067–6101 | 2045–2053 / 2517–2853 | 387–394 / 990–1285 | 3157–3168 / 6486–6646 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 3759–3773 / 5339–5361 | 8209–8215 / 8612–8617 | 6008–6013 / 4560–4564 | 1032–1037 / 1556–1563 | 9901–9939 / 8597–8632 | 1906–2892 / 4065–6215 | 2769–4171 ⚑ (placement 8: pass 1 3314.4, pass 2 3274.3) / 3842–5474 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 662–667 / 7652–7659 | 2244–2318 / 6574–6591 | 801–804 / 3195–3200 | 328–331 / 1069–1070 | 1673–1679 / 5756–5758 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 1372–1380 / 2079–2080 | 2539–3176 / 4095–4101 | 1348–2246 / 2087–2095 | 982–1374 / 1008–1011 | 6348–8237 / 5060–5062 | 930–1632 / 1426–1427 | 1350–1596 / 1795–1797 |
| our reference (C), timed in the same images | tools v1.2 | 549 / 1357–1361 | 1431–1432 / 1882–1887 | 402–407 / 1200–1204 | 260–261 / 829–832 | 981–982 / 2290–2294 | 208–213 / 919–922 | 354–356 / 1107–1111 |

Cache off:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 34481–34693 / 98928–99037 | 102768–103392 / 185064–186222 | 59959–60440 / 74879–75023 | 13578–14284 / 28225–28540 | 92962–95331 / 182336–183633 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 104958–105019 / 148799–149065 | 224510–224747 / 238215–238446 | 165890–166194 / 127220–127435 | 28981–29123 / 44599–44737 | 268457–268822 / 233998–234595 | 51684–51826 / 110126–110333 | 57865–57996 / 81478–81692 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 14054–14127 / 164009–164165 | 43132–43544 / 137808–137946 | 19940–20146 / 67329–67469 | 9126–9194 / 25155–25295 | 44314–44602 / 123329–123539 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 34699–34774 / 45428–46060 | 68903–68975 / 92956–93862 | 32724–32862 / 46683–47175 | 16814–17018 / 25473–25615 | 70846–71188 / 118371–119483 | 17081–17151 / 31384–31806 | 26341–26545 / 42367–42649 |
| our reference (C), timed in the same images | tools v1.2 | 15737 / 36214 | 35312 / 47847 | 10389 / 28569 | 6575 / 19832 | 25148 / 55756 | 5924 / 23384 | 9193 / 26326 |

The stack of each call (bytes; encode / decode, then read), by stack painting, less the null codec's depth for the same call:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 144 / 316 | 328 / 644 | 384 / 668 | 144 / 316 | 328 / 1052 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 208 / 296 | 408 / 448 | 496 / 640 | 208 / 296 | 408 / 448 | 208 / 352 | 232 / 344 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 148 / 228 | 188 / 284 | 132 / 356 | 132 / 284 | 132 / 228 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 88 / 268 | 128 / 380 | 128 / 276 | 88 / 348 | 128 / 396 | 92 / 268 | 88 / 348 |
| our reference (C) | tools v1.2 | 44 / 140 | 76 / 160 | 68 / 160 | 68 / 160 | 68 / 160 | 20 / 140 | 76 / 160 |

</details>

<details id="nucleo-g474re-cycles" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: cycles and stack per call<strong></strong></summary>

NUCLEO-G474RE, Cortex-M4F, at 170 MHz, code in flash. Each cell: encode / decode, then read every field once, in cycles per call: the range of the means over the eight placements, first pass. Two rows differ only where their ranges do not overlap. A message a library does not claim is "–". ⚑: the two passes differ by more than 1 % at one placement, in the mean and in the fastest call (both means are given).

Cache on:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 1851–1907 / 4411–5348 | 4896–5208 / 9873–10498 | 3496–3662 / 4789–5091 | 676–742 / 1783–1795 | 5629–5741 / 12078–12570 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 7259–7380 / 8799–9037 | 14342–14558 / 14048–14185 | 11232–11434 / 7689–7857 | 1734–1800 / 2634–2679 | 18202–18699 / 14965–15186 | 3398–3438 / 7162–7352 | 3392–3493 / 4876–4988 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 1202–1212 / 10784–10819 | 2812–2910 / 9520–9555 | 1447–1521 / 5158–5212 | 657–659 / 1937–1951 | 3068–3178 / 8899–9013 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 2057–2088 / 2930–2968 | 3524–3538 / 5857–5947 | 1772–1792 / 3231–3240 | 913–966 / 1637–1681 | 3518–3602 / 7850–7898 | 1043–1067 / 2091–2124 | 1581–1602 / 2820–2879 |
| our reference (C), timed in the same images | tools v1.2 | 883 / 2009 | 2023 / 2715 | 712 / 1955 | 352 / 1255 | 1436 / 3811 | 362 / 1431 | 571 / 1685 |

Cache off:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 3122–3321 / 7943–8164 | 8773–8922 / 14957–15120 | 5094–5261 / 6367–6422 | 981–984 / 2354–2373 | 7952–7984 / 16148–16194 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 9168–9431 / 13246–13312 | 19986–20096 / 21459–21484 | 14539–14743 / 11195–11312 | 2459–2569 / 3775–3840 | 23788–24463 / 21046–21127 | 4569–4608 / 10008–10028 | 5056–5110 / 7219–7253 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 1375–1379 / 16918–16924 | 4089–4182 / 14180–14488 | 1879–1882 / 6919–6996 | 839–841 / 2448–2456 | 4132–4178 / 12605–12690 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 3199–3306 / 4391–4404 | 6225–6341 / 8898–9008 | 2934–2983 / 4453–4511 | 1394–1421 / 2296–2312 | 6384–6423 / 11197–11441 | 1536–1584 / 3006–3007 | 2331–2399 / 3974–3996 |
| our reference (C), timed in the same images | tools v1.2 | 1486 / 3609 | 3206 / 4619 | 945 / 2954 | 562 / 2051 | 2297 / 5667 | 527 / 2404 | 806 / 2692 |

The stack of each call (bytes; encode / decode, then read), by stack painting, less the null codec's depth for the same call:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 144 / 316 | 328 / 644 | 384 / 668 | 144 / 316 | 328 / 1052 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 208 / 296 | 408 / 456 | 496 / 648 | 208 / 296 | 408 / 456 | 208 / 360 | 232 / 352 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 148 / 228 | 188 / 284 | 132 / 356 | 132 / 284 | 132 / 228 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 88 / 268 | 128 / 380 | 128 / 276 | 88 / 348 | 128 / 396 | 92 / 268 | 88 / 348 |
| our reference (C) | tools v1.2 | 44 / 140 | 76 / 160 | 68 / 160 | 68 / 160 | 68 / 160 | 20 / 140 | 76 / 160 |

</details>

<details id="nucleo-h723zg-cycles" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>: cycles and stack per call<strong></strong></summary>

NUCLEO-H723ZG, Cortex-M7, at 520 MHz, code in flash. Each cell: encode / decode, then read every field once, in cycles per call: the range of the means over the eight placements, first pass. Two rows differ only where their ranges do not overlap. A message a library does not claim is "–". ⚑: the two passes differ by more than 1 % at one placement, in the mean and in the fastest call (both means are given).

Cache on:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 969–984 / 2050–2058 | 2548–2565 / 4675–4707 | 1760–1783 / 2125–2144 | 387–409 / 908–912 | 2894–2943 / 5759–5772 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 3549–3710 / 4315–4371 | 7184–7245 / 7157–7273 | 5747–5796 / 3964–4011 | 949–974 / 1410–1422 | 9574–9640 / 8052–8114 | 1652–1661 / 3574–3580 | 1739–1770 / 2565–2596 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 635–639 / 6230–6262 | 1568–1582 / 5445–5472 | 704–707 / 2931–2940 | 339–341 / 1038–1043 | 1481–1484 / 5043–5055 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 1175–1198 / 1692–1719 | 1946–1975 / 3492–3587 | 1018–1032 / 1770–1792 | 527–544 / 902–917 | 1963–2009 / 4458–4549 | 632–679 / 1156–1172 | 861–887 / 1583–1652 |
| our reference (C), timed in the same images | tools v1.2 | 461 / 1110 | 1111 / 1589 | 363 / 1025 | 164 / 646 | 613 / 2036–2041 | 130 / 738 | 277 / 872 |

Cache off:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 3555–3988 / 8479–9603 | 11136–11646 / 17774–19582 | 6954–7300 / 7561–8128 | 1507–1670 / 3015–3153 | 11014–11742 / 19658–21499 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 13288–14084 / 15916–16954 | 27342–28528 / 27010–28598 | 21441–21758 / 14685–15397 | 3387–3646 / 4880–5248 | 34509–36150 / 28775–30125 | 6090–6450 / 12680–13250 | 6782–7045 / 9238–9668 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 1782–1948 / 19538–20902 | 5243–5425 / 16520–17456 | 2372–2484 / 8548–8976 | 1091–1236 / 2946–3104 | 5198–5495 / 15473–16248 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 4344–4875 / 5441–6134 | 8378–9522 / 11454–12558 | 4142–4742 / 5678–6296 | 2210–2407 / 3034–3218 | 8642–9505 / 14962–16188 | 2325–2566 / 3780–4099 | 3426–3696 / 5318–5828 |
| our reference (C), timed in the same images | tools v1.2 | 1965 / 4172 | 3816 / 5000 | 1352 / 3288 | 603 / 2086 | 2591 / 6301 | 585 / 2585 | 989 / 2896 |

The stack of each call (bytes; encode / decode, then read), by stack painting, less the null codec's depth for the same call:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 144 / 260 | 328 / 572 | 384 / 620 | 144 / 300 | 328 / 1020 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 208 / 296 | 408 / 456 | 496 / 648 | 208 / 296 | 408 / 456 | 208 / 360 | 232 / 352 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 148 / 228 | 188 / 284 | 132 / 348 | 132 / 276 | 132 / 228 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 88 / 268 | 120 / 380 | 120 / 276 | 80 / 348 | 120 / 396 | 92 / 268 | 80 / 348 |
| our reference (C) | tools v1.2 | 44 / 140 | 76 / 160 | 68 / 160 | 68 / 160 | 68 / 160 | 20 / 140 | 76 / 160 |

</details>

<details id="nucleo-g0b1re-cycles" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>: cycles and stack per call<strong></strong></summary>

NUCLEO-G0B1RE, Cortex-M0+, at 64 MHz, code in flash. Each cell: encode / decode, then read every field once, in cycles per call: the range of the means over the eight placements, first pass. Two rows differ only where their ranges do not overlap. A message a library does not claim is "–". ⚑: the two passes differ by more than 1 % at one placement, in the mean and in the fastest call (both means are given).

Cache on:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 3447–3457 / 6805–6907 | 9247–9388 / 13350–13359 | 4898–4916 / 5446–5498 | 829–861 / 1948–1958 | 7515–7522 / 14002–14011 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 7288–7386 / 10012–10084 | 15942–15974 / 16802–16852 | 11664–11723 / 8778–8816 | 1960–1996 / 2994–3007 | 18927–19073 / 16747–16788 | 3697–3748 / 7698–7741 | 4073–4093 / 5671–5676 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 1106–1107 / 13182–13323 | 3221–3238 / 11367–11456 | 1476–1488 / 5417–5471 | 621–625 / 1731–1734 | 3069–3078 / 9568–9671 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 2508–2600 / 3612–3683 | 4455–4668 / 7430–7556 | 2110–2208 / 3599–3644 | 991–1043 / 1747–1774 | 4523–4794 / 8847–8873 | 1175–1228 / 2433–2471 | 1677–1755 / 3095–3137 |
| our reference (C), timed in the same images | tools v1.2 | 1019 / 3111 | 2138 / 3840 | 683 / 2671 | 383 / 1840 | 1479 / 5254 | 348 / 2110 | 620 / 2379 |

Cache off:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 4148–4160 / 8387–8389 | 11043–11145 / 16372–16452 | 5893–5909 / 6760–6766 | 1019–1059 / 2500–2514 | 9075–9099 / 17467–17573 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 8667–8909 / 12342–12454 | 19003–19365 / 20669–20815 | 13874–14158 / 10742–10836 | 2410–2472 / 3796 | 22731–23169 / 20637–20735 | 4374–4502 / 9506–9574 | 4790–4892 / 7023–7053 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 1358–1360 / 16603–16637 | 4010–4054 / 14293–14369 | 1804–1822 / 6775–6795 | 784–792 / 2207–2209 | 3836–3864 / 12057–12093 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 3013–3059 / 4488–4582 | 5704–5828 / 9318–9494 | 2583–2651 / 4430–4508 | 1264–1270 / 2237–2257 | 5652–5770 / 10907–11077 | 1398–1426 / 3024–3082 | 2033–2071 / 3839–3889 |
| our reference (C), timed in the same images | tools v1.2 | 1271 / 4004 | 2772 / 5082 | 823 / 3447 | 490 / 2395 | 1865 / 6840 | 436 / 2751 | 775 / 3035 |

The stack of each call (bytes; encode / decode, then read), by stack painting, less the null codec's depth for the same call:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 240 / 376 | 464 / 744 | 528 / 776 | 240 / 376 | 464 / 1240 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 344 / 408 | 592 / 696 | 840 / 984 | 336 / 400 | 592 / 696 | 344 / 504 | 336 / 408 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 204 / 264 | 280 / 272 | 224 / 344 | 224 / 272 | 224 / 268 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 132 / 300 | 168 / 428 | 160 / 292 | 120 / 364 | 168 / 420 | 120 / 308 | 120 / 372 |
| our reference (C) | tools v1.2 | 104 / 208 | 112 / 256 | 100 / 256 | 100 / 256 | 100 / 256 | 76 / 204 | 112 / 256 |

</details>

<details id="sam-d20-xplained-pro-cycles" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>: cycles and stack per call<strong></strong></summary>

SAM D20 Xplained Pro, Cortex-M0+, at 48 MHz, code in flash. Each cell: encode / decode, then read every field once, in cycles per call: the range of the means over the eight placements, first pass. Two rows differ only where their ranges do not overlap. A message a library does not claim is "–". ⚑: the two passes differ by more than 1 % at one placement, in the mean and in the fastest call (both means are given).

Cache on:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 3443–3452 / 6742–6753 | 9016–9077 / 13203–13251 | 4877–4878 / 5499–5534 | 803–823 / 1953–1962 | 7485–7506 / 14121–14152 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 7248–7380 / 10291–10420 | 15818–16016 / 17194–17346 | 11608–11721 / 8954–9046 | 1975–1997 / 3027–3043 | 18889–19125 / 17109–17273 | 3703–3756 / 7976–8037 | 4045–4096 / 5822–5854 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 1167–1169 / 14229–14246 | 3320–3334 / 12094–12138 | 1516–1531 / 5742–5753 | 623–626 / 1756–1765 | 3195–3215 / 10191–10216 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 2474–2493 / 3727–3764 | 4382–4456 / 7657–7752 | 2059–2077 / 3689–3733 | 958–962 / 1740–1750 | 4443–4476 / 9018–9115 | 1160–1176 / 2521–2547 | 1646–1668 / 3180–3219 |
| our reference (C), timed in the same images | tools v1.2 | 956 / 3084 | 2142 / 3960 | 641 / 2688 | 382 / 1804 | 1481 / 5409 | 352 / 2138 | 639 / 2394 |

Cache off:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 3887 / 7889 | 10279 / 15315 | 5494 / 6347 | 930 / 2305 | 8433 / 16405 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 8157 / 11691 | 17918 / 19598 | 13020 / 10149 | 2254 / 3499 | 21392 / 19525 | 4134 / 9032 | 4540 / 6636 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 1303 / 16130 | 3847 / 13867 | 1723 / 6547 | 737 / 2083 | 3679 / 11643 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 2828 / 4314 | 5296 / 8936 | 2405 / 4238 | 1151 / 2075 | 5240 / 10428 | 1314 / 2892 | 1898 / 3664 |
| our reference (C), timed in the same images | tools v1.2 | 1189 / 3803 | 2657 / 4812 | 760 / 3270 | 460 / 2239 | 1755 / 6495 | 412 / 2611 | 735 / 2862 |

The stack of each call (bytes; encode / decode, then read), by stack painting, less the null codec's depth for the same call:

| Configuration | Tools | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | 240 / 376 | 464 / 744 | 528 / 776 | 240 / 376 | 464 / 1240 | – | – |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | 344 / 408 | 592 / 696 | 840 / 984 | 336 / 400 | 592 / 696 | 344 / 504 | 336 / 408 |
| pbview b03fbf6 (Rust) | tools v1.21.48 | 204 / 264 | 280 / 272 | 224 / 344 | 224 / 272 | 224 / 268 | – | – |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | 132 / 300 | 168 / 428 | 160 / 292 | 120 / 364 | 168 / 420 | 120 / 308 | 120 / 372 |
| our reference (C) | tools v1.2 | 104 / 208 | 112 / 256 | 100 / 256 | 100 / 256 | 100 / 256 | 76 / 204 | 112 / 256 |

</details>

<!-- /table:protobuf-cycles -->

## The host tests

Before the boards, each library ran the 130 cases on a PC (x86-64), built with AddressSanitizer and
UndefinedBehaviorSanitizer: valid messages, what every parser must accept, malformed input and input past a
capacity. The reference is Google's protobuf for Python (7.36.1, upb). A case whose result is not the reference's is in
the class the library's own documentation gives it:
<span class="v-ok">passed</span> where the library does what it documents (also where its documented rule differs
from the reference's), <span class="v-bad">FAIL</span> where it does not, <span class="v-note">observed</span> where its
documentation promises nothing on the point in the build tested: something to know, not a failure; and not applicable where the point does
not exist in the library. A cell's colour is its first verdict, the worst; the counts are never coloured. The decode of
every message a library claims was then fuzzed with libFuzzer under both sanitizers. The read check is the board's
harness run on the host, under both sanitizers. How:
[method](method-protobuf.md#the-host-tests).

<!-- table:protobuf-host -->

| Configuration | Tools | The host tests' cases | Read check, on the host | Fuzzing |  |
|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | <span class="v-note">observed</span>: 2 cases; passed: 123 cases (1 by a rule of its own documentation); not claimed: 5 cases | <span class="v-ok">passed</span>: refused | 5 messages, 6005 s in all (1,450,868,532 inputs), libFuzzer with AddressSanitizer and UndefinedBehaviorSanitizer: no findings | [record](../../records/protobuf/host/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | <span class="v-note">observed</span>: 3 cases; passed: 127 cases | <span class="v-ok">passed</span>: refused | 7 messages, 8407 s in all (782,741,490 inputs), libFuzzer with AddressSanitizer and UndefinedBehaviorSanitizer: no findings | [record](../../records/protobuf/host/pb_nanopb.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | <span class="v-note">observed</span>: 2 cases; passed: 117 cases (1 by a rule of its own documentation); not applicable: 6 cases; not claimed: 5 cases | <span class="v-ok">passed</span>: refused | 5 messages, 6005 s in all (2,559,446,036 inputs), libFuzzer with AddressSanitizer and UndefinedBehaviorSanitizer: no findings | [record](../../records/protobuf/host/pb_pbview.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | <span class="v-ok">passed</span>: 130 cases | refused | 7 messages, 8407 s in all (1,953,339,329 inputs), libFuzzer with AddressSanitizer and UndefinedBehaviorSanitizer: no findings | [record](../../records/protobuf/host/pb_roo_pb.json) |

<details id="micropb-0-9-2-c-23-host" markdown="1">
<summary><strong>MicroPB 0.9.2 (C++23)</strong>: every set, every difference, the fuzzing<strong></strong></summary>

| Set | Cases | Verdicts | Refused / accepted |
|---|---|---|---|
| valid messages | 34 | <span class="v-ok">passed</span>: 29 cases; not claimed: 5 cases | – |
| what every parser must accept | 20 | <span class="v-ok">passed</span>: 20 cases (1 by a rule of its own documentation) | – |
| malformed input | 70 | <span class="v-note">observed</span>: 2 cases; passed: 68 cases | 68 / 2 |
| input past a capacity | 6 | <span class="v-ok">passed</span>: 6 cases | 6 / 0 |

Every case where the result is not the reference's (3):

| Set | Case | Message | Result | The library's documentation | Verdict |
|---|---|---|---|---|---|
| what every parser must accept | a negative int32 as 5 bytes (truncated sign extension) | M1 Reading | refused with OUT_OF_RANGE (its documented rule, DETAILS.md:80) | Unknown field numbers are skipped, preserving forward compatibility. Known field numbers arriving with an unexpected wire type fail with `pb::error::WIRE_TYPE_MISMATCH`. ... Duplicate scalar fields keep the last value; duplicate nested messages merge; duplicate `oneof` fields keep the last alternative; repeated scalar fields accept packed, unpacked, or mixed encodings. | <span class="v-ok">passed</span> |
| malformed input | invalid UTF-8 in a proto3 string | M2 Config | accepted | nothing stated | <span class="v-note">observed</span> |
| malformed input | a lone surrogate in a proto3 string (UTF-8 of U+D800) | M2 Config | accepted | nothing stated | <span class="v-note">observed</span> |

Encoding: the same bytes as the reference's in 29 of 29 encodings (not judged: its documentation does not promise the same bytes). AddressSanitizer and UndefinedBehaviorSanitizer: clean. Built with Ubuntu clang version 21.1.8 (6ubuntu1), cases run at commit `fbe87f85304deb99cc70fb50cda49accca69ab5c`.

Fuzzing (commit `c058cb4`), each message's decode:

| Message | Seconds | Inputs | Corpus files | Coverage (libFuzzer's points) | Exit | Findings |
|---|---|---|---|---|---|---|
| M1 Reading | 1201 | 277,249,663 | 188 | 81 | 0 | none |
| M2 Config | 1201 | 263,154,025 | 161 | 125 | 0 | none |
| M3 Nested | 1201 | 314,955,515 | 126 | 94 | 0 | none |
| M4 Choice (oneof) | 1201 | 294,782,547 | 127 | 99 | 0 | none |
| M5 Table (map) | 1201 | 300,726,782 | 103 | 116 | 0 | none |

</details>

<details id="nanopb-0-4-9-3-c-host" markdown="1">
<summary><strong>nanopb 0.4.9.3 (C)</strong>: every set, every difference, the fuzzing<strong></strong></summary>

| Set | Cases | Verdicts | Refused / accepted |
|---|---|---|---|
| valid messages | 34 | <span class="v-ok">passed</span>: 34 cases | – |
| what every parser must accept | 20 | <span class="v-note">observed</span>: 1 case; passed: 19 cases | – |
| malformed input | 70 | <span class="v-note">observed</span>: 2 cases; passed: 68 cases | 68 / 2 |
| input past a capacity | 6 | <span class="v-ok">passed</span>: 6 cases | 6 / 0 |

Every case where the result is not the reference's (3):

| Set | Case | Message | Result | The library's documentation | Verdict |
|---|---|---|---|---|---|
| what every parser must accept | a map key twice: the last wins | M5 Table (map) | the value read back is the first one (61), not the last (62) | nothing stated | <span class="v-note">observed</span> |
| malformed input | invalid UTF-8 in a proto3 string | M2 Config | accepted | checked only with PB_VALIDATE_UTF8 (not set in our build) | <span class="v-note">observed</span> |
| malformed input | a lone surrogate in a proto3 string (UTF-8 of U+D800) | M2 Config | accepted | checked only with PB_VALIDATE_UTF8 (not set in our build) | <span class="v-note">observed</span> |

Encoding: the same bytes as the reference's in 31 of 34 encodings (not judged: its documentation does not promise the same bytes). AddressSanitizer and UndefinedBehaviorSanitizer: clean. Built with Ubuntu clang version 21.1.8 (6ubuntu1), cases run at commit `43ea4f0`.

Fuzzing (commit `15131ae`), each message's decode:

| Message | Seconds | Inputs | Corpus files | Coverage (libFuzzer's points) | Exit | Findings |
|---|---|---|---|---|---|---|
| M1 Reading | 1201 | 111,212,216 | 316 | 172 | 0 | none |
| M2 Config | 1201 | 135,462,754 | 285 | 213 | 0 | none |
| M3 Nested | 1201 | 53,939,307 | 240 | 182 | 0 | none |
| M4 Choice (oneof) | 1201 | 54,059,489 | 269 | 184 | 0 | none |
| M5 Table (map) | 1201 | 180,269,807 | 175 | 183 | 0 | none |
| M1b Reading, proto2 | 1201 | 51,774,364 | 246 | 176 | 0 | none |
| M2b Config, proto2 | 1201 | 196,023,553 | 247 | 196 | 0 | none |

</details>

<details id="pbview-b03fbf6-rust-host" markdown="1">
<summary><strong>pbview b03fbf6 (Rust)</strong>: every set, every difference, the fuzzing<strong></strong></summary>

| Set | Cases | Verdicts | Refused / accepted |
|---|---|---|---|
| valid messages | 34 | <span class="v-ok">passed</span>: 29 cases; not claimed: 5 cases | – |
| what every parser must accept | 20 | <span class="v-note">observed</span>: 1 case; passed: 19 cases (1 by a rule of its own documentation) | – |
| malformed input | 70 | <span class="v-note">observed</span>: 1 case; passed: 69 cases | 69 / 1 |
| input past a capacity | 6 | not applicable: 6 cases | 0 / 6 |

Every case where the result is not the reference's (9):

| Set | Case | Message | Result | The library's documentation | Verdict |
|---|---|---|---|---|---|
| what every parser must accept | an embedded message twice: merged | M3 Nested | the last occurrence kept, not merged (its documented rule) | Deliberate deviation: a singular _message_ field that occurs more than once is ... (last wins, its own rule) | <span class="v-ok">passed</span> |
| what every parser must accept | a map key twice: the last wins | M5 Table (map) | the value read back is the first one (61), not the last (62) | last occurrence wins for singular scalars; packed and unpacked repeated encodings (and mixtures) are both accepted; unknown fields are skipped | <span class="v-note">observed</span> |
| malformed input | field number 2^29 (above the largest) | M1 Reading | accepted | Error::BadTag: "Field number 0, or a group / reserved wire type"; nothing on numbers above the largest | <span class="v-note">observed</span> |
| input past a capacity | a string past its capacity (33 bytes) | M2 Config | accepted (no capacities: strings, bytes and repeated fields are views of the input) | no capacities | not applicable |
| input past a capacity | bytes past their capacity (33) | M2 Config | accepted (no capacities: strings, bytes and repeated fields are views of the input) | no capacities | not applicable |
| input past a capacity | 17 levels (capacity 16) | M2 Config | accepted (no capacities: strings, bytes and repeated fields are views of the input) | no capacities | not applicable |
| input past a capacity | 5 points (capacity 4) | M2 Config | accepted (no capacities: strings, bytes and repeated fields are views of the input) | no capacities | not applicable |
| input past a capacity | 9 map entries (capacity 8) | M5 Table (map) | accepted (no capacities: strings, bytes and repeated fields are views of the input) | no capacities | not applicable |
| input past a capacity | a nested tag past its capacity (33 bytes) | M3 Nested | accepted (no capacities: strings, bytes and repeated fields are views of the input) | no capacities | not applicable |

Encoding: the same bytes as the reference's in 28 of 29 encodings (not judged: its documentation does not promise the same bytes). AddressSanitizer and UndefinedBehaviorSanitizer: clean. Built with Ubuntu clang version 21.1.8 (6ubuntu1), cases run at commit `43ea4f0`.

Fuzzing (commit `15131ae`), each message's decode:

| Message | Seconds | Inputs | Corpus files | Coverage (libFuzzer's points) | Exit | Findings |
|---|---|---|---|---|---|---|
| M1 Reading | 1201 | 554,354,696 | 438 | 134 | 0 | none |
| M2 Config | 1201 | 386,664,733 | 455 | 154 | 0 | none |
| M3 Nested | 1201 | 417,156,793 | 370 | 133 | 0 | none |
| M4 Choice (oneof) | 1201 | 616,406,544 | 334 | 117 | 0 | none |
| M5 Table (map) | 1201 | 584,863,270 | 303 | 122 | 0 | none |

</details>

<details id="roo-pb-1-0-1-c-17-host" markdown="1">
<summary><strong>roo_pb 1.0.1 (C++17)</strong>: every set, every difference, the fuzzing<strong></strong></summary>

| Set | Cases | Verdicts | Refused / accepted |
|---|---|---|---|
| valid messages | 34 | <span class="v-ok">passed</span>: 34 cases | – |
| what every parser must accept | 20 | <span class="v-ok">passed</span>: 20 cases | – |
| malformed input | 70 | <span class="v-ok">passed</span>: 70 cases | 70 / 0 |
| input past a capacity | 6 | <span class="v-ok">passed</span>: 6 cases | 6 / 0 |

Every case where the result is not the reference's (0):

none.

Encoding: the same bytes as the reference's in 31 of 34 encodings (not judged: its documentation does not promise the same bytes). AddressSanitizer and UndefinedBehaviorSanitizer: clean. Built with Ubuntu clang version 21.1.8 (6ubuntu1), cases run at commit `d4b86fc`.

Fuzzing (commit `5c39db1`), each message's decode:

| Message | Seconds | Inputs | Corpus files | Coverage (libFuzzer's points) | Exit | Findings |
|---|---|---|---|---|---|---|
| M1 Reading | 1201 | 335,050,568 | 367 | 148 | 0 | none |
| M2 Config | 1201 | 298,032,084 | 339 | 248 | 0 | none |
| M3 Nested | 1201 | 186,132,910 | 355 | 207 | 0 | none |
| M4 Choice (oneof) | 1201 | 215,665,462 | 348 | 202 | 0 | none |
| M5 Table (map) | 1201 | 264,479,221 | 280 | 204 | 0 | none |
| M1b Reading, proto2 | 1201 | 347,165,091 | 225 | 124 | 0 | none |
| M2b Config, proto2 | 1201 | 306,813,993 | 303 | 199 | 0 | none |

</details>

The controls, builds of our reference with one fault, on the host (their names say what catches them on the boards; controls 3 and 4 run on the host only):

| Control | On the host |  |
|---|---|---|
| control 1: the length check removed (caught by the read check) | <span class="v-ok">caught</span>: by the sanitizers, in the malformed set (at "config truncated to 2 of 19 bytes") | [record](../../records/protobuf/host/pb_ctl1.json) |
| control 2: a fifth Point written past Config's storage (caught by the guards) | <span class="v-ok">caught</span>: by the sanitizers, in the capacity set (at "5 points (capacity 4)") | [record](../../records/protobuf/host/pb_ctl2.json) |
| control 3: a varint of 11 bytes accepted (caught by the malformed set) | <span class="v-ok">caught</span>: by the malformed set (1 case) | [record](../../records/protobuf/host/pb_ctl3.json) |
| control 4: a sign error in a decoded field (caught by the valid set) | <span class="v-ok">caught</span>: by the valid set (2 cases); the accept set (1 case) | [record](../../records/protobuf/host/pb_ctl4.json) |

Our reference codec (C) on the host: every case as the reference's; AddressSanitizer and UndefinedBehaviorSanitizer: clean ([record](../../records/protobuf/host/pb_ref.json)).

<!-- /table:protobuf-host -->

## The checks on the boards

A record exists only where every check of its runs held: each timed call's result right, the host's verdict for every
case, and the controls caught. Colours: <span class="v-ok">passed</span> <span class="v-ok">caught</span> passed
within its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation:
something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure
within its documentation, or our control not caught. The text says the same.

<!-- table:protobuf-checks -->

<details id="nrf5340-dk-checks" markdown="1">
<summary><strong>nRF5340 DK</strong>: the checks on the board<strong></strong></summary>

| Configuration | Tools | The host tests on the board | Guard words | Read check |  |
|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/nrf5340/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/nrf5340/pb_nanopb.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/nrf5340/pb_pbview.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | refused | [record](../../records/protobuf/nrf5340/pb_roo_pb.json) |
| control 1: the length check removed (caught by the read check) | tools v1.2 | – | – | <span class="v-ok">caught</span>: the read check saw the marker (a read past the input) | [record](../../records/protobuf/nrf5340/pb_ctl1.json) |
| control 2: a fifth Point written past Config's storage (caught by the guards) | tools v1.2 | – | – | <span class="v-ok">caught</span>: 2 guard words broken in the capacity set | [record](../../records/protobuf/nrf5340/pb_ctl2.json) |

</details>

<details id="raspberry-pi-pico-2-h-checks" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>: the checks on the board<strong></strong></summary>

| Configuration | Tools | The host tests on the board | Guard words | Read check |  |
|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/rp2350/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../libs/nanopb/protobuf/nanopb/configs/nanopb/records/protobuf-2026-12-13/rp2350.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../libs/pbview/protobuf/pbview/configs/pbview/records/protobuf-2026-12-13/rp2350.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | refused | [record](../../records/protobuf/rp2350/pb_roo_pb.json) |
| control 1: the length check removed (caught by the read check) | tools v1.2 | – | – | <span class="v-ok">caught</span>: the read check saw the marker (a read past the input) | [record](../../records/protobuf/rp2350/pb_ctl1.json) |
| control 2: a fifth Point written past Config's storage (caught by the guards) | tools v1.2 | – | – | <span class="v-ok">caught</span>: 2 guard words broken in the capacity set | [record](../../records/protobuf/rp2350/pb_ctl2.json) |

</details>

<details id="nucleo-g474re-checks" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>: the checks on the board<strong></strong></summary>

| Configuration | Tools | The host tests on the board | Guard words | Read check |  |
|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/stm32g474/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/stm32g474/pb_nanopb.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/stm32g474/pb_pbview.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | refused | [record](../../records/protobuf/stm32g474/pb_roo_pb.json) |
| control 1: the length check removed (caught by the read check) | tools v1.2 | – | – | <span class="v-ok">caught</span>: the read check saw the marker (a read past the input) | [record](../../records/protobuf/stm32g474/pb_ctl1.json) |
| control 2: a fifth Point written past Config's storage (caught by the guards) | tools v1.2 | – | – | <span class="v-ok">caught</span>: 2 guard words broken in the capacity set | [record](../../records/protobuf/stm32g474/pb_ctl2.json) |

</details>

<details id="nucleo-h723zg-checks" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>: the checks on the board<strong></strong></summary>

| Configuration | Tools | The host tests on the board | Guard words | Read check |  |
|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/stm32h723/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/stm32h723/pb_nanopb.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/stm32h723/pb_pbview.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | refused | [record](../../records/protobuf/stm32h723/pb_roo_pb.json) |
| control 1: the length check removed (caught by the read check) | tools v1.2 | – | – | <span class="v-ok">caught</span>: the read check saw the marker (a read past the input) | [record](../../records/protobuf/stm32h723/pb_ctl1.json) |
| control 2: a fifth Point written past Config's storage (caught by the guards) | tools v1.2 | – | – | <span class="v-ok">caught</span>: 2 guard words broken in the capacity set | [record](../../records/protobuf/stm32h723/pb_ctl2.json) |

</details>

<details id="nucleo-g0b1re-checks" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>: the checks on the board<strong></strong></summary>

| Configuration | Tools | The host tests on the board | Guard words | Read check |  |
|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/stm32g0b1/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/stm32g0b1/pb_nanopb.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/stm32g0b1/pb_pbview.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | refused | [record](../../records/protobuf/stm32g0b1/pb_roo_pb.json) |
| control 1: the length check removed (caught by the read check) | tools v1.2 | – | – | <span class="v-ok">caught</span>: the read check saw the marker (a read past the input) | [record](../../records/protobuf/stm32g0b1/pb_ctl1.json) |
| control 2: a fifth Point written past Config's storage (caught by the guards) | tools v1.2 | – | – | <span class="v-ok">caught</span>: 2 guard words broken in the capacity set | [record](../../records/protobuf/stm32g0b1/pb_ctl2.json) |

</details>

<details id="sam-d20-xplained-pro-checks" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>: the checks on the board<strong></strong></summary>

| Configuration | Tools | The host tests on the board | Guard words | Read check |  |
|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/samd20/pb_micropb_cpp.json) |
| nanopb 0.4.9.3 (C) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/samd20/pb_nanopb.json) |
| pbview b03fbf6 (Rust) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | <span class="v-ok">passed</span>: refused | [record](../../records/protobuf/samd20/pb_pbview.json) |
| roo_pb 1.0.1 (C++17) | tools v1.21.48 | the same verdicts as on the host, case for case (130 cases) | <span class="v-ok">passed</span>: no guard word broken | refused | [record](../../records/protobuf/samd20/pb_roo_pb.json) |
| control 1: the length check removed (caught by the read check) | tools v1.2 | – | – | <span class="v-ok">caught</span>: the read check saw the marker (a read past the input) | [record](../../records/protobuf/samd20/pb_ctl1.json) |
| control 2: a fifth Point written past Config's storage (caught by the guards) | tools v1.2 | – | – | <span class="v-ok">caught</span>: 2 guard words broken in the capacity set | [record](../../records/protobuf/samd20/pb_ctl2.json) |

</details>

The encoded size of each message's timed value set, in bytes (the same on every board):

| Configuration | M1 Reading | M2 Config | M3 Nested | M4 Choice (oneof) | M5 Table (map) | M1b Reading, proto2 | M2b Config, proto2 |
|---|---|---|---|---|---|---|---|
| MicroPB 0.9.2 (C++23) | 32 | 63 | 21 | 11 | 49 | – | – |
| nanopb 0.4.9.3 (C) | 32 | 63 | 21 | 11 | 49 | 12 | 14 |
| pbview b03fbf6 (Rust) | 32 | 63 | 21 | 11 | 49 | – | – |
| roo_pb 1.0.1 (C++17) | 32 | 63 | 21 | 11 | 49 | 12 | 14 |

<!-- /table:protobuf-checks -->

