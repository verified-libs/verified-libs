/* The host flag that plays PRIMASK (host_irq.h): no interrupt is ever raised here
 * (the wrap check runs in one context), so the pending hook does nothing. */
#include <stdint.h>
volatile uint32_t vl_masked;
volatile int vl_in_isr;
void vl_irq_unmasked(void) { }
