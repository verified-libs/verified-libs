/* AndersKaloer Ring-Buffer for the wrap check. The configurations its
 * documentation permits: a storage of a power-of-two size holding size - 1
 * bytes (README.md:8; ringbuffer.h:20-23, :65); ring_buffer_init also empties
 * a buffer (ringbuffer.h:64). ring_buffer_queue on a full buffer drops the
 * oldest byte (ringbuffer.c:19: "Is going to overwrite the oldest byte"): the
 * push used here checks ring_buffer_is_full first, as the benchmark adapter
 * does, and the plain ring_buffer_queue is the overwrite call (ring_buffer_queue_arr,
 * one ring_buffer_queue per byte, ringbuffer.c:29-35, the block overwrite). Block writes
 * are clamped to the room the same way; ring_buffer_peek by index is the
 * peek; ring_buffer_num_items the size. */
#include "ringbuffer.h"
#include "wrap.h"

#define AK_ROW(ID, SZ)                                                                                     \
    static ring_buffer_t rb##ID;                                                                           \
    static char d##ID[SZ];                                                                                 \
    static void rs##ID(void) { ring_buffer_init(&rb##ID, d##ID, SZ); }                                     \
    static uint32_t pu##ID(uintptr_t v, uintptr_t u)                                                       \
    {                                                                                                      \
        (void)u;                                                                                           \
        if (ring_buffer_is_full(&rb##ID)) return 0;                                                        \
        ring_buffer_queue(&rb##ID, (char)v);                                                               \
        return 1;                                                                                          \
    }                                                                                                      \
    static uint32_t po##ID(uintptr_t p, uintptr_t u) { (void)u; return ring_buffer_dequeue(&rb##ID, (char *)p); } \
    static uint32_t pn##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        ring_buffer_size_t space = (SZ) - 1 - ring_buffer_num_items(&rb##ID);                              \
        if (n > space) n = space;                                                                          \
        ring_buffer_queue_arr(&rb##ID, (const char *)p, n);                                                \
        return (uint32_t)n;                                                                                \
    }                                                                                                      \
    static uint32_t on##ID(uintptr_t p, uintptr_t n) { return (uint32_t)ring_buffer_dequeue_arr(&rb##ID, (char *)p, n); } \
    static uint32_t pk##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        uint32_t i = 0;                                                                                    \
        while (i < n && ring_buffer_peek(&rb##ID, (char *)p + i, i)) i++;                                  \
        return i;                                                                                          \
    }                                                                                                      \
    static uint32_t ov##ID(uintptr_t v, uintptr_t u) { (void)u; ring_buffer_queue(&rb##ID, (char)v); return 1; } \
    static uint32_t on_ov##ID(uintptr_t p, uintptr_t n) { ring_buffer_queue_arr(&rb##ID, (const char *)p, (ring_buffer_size_t)n); return (uint32_t)n; } \
    static uint32_t sz##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; return (uint32_t)ring_buffer_num_items(&rb##ID); } \
    static const rb_adapter a##ID = { rs##ID, pu##ID, po##ID, pn##ID, on##ID, 0, 0, 0, 0, 0, 0 };          \
    static const wrap_extra x##ID = { rs##ID, pk##ID, 0, ov##ID, sz##ID, 0, 0, 0, on_ov##ID };

AK_ROW(1, 2)
AK_ROW(2, 4)
AK_ROW(3, 128)
AK_ROW(4, 4096)
AK_ROW(5, 65536)

#define AK_T(ID, SZ) { "AndersKaloer Ring-Buffer size " #SZ, &a##ID, SZ - 1, 'p', 0, 1, 1, &x##ID, 0 }
const wrap_target anders_grid[] = { AK_T(1, 2), AK_T(2, 4), AK_T(3, 128), AK_T(4, 4096), AK_T(5, 65536) };
const int anders_grid_n = sizeof anders_grid / sizeof anders_grid[0];
