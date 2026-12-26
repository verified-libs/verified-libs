/* Adapter: FreeRTOS stream buffer (FreeRTOS-Kernel V11.3.3, stream_buffer.c unchanged) for several writers or
 * readers, in the form its header documents (include/stream_buffer.h:41-47): "If there are to be multiple different
 * writers then the application writer must serialize calls to writing API functions ... Likewise ... readers ...
 * One way to achieve such serialization in single core or SMP kernel is to place each API call inside a critical
 * section and use a block time of 0." So every send and every receive is inside taskENTER_CRITICAL() /
 * taskEXIT_CRITICAL() with a block time of 0 (in an interrupt: taskENTER_CRITICAL_FROM_ISR() and the FromISR
 * calls, as the adapter of the plain row does). Every write AND every read: the form for several writers and several
 * readers (MPMC), which also serves MPSC and SPMC; each call timed alone, never contended. Built without the
 * scheduler on the same shim as the plain row (shims/freertos: the critical sections are PRIMASK, nesting counted).
 * Trigger level 1, capacity RB_SLOTS - 1 bytes, as the plain row. */
#include "FreeRTOS.h"
#include "task.h"
#include "stream_buffer.h"
#include "bench.h"

static StaticStreamBuffer_t sbc_struct;
static uint8_t sbc_storage[RB_SLOTS];
static StreamBufferHandle_t sbc;

static inline int in_isr(void)
{
    uint32_t ipsr;
    __asm volatile("mrs %0, ipsr" : "=r"(ipsr));
    return ipsr != 0;
}

BENCH_ALIGN static void frsc_reset(void)
{
    if (!sbc) sbc = xStreamBufferCreateStatic(RB_SLOTS - 1, 1, sbc_storage, &sbc_struct);
    xStreamBufferReset(sbc);
}
BENCH_ALIGN static uint32_t frsc_push_n(uintptr_t p, uintptr_t n)
{
    uint32_t r;
    if (in_isr()) {
        UBaseType_t m = taskENTER_CRITICAL_FROM_ISR();
        r = (uint32_t)xStreamBufferSendFromISR(sbc, (const void *)p, n, NULL);
        taskEXIT_CRITICAL_FROM_ISR(m);
    } else {
        taskENTER_CRITICAL();
        r = (uint32_t)xStreamBufferSend(sbc, (const void *)p, n, 0);
        taskEXIT_CRITICAL();
    }
    return r;
}
BENCH_ALIGN static uint32_t frsc_pop_n(uintptr_t p, uintptr_t n)
{
    uint32_t r;
    if (in_isr()) {
        UBaseType_t m = taskENTER_CRITICAL_FROM_ISR();
        r = (uint32_t)xStreamBufferReceiveFromISR(sbc, (void *)p, n, NULL);
        taskEXIT_CRITICAL_FROM_ISR(m);
    } else {
        taskENTER_CRITICAL();
        r = (uint32_t)xStreamBufferReceive(sbc, (void *)p, n, 0);
        taskEXIT_CRITICAL();
    }
    return r;
}
BENCH_ALIGN static uint32_t frsc_push(uintptr_t v, uintptr_t u)
{
    (void)u;
    uint8_t b = (uint8_t)v;
    return frsc_push_n((uintptr_t)&b, 1);
}
BENCH_ALIGN static uint32_t frsc_pop(uintptr_t p, uintptr_t u) { (void)u; return frsc_pop_n(p, 1); }

const rb_adapter adapter_freertos_sb_crit = { frsc_reset, frsc_push, frsc_pop, frsc_push_n, frsc_pop_n, 0, 0 };
