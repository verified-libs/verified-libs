# tools-v1.21.51: the timers kind on the Raspberry Pi Pico 2

Proved once on 2026-12-29, without a board; not a test of the kind's harness.

What changed, on this board alone:

- the interrupt sweep (`kinds/timers/bench/main.c`): with the cache on 1, 10 and 100 pending alarms, an interrupt at every cycle,
  as on the other boards (up to tools-v1.21.50: 1 alone); with the cache off 1 pending alarm, an interrupt at every 11th cycle;
- the cost series (`kinds/timers/bench/onemain.c`): with the cache off 16 calls per case, with it on 256 as before. In every
  record until then the 256 calls of a case with the cache off took the same number of cycles (12 configurations, 4,272 cases).

The images of the timers kind (the concurrency bundles 400 and 401, the cost series; six boards), built from the same libraries on
tools-v1.21.50 and on this version: 907 images. On the other five boards the flash bytes of all 759 are identical; on this board all
148 differ (19 of the sweep, 129 of the cost series), as they must.

A record says what was done, per cache state: `swept` and `irq_wait_over` (the sweep), `calls_per_case` (the cost series). A record
made before stays as it is, at the version it names.
