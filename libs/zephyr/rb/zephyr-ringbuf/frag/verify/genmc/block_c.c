001200	#elif defined(LIB_ZEPHYR_BLOCK) || defined(LIB_ZEPHYR_ZC)
001210	/* Zephyr ring_buf v4.5.0 in its CONFIG_SMP code (see spsc_c.c). Capacity
001220	 * CAP (Zephyr reserves no slot). */
001230	#define CONFIG_SMP 1
001240	#define CONFIG_MP_MAX_NUM_CPUS 2
001250	#define memcpy model_memcpy
001260	#include <zephyr/sys/ring_buffer.h>
001270	#undef memcpy
001280	static struct ring_buf rb;
001290	static uint8_t storage[CAP];
001300	static void q_init(void) { ring_buf_init(&rb, CAP, storage); }
001310	#if defined(LIB_ZEPHYR_BLOCK)
001320	static size_t q_write(const uint8_t *src, size_t n) { return ring_buf_put(&rb, src, (uint32_t)n); }
001330	static size_t q_read(uint8_t *dst, size_t n) { return ring_buf_get(&rb, dst, (uint32_t)n); }
001340	#else
001350	static size_t q_write(const uint8_t *src, size_t n)
001360	{
001370	    uint8_t *a;
001380	    size_t len = ring_buf_put_ptr(&rb, &a, 0);
001390	    if (len > n) len = n;
001400	    for (size_t i = 0; i < len; i++) a[i] = src[i];
001410	    ring_buf_commit(&rb, len);
001420	    return len;
001430	}
001440	static size_t q_read(uint8_t *dst, size_t n)
001450	{
001460	    uint8_t *a;
001470	    size_t len = ring_buf_get_ptr(&rb, &a, 0);
001480	    if (len > n) len = n;
001490	    for (size_t i = 0; i < len; i++) dst[i] = a[i];
001500	    ring_buf_consume(&rb, len);
001510	    return len;
001520	}
001530	#endif
001540	
