000370	| heapless pool, `BoxPool` (Rust) | heapless | `e1b4a3f` (the ring buffers' pin, version 0.9.4) | MIT OR Apache-2.0 | lock-free: LL/SC on the boards, a tagged CAS on the host; not on Cortex-M0+ |
001040	| heapless pool | "only available on ... ARM architectures which instruction set include the LDREX, CLREX and STREX instructions" (`src/pool.rs`); lock-free |
001300	- *heapless.* Since 0.9.4 its `Box::into_raw`/`from_raw` carry a block across
001310	  the C interface (until 0.9.1 a heapless `Box` could not be made from a raw
001320	  pointer, and the adapter kept the live boxes in a table: the records made at
001330	  0.9.1 are of that adapter). `init` gives the pool a new singleton and every
001340	  block to it again.
001720	heapless pool, BoxPool (Rust)                pass   (expected pass)  interrupt-off sections: 0
001930	- *heapless.*
001940	  - Ran on the host: its CAS path (`treiber/cas.rs`, with portable-atomic's
001950	    `AtomicU128`).
001960	  - Not run: its board path, the LL/SC stack (`treiber/llsc.rs`). No host
001970	    check runs it, and no Miri run does (above).
001980	  - So the per-call checks of the bench image are the only test of the
001990	    heapless code the boards run.
002630	| heapless | – / 386 / 398 / 386 | – / 404 / 412 / 404 | 136 (128 of them the adapter's table) |
