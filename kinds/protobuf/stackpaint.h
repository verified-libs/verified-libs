/* Stack painting (lab/plans/2026-11-29-protobuf-kind.md, sections 5 and 11): a call is run on a stack of our own that is
 * painted with one word (VL_PAINT) first; after the call, the deepest word no longer holding the pattern gives the
 * call's stack depth. The bench subtracts the null adapter's depth for the same call. The stack switch is the only
 * part per target: on Cortex-M a few instructions (stackpaint.c, valid on Thumb-1 and Thumb-2), on the host the C
 * library's ucontext (host/stackcheck.c only). */
#ifndef VL_STACKPAINT_H
#define VL_STACKPAINT_H
#include <stddef.h>
#include <stdint.h>

#define VL_PAINT 0xA5A5A5A5u

/* Run fn(arg) on the words stack[0 .. words-1] (its top is stack + words; 8-byte aligned) after painting them, and
 * return the bytes it used: from the top down to the deepest word that is not the pattern. A depth equal to the whole
 * stack means it may have run past it (the caller's limit check). */
uint32_t vl_stack_run(void (*fn)(void *), void *arg, uint32_t *stack, size_t words);

/* The measurement alone, for a stack painted and used by other means. */
static inline uint32_t vl_stack_used(const uint32_t *stack, size_t words)
{
    size_t i = 0;
    while (i < words && stack[i] == VL_PAINT) i++;
    return (uint32_t)((words - i) * sizeof(uint32_t));
}
static inline void vl_stack_paint(uint32_t *stack, size_t words)
{
    for (size_t i = 0; i < words; i++) stack[i] = VL_PAINT;
}
#endif
