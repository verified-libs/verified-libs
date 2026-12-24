# One-core contract check

Is a ring buffer correct as an interrupt ↔ main queue on **one core**, for
**every instruction** at which the interrupt can come, from **every start
state** of a small buffer?

This is the check for the libraries that [GenMC](../genmc/README.md) cannot
judge: pxq RingBuffer_PackedState, lwrb without atomics, RIOT tsrb, Contiki,
the interrupt-lock designs and others rely on one core (volatile indices,
compiler barriers, interrupt masking) instead of C/C++ atomics. Under the
C/C++ memory model, which GenMC checks with free-running threads, such code
always has data races, whether or not it is correct for its contract. Here
the contract itself is executed.

## How
- **The interrupt at every instruction.** Main's call runs with the x86
  trap flag set, so the CPU stops after every instruction (SIGTRAP). At the
  chosen instruction the signal handler makes the interrupt's call, which
  runs to completion there: an interrupt on one core, at instruction
  granularity, in the library's own code (compiled for the host).
- **Interrupt masking.** PRIMASK becomes a flag ([`host_irq.h`](host_irq.h)):
  an interrupt point inside a masked section is held pending and taken
  right after the unmask, as on a Cortex-M. [`hostify.py`](hostify.py)
  makes a copy of the benchmark tree in which the Cortex-M instructions in
  inline assembly (`mrs/msr primask`, `cpsid/cpsie i`, `mrs ipsr`,
  barriers) become calls of that flag; nothing else changes, and the
  originals are never written. The libraries are then built from that copy
  with the benchmark's own rules (`libs.mk`) and adapters
  ([`Makefile.host`](Makefile.host)); pxq's locking topologies use a host
  lock in [`pxq_host.cpp`](pxq_host.cpp).
- **Every start state:** a buffer of `RB_SLOTS` = 8 slots, every start
  position (0-7) and every fill level (empty to full); with two interrupts
  in one call (every pair of points, quadratic in the call's length) the
  start positions 0 and 7 (the wrap) with the buffer empty, holding one
  byte, one short of full and full. Before each trial
  every slot is overwritten with 0xEE, so a slot read before it was written
  shows.
- **Calls:** main push / interrupt pop and main pop / interrupt push, two
  interrupts in one call (every pair of instruction points), blocks
  (push_n(3) / pop_n(2)), and where a library has a zero-copy API its
  acquire / write / commit and acquire / read / release, on either side; for MPSC, SPMC and MPMC also two producers or two
  consumers.
- **Verdict:** the result (return values, bytes popped, what is left,
  drained) must be one that the calls give one after the other: main's call
  before, between or after the interrupt's calls (linearisable), where a
  block may become visible byte by byte (any split of main's block with the
  interrupt's call between the parts). The result must also be an ideal
  FIFO's (the buffer's capacity, the same orders and splits), block and
  zero-copy calls included, so a sequential bug fails too: bytes lost,
  wrong, duplicated or reordered (not for bbqueue, whose push may be
  refused while there is room: a grant must be contiguous). A block call
  moves as many bytes as fit or are there, unless the target's row says
  otherwise with where the library's documentation says it ("all or none";
  "up to": any count from 1, the bytes still the FIFO's; "count not
  documented" makes it "up to" too, and the count is then observed, not a
  verdict); the run prints each such row. A zero-copy grant is one
  contiguous area, so it is "up to" for every library. Until 2026-12-06 the
  ideal FIFO judged single-byte calls only.
- **Controls:** the negative control (`broken.c`) and the four mutants
  (`mutants.c`) of the stress test must fail, and so must
  [`mutant_block.c`](mutant_block.c) (a block read that returns the count
  but copies nothing: only the ideal FIFO's bytes catch it); otherwise the
  run fails.

What it does not check: what a compiler for the target makes of the code
(that is the hardware interrupt sweep of
[`../../firmware/nrf5340-rb-stress`](../../firmware/nrf5340-rb-stress/README.md),
on the real machine code of six cores), and more than one core.

## Run
On the lab's machine (x86-64 Linux; the build and the run in the toolchain image,
`podman --network none`; no board):
```sh
bash run.sh                       # every library; exit 0 if every verdict is as expected
CONTRACT_DOUBLE=0 bash run.sh     # one interrupt per call only (about 2 minutes)
bash run.sh "pxq SPSC" "lwrb"     # some
```
For the comparison page: `python3 summary.py build/full-double.txt --json
../../site/data/contract.json` (then `site/gen_libdata.py`); it accepts only a
run that ended with `exit 0`.

The Rust libraries are built for the host with the toolchain image's cargo
(offline), their critical section on the same flag
(`../../firmware/rust-adapters/src/cs.rs`, `--cfg vl_host`; the firmware
builds do not set it).

## Results (2026-11-15, libraries as pinned in libs.lock, pxq 1.5.0)
The full run was made again on 2026-11-30 at the pinned versions (pxq 1.7.0,
lwrb v3.4.0; `site/data/contract.json`): every verdict is the same and pxq's
counts are unchanged (pxq is built for the host, so from 1.6.0 that is its
atomics build, `RB_ATOMIC_INDEX` 1; at 1.5.0 it was the `volatile` code
that Cortex-M0/M0+/M23 builds keep); lwrb's trial count changed with its v3.4.0 (405 151 to
147 161, pass both times), because a single byte now goes through its shorter
`lwrb_write_byte`/`lwrb_read_byte` and the check interrupts at every
instruction of a call. The text below is of the first runs.

pxq's volatile build (2026-12-01): a host build of pxq is its atomics build
(from 1.6.0, `RB_ATOMIC_INDEX` 1 on every core but Thumb-1). Its volatile
build, the code of Cortex-M0/M0+/M23, was checked at 1.7.0 with
`CONTRACT_DEFS=-DRB_ATOMIC_INDEX=0` (the same steps as `run.sh`, in the
toolchain image 2026-11-13, no network), two interrupts per call, beside a
run of the default build. Both builds: pxq SPSC 106 838 trials, MPSC
187 821, SPMC 197 777, MPMC 298 672, MPSC reserve/commit 517 739, all
**pass**; the pxq code of the two builds differs (other machine code), the
trial counts do not.

One interrupt per call, every library: the 29 configurations that document
interrupt safety pass, among them pxq in SPSC, MPSC, SPMC, MPMC and MPSC
with its new producer reservations (reserve/commit, 1.5.0). The control and
all four mutants fail, each with the right diagnosis (full_nowrap: not what
an ideal FIFO gives, a sequential bug; the others: no order of the calls
gives the result). The three configurations whose own documentation does
not claim interrupt safety fail, as on the boards: wizard97 as shipped and
Arduino RingBufferN as shipped (shared counter updated by both sides; the
hardware stress test finds errors in both too) and RT-Thread rt_ringbuffer
without a lock: with a full buffer at the wrap, an interrupt that pops 2
bytes in the middle of main's put of 3 lets main see the read index after
and the mirror bit before the pop (or the reverse), so main puts 3 bytes
into 2 free slots: one byte is overwritten and the buffer then holds 9
entries in 8 slots. That window is a few instructions long at one start
state; the boards have not hit it in the stress test so far. The variant
with RT-Thread's interrupt lock (as its serial driver uses it) passes.
`CONTRACT_VERBOSE=1` prints the first failing trial of each configuration
with the result it got and the results that were allowed.

Full run with two interrupts per call and the zero-copy calls (2026-11-16,
about 8.0 million trials, `build/full-double.txt`): every verdict as
expected (exit 0). All 37 configurations that document interrupt safety
pass, the four Rust
ones included (heapless spsc and mpmc, bbqueue, embassy-sync Pipe), and pxq
in SPSC, MPSC, SPMC, MPMC and MPSC with reserve/commit (508 309 trials); the
control, the four mutants and the three configurations that are not
interrupt-safe by their own documentation fail.
