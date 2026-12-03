# Finding: roo_pb, a float or double field of -0.0 was not written (fixed upstream)

| | |
|---|---|
| Library | [roo_pb](https://github.com/dejwk/roo_pb), MIT |
| Affected | 1.0.0 (`364fe659`) |
| Fixed in | [1.0.1](https://github.com/dejwk/roo_pb/releases/tag/1.0.1) (`7b28c3a6`, 2026-12-01), by commit [`1a8bf42`](https://github.com/dejwk/roo_pb/commit/1a8bf42861fb331da8eda4daabcf665818a7817f) |
| What | a proto3 `float` or `double` field without explicit presence, set to -0.0, was left out of the encoded message, so it was read back as +0.0 |
| Found by | the host tests of the Protocol Buffers kind ([method](../../../site/content/method-protobuf.md)), judged against Python protobuf |

## Timeline

| Date | |
|---|---|
| 2026-11-29 | Found by the host tests at 1.0.0. |
| 2026-11-30 | Reported to the maintainer by email; 90-day notice period. |
| 2026-12-01 | The maintainer released 1.0.1 with the fix. |
| 2026-12-02 | Checked here at 1.0.1: every valid case now gives the reference's values. |
| 2026-12-03 | Measured at 1.0.1 on the six boards and shown in the [Protocol Buffers results](../../../site/content/results-protobuf.md). |

Thanks to the maintainer for the fix and the release within a day.

## What the format asks
Protobuf's proto3 language guide: "If a float or double value is set to +0
it will not be serialized, but -0 is considered distinct and will be
serialized." ([proto3 guide](https://protobuf.dev/programming-guides/proto3/),
read 2026-11-29.)

## What 1.0.0 did
The code that roo_pb's compiler generates writes a proto3 `float` or
`double` field without explicit presence only if its value is not equal to
0. -0.0 compares equal to 0, so it was not written, and a decoder read the
field's default, +0.0. Explicit-presence fields (`optional`, proto2) were
not affected.

1.0.1 changes only the compiler (`compiler/roo_pbc/generate.py`): the
generated condition is now `x != 0 || std::signbit(x)`, and the generated
header includes `<cmath>`. The library's runtime sources are unchanged.

## Our host results, before and after
The kind's host tests (`kinds/protobuf/host/cases.py`, 34 valid cases of
the test messages), with roo_pb's own compiler run on the same schema, in
the toolchain image, built with `-O2` and with AddressSanitizer +
UndefinedBehaviorSanitizer:

| | valid cases as the reference | the same bytes as the reference | other sets (accept 20, malformed 70, capacity 6) |
|---|---|---|---|
| 1.0.0 (`364fe659`) | 30 of 34: the four cases with a -0.0 `float`, `double` or both were read back as +0.0 | 27 of 34 | as the reference |
| 1.0.1 (`7b28c3a6`) | 34 of 34 | 31 of 34 | as the reference (unchanged) |

The sanitizers reported nothing in either version. Of the generated files,
only `vl.pb.h` changed (two conditions and the include).

## On the boards, before and after
Each board record lists the valid cases that the library did not encode
as the reference does (`valid_enc`, judged by step A's verdicts). In roo_pb 1.0.0's records (five boards, the
SAM D20 had not joined yet) they are cases 3, 5, 6 and 7, the four with a
-0.0 `float`, `double` or both; in 1.0.1's (six boards) there are none.

- 1.0.0's records, kept as the evidence of the finding:
  [`records-1.0.0/`](records-1.0.0/README.md).
- 1.0.1's first smoke runs on the six boards (2026-12-03, 13 runs; their
  bundles' manifests are kept and follow later):
  [`smoke-1.0.1/`](smoke-1.0.1/README.md).
- 1.0.1's records: `records/protobuf/<board>/pb_roo_pb.json` and
  `records/protobuf/host/pb_roo_pb.json`.
