/* RT-Thread rt_ringbuffer (components/drivers/ipc/ringbuffer.c, v5.3.0, unchanged) for the wrap check, outside
 * RT-Thread with the benchmark's shims (shims/rtthread: RT_ALIGN_SIZE 8, the Kconfig default; no heap). What it
 * permits: rt_ringbuffer_init(rb, pool, size) with size > 0 (ringbuffer.c:42), rounded down to RT_ALIGN_SIZE
 * (:50), every byte of that usable: the read and write indices carry a mirror bit (ringbuffer.h:25-47), so a full
 * buffer is told from an empty one without a reserved slot. The indices are 31-bit fields reduced at buffer_size,
 * the mirror bit flipping at each pass (ringbuffer.c:99, :153, :213, :258): no free-running counter.
 * The calls: rt_ringbuffer_put and _get (as many bytes as fit / as there are), _putchar and _getchar, _data_len and
 * rt_ringbuffer_space_len (size and room), _reset (the clear), _peek (the contiguous part from the read index, not
 * consumed: the zero-copy read here, released with _get into a scratch area), and the overwrite calls
 * _putchar_force and _put_force. _put_force keeps the last buffer_size bytes of a longer block and returns the
 * count it stored, as its documentation gives ("it will overwrite the existing data", "Return the data size we put into
 * the ring buffer", :108-114); the result is the same as writing every byte with the oldest dropped, so the adapter reports n when
 * the count is min(n, buffer_size). Built as shipped (no lock) and with every call inside interrupts off, as
 * RT-Thread's serial driver uses it (RT_SERIAL_FIFO_LOCK; host_irq.h on the host). */
#include <stdint.h>
#include <rtdevice.h>
#include "host_irq.h"
#include "wrap.h"

static rt_uint8_t rtt_scratch[65536];

#define LK0 uint32_t pm_ = 0; (void)pm_;
#define UL0
#define LK1 uint32_t pm_ = host_irq_save();
#define UL1 host_irq_restore(pm_);

/* ID, the size given to rt_ringbuffer_init, the lock (0 as shipped, 1 interrupts off) */
#define RTT_ROW(ID, SZ, L)                                                                                 \
    static struct rt_ringbuffer r##ID;                                                                     \
    static rt_uint8_t d##ID[SZ];                                                                           \
    static void rs##ID(void) { LK##L rt_ringbuffer_init(&r##ID, d##ID, SZ); UL##L }                        \
    static void cl##ID(void) { LK##L rt_ringbuffer_reset(&r##ID); UL##L }                                  \
    static uint32_t pu##ID(uintptr_t v, uintptr_t u) { (void)u; LK##L uint32_t k = (uint32_t)rt_ringbuffer_putchar(&r##ID, (rt_uint8_t)v); UL##L return k; } \
    static uint32_t po##ID(uintptr_t p, uintptr_t u) { (void)u; LK##L uint32_t k = (uint32_t)rt_ringbuffer_getchar(&r##ID, (rt_uint8_t *)p); UL##L return k; } \
    static uint32_t pn##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        rt_uint32_t m = n > 0xFFFFFFFFu ? 0xFFFFFFFFu : (rt_uint32_t)n;                                    \
        LK##L uint32_t k = (uint32_t)rt_ringbuffer_put(&r##ID, (const rt_uint8_t *)p, m); UL##L return k;  \
    }                                                                                                      \
    static uint32_t on##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        rt_uint32_t m = n > 0xFFFFFFFFu ? 0xFFFFFFFFu : (rt_uint32_t)n;                                    \
        LK##L uint32_t k = (uint32_t)rt_ringbuffer_get(&r##ID, (rt_uint8_t *)p, m); UL##L return k;        \
    }                                                                                                      \
    static uint32_t ra##ID(uintptr_t pp, uintptr_t max)                                                    \
    {                                                                                                      \
        LK##L uint32_t l = (uint32_t)rt_ringbuffer_peek(&r##ID, (rt_uint8_t **)pp); UL##L                  \
        return l < max ? l : (uint32_t)max;                                                                \
    }                                                                                                      \
    static uint32_t rr##ID(uintptr_t n, uintptr_t u)                                                       \
    {                                                                                                      \
        (void)u;                                                                                           \
        LK##L uint32_t k = (uint32_t)rt_ringbuffer_get(&r##ID, rtt_scratch, (rt_uint32_t)n); UL##L return k; \
    }                                                                                                      \
    static uint32_t ov##ID(uintptr_t v, uintptr_t u) { (void)u; LK##L rt_ringbuffer_putchar_force(&r##ID, (rt_uint8_t)v); UL##L return 1; } \
    static uint32_t on_ov##ID(uintptr_t p, uintptr_t n)                                                    \
    {                                                                                                      \
        rt_uint32_t m = n > 0xFFFFFFFFu ? 0xFFFFFFFFu : (rt_uint32_t)n;                                    \
        LK##L uint32_t k = (uint32_t)rt_ringbuffer_put_force(&r##ID, (const rt_uint8_t *)p, m); UL##L      \
        uint32_t whole = m < (rt_uint32_t)rt_ringbuffer_get_size(&r##ID) ? m : (uint32_t)rt_ringbuffer_get_size(&r##ID); \
        return k == whole ? (uint32_t)m : k;                                                               \
    }                                                                                                      \
    static uint32_t sz##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; LK##L uint32_t k = (uint32_t)rt_ringbuffer_data_len(&r##ID); UL##L return k; } \
    static uint32_t rm##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; LK##L uint32_t k = (uint32_t)rt_ringbuffer_space_len(&r##ID); UL##L return k; } \
    static const rb_adapter a##ID = { rs##ID, pu##ID, po##ID, pn##ID, on##ID, 0, 0, 0, 0, ra##ID, rr##ID }; \
    static const wrap_extra x##ID = { cl##ID, 0, 0, ov##ID, sz##ID, rm##ID, 0, 0, on_ov##ID };

RTT_ROW(1, 8, 0)
RTT_ROW(2, 9, 0)
RTT_ROW(3, 16, 0)
RTT_ROW(4, 128, 0)
RTT_ROW(5, 1000, 0)
RTT_ROW(6, 1007, 0)
RTT_ROW(7, 65536, 0)
RTT_ROW(11, 8, 1)
RTT_ROW(13, 16, 1)
RTT_ROW(14, 128, 1)
RTT_ROW(15, 1000, 1)
RTT_ROW(17, 65536, 1)

#define ALIGN8(x) ((x) / 8 * 8)
#define RTT_T(ID, SZ, M) { "RT-Thread rt_ringbuffer, size " #SZ M, &a##ID, ALIGN8(SZ), 'p', 0, 1, 0, &x##ID, 0 }
const wrap_target rtthread_grid[] = {
    RTT_T(1, 8, ", as shipped"), RTT_T(2, 9, ", as shipped"), RTT_T(3, 16, ", as shipped"),
    RTT_T(4, 128, ", as shipped"), RTT_T(5, 1000, ", as shipped"), RTT_T(6, 1007, ", as shipped"),
    RTT_T(7, 65536, ", as shipped"),
    RTT_T(11, 8, " + interrupt lock"), RTT_T(13, 16, " + interrupt lock"), RTT_T(14, 128, " + interrupt lock"),
    RTT_T(15, 1000, " + interrupt lock"), RTT_T(17, 65536, " + interrupt lock"),
};
const int rtthread_grid_n = sizeof rtthread_grid / sizeof rtthread_grid[0];
