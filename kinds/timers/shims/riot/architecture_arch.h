/* RIOT architecture header for the timers kind: the word size of the build
 * (sys/include/architecture.h reads ARCHITECTURE_WORD_BITS). */
#pragma once
#if UINTPTR_MAX > 0xFFFFFFFFu
#define ARCHITECTURE_WORD_BITS 64
#else
#define ARCHITECTURE_WORD_BITS 32
#endif
