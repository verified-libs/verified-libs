# Protocol Buffers encoders and decoders (the fifth kind)

The plan is `lab/plans/2026-11-29-protobuf-kind.md`. This directory holds the kind's own files; the libraries are fetched
at their pins outside the repository and are never copied into it.

- `schema/`: the message set, the same for every library:
  - `vl.proto`: M1–M4;
  - `vl_table.proto`: M5, the map, apart for a library without maps;
  - `vl2.proto`: the proto2 variant.
- `options/`: each library's sizes for the set (the same sizes for all).
- `gen/`: how each generator runs in the toolchain image (`verified-libs/toolchain:2026-11-29`), offline and under
  `python3 -I`.
- `libs.lock` and `fetch.sh`: the C, C++ and pbview sources by commit.
- `pywheels.lock` and `fetch-py.sh`: Python packages a generator needs beyond the image.
- `rust/`: the Rust crate (pbview), its dependencies pinned by `Cargo.lock` (and `libs.lock` for pbview itself) and
  vendored into the libraries directory (`cargo vendor`), built offline.
- `held/`: the configurations held from publication until their maintainers' notices are settled. The tools read it
  beside this directory when it is there, and the shown configurations build to the same bytes without it.

## Licences

The kind's files are under the repository's MIT licence. Each library's licence, and the rule for a file that would
stand under another licence, are in [`LICENSE-NOTES.md`](LICENSE-NOTES.md).
