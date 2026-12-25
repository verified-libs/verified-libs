# Result records

The JSON records behind the [comparison page](../site/content/compare.html),
copied from the lab host by [`site/collect_records.py`](../site/collect_records.py).
How to check them: [Reproduce our results](../site/content/reproduce.md).

Each record's ledger line says with which version of the tools its images were last rebuilt byte for byte:
`ledger/libs/<library>/<kind>/<unit>.tsv`, one line per check (the record, the commit it was measured with, the
library's commit that rebuilds it identically, the tools version, MATCH, whether the ELF file is the same, the wall time,
the date), written each time a library takes a new tools version. The verify scripts print it as the record's ground
(`lab/tools/ground.py`). The export's earlier ledger (`lab/tools/image-ledger.py`: `ledger/<kind>/<library>.json`,
`ledger/shared.json`, [`ledger/units.tsv`](ledger/units.tsv)) is kept as it was, from the archive branch `archive/v1`.

- `bench-v2/<board>/`: the speed benchmark the pages show (version 2): one
  record per configuration, holding its eight images (one per placement)
  and every run of each, with the baseline of the run.
  `firmware/nrf5340-rb-bench/oneverify.sh` rebuilds a record's images and
  compares them.
- `bench/`: the code and RAM record of each board (`-rb-size-`), which the
  page shows, and the records of benchmark version 1, an archived series
  (below): the SPSC set, `-rust-` the Rust libraries, `-mp-` the modes for
  more than one producer or consumer, and the placement records
  (`-shiftN-`).
- `stress/`: one run per board and mode of the ISR stress test
  (`-rb-stress-`) and of the two-interrupt stress test (`-rb-mp-stress-`;
  per mode one run with random and one with aimed interrupts), as a
  reference for a run on your own board: of each campaign the first run of
  the mode that passed. The page's stress counts come from the whole
  campaigns (8 to 42 runs per board of the ISR test and 25 to 89 of the
  two-interrupt test, see
  [the report](../reports/2026-11-22-lwrb-v3.4.0-rerun.md)); the other
  records are not in the repository because of their size, ask for them at
  contact@verified-libs.org. A stress record is rebuilt by
  [`lab/tools/verify-build.sh`](../lab/tools/verify-build.sh) from the tools
  (since tools-v1.4): the flash bytes and addresses of its bundles and images
  decide, and whether the ELF files are the same is stated. Records made since
  then also hold each image's `image_sha256` (its flash bytes) and, for the
  bench's own rows of 2026-12-09, `per_lib.own` and `per_lib.bundle_libs`; they
  are on their library's branch, one configuration per record.

- `crc/<board>/`: the CRC kind's benchmark, one record per configuration
  (below), shown on the [CRC results page](../site/content/results-crc.md).

- `campaign/`: per board a summary of the campaign the page's stress
  counts come from: per mode and library the valid runs, the runs with
  errors and the runs it did not finish, and how often each mutant was caught
  (made by `firmware/nrf5340-rb-stress/reference.py make`; `reference.py
  compare` and `repeat.sh` compare a run on your own board with it).

Four of these files hold the results of several libraries in one record: `campaign/<board>.json` and
`campaign/2026-12-02/<board>.json`, the size extract `size/<board>-rb-size-20261130T*.json`, `timers/sizes/<board>.json`
and `crc/sizes/<core>.json`. Each configuration holds its own copy of each one its results come from, under its
library: `libs/<lib>/<kind>/<unit>/configs/<id>/records/` `campaign-20261122/`, `campaign-20261201/`,
`size-extract-20261130/`, `timers-sizes/` and `crc-sizes/` (the tools' own rows, the reference and the boards' CRC
units, under `kinds/<kind>/ours/configs/<id>/records/`). A copy is the original with its library fields cut to the
one configuration, and names the original in `member_copy` (its path and SHA-256); a campaign copy of 2026-12-01 also
holds the runs left out of the counts (`not_counted`), counted from that campaign's records, which it names with their
SHA-256 (made by [`lab/tools/model/shared_copies.py`](../lab/tools/model/shared_copies.py)). The results name the
copies. `reference.py merge` puts one board's campaign copies together again as one reference, of the libraries a
tree holds (`repeat.sh` does so where a tree has no `campaign/<board>.json`); `kinds/timers/bench/costverify.sh` checks
a timers sizes copy by its own row, and `kinds/crc/bench/crcsizecheck.sh` a CRC sizes copy by building its
configuration alone.

Each record names its source commit (`bench_commit` or `source_commit`),
toolchain image, flags, pinned library commits and, where a firmware ran,
its SHA-256 (`fw_sha256`).

`archived.json` lists the archived series: published records that are no
longer held against the tree at hand but against their own commit
([change log](../site/content/method.md#log-2026-11-23-v2), 2026-11-23). "Version 1" is every record
here that names commit `a7a206190337`. To check one of them, clone the
public repository with its history and run
[`lab/tools/verify-build.sh`](../lab/tools/verify-build.sh) on it: the
sources are taken from the public commit the series was published as.
An entry with `paths` archives only its commit's records under those
prefixes: the nRF5340 DK's and the NUCLEO-H723ZG's records of benchmark
version 2 and of the two CRC series, as they were before method version 3
([change log](../site/content/method.md#log-2026-11-26-v3), 2026-11-26). The records of method version 3 replaced them
in the same paths; the archived ones are in the public repository at the
entry's `public_commit`.

## Method version 3: `rb-bench/3` and `crc-bench/2`

The records made under method version 3 (2026-11-26; the
[method page](../site/content/method.md#method-version-3)) are of two new
record versions, made by the same programs
([`firmware/nrf5340-rb-bench/onerecords.py`](../firmware/nrf5340-rb-bench/onerecords.py)
and [`kinds/crc/bench/crcrecords.py`](../kinds/crc/bench/crcrecords.py)):
- `rb-bench/3` is `rb-bench/2` with one field more, `crc-bench/2` is
  `crc-bench/1` with the same field; every other field is unchanged.
- `option_registers`: the board's option registers, read through the debug
  probe without writing anything before the series and each of its jobs
  ([`lab/tools/read-options.py`](../lab/tools/read-options.py)). A list of
  readings, each distinct reading once, in time order. A reading
  (`board-options/1`) holds `board`, `chip`, `time`, `probe_rs` (the
  probe-rs version) and `regions`: per register or register block its
  `name`, `address`, `source` (the manual's section) and `words`.
- `option_registers_note`, only in a record whose option registers were
  read after its series rather than before it: says so, with the reading's
  time and the record's last run's. The four configurations measured in the
  night of 2026-12-08/09 have it (the owner's ruling, 2026-12-09).
- A record whose runs have no option registers is of the old version,
  written as before; a record whose runs have them is of the new one; a
  record of runs with and without them is not made.

The pages read both versions, and say per board which method version its
records are of ([`site/series_info.py`](../site/series_info.py)).

## The CRC records (`crc/`)

`crc/<board>/<adapter>.json`: the CRC kind's benchmark, one record per
board and configuration ([`kinds/crc`](../kinds/crc/README.md)),
made by [`kinds/crc/bench/crcrecords.py`](../kinds/crc/bench/crcrecords.py)
from the run files of `kinds/crc/bench/run-crc.py`. Schema `crc-bench/1`.
[`kinds/crc/bench/crcverify.sh`](../kinds/crc/bench/crcverify.sh) rebuilds
a record's eight images and compares them. The 221 records here are of two
series, six boards, two passes each, and of method version 3 on two boards:
- the first series, 120 records of the 20 configurations of step 2 (commit
  `6301058`, 2026-11-24 to 2026-11-25; the
  [report](../reports/2026-11-25-crc-first-series.md));
- the second series, 101 records of the 18 configurations of step 11 (the
  tables in RAM, and the board's CRC unit on the four boards that have
  one). Its commits are `04a2197` (NUCLEO-G474RE, the NUCLEO-G0B1RE's
  tables in RAM, SAM D20) and `40f1958` (the rest). The account is in the
  [report](../reports/2026-11-25-crc-second-series.md);
- method version 3, 73 records of commit `4032f80` (2026-11-26): every
  configuration of both series on the nRF5340 DK (35) and the
  NUCLEO-H723ZG (38), measured again (record version `crc-bench/2`,
  below). They replaced those boards' records of the two series, which
  are archived series now (`archived.json`).

Every record was rebuilt byte for byte from its commit. The records of
`4032f80` have this tree's CRC test sources; those of `6301058`, `04a2197`
and `40f1958` also rebuild from this tree's sources, and
the export's ledger said so ([`ledger/crc/`](ledger/crc/), kept from `archive/v1`), and the libraries' ledger lines
say so now (`ledger/libs/<library>/crc/`; the boards' own CRC units belong to no library and have none). Fields:

| Field | What it holds |
|---|---|
| `schema` | `crc-bench/1` |
| `board`, `core`, `board_id`, `board_decoded` | the board, its core, and the board as the image reported it |
| `code_location` | where the code ran from (`flash`) |
| `kind` | `crc` |
| `crc` | the CRC, by its catalogue name (`CRC-32/ISO-HDLC`, `CRC-16/IBM-3740`, `CRC-8/SMBUS`) |
| `adapter`, `lang`, `name` | the configuration (`kinds/crc/configs.txt`), its language and the name it carries |
| `bench_commit` | the commit the images were built from |
| `toolchain_image`, `toolchain` | the toolchain image and the compilers in it |
| `libs_pinned`, `crcany_generated_lock_sha256` | the libraries' pinned commits, and the checksum of crcany's generated sources |
| `result_version` | the version of the result block the image wrote |
| `clock_hz` | the core clock |
| `runs` | timed calls per scenario (256) |
| `lens`, `offsets` | the lengths (1, 4, 16, 64, 256, 1024 bytes) and the offsets from an 8-byte boundary (0, 1) |
| `overhead_subtracted` | the cycles of the cycle counter's read (the board's `BOARD_READ_OVERHEAD`, `firmware/common/<board>/board.h`), subtracted from every call |
| `empty_call_raw_min` | the shortest timed call of an empty function, before the subtraction; every run of the record must agree |
| `fixed_sha256`, `boot_image_sha256` | the fixed part (timing code, `main`, the reference) and the boot stub, the same in every image of a board |
| `far_bytes`, `layout` | the bytes between the adapter and the library, and the order of the parts of an image |
| `passes` | the passes of the series (2) |
| `images` | the eight images, one per placement (below) |

Per image: `place` (the placement, 0 to 28 bytes), `slot` (segment, offset
and size in the board's flash), `image_base`, `image_bytes`, `fw_sha256`
(the ELF file), `image_sha256` (the bytes in flash) and `runs`. Per run:
`time`, `host`, `probe_rs`, `pass`, `attempt` and `wait_s` (an attempt
read before the image had finished is repeated with a longer wait),
`seconds`, `run_number` (the host's number the image echoed),
`bundle` and `bundle_sha256` (the bundle written to the board), `errors`
and `baseline_errors` (calls whose result was not the reference's), and
`results` and `baseline`: per scenario
(`len<N>/offset<K>/cache_<off|on>`) `min`, `max`, `mean`, `first` and
`count` of the 256 calls, in cycles, for the configuration and for the
reference of its CRC in the same image.

Until 2026-12 a CRC record had test sources of its own in the export
(`CRC_TEST_SOURCES` in `lab/tools/public-export.py`, kept on `archive/v1`):
a change in `kinds/crc` did not touch the ring-buffer records, a change
elsewhere under `firmware/` did not touch the CRC records, and a change
under `firmware/common` counted for both. In a release each record stands
on its own ledger line.
