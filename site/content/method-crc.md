# Method: how CRC libraries are measured and checked

CRC libraries in C, C++ and Rust, benchmarked on six Cortex-M microcontroller boards: cycles per call
and per byte, flash and RAM. Every result is compared with a reference, on the host and on the boards.

<!-- written by site/kinds_page.py: opening -->
The method of one of the six kinds of library so far ([all kinds](kinds.md));
the other kinds': [embedded ring buffers](method.md), [fixed-block memory
pools](method-pools.md), [software timers](method-timers.md), [Protocol
Buffers encoders and decoders](method-protobuf.md) and [the cryptographic
primitives](method-crypto.md).
<!-- end of opening -->

Numbers: [results](results-crc.md), [comparison](compare-crc.html). Details and output:
[`kinds/crc/README.md`](../../kinds/crc/README.md), reports of the
[first](../../reports/2026-11-25-crc-first-series.md) and
[second series](../../reports/2026-11-25-crc-second-series.md).

## What is measured

A configuration is one library, one CRC and one implementation of it. The CRCs are CRC-32/ISO-HDLC,
CRC-16/IBM-3740 and CRC-8/SMBUS of the
[CRC RevEng catalogue](https://reveng.sourceforge.io/crc-catalogue/all.htm). The implementations are
bitwise, a table of 16, a table of 256, slicing by 4, zlib's braided words and a table-free byte step
([list](../../kinds/crc/README.md), steps 2 and 11). The boards are the
[six of the ring buffers](method.md#hardware).

A timed call computes the CRC of a whole message of 1, 4, 16, 64, 256 or 1024 bytes, at an 8-byte
boundary or one byte after it, with the cache off or on: 24 scenarios.

Two kinds of row are not a library as it ships:

- **"RAM (copied at start by the image)"**: the library's own code, its table moved from flash to RAM by
  our build and the start-up code. libcrc and CRC++ build their tables in RAM themselves.
- **The board's CRC unit**: hardware driven by [our code](../../kinds/crc/adapter_hw.c). The STM32 unit
  (NUCLEO-G474RE, G0B1RE, H723ZG) computes all three CRCs; the final XOR of CRC-32 is in our code. The
  Pico 2's DMA sniffer computes CRC-32 and CRC-16 (it has no CRC-8 mode) while our code waits.

All code runs from flash. With its cache off the Pico 2 reads it from the external QSPI flash.

## Cycles

Each configuration has firmware images of its own, at eight placements: its code moved by 0, 4 ... 28
bytes, 6144 bytes from its caller ([as for the ring buffers](method.md#benchmark)). Each image runs in
two passes. A number on the pages is the range over the placements, first pass.

A scenario is 256 calls, less the cost of reading the cycle counter; one byte of the message changes
between calls. The records also hold the second pass and each scenario's minimum, maximum, mean, first
call and count. The baseline, our bitwise reference for the same CRC, is timed in every image.

A mean includes the first call. In the tables that adds at most 2.45 % on the Pico 2 (16 bytes) and at
most 0.25 % on the other boards. The 1-byte figure is left out of them: at an 8-byte boundary with the
cache on, it is the first scenario after the cache is switched on.

## Bytes

Counted by symbol in the linked program: functions and constant tables in flash, objects in RAM.
Padding, text strings and constants without a symbol are left out. A table copied to RAM counts in
both. The CRC unit's bytes are those of our code.

## Compiler flags

The C libraries and our adapters are compiled with `-ffreestanding`, C++ and Rust code without it ([what the flag
does](method.md#toolchain)). On 2026-12-24 we compiled every C file both ways, and every object came out the same.

## <span id="what-the-same-as-the-reference-was-checked-for-and-how"></span>What is checked, and what a pass means

| What | Compared with the reference | Must be caught |
|---|---|---|
| the reference (`kinds/crc/ref_crc.c`) | itself against the catalogue's check value and residue, and Python's `zlib.crc32` and `binascii.crc_hqx` (CRC-32, CRC-16) | four builds with one parameter wrong |
| every configuration on the host, plain and with address and undefined-behaviour sanitizers; the Rust adapter also under Miri | the check value; lengths 0 to 300 at start alignments 0 to 7, in one call and cut in two at every point; one step for every input (CRC-32: every last byte after 65536 random states) | five broken adapters |
| CRC-32 of crcany (its three forms) and of zlib, by CBMC, parts of it computed for all 2<sup>32</sup> values | every previous CRC value and every message of the length given | one wrong value per proof |
| every configuration on the boards | every timed call | |

A pass says that all of these agreed, in every call of every run. It says nothing about what is not in the
table. The proofs do not cover any other library, nor other lengths of zlib's braided loop than 24, 40 and
60 bytes. For 40 and 60 bytes one part is argued, not machine-checked ([step 3b](../../kinds/crc/README.md)).

## What differs per board

What the cache switch covers ([sources](../../kinds/crc/flash-read-sources.md)):

| Board | Cache on | Flash wait states |
|---|---|---|
| NUCLEO-G474RE, 170 MHz | ART: instruction cache, a data cache of 256 bytes on DCode, prefetch (RM0440) | 4, as RM0440 requires at 170 MHz in boost mode (Table 9); ST's template for the board sets 8 |
| NUCLEO-G0B1RE, 64 MHz | an instruction cache of two 8-byte lines and prefetch; "No data cache is available on Cortex-M0+" (RM0444) | 2 |
| nRF5340 DK, 64 MHz | the application core's cache, 16-byte lines, instruction and data accesses to flash (nRF5340 Product Specification v1.6) | no setting |
| NUCLEO-H723ZG, 520 MHz | the Cortex-M7 L1 instruction and data caches, 32-byte lines | 3, as RM0468 requires for an AXI clock of 260 MHz (Table 16) |
| SAM D20 Xplained Pro, 48 MHz | the NVM controller's direct-mapped cache; the data sheet does not say whether data reads are cached | 1 |
| Raspberry Pi Pico 2, 150 MHz | the 16 kB XIP cache, 8-byte lines, in front of the external QSPI flash; with it off every read goes to the flash | a miss is a QSPI transfer |

## What is not measured

- The SAM D20's DSU, which can compute a CRC-32, and other CRC hardware than the units above. The
  nRF5340 has no such unit.
- Slicing by 8 or 16, and other configurations of the libraries than those shown.
- The building of a table in RAM (libcrc, CRC++), done before the timed calls; and a table that an
  application copies to RAM at another time than the start.

## What the placements show

Figures of the first series ([report](../../reports/2026-11-25-crc-first-series.md)). Those of the
NUCLEO-H723ZG and the nRF5340 DK are from before method version 3 (archived series).

On five of the six boards both passes give the same numbers, to the cycle. On the Pico 2, 90 of 7680
means differ, all with the cache on, by at most 1.26 %; the shortest call is the same. That fits its XIP
cache, which replaces a line at random (RP2350 datasheet 4.4.1.2;
[report](../../reports/2026-11-27-crc-unexplained.md), item 2).

Where the code lies moves a number more. The spread of a configuration over its placements:

| Board | Cache off | Cache on | The step, with the cache off |
|---|---:|---:|---|
| NUCLEO-G474RE | up to 23 % | up to 23 % | 8 bytes, a flash read (RM0440 3.2) |
| NUCLEO-G0B1RE | up to 19 % | up to 25 % | 8 bytes, a flash read (RM0444 3.2) |
| nRF5340 DK | up to 41 % | at most 0.12 % | 16 bytes, a cache line (Product Specification v1.6, 5.4.1) |
| NUCLEO-H723ZG | up to 447 % | at most 2.4 % | slow where the loop crosses a 32-byte flash word (RM0468 4.3.8); three configurations looked at, at 64 MHz |
| Raspberry Pi Pico 2 | below 14 % | at most 0.23 % | 8 bytes, exactly for 15 of 20 configurations ([report](../../reports/2026-11-27-crc-unexplained.md), item 3) |
| SAM D20 Xplained Pro | 0 | at most 4.5 % | |

The step fits the manual's figure; the mechanism was not measured. On the Pico 2 it is not explained which
of the two positions is the slow one. Two configurations differ only where their ranges do not overlap. With
the cache off a single placement says little on the first four boards.

## Method version 3

Since 2026-11-26 ([what it is](method.md#method-version-3)). The NUCLEO-H723ZG (520 MHz with 3 wait
states, before 64 MHz with 7) and the nRF5340 DK (new boot stub, same measured code) were measured
again; their earlier records are archived, linked from the [results page](results-crc.md). The other
boards' images are the same byte for byte, so their records stand.

### The NUCLEO-H723ZG at 520 MHz

With the cache off a call takes more cycles than at 64 MHz, and less time (first pass):

| | 64 MHz | 520 MHz |
|---|---:|---:|
| CRC-32, table of 256, cache off, placement 0 | 32 cycles per byte | 38 |
| the same, placement 4 | 34 | 42 |
| the same, placement 0, 1024 bytes | 32 796 cycles, 512 µs | 38 968 cycles, 74.9 µs |
| the reference, cache off | 59 cycles per byte | 64 |
| the two with the cache on | 8 and 41 | 8 and 41 |
| the board's CRC unit, cache on | 1.5 cycles per byte | 3.0 |
| the unit, 16 bytes | 55 cycles | 85 |
| the unit, 1024 bytes | 1567 cycles, 24.5 µs | 3109 cycles, 6.0 µs |

A read from the flash array costs 8 core cycles at both clocks. The rest of an access is counted in cycles of
the bus, which now runs at half the core clock (RM0468 4.3.8, Table 16). So does the bus to the CRC unit,
which fits its doubling; that was not measured further.

Not explained: about 2 more bus cycles per access is inferred from one pair of placements, not counted. The
rise for a call of 1 byte (+23 cycles for the reference, +28 for the configuration) cannot be split between
instruction fetches and table loads, and why the two differ is not known.

## The comparison page's score

For each value with a weight, a row gets the smallest value shown divided by its own; the score is the weighted
mean of these, times 100, to one decimal. The cycles are ranges, so the score is one too: its low end uses the
row's upper ends, its high end the row's lower ends, both against the smallest lower end shown. Bytes are exact.
The rows are ordered by the high end, ties by name. "Overlaps above" marks a score not told apart from the one
above it, judged before rounding.

The values are the cycles of one call, the cycles per byte, and flash and RAM together, so a table built in
RAM is not free. The board's CRC unit is scored like any row; the reference has no score. Correctness,
language, licence and the API are not in it. The marks "overlaps" beside the cycles, against a
configuration you chose, are judged on the numbers as shown.

## Change log

<details id="change-log" markdown="1">
<summary><strong>Change log</strong>: what changed in the CRC kind's method, newest first; the changes that concern every kind are in the <a href="changes.html">change log</a></summary>

- <span id="log-2026-12-29-not-shown"></span>**2026-12-29**: fewer rows in the tables, the comparison and the counts. No other number changes.
- <span id="log-2026-12-27-crcpp"></span>**2026-12-27**: CRC++ 1.2.3.0 to commit `62d4791`. Its images are the same byte for byte. No number
  changed.
- <span id="log-2026-12-22-halves"></span>**2026-12-22**: a value exactly halfway between two shown numbers is rounded up on every page.
  26 places on the results page change by one in the last digit; no measurement changed.
- <span id="log-2026-12-12-own-files"></span>**2026-12-12**: each configuration's class, table place, notes and results are read from its own
  files. No number changes.
- <span id="log-2026-11-26-v3"></span>**2026-11-26**: method version 3 ([every kind](changes.md#log-2026-11-26-v3)). The nRF5340 DK and the
  NUCLEO-H723ZG measured again (records of `4032f80`), their earlier records archived.
- <span id="log-2026-11-25-series-2"></span>**2026-11-25**: second series, with rows for tables copied to RAM, for the CRC units of the
  NUCLEO-G474RE, G0B1RE and H723ZG, and for the Pico 2's DMA sniffer.
- <span id="log-2026-11-25-ranges"></span>**2026-11-25**: every number is the range over the eight placements (first pass), cache on and off.
  Two rows differ only where their ranges do not overlap.
- <span id="log-2026-11-25-published"></span>**2026-11-25**: published; the method is frozen at `crc-method-freeze`.
- <span id="log-2026-11-24-same-image"></span>**2026-11-24**: the same-image rule for CRC records
  ([every kind](changes.md#log-2026-11-22-same-image)).

</details>
