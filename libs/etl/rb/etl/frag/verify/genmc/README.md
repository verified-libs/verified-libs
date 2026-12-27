001120	| ETL queue_spsc_atomic 20.49.0 | **pass** | 6132 | fail: race | fail: race |
001550	- ETL: `<type_traits>` is included before ETL, which derives its traits
001560	  from the STL but expects that header to be included already.
001870	| ETL `front(value)` + `pop()` | **pass** | 10820 | fail: race | fail: race | – |
001880	| ETL `empty()` + `front()` reference + `pop()` | **pass** | 10820 | fail: race | fail: race | – |
002000	## MPMC with a mutex: ETL `queue_mpmc_mutex` ([`mpmc_cxx.cpp`](mpmc_cxx.cpp))
002010	This queue's documented mode is threads. It locks with `etl::mutex`, which
002020	without an OS is a spin lock on the GCC/Clang `__sync` builtins
002030	(`-DETL_NO_STD_MUTEX` selects it here, as on bare metal). An interrupt that
002040	spins on a lock held by the code it preempted never returns on one core. So
002050	the queue is not for interrupt contexts, and it is not in the on-board
002060	interrupt stress test.
002070	
002080	The check: producer p pushes p·16+1 .. p·16+K, and the consumers pop all the
002090	values between them. After all threads are joined, main asserts that every
002100	value arrived exactly once, and that each consumer saw each producer's values
002110	in increasing order. Capacity is 2, so the queue runs full and empty, and the
002120	probes show both states were reached. Two producers plus two consumers did
002130	not finish in 20 minutes, so two cases cover the two sides of the lock:
002140	
002150	| Run (2026-11-08), ETL 20.49.0 | Result | Executions | Control: a mutex that does not lock | Probes full / empty |
002160	|---|---|---|---|---|
002170	| 2 producers + 1 consumer, K = 2 | **pass** | 5952 | fail (assertion) | reached / reached |
002180	| 1 producer + 2 consumers, K = 4 | **pass** | 39268 | fail (assertion) | reached / reached |
002190	
002200	`run.sh` exited 0 with all 92 checks as expected (about 5 minutes).
