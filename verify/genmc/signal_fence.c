/*
 * How GenMC treats a signal fence (atomic_signal_fence, LLVM: fence
 * syncscope("singlethread")). Message passing between two threads with
 * relaxed atomics and only signal fences: in C/C++ a data race on `data`
 * (a signal fence orders a thread against a handler in the same thread only).
 * GenMC v0.20.0 takes the fences as thread fences and finds no race; without
 * them it finds the race (-DNO_FENCE). run.sh records both, because some
 * pxq configurations rely on signal fences (README, pxq).
 */
#include <pthread.h>
#include <assert.h>
#include <stdint.h>
#ifdef NO_FENCE
#define SFENCE(o)
#else
#define SFENCE(o) __atomic_signal_fence(o)
#endif
static int data;
static uint16_t flag;
static void *producer(void *a)
{
    (void)a;
    data = 42;
    SFENCE(__ATOMIC_RELEASE);
    __atomic_store_n(&flag, 1, __ATOMIC_RELAXED);
    return 0;
}
static void *consumer(void *a)
{
    (void)a;
    if (__atomic_load_n(&flag, __ATOMIC_RELAXED)) {
        SFENCE(__ATOMIC_ACQUIRE);
        assert(data == 42);
    }
    return 0;
}
int main(void)
{
    pthread_t p, c;
    pthread_create(&p, 0, producer, 0);
    pthread_create(&c, 0, consumer, 0);
    pthread_join(p, 0);
    pthread_join(c, 0);
    return 0;
}
