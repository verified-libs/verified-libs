/* The configuration a NuttX build would generate (include/nuttx/config.h),
 * written by hand for the timers kind: NuttX's watchdog timers (sched/wdog)
 * built alone, tickless with an alarm (CONFIG_SCHED_TICKLESS_ALARM), on the
 * host with the sim architecture's headers. Only what the watchdog code and
 * the headers it includes read. */
#ifndef __VL_NUTTX_CONFIG_H
#define __VL_NUTTX_CONFIG_H
#define CONFIG_ARCH "sim"
#define CONFIG_ARCH_SIM 1
#define CONFIG_HOST_X86_64 1
#define CONFIG_SCHED_TICKLESS 1
#define CONFIG_SCHED_TICKLESS_ALARM 1
#define CONFIG_USEC_PER_TICK 1000
#define CONFIG_SYSTEM_TIME64 1
#define CONFIG_TIMER_ADJUST_USEC 0
/* Options the headers the watchdog includes need to compile, and the watchdog
 * does not read: their values do not reach the watchdog's code. */
#define CONFIG_NFILE_DESCRIPTORS_PER_BLOCK 8
#define CONFIG_STREAM_OUT_BUFFER_SIZE 64
#define CONFIG_STREAM_HEXDUMP_BUFFER_SIZE 128
#define CONFIG_STREAM_BASE64_BUFFER_SIZE 128
#define CONFIG_LIBC_MAX_EXITFUNS 0
#endif
