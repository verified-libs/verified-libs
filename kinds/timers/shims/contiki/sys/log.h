/* Contiki-NG's log for the timers kind: the files used (process.c, etimer.c,
 * ctimer.c) log only for debugging (LOG_DBG, LOG_WARN); here every log line
 * is nothing, which a build with the log level at "none" also gives. Contiki-NG's
 * own sys/log.h includes the network stack's headers, which this kind does
 * not build. */
#pragma once
#define LOG_LEVEL_NONE 0
#define LOG_LEVEL_SYS LOG_LEVEL_NONE
#define LOG_ERR(...) do {} while (0)
#define LOG_WARN(...) do {} while (0)
#define LOG_INFO(...) do {} while (0)
#define LOG_DBG(...) do {} while (0)
