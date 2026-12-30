002240	2026-12-30: DNedic/lockfree 3.0.2 spsc::RingBuf (pass, 7 118 executions),
002250	with release and acquire mutants that fail; its bulk Write/Read passes with
002260	mutants failing and all four probes reached.
002270	
002280	## MPMC lock-free: DNedic/lockfree 3.0.2 `mpmc::Queue` ([`mpmc_cxx.cpp`](mpmc_cxx.cpp))
002290	The queue has a new algorithm in 3.0.2 (one ring of free slots, one of slots
002295	ready to read), so the bounds, the broken copies and two of the checks are new.
002300	The capacity is 4. K is the values per producer, RETRY the tries per call. A
002305	call takes more steps than in 3.0.1: 2 producers + 1 consumer with K = 3 did
002310	not finish in 20 minutes, so K = 2, and the threads start at a queue that has
002315	run 3 values (START) or is full (FILL).
002320	
002325	| Run (2026-12-30), lockfree 3.0.2, CAP 4 | Result | Executions |
002330	|---|---|---|
002335	| 2 producers + 1 consumer, K = 2, RETRY 1, START 3 | **pass** | 213 136 |
002340	| 2 producers at a full queue + 1 consumer, K = 1, RETRY 2, FILL 4 | **pass** | 182 740 |
002345	| 1 producer + 2 consumers, K = 4, RETRY 1, START 3 | **pass** | 645 996 |
002350	| 2 producers + 2 consumers, K = 1, RETRY 2, START 3 | **pass** | 12 864 |
002355	| no push refused with a slot free (2 + 1, K = 2) | **pass** | 213 136 |
002360	| no pop refused with a value inside (1 + 2, K = 4) | **pass** | 270 |
002365	
002370	The broken copies (the release half of every compare-and-swap taken away; the
002375	acquire half and the acquire loads taken away) fail with a race in 2 + 1, 1 + 2
002380	and 2 + 2. A full and an empty queue are both reached. On 3.0.1 the last two
002385	checks of the table fail.
002390	
