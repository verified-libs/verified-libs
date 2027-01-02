# roo_pb 1.0.0's records

The records of roo_pb 1.0.0 (pin `364fe659e5c491c46a9e1a9416a5967472cf3073`), kept unchanged as the evidence of the
finding on the page above: the host record of step A (`host/`) and the board records of six boards (`<board>/`).
roo_pb 1.0.1 fixes the finding; its own records are under `records/protobuf/`.

| Record | Built at (our commit) | Toolchain image |
|---|---|---|
| `host/pb_roo_pb.json` | `43ea4f0` | `verified-libs/toolchain:2026-11-29` |
| `nrf5340/`, `rp2350/`, `stm32g0b1/`, `stm32g474/` | `29c5f29` (images rebuilt to the same bytes at `ed281b5`) | `verified-libs/toolchain:2026-11-29` |
| `stm32h723/` | `c3e1708` (images rebuilt to the same bytes at `ed281b5`) | `verified-libs/toolchain:2026-11-29` |
| `samd20/` | `190111d` (its bundle 609 run again there, the reviewer's ruling (b) of 2026-12-01) | `verified-libs/toolchain:2026-11-29` |

These records are not rebuilt by the record ledger (`lab/tools/image-ledger.py`, `records/rebuilt.json`): the
sources of this tree pin roo_pb 1.0.1, so their images are not this tree's. Their five entries left `records/protobuf/held/rebuilt.json`
when they moved here (2026-12-03); they were `match` there until then.

To rebuild a board record's images, check out the commit its `bench_commit` names and run
`kinds/protobuf/bench/protoverify.sh` there on the record: it fetches the libraries at that commit's pins (roo_pb
1.0.0 among them), builds the board's images in the toolchain image the record names, and compares them with the
record's checksums. The host record is remade with step A's tools at its commit (`kinds/protobuf/host/`).
