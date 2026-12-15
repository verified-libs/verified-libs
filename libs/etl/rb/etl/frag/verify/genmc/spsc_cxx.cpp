000590	#elif defined(LIB_ETL)
000600	/* ETL derives its traits from the STL here but expects <type_traits> to be
000610	 * included already (the firmware build gets it through other headers). */
000620	#include <type_traits>
000630	#include <new>
000640	#include "etl/queue_spsc_atomic.h"
000650	/* Placement new: a static object with a destructor needs __dso_handle,
000660	 * which GenMC does not provide (as in the firmware adapter). */
000670	using Q = etl::queue_spsc_atomic<uint8_t, CAP>;
000680	alignas(Q) static unsigned char q_mem[sizeof(Q)];
000690	static Q *q;
000700	static void q_init() { q = new (q_mem) Q(); }
000710	static bool q_push(uint8_t v) { return q->push(v); }
000720	static bool q_pop(uint8_t *v) { return q->pop(*v); }
000730	
001230-tools-15	#elif defined(LIB_ETL_BIP)
001230-tools-16	/* ETL bip_buffer_spsc_atomic (tools-v1.10, as the benchmark adapter): one element through the library's regions,
001230-tools-17	 * write_reserve(1) + write_commit, read_reserve(1) + read_commit; placement new as for queue_spsc_atomic. */
001230-tools-18	#include <type_traits>
001230-tools-19	#include <new>
001230-tools-20	/* Test-only, as _GLIBCXX_ATOMIC for pxq: the header reaches <stdlib.h> through etl/hash.h after libstdc++ has
001230-tools-21	 * included glibc's; GenMC's own <stdlib.h> would then redeclare malloc/free/atexit/aligned_alloc as static. Its guard
001230-tools-22	 * is set so glibc's declarations stand (this harness allocates nothing: placement new into static storage). And this
001230-tools-23	 * file's N (the item count) is a macro that would rename ETL's template parameters N: it is set aside around the
001230-tools-24	 * include. The code under test is unchanged. */
001230-tools-25	#define __STDLIB_H__
001230-tools-26	#pragma push_macro("N")
001230-tools-27	#undef N
001230-tools-28	#include "etl/bip_buffer_spsc_atomic.h"
001230-tools-29	#pragma pop_macro("N")
001230-tools-30	using Q = etl::bip_buffer_spsc_atomic<uint8_t, CAP>;
001230-tools-31	alignas(Q) static unsigned char q_mem[sizeof(Q)];
001230-tools-32	static Q *q;
001230-tools-33	static void q_init() { q = new (q_mem) Q(); }
001230-tools-34	static bool q_push(uint8_t v) { etl::span<uint8_t> w = q->write_reserve(1); if (w.size() == 0) return false; w[0] = v; q->write_commit(w); return true; }
001230-tools-35	static bool q_pop(uint8_t *v) { etl::span<uint8_t> r = q->read_reserve(1); if (r.size() == 0) return false; *v = r[0]; q->read_commit(r); return true; }
