000930	#elif defined(LIB_RTSPSC)
000940	#include "rtq/spsc_queue.hpp"
000950	static rtq::SpscQueue<uint8_t, CAP> q;
000960	static void q_init() {}
000970	static bool q_push(uint8_t v) { return q.push(v); }
000980	static bool q_pop(uint8_t *v) { return q.pop(*v); }
000990	
