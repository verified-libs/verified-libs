000390	| Contiki-NG `ctimer` | BSD-3-Clause | release/v5.2, `4ccd1a3` (the pools kind's pin) | in the main loop (`ctimer_process`, run by `process_run`) | 32 bits (`clock_time_t`, our configuration) |
001880	## Contiki-NG added (2026-11-28)
001890	
001900	**How it is built** (its adapter and shims come with Contiki-NG's branch). Contiki-NG's
001910	callback timers (`os/sys/ctimer.c`) are built alone, with what they run on:
001920	its event timers (`etimer.c`), its timers (`timer.c`), its process loop
001930	(`process.c`) and its list (`lib/list.c`). All are compiled unchanged inside
001940	the adapter. The platform part is ours:
001950	- `clock_time()` is the test's time, 32 bits (in its configuration header, which comes with Contiki-NG's branch);
001960	- a periodic clock interrupt calls `etimer_request_poll()` at every tick
001970	  ("Typically, this function would be called from the timer interrupt
001980	  handler when the clock has ticked", `etimer.h`);
001990	- the main loop runs the processes until none has an event (`process_run`);
002000	- `rtimer-arch.h` and the log are ours, only for the headers.
002010	
002020	**What it documents.** A ctimer's callback runs in a process. "It is not safe
002030	to manipulate callback timers within an interrupt context" (`ctimer.h`), so S1
002040	does not apply and S2 is *outside its documentation*. Nothing is said about
002050	the order of timers that expire together. `etimer_process` posts them in the
002060	order of its list, the last one set first (`etimer.c`, `add_timer`). So C3 is
002070	observed for it, not judged, as for every library that states no order.
002080	
002090	**A correction of ours.** The first adapter asked etimer to look at its timers
002100	only in the main loop, and only when `etimer_next_expiration_time()` had
002110	passed. That is not what a platform does: its clock interrupt asks at the
002120	tick itself, before the main loop runs again. That adapter had 39,223 alarms
002130	late (C2a), all of them ours. The adapter now asks at every tick, as `etimer.h`
002140	describes.
002150	
002160	**The results.** It passes the scenario test, 384 sequences, plain and with
002170	ASan and UBSan (C1, C2 and C4 judged). Observed, not judged:
002180	- C2a: every alarm fired by the end of the first service at or after its due
002190	  time;
002200	- C3: out of order, 609,022 fires after an alarm due later in the same
002210	  service (the last one set first, as above);
002220	- S2: in 6,118 of 150,708 trials an alarm never fired.
002230	
002890	| Contiki-NG | every alarm by the end of the first service at or after its due time | out of order: 609,022 fires | |
