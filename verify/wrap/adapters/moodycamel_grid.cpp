/* moodycamel ReaderWriterQueue (cameron314/readerwriterqueue v1.0.7, readerwriterqueue.h, header only) for the wrap
 * check, built as the benchmark builds it (atomicops.h through its FreeRTOS branch with the declaration-only stubs
 * of shims/moodycamel; exceptions off). What it permits: ReaderWriterQueue<T, size_t MAX_BLOCK_SIZE = 512>
 * (readerwriterqueue.h:75), MAX_BLOCK_SIZE a power of two of at least 2 (:111-112), any T, constructed for `size`
 * elements (:100-105). Its storage is a ring of blocks, each a power of two with one spare slot, and blocks are
 * never removed (:95-96). Where size + 1 rounded up to a power of two is at most 2 * MAX_BLOCK_SIZE, the queue is one
 * block of ceilToPow2(size + 1) slots (:116-117), so try_enqueue holds exactly that less one. With more blocks
 * (MAX_BLOCK_SIZE slots each, (size + 2 * MAX_BLOCK_SIZE - 3) / (MAX_BLOCK_SIZE - 1) of them, :118-124), how many fit
 * without an allocation depends on where the consumer is (max_capacity's note, :512-516): at least `size`, which the
 * constructor's arithmetic guarantees ("the effective number of slots that are guaranteed to be usable at any time",
 * :118-122), and at most max_capacity, the blocks' slots less one each. Those rows are checked with the capacity as
 * that range (wrap_target.cap_hi): a push must succeed below `size` and fail at max_capacity, and order, loss and
 * duplicates are checked as always. Inside a block, front and tail are size_t reduced with the block's mask: no
 * free-running counter.
 * The calls: try_enqueue (never allocates), try_dequeue, peek (checked against the element try_dequeue then gives:
 * a difference counts as a torn element), pop (the skip, one at a time), size_approx (size: exact in one thread),
 * max_capacity (checked inside the size query, which returns 0xFFFFFFFF where it is not the blocks' usable slots). No
 * block call: the loops stand in, as in the benchmark adapter. enqueue (which allocates a block when full) has no
 * capacity and is not run. */
#include <stdint.h>
#include <string.h>
#include "readerwriterqueue.h"
#include "wrap.h"

namespace {
struct S12 { uint8_t b[12]; };
long counted_alive;
struct Counted {
    uint8_t v = 0;
    uint32_t magic = 0x5eed;
    Counted() { counted_alive++; }
    Counted(const Counted &o) : v(o.v), magic(o.magic) { counted_alive++; }
    Counted(Counted &&o) noexcept : v(o.v), magic(o.magic) { counted_alive++; }
    Counted &operator=(const Counted &o) { v = o.v; magic = o.magic; return *this; }
    Counted &operator=(Counted &&o) noexcept { v = o.v; magic = o.magic; return *this; }
    ~Counted() { counted_alive--; magic = 0; }
};
template <class T> struct El;
template <> struct El<uint8_t> {
    static uint8_t make(uint8_t b) { return b; }
    static bool get(const uint8_t &e, uint8_t &b) { b = e; return true; }
};
template <> struct El<uint32_t> {
    static uint32_t make(uint8_t b) { return 0x01010101u * b; }
    static bool get(const uint32_t &e, uint8_t &b) { b = (uint8_t)e; return e == 0x01010101u * b; }
};
template <> struct El<S12> {
    static S12 make(uint8_t b) { S12 s; memset(s.b, b, sizeof s.b); return s; }
    static bool get(const S12 &e, uint8_t &b) { b = e.b[0]; for (uint8_t x : e.b) if (x != b) return false; return true; }
};
template <> struct El<Counted> {
    static Counted make(uint8_t b) { Counted c; c.v = b; return c; }
    static bool get(const Counted &e, uint8_t &b) { b = e.v; return e.magic == 0x5eed; }
};

constexpr size_t pow2_above(size_t n) { size_t p = 1; while (p < n + 1) p <<= 1; return p; }
/* the slots try_enqueue can use without an allocation: one block of pow2_above(size), or the constructor's blocks */
constexpr bool one_block(size_t size, size_t mbs) { return pow2_above(size) <= 2 * mbs; }
constexpr size_t usable(size_t size, size_t mbs)
{
    return one_block(size, mbs) ? pow2_above(size) - 1 : (size + mbs * 2 - 3) / (mbs - 1) * (mbs - 1);
}

template <class T, size_t SIZE, size_t MBS> struct Q {
    using RWQ = moodycamel::ReaderWriterQueue<T, MBS>;
    static constexpr uint32_t CAP = (uint32_t)usable(SIZE, MBS);   /* exact (one block) or the most (several) */
    static RWQ &q() { static RWQ r(SIZE); return r; }
    static void reset() { T e; while (q().try_dequeue(e)) {} }
    static uint32_t push(uintptr_t v, uintptr_t) { return q().try_enqueue(El<T>::make((uint8_t)v)) ? 1u : 0u; }
    static uint32_t pop(uintptr_t p, uintptr_t)
    {
        T *front = q().peek();
        uint8_t fb = 0;
        bool fok = front && El<T>::get(*front, fb);
        T e{};
        if (!q().try_dequeue(e)) { if (front) wrap_torn = wrap_torn + 1; return 0; }
        uint8_t b = 0;
        if (!El<T>::get(e, b) || !fok || fb != b) wrap_torn = wrap_torn + 1;
        *(uint8_t *)p = b;
        return 1;
    }
    static uint32_t push_n(uintptr_t p, uintptr_t n) { uint32_t i = 0; while (i < n && push(((const uint8_t *)p)[i], 0)) i++; return i; }
    static uint32_t pop_n(uintptr_t p, uintptr_t n) { uint32_t i = 0; while (i < n && pop(p + i, 0)) i++; return i; }
    static uint32_t skip_n(uintptr_t n, uintptr_t) { uint32_t i = 0; while (i < n && q().pop()) i++; return i; }
    static uint32_t size(uintptr_t, uintptr_t)
    {
        if (q().max_capacity() != CAP) return 0xFFFFFFFFu;
        return (uint32_t)q().size_approx();
    }
    static long alive() { return counted_alive; }
    static const rb_adapter a;
    static const wrap_extra x;
};
template <class T, size_t S, size_t B> const rb_adapter Q<T, S, B>::a = { reset, push, pop, push_n, pop_n, 0, 0, 0, 0, 0, 0 };
template <class T, size_t S, size_t B>
const wrap_extra Q<T, S, B>::x = { nullptr, nullptr, skip_n, nullptr, size, nullptr, nullptr,
                                   std::is_same<T, Counted>::value ? alive : nullptr, nullptr };
}   // namespace

#define MC(T, S, B) { "moodycamel ReaderWriterQueue<" #T ", " #B ">(" #S ")", &Q<T, S, B>::a, Q<T, S, B>::CAP, 'p', 0, 1, 1, \
                      &Q<T, S, B>::x, nullptr, 0 }
/* several blocks: at least S, at most the blocks' slots (the range) */
#define MCR(T, S, B) { "moodycamel ReaderWriterQueue<" #T ", " #B ">(" #S "), several blocks", &Q<T, S, B>::a, S, 'p', 0, 1, 0, \
                       &Q<T, S, B>::x, nullptr, Q<T, S, B>::CAP }
extern "C" const wrap_target moodycamel_grid[] = {
    MC(uint8_t, 1, 512), MC(uint8_t, 2, 512), MC(uint8_t, 127, 512), MC(uint8_t, 128, 512), MC(uint8_t, 1000, 512),
    MC(uint8_t, 1, 2), MC(uint8_t, 2, 2), MC(uint8_t, 3, 2),
    MC(uint32_t, 127, 512), MC(S12, 127, 512), MC(Counted, 127, 512),
    MCR(uint8_t, 5, 2), MCR(uint8_t, 127, 2), MCR(uint8_t, 128, 16), MCR(uint8_t, 1000, 64), MCR(uint8_t, 4096, 512),
    MCR(uint32_t, 128, 16), MCR(Counted, 128, 16),
};
extern "C" const int moodycamel_grid_n = sizeof(moodycamel_grid) / sizeof(wrap_target);
