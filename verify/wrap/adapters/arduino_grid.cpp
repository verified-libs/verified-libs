/* Arduino RingBufferN (ArduinoCore-API api/RingBuffer.h) and SafeRingBufferN (ArduinoCore-renesas
 * cores/arduino/SafeRingBuffer.h) for the wrap check. What they permit: RingBufferN<int N> (RingBuffer.h:36-37),
 * any N > 0, all N slots usable (isFull: _numElems == N, :134-137; no slot is reserved). _iHead and _iTail are
 * int, reduced modulo N ((uint32_t)(index + 1) % N, :127-131): no free-running counter. SafeRingBufferN<N> is
 * RingBufferN with read_char, store_char and available inside `synchronized` (SafeRingBuffer.h:29-66, sync.h:11-29:
 * PRIMASK saved, interrupts off, restored; host_irq.h on the host). The calls: store_char (it drops the byte when
 * full, RingBuffer.h:77, so availableForStore is asked first, as the benchmark adapter does), read_char, peek
 * (checked against the byte read_char then gives: a difference counts as a torn element), available and
 * availableForStore (size and room; isFull is checked inside the size query, which returns 0xFFFFFFFF where it
 * disagrees), clear. No block call: the loops stand in, as in the benchmark adapter. RingBufferN as shipped is not
 * meant for an interrupt and a task (ArduinoCore-API issue #195); in one context, as here, it is used as
 * documented. */
#include <stdint.h>
#include "SafeRingBuffer.h"
#include "wrap.h"

namespace {
template <class RB> struct A {
    static RB rb;
    static void reset() { rb.clear(); }
    static uint32_t push(uintptr_t v, uintptr_t)
    {
        if (rb.availableForStore() <= 0) return 0;
        rb.store_char((uint8_t)v);
        return 1;
    }
    static uint32_t pop(uintptr_t p, uintptr_t)
    {
        int k = rb.peek();
        int c = rb.read_char();
        if (c < 0) return 0;
        if (k != c) wrap_torn = wrap_torn + 1;
        *(uint8_t *)p = (uint8_t)c;
        return 1;
    }
    static uint32_t push_n(uintptr_t p, uintptr_t n) { uint32_t i = 0; while (i < n && push(((const uint8_t *)p)[i], 0)) i++; return i; }
    static uint32_t pop_n(uintptr_t p, uintptr_t n) { uint32_t i = 0; while (i < n && pop(p + i, 0)) i++; return i; }
    static uint32_t size(uintptr_t, uintptr_t)
    {
        int n = rb.available();
        if (rb.isFull() != (rb.availableForStore() == 0)) return 0xFFFFFFFFu;
        return (uint32_t)n;
    }
    static uint32_t room(uintptr_t, uintptr_t) { return (uint32_t)rb.availableForStore(); }
    static const rb_adapter a;
    static const wrap_extra x;
};
template <class RB> RB A<RB>::rb;
template <class RB> const rb_adapter A<RB>::a = { reset, push, pop, push_n, pop_n, 0, 0, 0, 0, 0, 0 };
template <class RB> const wrap_extra A<RB>::x = { reset, nullptr, nullptr, nullptr, size, room, nullptr, nullptr, nullptr };
}   // namespace

#define AP(N) { "Arduino RingBufferN<" #N "> as shipped", &A<arduino::RingBufferN<N>>::a, N, 'p', 0, 1, 1, &A<arduino::RingBufferN<N>>::x, nullptr }
#define AS(N) { "Arduino SafeRingBufferN<" #N ">", &A<arduino::SafeRingBufferN<N>>::a, N, 'p', 0, 1, 1, &A<arduino::SafeRingBufferN<N>>::x, nullptr }
extern "C" const wrap_target arduino_grid[] = {
    AP(1), AP(2), AP(3), AP(128), AP(1000), AP(65536),
    AS(1), AS(2), AS(3), AS(128), AS(1000), AS(65536),
};
extern "C" const int arduino_grid_n = sizeof(arduino_grid) / sizeof(wrap_target);
