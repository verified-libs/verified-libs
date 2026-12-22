/* FreeRTOS stream buffer (FreeRTOS-Kernel V11.3.3, stream_buffer.c unchanged) for the wrap check, built without
 * the scheduler with the benchmark's shim (shims/freertos), and with dynamic allocation switched on as well
 * (freertos_cfg/FreeRTOSConfig.h; pvPortMalloc here is malloc). What it permits:
 * - a stream buffer of xBufferSizeBytes created statically (xStreamBufferCreateStatic, stream_buffer.h:264-267),
 *   storage "at least xBufferSizeBytes big" (:208-210), holding xBufferSizeBytes - 1 bytes: xLength is
 *   xBufferSizeBytes (stream_buffer.c:1651) and the space reported is at most xLength - 1 (:779-787, :835);
 * - the same created dynamically (xStreamBufferCreate), which adds the byte itself (stream_buffer.c:391-393), so it
 *   holds xBufferSizeBytes;
 * - the task and the ...FromISR calls (one writer and one reader, tasks or interrupts).
 * xHead and xTail are size_t reduced at xLength (stream_buffer.c:234-236, :1519-1523): no free-running counter.
 * The calls: xStreamBufferSend and xStreamBufferReceive with a zero timeout (as many bytes as fit / as there are),
 * their FromISR forms in rows of their own, xStreamBufferReset (the clear), xStreamBufferBytesAvailable and
 * xStreamBufferSpacesAvailable (size and room). xStreamBufferIsEmpty and xStreamBufferIsFull are checked inside the
 * size query: where either disagrees with the bytes available, the query returns 0xFFFFFFFF, which no fill level
 * is, so the check reports it at once. The trigger level (1 here) only decides when a blocked task wakes
 * (stream_buffer.h:194-206); no call here blocks. */
#include <stdlib.h>
#include <stdint.h>
#include "FreeRTOS.h"
#include "stream_buffer.h"
#include "wrap.h"

void *pvPortMalloc(size_t n) { return malloc(n); }
void vPortFree(void *p) { free(p); }

static uint32_t sb_size(StreamBufferHandle_t h)
{
    size_t n = xStreamBufferBytesAvailable(h), room = xStreamBufferSpacesAvailable(h);
    if ((xStreamBufferIsEmpty(h) == pdTRUE) != (n == 0) || (xStreamBufferIsFull(h) == pdTRUE) != (room == 0))
        return 0xFFFFFFFFu;
    return (uint32_t)n;
}

/* ID, how it is made (S: static, D: dynamic), xBufferSizeBytes, ISR: the FromISR calls */
#define FR_ROW(ID, HOW, SZ, ISR)                                                                           \
    static StreamBufferHandle_t h##ID;                                                                     \
    FR_STORE_##HOW(ID, SZ)                                                                                 \
    static void rs##ID(void)                                                                               \
    {                                                                                                      \
        if (!h##ID) h##ID = FR_MAKE_##HOW(ID, SZ);                                                         \
        xStreamBufferReset(h##ID);                                                                         \
    }                                                                                                      \
    static void cl##ID(void) { xStreamBufferReset(h##ID); }                                                \
    static uint32_t pn##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        return (uint32_t)(ISR ? xStreamBufferSendFromISR(h##ID, (const void *)p, n, NULL)                  \
                              : xStreamBufferSend(h##ID, (const void *)p, n, 0));                          \
    }                                                                                                      \
    static uint32_t on##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        return (uint32_t)(ISR ? xStreamBufferReceiveFromISR(h##ID, (void *)p, n, NULL)                     \
                              : xStreamBufferReceive(h##ID, (void *)p, n, 0));                             \
    }                                                                                                      \
    static uint32_t pu##ID(uintptr_t v, uintptr_t u) { (void)u; uint8_t b = (uint8_t)v; return pn##ID((uintptr_t)&b, 1); } \
    static uint32_t po##ID(uintptr_t p, uintptr_t u) { (void)u; return on##ID(p, 1); }                    \
    static uint32_t sz##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; return sb_size(h##ID); }          \
    static uint32_t rm##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; return (uint32_t)xStreamBufferSpacesAvailable(h##ID); } \
    static const rb_adapter a##ID = { rs##ID, pu##ID, po##ID, pn##ID, on##ID, 0, 0, 0, 0, 0, 0 };          \
    static const wrap_extra x##ID = { cl##ID, 0, 0, 0, sz##ID, rm##ID, 0, 0, 0 };
#define FR_STORE_S(ID, SZ) static StaticStreamBuffer_t st##ID; static uint8_t sto##ID[SZ];
#define FR_STORE_D(ID, SZ)
#define FR_MAKE_S(ID, SZ) xStreamBufferCreateStatic(SZ, 1, sto##ID, &st##ID)
#define FR_MAKE_D(ID, SZ) xStreamBufferCreate(SZ, 1)

FR_ROW(1, S, 2, 0)
FR_ROW(2, S, 3, 0)
FR_ROW(3, S, 129, 0)
FR_ROW(4, S, 1001, 0)
FR_ROW(5, S, 65537, 0)
FR_ROW(6, S, 129, 1)
FR_ROW(7, D, 1, 0)
FR_ROW(8, D, 2, 0)
FR_ROW(9, D, 128, 0)
FR_ROW(10, D, 1000, 0)
FR_ROW(11, D, 128, 1)

#define FR_S(ID, SZ, M) { "FreeRTOS stream buffer, xStreamBufferCreateStatic(" #SZ ")" M, &a##ID, (SZ) - 1, 'p', 0, 1, 1, &x##ID, 0 }
#define FR_D(ID, SZ, M) { "FreeRTOS stream buffer, xStreamBufferCreate(" #SZ ")" M, &a##ID, SZ, 'p', 0, 1, 1, &x##ID, 0 }
const wrap_target freertos_grid[] = {
    FR_S(1, 2, ""), FR_S(2, 3, ""), FR_S(3, 129, ""), FR_S(4, 1001, ""), FR_S(5, 65537, ""),
    FR_S(6, 129, ", the FromISR calls"),
    FR_D(7, 1, ""), FR_D(8, 2, ""), FR_D(9, 128, ""), FR_D(10, 1000, ""),
    FR_D(11, 128, ", the FromISR calls"),
};
const int freertos_grid_n = sizeof freertos_grid / sizeof freertos_grid[0];
