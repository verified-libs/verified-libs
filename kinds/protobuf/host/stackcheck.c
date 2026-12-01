/* The step A check of stack painting (lab/plans/2026-11-29-protobuf-kind.md, section 13): a function of known stack use
 * (a fixed array on the stack) must be measured at its size within one word. Measured as: the depth of a function with
 * an array of N bytes, less that of the same function with 64 bytes, must be N - 64 within one word (4 bytes), for N up to
 * 4096; the function's own frame (return address, saved registers, alignment) is the same in both and is printed, as is
 * the empty function's depth (the switch and the call). Host side (x86-64): the call runs on a painted stack of our own through ucontext (no sanitizers: they do
 * not follow a stack switch). The Cortex-M side of vl_stack_run (stackpaint.c) gets the same check in the step C smoke
 * image. Exit 0 if every size is within one word. */
#define _XOPEN_SOURCE 700
#include <stdio.h>
#include <string.h>
#include <ucontext.h>
#include "../stackpaint.h"

static ucontext_t main_ctx, run_ctx;
static void (*run_fn)(void *);
static void *run_arg;
static uint32_t *run_stack;
static size_t run_words;
static void trampoline(void) { run_fn(run_arg); }

uint32_t vl_stack_run(void (*fn)(void *), void *arg, uint32_t *stack, size_t words)
{
    run_fn = fn;
    run_arg = arg;
    run_stack = stack;
    run_words = words;
    vl_stack_paint(run_stack, run_words);
    getcontext(&run_ctx);
    run_ctx.uc_stack.ss_sp = run_stack;
    run_ctx.uc_stack.ss_size = run_words * sizeof(uint32_t);
    run_ctx.uc_link = &main_ctx;
    makecontext(&run_ctx, trampoline, 0);
    swapcontext(&main_ctx, &run_ctx);
    return vl_stack_used(run_stack, run_words);
}

volatile uint32_t sink;
static void empty(void *p) { (void)p; sink = 1; }
#define KNOWN(n) \
    static __attribute__((noinline)) void known_##n(void *p) \
    { \
        volatile uint8_t a[n]; \
        for (unsigned i = 0; i < n; i++) a[i] = (uint8_t)(i + (uintptr_t)p); \
        sink = a[n - 1]; \
    }
KNOWN(64)
KNOWN(256)
KNOWN(1024)
KNOWN(4096)

static _Alignas(16) uint32_t stack[16384];

int main(void)
{
    const struct { void (*fn)(void *); unsigned size; } k[] = {
        { known_64, 64 }, { known_256, 256 }, { known_1024, 1024 }, { known_4096, 4096 },
    };
    uint32_t base = vl_stack_run(empty, 0, stack, sizeof stack / 4);
    uint32_t d64 = vl_stack_run(known_64, 0, stack, sizeof stack / 4);
    int bad = 0;
    printf("empty function: %u bytes (the switch and the call)\n", base);
    printf("array of 64 bytes: %u bytes, of which %u the function's own frame beyond the array and the empty function's\n",
           d64, d64 - base - 64);
    for (unsigned i = 1; i < sizeof k / sizeof k[0]; i++) {
        uint32_t d = vl_stack_run(k[i].fn, 0, stack, sizeof stack / 4);
        long off = (long)(d - d64) - (long)(k[i].size - 64);
        int ok = off >= -4 && off <= 4;
        printf("array of %4u bytes: %u bytes, %ld from the expected %u above the 64-byte one (%s)\n", k[i].size, d, off,
               k[i].size - 64, ok ? "ok" : "OFF");
        bad |= !ok;
    }
    return bad;
}
