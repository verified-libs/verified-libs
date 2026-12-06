/* The index wrap and configuration check: every configuration in the target
 * table (wrap_targets, generated per build by run.sh) is driven in one
 * context, past its index wraps, and every call is checked against a
 * reference FIFO of the capacity the library documents for it.
 *
 * The reference: write and read sequence numbers (64 bits; they never wrap
 * here). The byte at sequence s is val(s), a hash of s, so a byte lost,
 * repeated or out of place by any distance shows. Each call's answer must be
 * the model's: push/pop succeed exactly when there is room / an element;
 * a block call moves min(n, room) ('p') or all of n or nothing ('a'); a
 * zero-copy area is never larger than the room / the fill. Where a library's
 * capacity depends on where the reader is (wrap_target.cap_hi), the capacity
 * is a range: a push must succeed below the documented least and must fail at
 * the most it can hold; the bytes are checked as always.
 *
 * Phases per configuration:
 *   the boundary battery (below) at a series of start positions:
 *     - indices of 8 or 16 bits: every index start value (2^bits starts);
 *     - indices reduced modulo the storage: every slot position, several laps;
 *     - wider indices: a band of start positions just below and above each wrap,
 *       one of them at the wrap less the capacity, so that the one crossing of
 *       the wrap (per object) happens with the buffer full;
 *   the pump between the bands: block calls of varying size with the fill
 *     varying, every byte checked, up to and past 2^16 and 2^32 bytes.
 * The battery at a start position (empty buffer): pop from empty; fill to the
 * capacity one by one; push into full (single and block); one free; drain one
 * by one; pop from empty; one used; a block of the capacity in and out; a
 * block of capacity-1 then one of 2; the zero-copy calls where the adapter has
 * them. Every block call that starts away from slot 0 crosses the end of the
 * storage somewhere in the series.
 *
 * Usage: wrap [NAME-SUBSTRING ...]. Environment: WRAP_FAST=1 stops after 2^16
 * (a quick check of the harness; never a result of the wrap check).
 *
 * Built with AddressSanitizer and UBSan (run.sh FLAVOUR=asan) it is a run kind of its own, the sanitizer run, usually
 * in the fast form: its question is whether a sanitizer reports anything, not the wrap check's. A configuration that
 * runs to its end is "no sanitizer report", never "pass"; one a sanitizer stops is "sanitizer report". Its gate:
 * the references run without a report, every control it can reach is caught, and its own control, an out-of-bounds
 * write (mutants.c, wrap_mut_oob), is stopped by a sanitizer report. The controls of the 2^32 crossing cannot be
 * reached in the fast form: they are named and left out of its gate, and the 2^32 crossings are covered by the plain
 * and i386 full runs, not by the sanitizer runs.
 * Exit 1 if a configuration that must pass did not, or a control was not caught. */
#include "wrap.h"
#include <algorithm>
#include <cinttypes>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>

#if defined(__SANITIZE_ADDRESS__)
static const bool SAN = true;    /* a sanitizer build: the run kind "sanitizer" */
#else
static const bool SAN = false;
#endif

/* where a configuration's run is, shared with the parent: a run that crashes
   (a library writing or reading out of bounds) is reported with its phase */
struct Where { char phase[96]; uint64_t w, r; };
static Where *where;
static void mark(const char *phase, uint64_t w, uint64_t r)
{
    if (!where) return;
    snprintf(where->phase, sizeof where->phase, "%s", phase);
    where->w = w; where->r = r;
}

volatile uint32_t wrap_torn;

static inline uint8_t val(uint64_t s) { return (uint8_t)((s * 0x9E3779B97F4A7C15ull) >> 56); }

static uint64_t gcd(uint64_t a, uint64_t b) { while (b) { uint64_t t = a % b; a = b; b = t; } return a; }

struct Run {
    const wrap_target &t;
    const rb_adapter *a;
    uint64_t w = 0, r = 0, calls = 0;
    const char *phase = "start";
    bool bad = false;
    char msg[512] = "";
    std::vector<uint8_t> buf;

    explicit Run(const wrap_target &tt) : t(tt), a(tt.a), buf(std::max<uint32_t>(tt.cap, 2) + 2) {}
    uint64_t fill() const { return w - r; }
    uint64_t hi() const { return t.cap_hi ? t.cap_hi : t.cap; }
    uint64_t room() const { return fill() < t.cap ? t.cap - fill() : 0; }   /* the room it must have */

    void fail(const char *call, const char *what, uint64_t got, uint64_t want)
    {
        if (bad) return;
        bad = true;
        snprintf(msg, sizeof msg,
                 "%s: %s at write count %" PRIu64 ", read count %" PRIu64 " (fill %" PRIu64 "): %s %" PRIu64
                 ", the model %" PRIu64,
                 phase, call, w, r, fill(), what, got, want);
    }
    void torn(const char *call)
    {
        if (wrap_torn) { fail(call, "element not as pushed in every byte", wrap_torn, 0); wrap_torn = 0; }
    }

    bool push1()
    {
        calls++;
        bool want = fill() < t.cap, may = fill() < hi();
        uint32_t ok = a->push(val(w), 0);
        if ((ok != 0) != want && !(ok && may)) { fail("push", "answer", ok != 0, want); return false; }
        if (ok) w++;
        return ok;
    }
    bool pop1()
    {
        calls++;
        bool want = fill() > 0;
        uint8_t b = (uint8_t)~val(r);
        uint32_t ok = a->pop((uintptr_t)&b, 0);
        if ((ok != 0) != want) { fail("pop", "answer", ok != 0, want); return false; }
        torn("pop");
        if (ok) {
            if (b != val(r)) fail("pop", "byte", b, val(r));
            r++;
        }
        return ok;
    }
    uint32_t pushn(uint32_t n)
    {
        calls++;
        if (buf.size() < n) buf.resize(n);
        for (uint32_t i = 0; i < n; i++) buf[i] = val(w + i);
        uint64_t rm = room();
        uint32_t want = t.block == 'p' ? (uint32_t)std::min<uint64_t>(n, rm) : (n <= rm ? n : 0);
        uint32_t most = t.cap_hi ? (uint32_t)std::min<uint64_t>(n, hi() - fill()) : want;   /* 'p' only */
        uint32_t got = a->push_n((uintptr_t)buf.data(), n);
        if (got < want || got > most) { fail("push_n", "count", got, want); return 0; }
        w += got;
        return got;
    }
    uint32_t popn(uint32_t n)
    {
        calls++;
        if (buf.size() < n) buf.resize(n);
        uint64_t f = fill();
        uint32_t want = t.block == 'p' ? (uint32_t)std::min<uint64_t>(n, f) : (n <= f ? n : 0);
        uint32_t got = a->pop_n((uintptr_t)buf.data(), n);
        if (got != want) { fail("pop_n", "count", got, want); return 0; }
        torn("pop_n");
        for (uint32_t i = 0; i < got && !bad; i++)
            if (buf[i] != val(r + i)) { r += i; fail("pop_n", "byte", buf[i], val(r)); return 0; }
        r += got;
        return got;
    }
    /* zero-copy: an area no larger than asked, than the room / the fill */
    uint32_t wr(uint32_t max)
    {
        calls++;
        uint8_t *p = nullptr;
        uint32_t k = a->dma_wr_acquire((uintptr_t)&p, max);
        if (k > std::min<uint64_t>(max, room())) { fail("write acquire", "area", k, std::min<uint64_t>(max, room())); return 0; }
        for (uint32_t i = 0; i < k; i++) p[i] = val(w + i);
        uint32_t c = a->dma_wr_commit(k, 0);
        if (c != k) { fail("write commit", "count", c, k); return 0; }
        w += k;
        return k;
    }
    uint32_t rd(uint32_t max)
    {
        calls++;
        const uint8_t *p = nullptr;
        uint32_t k = a->dma_rd_acquire((uintptr_t)&p, max);
        if (k > std::min<uint64_t>(max, fill())) { fail("read acquire", "area", k, std::min<uint64_t>(max, fill())); return 0; }
        for (uint32_t i = 0; i < k; i++)
            if (p[i] != val(r + i)) { r += i; fail("read area", "byte", p[i], val(r)); return 0; }
        uint32_t c = a->dma_rd_release(k, 0);
        if (c != k) { fail("read release", "count", c, k); return 0; }
        r += k;
        return k;
    }
    /* a block call with a count near SIZE_MAX: clamped to the room / the fill ('p') or refused ('a').
       The buffers hold the bytes the model allows plus 16: a call may look at the next byte before it
       finds no room (a loop of single calls does), and the caller owns n bytes anyway; an access
       further out (a count that overflowed in a size computation) is out of bounds for ASan */
    void huge_calls()
    {
        const uintptr_t ns[] = { UINTPTR_MAX, UINTPTR_MAX / 4 + 1, (uintptr_t)1 << 31 };
        for (uintptr_t n : ns) {
            if (bad) return;
            calls++;
            uint64_t rm = room();
            std::vector<uint8_t> b(rm + 16);
            for (uint64_t i = 0; i < rm; i++) b[i] = val(w + i);
            uint64_t want = t.block == 'p' ? rm : 0;
            uint32_t got = a->push_n((uintptr_t)b.data(), n);
            if (got != want) { fail("push_n (huge count)", "count", got, want); return; }
            w += got;
            calls++;
            uint64_t f = fill();
            std::vector<uint8_t> d(f + 16);
            want = t.block == 'p' ? f : 0;
            got = a->pop_n((uintptr_t)d.data(), n);
            if (got != want) { fail("pop_n (huge count)", "count", got, want); return; }
            for (uint32_t i = 0; i < got; i++)
                if (d[i] != val(r + i)) { r += i; fail("pop_n (huge count)", "byte", d[i], val(r)); return; }
            r += got;
        }
    }
    void queries(const char *where)
    {
        const wrap_extra *x = t.x;
        if (!x || bad) return;
        if (x->size) { calls++; uint32_t v = x->size(0, 0); if (v != fill()) fail(where, "size()", v, fill()); }
        if (x->room) { calls++; uint32_t v = x->room(0, 0); if (v != room()) fail(where, "room()", v, room()); }
        if (x->alive) {
            /* a library constructs every slot up front (the count stays the same) or constructs
               on push and destroys on pop (the count less the fill stays the same): one of the
               two must hold at every check, the same one throughout */
            long n = x->alive(), d = n - (long)fill();
            if (!have_alive) { alive0 = d; alive_n0 = n; have_alive = true; }
            if (n != alive_n0) upfront = false;
            if (d != alive0) placed = false;
            if (!upfront && !placed) fail(where, "elements alive", (uint64_t)n, (uint64_t)alive_n0);
        }
    }
    bool have_alive = false, upfront = true, placed = true;
    long alive0 = 0, alive_n0 = 0;
    void peek_skip()
    {
        const wrap_extra *x = t.x;
        if (!x || bad) return;
        if (x->peek_n) {
            calls++;
            uint64_t f = fill();
            uint32_t n = t.cap;
            uint32_t want = t.block == 'p' ? (uint32_t)std::min<uint64_t>(n, f) : (n <= f ? n : 0);
            if (buf.size() < n) buf.resize(n);
            uint32_t got = x->peek_n((uintptr_t)buf.data(), n);
            if (got != want) { fail("peek_n", "count", got, want); return; }
            for (uint32_t i = 0; i < got; i++)
                if (buf[i] != val(r + i)) { fail("peek_n", "byte", buf[i], val(r + i)); return; }
            queries("after peek_n");
        }
        if (x->skip_n && fill()) {
            calls++;
            uint32_t n = (uint32_t)(fill() + 1) / 2;
            uint32_t got = x->skip_n(n, 0);
            if (got != n) { fail("skip_n", "count", got, n); return; }
            r += got;
            queries("after skip_n");
        }
    }
    /* The overwrite mode: from full, 2C + 3 single overwrites without a read (the write index goes twice
       round a 2C index space, as a library that counts in [0, 2C) must survive), then the same range again
       in blocks where the library has a block overwrite. Every battery for C <= 1024; above that every
       64th battery, the others C + 3 from full (the run time). */
    uint64_t ow_batteries = 0;
    void overwrite()
    {
        const wrap_extra *x = t.x;
        if (!x || (!x->push_over && !x->push_over_n) || bad) return;
        while (fill() < t.cap && !bad) push1();
        if (bad) return;
        bool longer = t.cap <= 1024 || ow_batteries % 64 == 0;
        ow_batteries++;
        uint64_t total = longer ? 2ull * t.cap + 3 : (uint64_t)t.cap + 3;
        if (x->push_over) {
            for (uint64_t i = 0; i < total && !bad; i++) {
                calls++;
                if (fill() == t.cap) r++;   /* the oldest is dropped */
                uint32_t ok = x->push_over(val(w), 0);
                if (!ok) { fail("overwrite push", "answer", 0, 1); return; }
                w++;
                queries("after overwrite");   /* after each one: a count that wraps shows between C and 2C */
            }
        }
        if (x->push_over_n && !bad) {
            while (fill() < t.cap && !bad) push1();
            /* blocks of C/3 + 1, then one of C + 1 (more than the buffer holds) */
            uint64_t done = 0;
            uint32_t k = t.cap / 3 + 1;
            while (done < total && !bad) {
                uint32_t n = done + k >= total ? t.cap + 1 : k;
                calls++;
                if (buf.size() < n) buf.resize(n);
                for (uint32_t i = 0; i < n; i++) buf[i] = val(w + i);
                uint32_t got = x->push_over_n((uintptr_t)buf.data(), n);
                if (got != n) { fail("overwrite push_n", "count", got, n); return; }
                w += n;
                if (fill() > t.cap) r = w - t.cap;   /* the oldest are dropped */
                done += n;
                queries("after block overwrite");
            }
        }
        drain();
    }
    void drain()
    {
        for (int i = 0; i < 4 && fill() && !bad; i++) popn(t.cap);
        while (fill() && !bad) pop1();
    }

    void battery()
    {
        uint32_t C = t.cap;
        mark(phase, w, r);
        queries("empty");
        pop1();                                     /* pop from empty */
        popn(1);
        pushn(0); popn(0);                          /* zero-length calls change nothing */
        for (uint32_t i = 0; i < C && !bad; i++) push1();   /* fill one by one */
        queries("full");
        push1();                                    /* push into full */
        pushn(1);
        pushn(0); popn(0);
        pop1(); push1(); push1();                   /* one free, then full again */
        for (uint32_t i = 0; i < C && !bad; i++) pop1();    /* drain one by one */
        pop1();
        push1(); queries("one used"); peek_skip(); popn(C);   /* one used */
        pushn(C); popn(C);                          /* a block of the capacity */
        if (C >= 2) { pushn(C - 1); queries("one free"); peek_skip(); pushn(2); popn(C); }
        if (t.huge && !t.cap_hi) { pushn(C / 2 + 1); huge_calls(); drain(); }
        overwrite();
        if (a->dma_wr_acquire && !bad) {
            uint32_t got = 0;
            for (int i = 0; i < 3 && !bad; i++) got += wr(C);
            if (!got && !bad) fail("write acquire", "no area on an empty buffer, three times", 0, 1);
            for (int i = 0; i < 3 && fill() && !bad; i++) rd(C);
        }
        drain();
        queries("drained");
    }

    /* a crossing at fill level (k, m), from empty at the position X - k: the write of X with
       k unread elements before it, then, once those k are read, the read of X with m in the
       buffer (X and m - 1 behind it); the counts are checked on both sides of both */
    void cross(uint32_t k, uint32_t m)
    {
        mark(phase, w, r);
        for (uint32_t i = 0; i < k && !bad; i++) push1();
        queries("before the write crossing");
        push1();
        queries("after the write crossing");
        for (uint32_t i = 0; i < k && !bad; i++) pop1();
        for (uint32_t i = 1; i < m && !bad; i++) push1();
        queries("before the read crossing");
        pop1();
        queries("after the read crossing");
        drain();
    }
    /* from empty at position w to empty at position `to` (>= w), every byte checked */
    void advance(uint64_t to)
    {
        uint64_t i = 0;
        while (w < to && !bad) {
            uint32_t n = (uint32_t)std::min<uint64_t>(t.cap, to - w);
            pushn(n);
            popn(n);
            i++;
        }
    }
    /* block calls of varying size with a varying fill, up to `to` */
    void pump(uint64_t to)
    {
        mark(phase, w, r);
        uint64_t i = 0;
        uint32_t C = t.cap;
        while (w + C < to && !bad) {
            uint32_t pa = 1 + (uint32_t)((i * 7) % C), pb = 1 + (uint32_t)((i * 5 + 3) % C);
            if (t.block == 'a') pa = (uint32_t)std::min<uint64_t>(pa, room() ? room() : 1);
            pushn(pa);
            if (t.block == 'a') pb = (uint32_t)std::min<uint64_t>(pb, fill() ? fill() : 1);
            popn(pb);
            i++;
        }
        drain();
        advance(to);
    }
};

/* the step between two start positions: more than one battery moves, and
 * coprime with 2 and with every likely storage size (C, C+1, C+2), so the
 * starts meet every residue of a power of two and every slot position */
static uint64_t step_of(uint32_t C)
{
    uint64_t q = 8ull * C + 8, m = 2ull * C * (C + 1) * (C + 2);
    while (gcd(q, m) != 1) q++;
    return q;
}

struct Result { uint64_t starts = 0, crossings = 0; int levels = 0; std::vector<const char *> wraps; };

static void sweep(Run &R, uint64_t from, uint64_t count, uint64_t q, Result &res)
{
    if (R.w > from) from = R.w;
    R.advance(from);
    for (uint64_t i = 0; i < count && !R.bad; i++) {
        R.battery();
        res.starts++;
        R.advance(from + (i + 1) * q);
    }
}

/* what a configuration's run reports to the parent (shared memory) */
struct Slot { Where where; char out[1024]; int unexpected, caught_where_expected, done; };

/* one configuration; returns 1 if the result is not the expected one */
static int run_one(const wrap_target &t, bool fast, Slot *sl)
{
        int unexpected = 0;
        if (t.cap_hi && (t.block != 'p' || t.cap_hi < t.cap || t.a->dma_wr_acquire || t.a->dma_rd_acquire ||
                         (t.x && (t.x->room || t.x->peek_n || t.x->push_over || t.x->push_over_n)))) {
            /* a capacity range has no exact room, area or overwrite to check against */
            fprintf(stderr, "%s: cap_hi with a call the range does not model\n", t.name);
            exit(2);
        }
        Run R(t);
        Result res;
        t.a->reset();
        wrap_torn = 0;
        uint32_t C = t.cap;
        uint64_t q = step_of(C);
        /* a band: start positions around a wrap point, every slot position at least twice
           where that stays within about 2^27 bytes, else as many as fit */
        uint64_t band = std::max<uint64_t>(8, std::min<uint64_t>(2ull * (C + 2), (1ull << 27) / q));
        const char *style;
        R.phase = "starts from 0";
        /* about 2^31 bytes of batteries at most per series of starts */
        const uint64_t budget = (1ull << 31) / q;
        if ((t.idx_bits == 8 || t.idx_bits == 16) && (1ull << t.idx_bits) <= budget) {
            style = t.idx_bits == 8 ? "every 8-bit start value" : "every 16-bit start value";
            sweep(R, 0, std::max<uint64_t>(1ull << t.idx_bits, 2ull * (C + 2)), q, res);
        } else if (t.idx_bits == 0 && 2ull * (C + 2) + 8 <= budget) {
            style = "every slot position";
            sweep(R, 0, 2ull * (C + 2) + 8, q, res);
        } else if (t.idx_bits == 0 || t.idx_bits == 8 || t.idx_bits == 16) {
            style = "spread slot positions";   /* the step q is coprime with the storage: the starts spread over it */
            sweep(R, 0, std::max<uint64_t>(budget, 16), q, res);
        } else {
            style = "bands around the wraps";
            sweep(R, 0, band, q, res);
        }
        res.wraps.push_back("start");
        uint64_t marks[] = { 1ull << 8, 1ull << 16, 1ull << 32 };
        const char *mark_names[] = { "2^8", "2^16", "2^32" };
        /* the fill levels at a crossing: the write of the position at the wrap with k unread
           elements before it, then (the k read) its read with m elements in the buffer */
        struct Level { const char *name; int64_t k, m; };
        const Level levels[] = { { "empty", 0, 1 }, { "one", 1, 2 }, { "C-1", (int64_t)C - 2, (int64_t)C - 1 },
                                 { "full", (int64_t)C - 1, (int64_t)C } };
        for (int m = 0; m < 3 && !R.bad; m++) {
            if (fast && m == 2) break;
            uint64_t W = marks[m];
            char ph[96];
            /* a band of starts below the wrap that ends before it: the counters cross a wrap
               point once per lap, and these crossings are the level crossings below */
            uint64_t lo = W > (band + 2) * q ? W - (band + 2) * q : 0;
            if (R.w < lo) {
                snprintf(ph, sizeof ph, "pump to %s", mark_names[m]);
                R.phase = strdup(ph);
                R.pump(lo);
            }
            if (R.w + 3 * q <= W) {
                snprintf(ph, sizeof ph, "band below %s", mark_names[m]);
                R.phase = strdup(ph);
                sweep(R, R.w, std::min<uint64_t>(band, (W - 2 * q - R.w) / q), q, res);
            }
            /* one crossing per level, at this and the next multiples of W (each a wrap of a
               counter of that width), in rising fill */
            int64_t seen[4][2]; int ns = 0;
            for (const Level &L : levels) {
                if (R.bad) break;
                if (L.k < 0 || L.k > (int64_t)C - 1 || L.m < 1 || L.m > (int64_t)C) continue;
                bool dup = false;
                for (int i = 0; i < ns; i++) dup |= seen[i][0] == L.k && seen[i][1] == L.m;
                if (dup) continue;
                seen[ns][0] = L.k; seen[ns][1] = L.m; ns++;
                uint64_t X = (R.w + (uint64_t)L.k + W - 1) / W * W;
                snprintf(ph, sizeof ph, "pump to a multiple of %s", mark_names[m]);
                R.phase = strdup(ph);
                if (R.w < X - (uint64_t)L.k) R.pump(X - (uint64_t)L.k);
                snprintf(ph, sizeof ph, "crossing %s, level %s", mark_names[m], L.name);
                R.phase = strdup(ph);
                R.cross((uint32_t)L.k, (uint32_t)L.m);
                res.crossings++;
            }
            res.levels = ns;
            snprintf(ph, sizeof ph, "band above %s", mark_names[m]);
            R.phase = strdup(ph);
            if (!R.bad && R.w < W + band * q) sweep(R, R.w, band, q, res);
            if (!R.bad) res.wraps.push_back(mark_names[m]);
        }
        if (!R.bad && !fast) { R.phase = "pump past 2^32"; R.pump(R.w + (1ull << 20)); }
        /* clear (or init) on a used buffer at every slot position, then the battery */
        Run R2(t);
        if (!R.bad) {
            t.a->reset();
            R2.phase = "clear at every slot position";
            for (uint64_t i = 0; i < std::min<uint64_t>(2ull * (C + 2) + 8, std::max<uint64_t>(16, (1ull << 30) / q)) && !R2.bad; i++) {
                uint32_t k = (uint32_t)(i % (C + 1));
                if (k) R2.pushn(k);
                R2.calls++;
                if (t.x && t.x->clear && (i & 1)) t.x->clear(); else t.a->reset();
                R2.r = R2.w;   /* everything in it is gone */
                R2.queries("after clear");
                R2.pop1();
                R2.battery();
                res.starts++;
                R2.advance(R2.w + q);
            }
        }
        /* an object never initialised, where the library documents static zero-init */
        wrap_target t3 = t;
        if (t.x && t.x->fresh) { t3.a = t.x->fresh; t3.x = nullptr; }   /* its optional calls are the first object's */
        Run R3(t3);
        if (!R.bad && !R2.bad && t.x && t.x->fresh) {
            R3.phase = "static object without init";
            for (uint64_t i = 0; i < std::min<uint64_t>(2ull * (C + 2), std::max<uint64_t>(16, (1ull << 30) / q)) && !R3.bad; i++) { R3.battery(); R3.advance(R3.w + q); }
        }
        Run &E = R.bad ? R : R2.bad ? R2 : R3;
        R.calls += R2.calls + R3.calls;
        bool passed = !E.bad;
        /* a sanitizer build (the run kind "sanitizer"): a row that runs to its end has no sanitizer report; it is never
           called a pass of the wrap check */
        const char *verdict = t.expect ? (passed ? (SAN ? "no sanitizer report" : "pass") : "FAIL") : (passed ? "NOT CAUGHT" : "caught");
        if (passed != (t.expect != 0)) unexpected++;
        int o = snprintf(sl->out, sizeof sl->out,
                         "%-58s cap %6u  %-24s %8" PRIu64 " starts  %2" PRIu64 " crossings at %d levels  %12" PRIu64
                         " calls  %12" PRIu64 " bytes  %s%s\n",
                         t.name, C, style, res.starts, res.crossings, res.levels, R.calls, R.w, verdict, fast ? " (fast)" : "");
        if (E.bad && o > 0 && (size_t)o < sizeof sl->out) snprintf(sl->out + o, sizeof sl->out - o, "    first: %s\n", E.msg);
        sl->caught_where_expected = !passed && (!t.catch_in || strstr(E.msg, t.catch_in));
        return unexpected;
}

/* The configurations run in forked children, WRAP_JOBS at a time (default 1); the
 * lines come out in table order. The gate: a configuration is reported as "pass"
 * only if, in the same run, the reference passed and every control was caught
 * (where a control names the phase that must catch it, in that phase). */
int main(int argc, char **argv)
{
    bool fast = getenv("WRAP_FAST") && *getenv("WRAP_FAST") == '1';
    int jobs = getenv("WRAP_JOBS") ? atoi(getenv("WRAP_JOBS")) : 1;
    if (jobs < 1) jobs = 1;
    std::vector<wrap_target> all, sel;
    wrap_collect(all);
    for (const wrap_target &t : all) {
        bool hit = argc <= 1;
        for (int i = 1; i < argc; i++) hit |= strstr(t.name, argv[i]) != nullptr;
        if (hit) sel.push_back(t);
    }
    if (sel.empty()) { fprintf(stderr, "no configuration matches\n"); return 2; }
    size_t n = sel.size();
    Slot *slots = (Slot *)mmap(nullptr, n * sizeof(Slot), PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    if (slots == MAP_FAILED) { perror("mmap"); return 2; }
    memset(slots, 0, n * sizeof(Slot));
    std::vector<pid_t> pids(n, 0);
    size_t next = 0, printed = 0;
    int running = 0;
    while (printed < n) {
        while (running < jobs && next < n) {
            size_t i = next++;
            snprintf(slots[i].where.phase, sizeof slots[i].where.phase, "start");
            fflush(stdout);
            pid_t pid = fork();
            if (pid < 0) { perror("fork"); return 2; }
            if (pid == 0) { where = &slots[i].where; _exit(run_one(sel[i], fast, &slots[i])); }
            pids[i] = pid;
            running++;
        }
        int st = 0;
        pid_t pid = wait(&st);
        if (pid < 0) { perror("wait"); return 2; }
        running--;
        size_t i = 0;
        while (i < n && pids[i] != pid) i++;
        if (i == n) continue;
        Slot &sl = slots[i];
        const wrap_target &t = sel[i];
        if (WIFEXITED(st) && WEXITSTATUS(st) <= 1) {
            sl.unexpected = WEXITSTATUS(st);
            if (t.catch_in && !strcmp(t.catch_in, "sanitizer report")) sl.caught_where_expected = 0;   /* ran to its end */
        } else {
            /* the run ended abnormally: a crash, or a sanitizer's report (run.sh: ASan exit code 86, UBSan 87) */
            bool rep = WIFEXITED(st) && (WEXITSTATUS(st) == 86 || WEXITSTATUS(st) == 87);
            sl.unexpected = t.expect ? 1 : 0;
            sl.caught_where_expected = t.catch_in && !strcmp(t.catch_in, "sanitizer report") ? rep
                                       : !t.catch_in || strstr(sl.where.phase, t.catch_in);
            snprintf(sl.out, sizeof sl.out,
                     "%-58s cap %6u  ended abnormally (%s %d) in %s at write count %" PRIu64 ", read count %" PRIu64 "  %s\n",
                     t.name, t.cap, WIFSIGNALED(st) ? "signal" : "exit", WIFSIGNALED(st) ? WTERMSIG(st) : WEXITSTATUS(st),
                     sl.where.phase, sl.where.w, sl.where.r, t.expect ? (rep ? "sanitizer report" : "FAIL") : "caught");
        }
        sl.done = 1;
        while (printed < n && slots[printed].done) { fputs(slots[printed].out, stdout); fflush(stdout); printed++; }
    }
    /* the gate. A sanitizer run in the fast form (2^16) cannot reach a control of the 2^32 crossing: such a control
       is left out of its gate and named; the 2^32 crossings are the plain and i386 full runs' (README.md) */
    int unexpected = 0, controls = 0, refs = 0, gate_ok = 1, unreachable = 0;
    for (size_t i = 0; i < n; i++) {
        unexpected += slots[i].unexpected;
        if (strncmp(sel[i].name, "control: ", 9) && strncmp(sel[i].name, "held control: ", 14)) continue;
        if (SAN && fast && sel[i].catch_in && strstr(sel[i].catch_in, "2^32")) {
            unreachable++;
            unexpected -= slots[i].unexpected;   /* its "NOT CAUGHT (fast)" is expected in this form: not counted in the exit status */
            printf("gate: %s is not reachable in the fast form: left to the plain and i386 full runs\n", sel[i].name);
            continue;
        }
        controls++;
        refs += sel[i].expect != 0;
        if (slots[i].unexpected) gate_ok = 0;
        if (!sel[i].expect && !slots[i].caught_where_expected) {
            gate_ok = 0;
            printf("gate: %s was not caught in \"%s\"\n", sel[i].name, sel[i].catch_in ? sel[i].catch_in : "any phase");
        }
    }
    /* every control of this build must have run: a run that leaves one out has no gate */
    int all_controls = 0;
    for (const wrap_target &t : all) all_controls += !strncmp(t.name, "control: ", 9) || !strncmp(t.name, "held control: ", 14);
    if (controls + unreachable < all_controls) {
        gate_ok = 0;
        printf("gate: %d of the build's %d controls ran\n", controls + unreachable, all_controls);
    }
    int lib = 0;
    for (const wrap_target &t : sel) lib += strncmp(t.name, "control: ", 9) && strncmp(t.name, "held control: ", 14);
    if (lib && SAN && (!gate_ok || !controls))
        printf("sanitizer gate NOT met (%d controls in this run): no configuration above is reported as without a sanitizer report\n", controls);
    else if (lib && SAN)
        printf("sanitizer gate met: the %s ran without a sanitizer report, and all %d mutants%s were caught where they must be, "
               "the sanitizer control by a sanitizer report%s\n", refs == 1 ? "reference" : "references", controls - refs,
               fast ? " reachable in the fast form" : "", unreachable ? "; the 2^32 crossings: the plain and i386 full runs" : "");
    else if (lib && (!gate_ok || !controls))
        printf("gate NOT met (%d controls in this run): no configuration above is reported as a pass\n", controls);
    else if (lib)
        printf("gate met: the %s passed, and all %d mutants were caught where they must be\n",
               refs == 1 ? "reference" : "references", controls - refs);
    return unexpected || (lib && (!gate_ok || !controls)) ? 1 : 0;
}
