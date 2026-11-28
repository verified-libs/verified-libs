/* The SoC interrupt header the POSIX architecture includes (posix_soc_if.h:
 * "Must exist and define _ARCH_IRQ/ISR_* macros"), for the timers kind on the
 * host. Zephyr's interrupt lock there is posix_irq_lock/posix_irq_unlock, which
 * our port (zephyr_port.c) makes the test's interrupts off. No interrupt line is
 * connected: the timer interrupt is the test's (expire). */
#pragma once
