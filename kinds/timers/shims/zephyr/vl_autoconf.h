/* The configuration a Zephyr build would generate (zephyr/autoconf.h), written
 * by hand for the timers kind: Zephyr's timeout queue (kernel/timeout.c) built
 * alone, on the host (the POSIX architecture's headers) and, later, on the
 * boards. Only what the timeout code and the headers it includes read. */
#pragma once
#define CONFIG_SYS_CLOCK_TICKS_PER_SEC 1000
#define CONFIG_SYS_CLOCK_HW_CYCLES_PER_SEC 1000
#define CONFIG_SYS_CLOCK_EXISTS 1
#define CONFIG_TICKLESS_KERNEL 1
#define CONFIG_SYS_CLOCK_MAX_TIMEOUT_DAYS 365
#define CONFIG_TIMEOUT_64BIT 1
/* the backend of the timeout queue: CONFIG_TIMEOUT_BACKEND_* from the build (Makefile), one object each */
#define CONFIG_TIMEOUT_HEAP_MAX_ENTRIES 128
#define CONFIG_MULTITHREADING 1
#define CONFIG_NUM_PREEMPT_PRIORITIES 15
#define CONFIG_NUM_COOP_PRIORITIES 16
#define CONFIG_NUM_METAIRQ_PRIORITIES 0
#define CONFIG_MP_MAX_NUM_CPUS 1
#define CONFIG_ATOMIC_OPERATIONS_BUILTIN 1
#define CONFIG_ARCH_POSIX 1
/* kernel/Kconfig's defaults, where the headers read them */
#define CONFIG_PRIORITY_CEILING -128
#define CONFIG_MAIN_STACK_SIZE 1024
#define CONFIG_ISR_STACK_SIZE 2048
#define CONFIG_SCHED_SIMPLE 1
#define CONFIG_WAITQ_SIMPLE 1
#define CONFIG_ARCH "posix"
