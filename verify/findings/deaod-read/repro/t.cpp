// Minimal check of deaod spsc_queue read() at 073139bb (host, container, no network).
#include <string.h>
#include <stdint.h>
#include <stdio.h>
#include "deaod/spsc_queue.hpp"

template <class T, class Mk> static int run(const char *name, Mk mk)
{
    int bad = 0;
    {   // read(count, ptr)
        deaod::spsc_queue<T, 16> q;
        T src[3] = { mk(0x11), mk(0x22), mk(0x33) };
        size_t w = q.write(3, src);
        T dst[3]; memset(dst, 0xEE, sizeof dst);
        size_t r = q.read(3, dst);
        int same = memcmp(dst, src, sizeof src) == 0;
        T rest; bool more = q.pop(rest);
        printf("%s read(count, ptr): wrote %zu, read returned %zu, dst equal to the written: %s, empty after: %s\n",
               name, w, r, same ? "yes" : "no", more ? "no" : "yes");
        bad += !same;
    }
    {   // read(beg, end)
        deaod::spsc_queue<T, 16> q;
        T src[3] = { mk(0x44), mk(0x55), mk(0x66) };
        q.write(3, src);
        T dst[3]; memset(dst, 0xEE, sizeof dst);
        size_t r = q.read(dst, dst + 3);
        int same = memcmp(dst, src, sizeof src) == 0;
        printf("%s read(beg, end): read returned %zu, dst equal to the written: %s\n", name, r, same ? "yes" : "no");
        bad += !same;
    }
    {   // the queue's content after a read: push 3, read 3 into a buffer of other values, push 3 more, pop them one by one
        deaod::spsc_queue<T, 16> q;
        T a[3] = { mk(0x01), mk(0x02), mk(0x03) };
        T other[3] = { mk(0xA1), mk(0xA2), mk(0xA3) };
        q.write(3, a);
        q.read(3, other);
        T b[3] = { mk(0x04), mk(0x05), mk(0x06) };
        q.write(3, b);
        T got[3]; int n = 0;
        while (n < 3 && q.pop(got[n])) n++;
        printf("%s after read: %d popped, equal to the second write: %s; the read's buffer now equal to the first write: %s\n",
               name, n, (n == 3 && memcmp(got, b, sizeof b) == 0) ? "yes" : "no", memcmp(other, a, sizeof a) == 0 ? "yes" : "no");
    }
    {   // pop one by one (the single-element call) for comparison
        deaod::spsc_queue<T, 16> q;
        T src[3] = { mk(0x77), mk(0x88), mk(0x99) };
        q.write(3, src);
        T d[3]; int n = 0;
        while (n < 3 && q.pop(d[n])) n++;
        printf("%s pop one by one: %d, equal: %s\n", name, n, (n == 3 && memcmp(d, src, sizeof src) == 0) ? "yes" : "no");
    }
    return bad;
}
struct W { uint32_t a; uint16_t b; uint8_t c[2]; };
int main()
{
    int bad = run<uint8_t>("uint8_t", [](uint8_t v) { return v; });
    bad += run<W>("struct W (8 bytes, trivially copyable)", [](uint8_t v) { W w; w.a = 0x01010101u * v; w.b = (uint16_t)(0x0101u * v); w.c[0] = w.c[1] = v; return w; });
    printf("failed comparisons: %d\n", bad);
    return bad ? 1 : 0;
}
