# MCP server: measured embedded libraries for AI agents

This [Model Context Protocol](https://modelcontextprotocol.io) server gives an AI agent the measurements of
<https://verified-libs.org>: speed, size and tests of embedded C, C++ and Rust libraries on six Cortex-M boards. It covers
ring buffers, CRC calculation, fixed-block memory pools, software timers, Protocol Buffers and cryptographic primitives.

## Install

```sh
git clone https://github.com/verified-libs/verified-libs.git && cd verified-libs
curl -f --fail-early "https://verified-libs.org/data/{libs,crc,pools,timers,protobuf,crypto}.json" -o "site/data/#1.json"
claude mcp add verified-libs -- python3 "$PWD/mcp-server/server.py"
```

It needs Python 3.9 or newer and no packages. The third command is for Claude Code. Other clients take the same command
in their JSON configuration:

```json
{"mcpServers": {"verified-libs": {"command": "python3", "args": ["/path/to/verified-libs/mcp-server/server.py"]}}}
```

For new results, run `git pull` and the `curl` command again. A data file's layout follows its page and can change with it.

## An example

"Which C ring buffers with a permissive licence can I use between an interrupt and the main loop on a Cortex-M0+?" The
agent calls `compare_ring_buffers`. You can make the same call in a shell:

```sh
python3 mcp-server/server.py --call compare_ring_buffers \
    '{"board": "nucleo-g0b1re", "language": "C", "require": ["zero_stress_errors", "permissive_license"]}'
```

The answer names every configuration that fits, by name, with its numbers and its test results. One of its rows, as of
27 December 2026:

```json
{"name": "QuantumLeaps LFRB", "version": "4.1.0", "language": "C", "license": "MIT", "stress_group": "clean",
 "cycles": {"push": 69.0, "pop": 61.0, "block_per_byte": 12.24}, "code_bytes": {"flash": 524, "ram": 140},
 "isr_stress_this_board": {"runs": 13, "errors": 0}, "genmc": {"SPSC": {"verdict": "pass"}},
 "one_core_contract": {"verdict": "pass"}, "from_the_tests": "1 note: call get_ring_buffer for the text"}
```

"clean" is the group with 0 errors in the stress tests on every board tested.

## Tools

| Tool | What it gives |
|---|---|
| `about` | the tests, the boards, the limits, the conflict of interest, the licence of the data |
| `list_ring_buffers`, `compare_ring_buffers` | the configurations; one board's table with filters and optional weights |
| `get_ring_buffer` | one configuration on every board, with its notes and findings |
| `ring_buffer_capabilities` | what each library's documentation offers, and whether it was tested here |
| `list_findings` | the published defects: versions affected, where fixed |
| `list_crc_configurations`, `compare_crc` | one CRC on one board: cycles, flash, RAM, with the board's CRC unit |
| `list_pool_configurations`, `compare_pools` | init, alloc and free on one board, and use from interrupts |
| `list_timer_configurations`, `compare_timers` | starting and stopping under interrupts, bytes, cycles per call |
| `list_protobuf_configurations`, `compare_protobuf` | encode and decode of one message on one board, checks, host tests |
| `list_crypto_configurations`, `compare_crypto` | SHA-256, ChaCha20-Poly1305, AES-GCM, AES-CCM: known answers, cycles, bytes |

The list and compare tools answer in a short form. `"detail": "full"` gives every field, with the records, dates and
quotes. `"configuration": "<name>"` gives every field of one. `python3 mcp-server/server.py --tools` prints all arguments.

There is no ranking by the project. Without weights the order is by name; with the caller's weights it is that of the
website's comparison page. pxq RingBuffer_PackedState is written by the project owner, and every answer that shows it
[says so](https://verified-libs.org/method.html#conflict-of-interest).

## Limits

- A result holds for the library version, board, compiler and flags it names.
- 0 errors in a stress test is not a proof of correctness.
- For cryptographic code, whether the time depends on the data or the key is not measured. The results are not a security review.
- The answers are as new as the data you fetched; each carries the data file's SHA-256.
- It runs on your machine over stdio, reads only its own files, and uses no network. There is no hosted server.

It has been tried with one client, Claude Code. If yours has trouble with it, write to contact@verified-libs.org.

## Tests

```sh
python3 -m unittest discover -s mcp-server/tests
```

They run the server as a client would, and compare every kind's answers with the website's own script. That comparison
needs `gjs` and is skipped without it. This is version 0.36.0.
