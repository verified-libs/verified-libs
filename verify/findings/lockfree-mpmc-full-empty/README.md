# Finding: DNedic lockfree, mpmc::Queue says full or empty when it is not, and can hang in an interrupt (fixed in 3.0.2)

| | |
|---|---|
| Library | [lockfree](https://github.com/DNedic/lockfree) by Djordje Nedic, MIT |
| Affected | `mpmc::Queue` from 2.0.0 (2023-05-27), its first version, to 3.0.1 (`ae6c4df`, 2026-05-03). `mpmc::PriorityQueue` is built from it. The `spsc` classes are not affected. |
| Fixed in | 3.0.2 (`df364d1`, 2026-12-30): [`8274fe3`](https://github.com/DNedic/lockfree/commit/8274fe383240080eb7dd0618cea1622b4f92e905) |
| Found by | reading the code, then small programs with threads and with a timer signal as the interrupt |

## Timeline

- 2026-12-26: found at 3.0.1.
- 2026-12-27: sent to the author by email.
- 2026-12-30: the author released 3.0.2. Our programs ran again on 3.0.1 and 3.0.2 (below).

## What happened up to 3.0.1

1. **A call failed for no reason.** `Push` and `Pop` read the queue's counter first and the slot after it. When another thread or an interrupt used that slot in between, the
   call took the slot for full (`Push`) or empty (`Pop`) and returned `false`, although there was room or there were elements. A caller that tries again loses nothing. A caller
   that drops an element on `false` lost it.
2. **A call in an interrupt never returned.** When an interrupt came in the middle of a `Push` and filled the queue, or in the middle of a `Pop` and emptied it, its last call
   waited for a slot that only the interrupted call could finish.

## In 3.0.2

The queue has a new algorithm: one ring of free slots and one of slots ready to read. A call that finds its counter out of date reads it again, and no call waits for another one
to finish. The version's change log says that this takes more atomic operations per element. On our four boards with this queue (nRF5340, STM32G474, STM32H723, RP2350) one
`Push` or `Pop` of a byte takes 2.2 to 3.7 times the cycles of 3.0.1. For a queue of 128 bytes, flash goes from 244–256 to 416–476 bytes and RAM from 1,036 to 1,172 bytes.

The programs, on both versions:

| | 3.0.1 | 3.0.2 |
|---|---|---|
| 1: two threads push, at most 800 of 1,024 places taken | 1,205 of 1,600,000 refused | 0 |
| 1: two threads pop, at least 200 elements inside | 1,685 of 1,200,000 refused | 0 |
| 2: a timer signal fills or empties a queue of 4 | hangs after 1 to 6 signals | no hang after 100,050 signals |

A model check (GenMC) with two producers, and one with two consumers, finds the first fault in 3.0.1 and none in 3.0.2.

Our board tests do not show that the two faults are gone: they passed on 3.0.1 too, because they try a refused call again and their interrupts make one call each.
3.0.2 passes them too: 96 runs on the same four boards, with no element lost, doubled or wrong.
