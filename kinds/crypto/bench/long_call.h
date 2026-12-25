/* counted(): time_call() for calls of any length up to 2^32 cycles, for main_aead.c's AEAD_LONG and its test
 * (test_long_call.c). The Cortex-M0+ boards time with SysTick, 24 bits, so time_call() alone gives a call's cycles modulo
 * 16,777,216. Here the counter's own interrupt counts its wraps: on right before the call, off right after it, so that
 * it can come nowhere else (the known answers and the painted stack are run without it). It costs the call 31 to 34 cycles for
 * each 16.7 million. The other boards count 32 bits (DWT): there it is time_call(). Include after board.h. */
#pragma once
#include <stdint.h>

#if defined(__ARM_ARCH_6M__)
static volatile uint32_t wraps;
void SysTick_Handler(void) { wraps++; }

/* Every call starts with the counter at its top (a write to SYST_CVR clears it without an interrupt, the next cycle
 * loads it), a few cycles before time_call()'s first reading, so c = (first - second reading) modulo 2^24 is close to
 * 2^24 only where the second reading was a few cycles before or after a wrap. w and now are read with the interrupt still
 * on and again until no wrap came between them, so they belong together: now close to the counter's top says that w holds
 * a wrap of just now. With c close to 2^24 that wrap came after the second reading, or before it by fewer cycles than lay
 * before the first; both ways c already stands for it, and it is taken back. */
__attribute__((noinline, aligned(32), section(".text.bench_harness")))
static uint32_t counted(rb_op op, uintptr_t a, uintptr_t b, uint32_t *ret)
{
    wraps = 0;
    SYST_CVR = 0;
    SYST_CSR |= 2u;                         /* TICKINT */
    uint32_t c = time_call(op, a, b, ret);
    uint32_t w, now;
    do {
        w = wraps;
        now = SYST_CVR;
        __asm volatile("nop\n nop\n nop\n nop");      /* a wrap up to here has had its interrupt */
    } while (w != wraps);
    SYST_CSR &= ~2u;
    if (w && c > 0xFFFF00u && now > 0x7FFFFFu)
        w--;
    return c + (w << 24);
}
#else
#define counted time_call
#endif
