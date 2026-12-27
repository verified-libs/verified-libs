# MCP server: the comparisons for AI agents

An AI agent asked to "pick a ring buffer for this Cortex-M0+ project" usually
answers from memory: the library it has seen most often. This server gives it
measurements instead: the comparisons a person gets on
<https://verified-libs.org/compare.html> (embedded ring buffers),
<https://verified-libs.org/compare-crc.html> (CRC calculation),
<https://verified-libs.org/compare-pools.html> (fixed-block memory pools),
<https://verified-libs.org/compare-timers.html> (software timers),
<https://verified-libs.org/compare-protobuf.html> (Protocol Buffers) and
<https://verified-libs.org/compare-crypto.html> (cryptographic primitives),
as tools an agent can call.

It is a small [Model Context Protocol](https://modelcontextprotocol.io)
server over stdio, version 0.32.0. It answers from six data files, the ones
the website's comparisons are built from:
[`libs.json`](https://verified-libs.org/data/libs.json),
[`crc.json`](https://verified-libs.org/data/crc.json),
[`pools.json`](https://verified-libs.org/data/pools.json),
[`timers.json`](https://verified-libs.org/data/timers.json),
[`protobuf.json`](https://verified-libs.org/data/protobuf.json) and
[`crypto.json`](https://verified-libs.org/data/crypto.json). They are made when
the website is built and are not in the repository: you fetch them once, as
below. A file's layout follows its page and can change with it. The server itself uses no network and writes nothing; beside its own
code it reads those six files and the repository's list of kinds. Python 3.9
or newer (tested with 3.14), standard library only; nothing to install.

## Get the data

Clone the repository and fetch the six data files into its `site/data`:

```sh
git clone https://github.com/verified-libs/verified-libs.git
cd verified-libs
curl -f --fail-early "https://verified-libs.org/data/{libs,crc,pools,timers,protobuf,crypto}.json" -o "site/data/#1.json"
```

For new results, run `git pull` and the same `curl` command again.

## Use it

Tell your client to start `python3 mcp-server/server.py` (on Windows:
`python`).

Claude Code:

```sh
claude mcp add verified-libs -- python3 /path/to/verified-libs/mcp-server/server.py
```

Clients with a JSON configuration (Claude Desktop, Cursor and others):

```json
{
  "mcpServers": {
    "verified-libs": {
      "command": "python3",
      "args": ["/path/to/verified-libs/mcp-server/server.py"]
    }
  }
}
```

An agent with a shell and no MCP configuration can call a tool directly:

```sh
python3 mcp-server/server.py --tools
python3 mcp-server/server.py --call compare_ring_buffers \
    '{"board": "nucleo-g0b1re", "require": ["zero_stress_errors", "permissive_license"], "weights": {"push": 5, "pop": 5}}'
python3 mcp-server/server.py --call compare_crc '{"crc": "CRC-16/IBM-3740", "board": "nucleo-g0b1re", "length": 64}'
```

The data is what you fetched last. Every answer carries the SHA-256 of the
data file it was computed from.
`--data FILE`, `--crc-data FILE` and `--pools-data FILE` take another file
of the same kind.

## Tools

| Tool | What it gives |
|---|---|
| `about` | What is measured and how to read it: the tests, the boards and their records, the limits, the conflict of interest, the licence. |
| `list_ring_buffers` | The tested configurations by name, with language, licence, documented producer/consumer modes and their group in the interrupt stress test. |
| `compare_ring_buffers` | The comparison table for one board: filters for hard requirements, optional weights for a speed ranking. Each answer links to the same view on the website. One row per configuration as it was measured; the topology and cores arguments keep the configurations whose documentation declares that use. Every cell is the configuration's own result file (its numbers, date and file), "not tested" where its documentation declares the use and there is no result, "not applicable" where it does not declare it. |
| `get_ring_buffer` | One configuration on every board and in every mode, with what the results page says about it in words: its notes and any published finding, and what its documentation offers (two cores; more than one producer or consumer; overwrite when full; blocking or async calls; element types beyond bytes; zero-copy: in this configuration, in another one, only with the application's own lock, no, or not stated, with file and line) and what else it offers, not measured. |
| `ring_buffer_capabilities` | The capability matrix of capabilities.html: per library, those six readings, each as tested and timed here, tested only, documented but not measured, only with the application's own lock, no, or not stated. One entry per library in name order, no ranking. |
| `list_findings` | The published findings: what was wrong, the versions affected, where it was fixed, and the version the comparison shows; a finding of a kind other than ring buffers names its kind (`kind`) and the version that kind's comparison shows. |
| `list_crc_configurations` | The CRC configurations (one library, one CRC, one way of computing it) with library, language, CRC, class and where the table lies, and the boards' CRC units with the boards that have one. No numbers. |
| `compare_crc` | The CRC comparison table for one CRC, board, message length, start and cache: per configuration the cycles for one call and per byte as `{min, max}` over eight placements of the code, the same as the page shows them, flash and RAM bytes, the link to its record, and per number `overlaps`: the rows whose range overlaps this one's, which this series does not tell apart. The reference (baseline) is the last row. In the order of the configuration list, or sorted by name, flash or RAM bytes; cycles are not sorted. Optional weights (cycles, cycles per byte, bytes) give each row a score range as on the page, order the rows by its highest end and mark a score that overlaps the one above (`score_not_told_apart_from_the_row_above`). Length 1 is in the data, not on the page, and the answer says why. The board's CRC unit, driven by our code (not a library), is a row of the same table after the libraries, with `hardware_not_a_library`, and with weights it is scored like any row; `kind: "library"` leaves it out. Only on the boards that have one. |
| `list_pool_configurations` | The fixed-block memory pool configurations (one pool of 32 blocks of 32 bytes, alloc and free) with library, version, language, licence, the lock as built, `documented_use_from_interrupts`: the library's own words with their source, `tested: false` (the words are the library's, not a result; what the concurrency series observed is in `compare_pools`), `declared_use`: each reading of its use file with the library's own sentence (`quote`) and `where` it says so, and the boards it declares (`not_applicable` with why on a board it does not apply to), and its `notes`. Our reference free list with interrupts off is listed apart, as ours. No numbers. Until the first series is published: `published: false` and nothing else. |
| `compare_pools` | The pools comparison table for one board, scenario (`pair`, `pair_full`, `fill_drain_lifo`, `fill_drain_fifo`, `mixed`, `empty`) and cache: per configuration the cycles of init, alloc and free as `{min, max}` over eight placements of the code, the same as the page shows them, flash and RAM bytes, the lock as built, `documented_use_from_interrupts` (the library's words, in no score) and `declared_use`, where the concurrency series has results `use_from_interrupts_observed` (its class and what it observed, never a score; a library is tested only in the use its documentation covers: where it documents no use from interrupts, `{not_applicable: true}` with the reason), the argument `use_from_interrupts` as a filter (`"documented"`: the libraries whose documentation states use from interrupts; `"passed"`: the rows that passed the series within their documentation), `not_tested`: the tests a row has no result of on the board (a row its use file declares there without any result has both), `another_build_of` on a configuration that is another build of a library (C_Allocator with its lock option `ALLOC_LOCK_CMSIS_RTOS2`, a row of its own, run in the concurrency series only, its cycles and bytes `not_tested`), the link to its record, and per number `overlaps`. Our row with interrupts off has `ours_not_a_library`, is scored like any row, and `kind: "library"` leaves it out; the reference free list (baseline) is the last row. Optional weights (alloc, free, bytes) give a score range as on the page. Until the first series is published: `published: false` and no rows. |
| `list_timer_configurations` | The software-timer configurations (many one-shot alarms on one hardware timer), our rows (not libraries), the boards with the sweep each ran (1, 10 and 100 pending alarms; on the Pico 2 1 only), and what each library documents of each point of the contract with its source (`documented`), and per configuration its `declared_use` (its use file's readings: the library's own sentence and where, or our note) and `notes`. No results and no ranking. |
| `compare_timers` | The timers comparison table for one board (or `board: "every"` with one `configuration`): per configuration what the interrupt sweep found or observed in S1 (the timer interrupt runs the expiry) and S2 (the interrupt starts or stops), each with its `class` from the library's own documentation (`within`: passed, or a finding; `ours`; `control`; `na`: not applicable, with the reason, where the library's documentation does not cover the scenario, with `not_applicable: true`) and its text as on the page, its `declared_use` (each point and scenario: class, the library's own sentence and where, or our note), the longest wait of an interrupt where the configuration takes interrupts off, the coverage, the bytes of the one-context series (flash, static RAM, RAM per alarm, the kernel stubs counted apart; `preview` where they come from the host build before their records exist), and the link to its record. With `view: "one_context"` the values the weights score, at `pending_alarms` and `cache`: flash, RAM at N (static + N × per alarm) and the cycles of one call where nothing interrupts it for each operation of start, stop, and expiry and poll that the configuration has; with `view: "one_operation"` the bytes and one `operation`'s cycles at 1, 10 and 100 pending alarms. Optional `weights` (0 to 10: `flash`, `ram`, `start`, `stop`, `expiry`) give each row of the `one_context` view on one board a score range, as the page does, and order the rows by it; the reference without a lock stays last, unscored. Filters `language` and `class`, never part of a score; without weights no ranking. |
| `list_protobuf_configurations` | The Protocol Buffers encoders and decoders without a heap (one configuration per library) with language, licence (and its note, where generated code is under the library's licence), repository, commit, the messages each claims and its `declared_use` (each point of the host tests: its class, the library's own words and where, or our note); the boards. No results and no ranking. |
| `compare_protobuf` | The Protocol Buffers comparison table for one `board` and one `message` (`cache` on or off): per configuration that claims the message its licence, flash (and its parts) and static RAM, the stack of encode and decode, the cycles of encode and of decode-then-read-every-field as ranges over the eight placements (⚑ where the two passes differ by more than 1 % at one placement, both given), the encoded size, the checks on the board in their class, the link to its record and its `declared_use`; our reference beside them and the controls caught. Optional `weights` (0 to 10: `flash`, `ram`, `stack`, `encode`, `decode`) give a score range, as the page does, and order the rows by it; without weights no ranking. A library that does not claim the message is named in `not_claimed_by`, never scored down. |
| `list_crypto_configurations` | The cryptographic primitives' configurations (jobs: SHA-256, ChaCha20-Poly1305, AES-GCM and AES-CCM; one library built with one set of its own options each) with library, language, licence, the job, the options as built, the boards each use file declares, its known answers on the host, and the library's own words on its timing (`documented_timing`: quoted with their source, never graded and never tested by this series; where it says nothing, `timing_searched` names what was searched). With `configuration`, that one alone with its notes: what was built and timed, each with its place. No numbers and no ranking. |
| `compare_crypto` | The cryptographic primitives' comparison table for one job, `board` and `cache`, with the page's filters (`language`, `licence`, `build`; for ChaCha20-Poly1305, AES-GCM and AES-CCM also `direction`, seal or open, and `tag_compared_by`, `after_refused_tag`, `in_place`, `streamed_form`; for AES-GCM and AES-CCM also `aes_tables`): per configuration its licence, its known answers on the board and on the host, cycles per byte and the cycles of each timed operation as `{min, max}` over eight placements of the code, flash, RAM, context and stack bytes, the link to its record, and `not_tested` (a configuration without a result on the board: supported, not tested). The configurations by name; no ranking of ours. Optional `weights` (0 to 10: a 64-byte message, cycles per byte, 4096 bytes in 1-byte pieces, flash, stack) give a score range, as the page does, and order the rows by it. Both tools' answers say that whether the time depends on the data or the key is not measured, and that the results are not a review of a library's security. |

All are read-only and take a fraction of a second. A full comparison
can be over 100 000 characters; filters make it shorter.

## The same answer as the website

The project's rule is one query for people and for AIs. The server therefore
does not have a comparison of its own: [`vlquery.py`](vlquery.py) is a port of
the page's script, [`site/compare.js`](../site/compare.js), and
[`tests/test_parity.py`](tests/test_parity.py) runs that script itself (under
gjs, with a stand-in for the page) and compares it with the port for 3841
views: every board in every producer/consumer mode, plain, ranked and sorted
by every column in both directions, and 2500 views drawn with a fixed seed.
For each view the rows, their order, the text of every cell, the groups
the count line, the source line and the
address must be the same.
The same for CRC: [`crcquery.py`](crcquery.py) is a port of
[`site/compare-crc.js`](../site/compare-crc.js), and
[`tests/test_parity_crc.py`](tests/test_parity_crc.py) compares them for
2909 views (every CRC, board, length, start and cache; every sort; every
configuration chosen, with its overlap marks; filters; seven sets of weights
on every board and CRC, with the score marks; 1500 views drawn with a fixed
seed). And for the pools: [`poolsquery.py`](poolsquery.py) is a port of
[`site/compare-pools.js`](../site/compare-pools.js), and
[`tests/test_parity_pools.py`](tests/test_parity_pools.py) compares them on
the committed data and on a copy of it with one library's results on one
board taken out, so that its use file's declaration gives a row "not tested"
(made by the test, never in the tree): every board, scenario and cache;
every sort; every configuration chosen, with its overlap marks; filters;
seven sets of weights on every board, with the score marks; 1500 views drawn
with a fixed seed. The pools tools are in
[`poolstools.py`](poolstools.py). And for the software timers:
[`timersquery.py`](timersquery.py) is a port of
[`site/compare-timers.js`](../site/compare-timers.js), and
[`tests/test_parity_timers.py`](tests/test_parity_timers.py) compares them for
every board (and every board for each configuration), every language and class
filter, on the committed data and on data made by the test from other records
(the smoke runs of all six boards, where they exist). The timers tools are in
[`timerstools.py`](timerstools.py). And for the cryptographic primitives:
[`cryptotools.py`](cryptotools.py) holds the tools and the port of
[`site/compare-crypto.js`](../site/compare-crypto.js), and
[`tests/test_parity_crypto.py`](tests/test_parity_crypto.py) compares them.

What follows from that:

- **No ranking by us.** Without weights the order is alphabetical, and the
  answer says that it is not a ranking. For CRC every number is a range, and
  so is the score of the caller's weights; a score that overlaps the one
  above it is marked as not told apart. With weights the score is the page's:
  `100 × Σ(weight × fastest / value) / Σ weights`, speed only.
- **Correctness is not a weight.** Every answer is in four groups: 0 errors
  in the ISR stress test on every board tested, not tested, observed (the
  library's documentation makes no statement on concurrency, so no
  verdict), errors; in a producer/consumer mode's view the groups are by that
  mode's own stress test (in the test with two interrupts, or no result of its
  own). No weight moves a library from one group to another.
- **The owner's library is labelled.** pxq RingBuffer_PackedState is written
  by the project owner. Every row has `written_by_project_owner`, an answer
  that shows it carries a conflict-of-interest note, and the server's
  instructions tell the agent to say so
  ([how the project handles it](https://verified-libs.org/method.html#conflict-of-interest)).
  [`tests/test_server.py`](tests/test_server.py) checks this for every tool.
- **Every number names its source**: the board, the library version and
  commit, the records, and the link to the same view on the site.

## Limits

- The server tells an agent what was measured, on which boards and versions.
  It cannot make an agent read it carefully. The reading rules are in the
  server's instructions and in `about`; the link to the site in each answer
  lets a person check what the agent says.
- Of the notes per library on the
  [results page](https://verified-libs.org/results.html#notes-per-library),
  the tools have those that say something about the version shown; notes
  about earlier versions and earlier campaigns are on the results page only.
  Findings still under the notice period to the maintainer are not in the
  data.
- The stress results of the multi-producer and multi-consumer modes are on
  the results page, not in this data (as on the comparison page).
- stdio only: the server runs on your machine, from your checkout. There is
  no hosted server.
- Tested against the protocol's specification (versions 2025-11-25,
  2025-06-18, 2025-03-26 and 2024-11-05) with our own client test, and tried
  with one real client (Claude Code), not yet with a range of them. If yours
  does not get along with it, write to contact@verified-libs.org.

## Tests

```sh
python3 -m unittest discover -s mcp-server/tests
```

`test_server.py` starts the server and talks to it as a client would.
`test_parity.py`, `test_parity_crc.py`, `test_parity_pools.py` and
`test_parity_timers.py` need `gjs` to run the website's scripts and are skipped
without it. When `site/compare.js`, `site/compare-crc.js`,
`site/compare-pools.js` or `site/compare-timers.js` changes, its port changes
with it, and the parity test says where they differ. `test_server_pools.py` and
`test_server_timers.py` check the pools and timers tools, and that the other
tools' definitions are unchanged by them.
