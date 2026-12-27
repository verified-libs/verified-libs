# Finding: diffstorm/cb, the block read lacked acquire ordering (fixed upstream)

| | |
|---|---|
| Library | [diffstorm/cb](https://github.com/diffstorm/cb), MIT |
| Affected | `a024be9` (version 1.4, 2026-12-07): the block read's copy path, count >= CB_MEMCPY_THRESHOLD (default 8) |
| Fixed in | [`3743fab`](https://github.com/diffstorm/cb/commit/3743fab42bd2926d9c4fccb1968f3dba4d9fb71b) (2026-12-13), in version 1.5 (`3a3df1c`) |
| Defect | the consumer's block copy lacks acquire ordering after reading the producer's index (multi-core targets) |
| Found by | GenMC (RC11 model checking) while preparing the library's update |

## Timeline

- 2026-12-13: found at `a024be9`. GenMC shows a non-atomic race between the producer's copy into the buffer and the
  consumer's copy out of it (cb.c:570 and cb.c:661), after only a relaxed read of the producer's index (cb.c:646). A
  control with one barrier added passes.
- 2026-12-13: reported to the maintainer by email.
- 2026-12-13: fixed the same day (`3743fab`: the barrier after the index loads of the copy path).
- Checked at `3a3df1c` (1.5): GenMC passes (threshold 1, block 2, buffer 4; and the default threshold 8, block 8,
  buffer 16).

## What a user saw

In the documented multi-core mode (performance mode 0, the default), `cb_remove_bulk` of 8 or more items could copy
out bytes the producer had not yet made visible to that core. 1.4 never ran on our boards (the shown version stayed
1.3, and our adapter did not call the block API then); the model checker shows the missing order. The element calls
(`cb_insert`/`cb_remove`) and block calls below the threshold were not affected.

## What we test since

Our adapter calls the library's block API (`cb_insert_bulk`/`cb_remove_bulk`) from 1.5 on, so the speed rows' block
columns and the stress test's block modes (1..16 items per call, on one core and on the Pico 2's two cores) use it.
GenMC's block case runs at the pin ([`cb_block.c`](../../genmc/cb_block.c)).
