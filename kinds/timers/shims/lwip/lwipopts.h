/* lwIP options for the software-timers kind: lwIP's timeouts (core/timeouts.c)
 * and the memp pool they take their entries from, without the stack. NO_SYS 1
 * (no OS: sys_check_timeouts from the main loop, lwIP's documented use without
 * an OS); every protocol off, so that no cyclic timer of the stack is
 * registered; MEMP_NUM_SYS_TIMEOUT is the kind's TIMER_N, so every alarm of a
 * test has an entry. SYS_LIGHTWEIGHT_PROT stays at lwIP's default (1): memp
 * guards its free list with SYS_ARCH_PROTECT, our port (sys_arch.c). */
#pragma once
#define NO_SYS                 1
#define SYS_LIGHTWEIGHT_PROT   1
#define LWIP_TIMERS            1
#define MEMP_NUM_SYS_TIMEOUT   128
#define LWIP_RAW               0
#define LWIP_UDP               0
#define LWIP_TCP               0
#define LWIP_ICMP              0
#define LWIP_IGMP              0
#define LWIP_DNS               0
#define LWIP_DHCP              0
#define LWIP_AUTOIP            0
#define LWIP_ACD               0
#define LWIP_ARP               0
#define LWIP_ETHERNET          0
#define LWIP_IPV4              1
#define LWIP_IPV6              0
#define LWIP_NETCONN           0
#define LWIP_SOCKET            0
#define IP_REASSEMBLY          0
#define IP_FRAG                0
#define PBUF_POOL_SIZE         0
#define MEMP_NUM_PBUF          0
#define LWIP_STATS             0
#define MEMP_OVERFLOW_CHECK    0
#define MEMP_SANITY_CHECK      0
#define MEM_ALIGNMENT          4
