# The Protocol Buffers kind on the boards (step B: images built and counted, no write)

The plan is `lab/plans/2026-11-29-protobuf-kind.md` (sections 5 to 7 and 11). What is here, and the choices step B made
where the plan leaves them open:

- **`pbmain.c`**, the image: one configuration (`BENCH_CODEC`) and our reference (`pb_ref`) as the baseline, in one
  context, as the timers kind's cost image. For each of the two, on the messages it supports:
  1. **cycles:** the timed value set of each message, 256 calls of each operation with the cache off and on:
     - encode, from the library's form already filled;
     - decode, then read every field once (`decode` + `read_all` in one timed call), from the input in RAM.

     Every call's result is checked (its error code, `read_all`'s checksum, and our reference's reading of the bytes
     the library wrote); a wrong one counts in `timed_err`, and the record must have 0.
  2. **the host tests' four sets on the board** (valid, accept, malformed, capacity: `host/cases.py`, 130 cases), one
     bit per case. The records tool judges these against step A's host results for the same library: the same
     verdicts, case for case.
  3. **the read check** (plan section 7): the case's input with 8 bytes of `X` right behind it. 0 refused, 1
     accepted without the marker, 2 the marker read (a read past the input). Control 1 must give 2.
  4. **the stack:** each operation once on a painted stack of our own (`../stackpaint.c`), less the null codec's depth
     for the same call.
- **The smoke** (the run number's low byte 0x53): M1 and M2, 16 calls, cache off and on, the four sets' cases of
  those two messages, the read check, the stack and the guards. The plan says "M1 only". M2 is added because both
  controls are caught on Config cases: the read check, and control 2's fifth Point. M1 alone would leave them
  untried.
- **The timed value sets** (`vectors.py` `timed()`): every field set, at typical sizes. M1 has all eight fields. M2
  has a 9-byte name, a 16-byte key, 8 levels of 1 to 3 bytes and 2 points. M3 sets both nested levels, M4 the string
  member, and M5 has 4 entries. M1b and M2b (proto2) set every field. The plan says "each supported message" without
  values, so the method page states these.
- **The guards** (plan section 2, "canary words before and after every buffer and message structure"):
  - they are made by the linker, not by the adapters, so no adapter or crate source changed after step A's host
    results;
  - `onepb.py` lists every RAM input section of the image's objects (`-fdata-sections`: one per static object). It
    writes the slot linker script with 16 bytes before and after each, and a table of their addresses in flash;
  - `pbmain.c` paints them at start and checks them after every call of the sets and the read check, and after each
    batch of the cycles and the stack;
  - control 2's fifth Point lands in the guard behind our reference's Config storage. The guards are not input
    sections, so they are in no size.
- **`vectors.py`** writes the board's inputs from the reference (Python protobuf 7.36.1, upb) and `host/cases.py`.
  `vectors_check.c` checks them on the host before any image: the C values hash to the reference's text, and our
  reference decodes, refuses and reads them as the reference does. `vectors.c` is never committed; its sha256 is in
  every manifest and record.
- **`onepb.py`** builds the images (the timers kind's `onetimer.py` with this kind's parts), `pbslots.py` their slots
  (version 2's rules; the controls at placement 0 only), `pbbuild.sh` runs both in the image. The kind's segments are
  **608 to 699**: the plan names 600 as "a multiple of 1, 2, 4 and 16", which it is not (`pbslots.py`).
- **Sizes**, as the timers kind's null-image method, classed by object:
  - ours (`adapter_*`; for a header-only C++ library its library and generated code are instantiated there, one
    number, as the plan says);
  - library (`lib_*`, a Rust dependency's objects);
  - generated (`gen_*`, nanopb's);
  - our Rust crate (our glue and the generated code together);
  - the Rust core;
  - the toolchain's libraries (what the configuration pulls in).
- **Rust on the boards:** each crate gets a panic handler that calls the harness's `abort()`, under
  `cfg(target_os = "none")`, so the host builds (feature `host`) do not change.
- **Soft float, also for Rust:** the cores with an FPU build the crates with `-C target-cpu=<core> -C
  target-feature=-fpregs` (onepb.py `rust_flags`), since rustc's target-cpu alone turns the FPU on for code generation.
  No board's start-up enables the FPU, and the C side is `-mfloat-abi=soft`. `vfp_check()` refuses any object with a
  floating-point instruction (`test_vfpcheck.py`; the plan, section 5, quotes rustc's documentation).
- **No stdio on the boards:** the board builds define `VL_BOARD`. Under it `adapter_rust.c`'s layout check calls
  `abort()` without its `fprintf` (newlib's stdio would pull in malloc, and the slot script has no heap). The host
  builds do not define it, so they compile as before.
- **C++ messages in static storage:** a C++ adapter whose message objects have destructors keeps them in static
  storage, built once with placement new by a constructor function. As plain statics their destructors would need
  `__dso_handle`, which the boards do not have (no start files); the ETL adapters of the other kinds do the same.
