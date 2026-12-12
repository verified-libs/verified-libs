/* RIOT CPU configuration for the timers kind: ztimer is built without a CPU of
 * RIOT. thread_config.h (included through ztimer.h) requires the three stack
 * sizes per CPU; no thread is created, so their values are not used. */
#pragma once
#define THREAD_STACKSIZE_DEFAULT 1024
#define THREAD_STACKSIZE_IDLE 256
#define THREAD_EXTRA_STACKSIZE_PRINTF 0
