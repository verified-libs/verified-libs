/* The port of lwIP for the software-timers kind: SYS_ARCH_PROTECT (memp's
 * free list) as interrupts off, as the pools kind's port does
 * (kinds/pools/shims/lwip/sys_arch.c), and sys_now as the test's time source
 * (lwIP's timeouts read it: 32-bit milliseconds, here the test's ticks). This
 * is our port, not lwIP's code: lwIP leaves both to the port. */
#include "timer.h"
#include "lwip/sys.h"
sys_prot_t sys_arch_protect(void) { return timer_irq_disable(); }
void sys_arch_unprotect(sys_prot_t pval) { timer_irq_restore(pval); }
u32_t sys_now(void) { return (u32_t)vt_now(); }
