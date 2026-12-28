/* What a Contiki-NG platform supplies to sys/rtimer.h, which contiki.h
 * includes. The rtimer is not used by the ctimer (sys/ctimer.c, sys/etimer.c
 * run on clock_time()); this only lets the header compile. */
#ifndef RTIMER_ARCH_H_
#define RTIMER_ARCH_H_
#define RTIMER_ARCH_SECOND 1000
rtimer_clock_t rtimer_arch_now(void);
#endif
