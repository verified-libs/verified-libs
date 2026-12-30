# Finding: deaod spsc_queue, read() copied into the queue instead of out of it (fixed upstream)

| | |
|---|---|
| Library | [deaod spsc_queue](https://github.com/Deaod/spsc_queue), BSD-2-Clause |
| Affected | commit `073139bb` (the library has no releases; its CMakeLists.txt says version 1.0) |
| Fixed in | commit [`16aaae9`](https://github.com/Deaod/spsc_queue/commit/16aaae9f832a869a31f1e435f454cecc0d2b0065) (2026-12-12), "Rework queue around options, add tests, CI and new benchmarks" |
| What | for a trivially copyable type, `read()` copied the caller's buffer into the queue's storage and dropped the queued elements; for a type that is not trivially copyable, `read()` did not compile |
| Found by | reading the library's code while writing the [wrap check](../../../site/content/method.md#wrap-check)'s grid for `read()`; a host test confirmed it the same day |

## Timeline

| Date | |
|---|---|
| 2026-12-06 | Found at `073139bb` by reading the code; a host test confirmed it the same day (the reproduction below). |
| 2026-12-06 | Reported to the maintainer by email; 90-day notice period. |
| 2026-12-12 | The maintainer fixed it in commit `16aaae9`. |
| 2026-12-12 | Checked here at `16aaae9`: the reproduction below passes, and the ring-buffer kind's one-core contract check passes. Measured at `16aaae9` and shown in the [ring-buffer comparison](../../../site/content/compare.html). |

Thanks to the maintainer for the fix.

## The two parts
1. For a trivially copyable type, `read()` copied in the wrong direction: from the caller's buffer into the queue's
   storage. It still returned the count and advanced the head, so the caller's buffer was left unchanged and the
   queued elements were lost. `read(count, ptr)` and `read(beg, end)` both did so; `pop()` and `write()` were
   correct.
2. For a type that is not trivially copyable (for example `std::string`), `read()` did not compile.

The second part could not lose data; the first lost the elements of every `read()` of a trivially copyable type.

## An example

```c++
deaod::spsc_queue<uint8_t, 16> q;
uint8_t in[3]  = {1, 2, 3};
uint8_t out[3] = {9, 9, 9};
q.write(3, in);            // returns 3
auto n = q.read(3, out);   // returns 3
// out is still {9, 9, 9}; expected {1, 2, 3}
// q is now empty: the three elements are gone
```

## Where
At `073139bb`, in `include/deaod/spsc_queue.hpp`:
- `read_trivial()`: the three `std::copy_n` calls at lines 1189, 1196 and 1202 gave `elems` as the source and the
  queue's buffer as the destination.
- `read_copy()`: line 1244 assigned `*elems = std::move(elem)` where `elem` is a `T*`; line 1277 is the same.

At `16aaae9`:
- `read_trivial()` copies from the queue's buffer to `elems`.
- `read_copy()` moves each element out and destroys it, with a scope guard that stores the head. It compiles.

## How to reproduce
The files are in `repro/`: [`t.cpp`](repro/t.cpp), [`nt.cpp`](repro/nt.cpp), [`run.sh`](repro/run.sh) and its
output, [`output.txt`](repro/output.txt). `run.sh` builds both
programs at both commits in the toolchain image, without network:
- `t.cpp` checks `read(count, ptr)`, `read(beg, end)`, the queue's content after a read, and `pop()` one by one, for
  `uint8_t` and an 8-byte trivially copyable struct. At `073139bb`: 4 failed comparisons, `pop()` correct. At
  `16aaae9`: 0 failed comparisons.
- `nt.cpp` calls `read()` with `std::string`. `073139bb` does not compile it; `16aaae9` does.

The ring-buffer kind's one-core contract check shows the first part as well: its block comparison, added after the
finding, fails at `073139bb` and passes at `16aaae9`.
