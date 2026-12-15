000860	#elif defined(LIB_ZEPHYR)
000870	/* Zephyr ring_buf (v4.5.0, header only) in its SMP configuration
000880	 * (CONFIG_SMP=y, 2 CPUs: __atomic acquire/release on the indices); the
000890	 * default single-core configuration uses plain accesses with compiler
000900	 * barriers, a data race under C11 by definition, so it is not checked here.
000910	 * Built with the minimal Zephyr header shims of the benchmark. */
000920	#define CONFIG_SMP 1
000930	#define CONFIG_MP_MAX_NUM_CPUS 2
000940	/* ring_buf_put/get copy with memcpy and a run-time length, which GenMC
000950	 * cannot track: a byte loop with the same semantics (as for kostyk). */
000960	#include <string.h>
000970	static void *model_memcpy(void *dst, const void *src, size_t n)
000980	{
000990	    uint8_t *d = dst;
001000	    const uint8_t *s = src;
001010	    for (size_t i = 0; i < n; i++) d[i] = s[i];
001020	    return dst;
001030	}
001040	#define memcpy model_memcpy
001050	#include <zephyr/sys/ring_buffer.h>
001060	#undef memcpy
001070	static struct ring_buf q;
001080	static uint8_t storage[CAP];
001090	static void q_init(void) { ring_buf_init(&q, CAP, storage); }
001100	static bool q_push(uint8_t v) { return ring_buf_put(&q, &v, 1) == 1; }
001110	static bool q_pop(uint8_t *v) { return ring_buf_get(&q, v, 1) == 1; }
001120	
