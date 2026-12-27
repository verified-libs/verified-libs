002240	2026-11-12: DNedic/lockfree 3.0.1 spsc::RingBuf (pass, 7 118 executions),
002250	with release and acquire mutants that fail; its bulk Write/Read passes with
002260	mutants failing and all four probes reached.
002270	
002280	## MPMC lock-free: DNedic/lockfree 3.0.1 `mpmc::Queue` ([`mpmc_cxx.cpp`](mpmc_cxx.cpp))
002290	The same check as for ETL above, with the queue's own lock-free algorithm
002300	(CAS on the read and write counters, a sequence count per slot). Its
002310	capacity must be a power of 2 above 2, so CAP = 4, and K is chosen so the
002320	6 values still overrun it. Push also returns false while another producer
002330	is between its CAS and its slot store (not only when full); the bounded
002340	retries cover that. With 3 retries per operation the runs did not finish in
002350	40 minutes; with 2 they do:
002360	
002370	| Run (2026-11-12), lockfree 3.0.1, CAP 4, RETRY 2 | Result | Executions | release -> relaxed | acquire -> relaxed | Probes full / empty |
002380	|---|---|---|---|---|---|
002390	| 2 producers + 1 consumer, K = 3 | **pass** | 63 488 | fail (race) | fail (race) | reached / reached |
002400	| 1 producer + 2 consumers, K = 6 | **pass** | 83 968 | fail (race) | fail (race) | reached / reached |
002410	
002420	`run.sh` with this section: all 130 checks as expected (2026-11-12).
002430	
