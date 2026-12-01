/* Stack painting on Cortex-M (stackpaint.h): vl_stack_call switches SP to the painted stack, calls fn(arg) and switches
 * back. The instructions are valid on ARMv6-M (Thumb-1: M0+) and ARMv7-M/ARMv8-M (Thumb-2). Interrupts that come
 * during the call use the same stack (MSP), so the bench runs the measured call with the timed interrupts off; an
 * interrupt's frame would be counted otherwise. */
#include "stackpaint.h"

#if defined(__arm__)
void vl_stack_call(void *arg, void (*fn)(void *), void *top);
__asm__(
    "  .text\n"
    "  .thumb\n"
    "  .syntax unified\n"
    "  .global vl_stack_call\n"
    "  .type vl_stack_call, %function\n"
    "  .thumb_func\n"
    "vl_stack_call:\n"
    "  push {r4, lr}\n"
    "  mov r4, sp\n"
    "  mov sp, r2\n"
    "  blx r1\n"
    "  mov sp, r4\n"
    "  pop {r4, pc}\n"
    "  .size vl_stack_call, . - vl_stack_call\n");

uint32_t vl_stack_run(void (*fn)(void *), void *arg, uint32_t *stack, size_t words)
{
    vl_stack_paint(stack, words);
    vl_stack_call(arg, fn, stack + words);
    return vl_stack_used(stack, words);
}
#endif
