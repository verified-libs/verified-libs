000850	#elif defined(LIB_ETL_FRONT) || defined(LIB_ETL_FRONT_REF)
000860	#include <type_traits>
000870	#include <new>
000880	#include "etl/queue_spsc_atomic.h"
000890	using Q = etl::queue_spsc_atomic<uint8_t, CAP>;
000900	alignas(Q) static unsigned char q_mem[sizeof(Q)];
000910	static Q *q;
000920	static void q_init() { q = new (q_mem) Q(); }
000930	static size_t q_write(const uint8_t *src, size_t) { return q->push(src[0]) ? 1 : 0; }
000940	static size_t q_read(uint8_t *dst, size_t)
000950	{
000960	#if defined(LIB_ETL_FRONT)
000970	    if (!q->front(dst[0])) return 0;
000980	#else
000990	    if (q->empty()) return 0;
001000	    dst[0] = q->front();  /* unchecked reference, read in place */
001010	#endif
001020	    bool ok = q->pop();
001030	    assert(ok);
001040	    return 1;
001050	}
001060	
