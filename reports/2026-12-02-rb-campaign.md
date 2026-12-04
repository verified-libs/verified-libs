# Ring buffers: the full ISR and two-interrupt campaign at 3fd09d8 (night 2026-12-01/02)

The campaign of the plan `lab/plans/2026-12-01-rb-campaign-plan.md`: on all six boards one full pass of the ISR
stress test's 17-entry rotation (the Pico 2: 34, its two-core entries included; the SAM D20 in three parts), then the
two-interrupt test (MPSC / SPMC) for five hours, every board from its own copy of the tree at `3fd09d8`, driven by
`lab/tools/rb-night.sh`. The smoke of every step ran the morning before (2026-12-01, 05:05 to 07:01 UTC).

## Result

- **ISR stress test:** on every board every run finished, and in every run every library was error-free in the modes
  it claims (17 runs per board, 34 on the Pico 2; the SAM D20's three parts 17 runs each). The negative control was
  caught in every run. The libraries with errors are the ones that were already known to fail: wizard97 and Arduino
  RingBufferN as shipped, RT-Thread rt_ringbuffer without a lock (block modes), and on the Pico 2's two-core modes the
  libraries that do not claim two cores.
- **Two-interrupt test:** no errors in any library in its documented mode across all valid runs, on every board; the
  control (an SPSC library used with two producers / consumers) was caught in every valid run.

| Board | ISR pass (UTC) | Two-interrupt campaign | Runs | Valid | Not error-free |
|---|---|---|---|---|---|
| NUCLEO-H723ZG | 18:01 to 19:07 | 19:27 to 00:27 | 196 | 196 | 0 |
| NUCLEO-G474RE | 18:01 to 20:55 | 21:16 to 02:19 | 83 | 83 | 0 |
| Pico 2 | 18:01 to 22:08 | 22:37 to 03:40 | 92 | 92 | 0 |
| NUCLEO-G0B1RE | 18:01 to 01:32 | 01:52 to 06:55 | 43 | 43 | 0 |
| nRF5340 DK | 18:01 to 03:51 | 04:23 to 09:46 | 25 | 23 | 0 |
| SAM D20 Xplained Pro | 18:01 to 05:21 (three parts) | 05:30 to 10:33 | 27 | 27 | 0 |

The nRF5340's two runs that are not valid are runs whose control was not caught (summarize.py's rule): they count
for no library.

## The Pico 2's stop at 22:09 UTC

At the switch from the ISR test's bundle to the two-interrupt test's combined SRAM bundle, one write (probe-rs
download) took 42 s. The driver stops a board on any write over 40 s (the Pico 2's hub port cuts power after about
65 s, so a long write is stopped before that), and it did: STOPPED at 22:09:44, the two-interrupt smoke not run.

The cause: the runner's partial path (`uart_host.py`): at a switch to a bundle whose images partly match those in
flash, it writes the changed images with `--restore-unwritten`, which reads back and rewrites the rest of each
erased sector. With 40 ISR slots the same and 8 two-interrupt slots new, that took longer than a whole write.

The ISR campaign's records (ended 22:08, before the stop) stand.

**Ruling (A)** (the reviewer, 2026-12-01, 22:10): the two-interrupt smoke and campaign again that night, with these
conditions:

1. On the Pico 2 every bundle switch from then on takes the whole-bundle path. The driver removes the probe's
   state file before a switch, with no runner change (`rb-night.sh` phase `mp-resume`, eef19b3). The 40 s watch stays.
2. The first whole write is verified before run 0, since the cut download left the flash state unknown.
3. The stop and its cause go into these notes.
4. The Pico 2's write cap was raised to 15, later to 16 for the first run of the two-core configuration below,
   to 20 for its second run and to 24 for its third.
5. STOPPED is cleared with the reason logged.

**The verified write** (22:12 UTC, by hand): the whole bundle downloaded in 31.8 s, and the verify read-back was
correct in 55 s in all. For comparison, a download that only pre-verifies takes 11.3 s. The two-interrupt smoke then
ran (22:14 to 22:37, 16 runs, ok), and so did the campaign (92 runs).

**The watch during `mp-resume`:** the driver at eef19b3 watched the two-interrupt steps in phase `night` only, so the
`mp-resume` run of 22:14 started without its watcher. A stand-in watcher with the same rules (a write over 40 s, a
library not error-free, a run that failed on the board) watched it from 22:15:12, 50 s after the start, before any
bundle switch, until the driver ended at 03:40. It never had to stop anything. 8b31891 fixes the driver: the watch
runs in every phase but the smoke.

## The Pico 2's two-core configuration (library 41)

After the Pico 2's campaign, one more configuration ran on it from the branch that adds it: pxq RingBuffer-Cortex
1.7.0 in its documented two-core form (`Topology::CrossCore<Topology::SPSC<>>`, one context on each core), in its
own image so that no other library's image changes. Every write took the whole-bundle path.

It first ran at a53e6ae (03:40 to 04:29 UTC). Every library was error-free there too, but that build's other
images differed from this tree's in their debug line numbers, so its records did not rebuild to it. It ran again at
e093749 (2026-12-02, 23:21 to 00:07 UTC; every library error-free, the control caught in every campaign run), with the
two-core additions in the stress test's shared scripts and harness. Those went into copies of their own
(`*_xcore.*` in `firmware/nrf5340-rb-stress`: `run_xcore.sh`, `main_xcore.c`, `Makefile_xcore` and others; the
shared files are as on main again), so the tree that made e093749's records is no longer the one they would be
checked against; they are kept in `2026-12-02-rb-campaign-two-core-e093749/` beside this report. The configuration
ran a third time at 3bf74e7, the tree with those copies. Libraries 0 to 39 are byte for byte the images of 3fd09d8
in both bundles; library 41 is built from `main_xcore.c`, so its image is its own, not e093749's. The numbers below
are this run's:

- **Smoke** (2026-12-03, 23:40 to 23:59 UTC): 34 runs, every entry of the rotation once and shrunk. Every library
  was error-free in each run. The control was not caught in 8 runs, the same 8 runs as in e093749's smoke and the ISR
  smoke.
- **Campaign** (2026-12-04, 00:01 to 00:29 UTC): 34 runs. Every library was error-free in each run, and the control
  was caught in every one.
- **Writes:** 4 whole writes (smoke: SRAM, then flash; campaign: flash, then SRAM), each under 40 s, with no retry.

| Configuration | Two-core modes | One-core (ISR) modes |
|---|---|---|
| pxq, two-core form (library 41) | 43,532,524 values, 0 errors | 31,954,888 values, 0 errors |
| pxq, plain SPSC (library 0) | 0 errors | 0 errors |
| Control | 945,602 errors | 111,010 errors |

Its records: `records/stress/2026-12-03-two-core/` (10 raw records, the first passing run of each mode; the image
holds libraries 0, 35 (the control) and 41) and `records/campaign/2026-12-03-two-core/pico2.json` (its summary), made
by `site/collect_records.py --sub 2026-12-03-two-core --libs-run` from the campaign directory
`overnight-20261204T000116Z-pico2`.

## Flash writes

Bundle changes per board, counted from the records' bundle checksums since 2026-12-01 05:00 UTC
(the smoke included):

| Board | Stress bundle changes | Cap |
|---|---|---|
| NUCLEO-H723ZG | 6 | 6 |
| NUCLEO-G474RE | 6 | 6 |
| NUCLEO-G0B1RE | 6 | 6 |
| nRF5340 DK | 6 | 6 |
| SAM D20 Xplained Pro | 6 | 6 |
| Pico 2 | 13 | 16, with 2 benchmark writes and the cut one |

On the Pico 2 that is 13 stress writes, 2 benchmark writes and the cut write: 16 of its 16. The two-core
configuration's second and third runs added 4 whole writes each: 24 of its 24. No board went over its cap.

## Records

- `records/stress/2026-12-02/`: 76 raw records. Per board, they are the first passing run of each ISR mode (the SAM
  D20: of each part) and of each two-interrupt mode and aim. They are kept as the boards wrote them. These are
  multi-library records, so they name every library of the image.
- `records/campaign/2026-12-02/`: one summary per board of its ISR campaign (`reference.py make`; the SAM D20's three
  parts joined). These are made with `site/data/hold.txt`, so a configuration held from the shown data is left out.
- The published records directly in `records/stress` and `records/campaign` (the archived series "version 1") are
  unchanged.
- Made by `site/collect_records.py --sub 2026-12-02` from the campaign directories named in `rb-night.sh`'s per-board
  logs.
