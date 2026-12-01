/* The boards' checksum of a message's values (values.h), in place of the canonical text's (values.c vl_checksum): FNV-1a
 * over the same fields, in the same order, under the same conditions as the text (values.c format()), each written as
 * fixed-width bytes, little endian, instead of decimal or hex:
 *   the message's index (1 byte); an int32, uint32, float (its bits) 4 bytes; an int64, uint64, double (its bits)
 *   8 bytes; a bool 1 byte (0 or 1); a string or bytes its length (1 byte, at most VL_STR) and the bytes; a repeated
 *   field its count (1 byte, at most the canonical form's) and the items; a presence or oneof case 1 byte, then the
 *   field only where the text prints it; the map's entries in key order with a key printed once (the text's walk),
 *   each behind a 1, and a 0 at the end.
 * So two values give the same bytes exactly when they give the same text, and this checksum equals another exactly when
 * the text's does, but for FNV collisions (the host check: bench/hostrun.sh, every case of every library). The text
 * stays on the host (values.c): the host tests print it. bench/vectors.py computes the same checksum in Python
 * (bsum()) from the reference's message; vectors_check.c checks the two agree for every case. */
#include <string.h>
#include "bsum.h"

typedef struct { uint32_t h; } fnv;

static void b8(fnv *f, uint8_t x) { f->h ^= x; f->h *= 16777619u; }
static void b32(fnv *f, uint32_t x) { for (int i = 0; i < 4; i++) { b8(f, (uint8_t)x); x >>= 8; } }
static void b64(fnv *f, uint64_t x) { b32(f, (uint32_t)x); b32(f, (uint32_t)(x >> 32)); }
static void bstr(fnv *f, const vl_str *s)
{
    unsigned n = s->len < VL_STR ? s->len : VL_STR;
    b8(f, (uint8_t)n);
    for (unsigned i = 0; i < n; i++) b8(f, (uint8_t)s->s[i]);
}
static void blevels(fnv *f, uint8_t n_levels, const uint32_t *l)
{
    unsigned n = n_levels < VL_LEVELS ? n_levels : VL_LEVELS;
    b8(f, (uint8_t)n);
    for (unsigned i = 0; i < n; i++) b32(f, l[i]);
}

uint32_t vl_bsum(unsigned msg, const vl_values *v)
{
    fnv f = { 2166136261u };
    b8(&f, (uint8_t)msg);
    switch (msg) {
    case VL_READING: {
        const vl_reading *r = &v->reading;
        uint32_t g; uint64_t o;
        memcpy(&g, &r->gain, 4); memcpy(&o, &r->offset, 8);
        b32(&f, (uint32_t)r->temp); b32(&f, (uint32_t)r->delta); b64(&f, r->uptime); b32(&f, r->serial);
        b32(&f, g); b64(&f, o); b8(&f, r->ok ? 1 : 0); b32(&f, (uint32_t)r->mode);
        break;
    }
    case VL_CONFIG: {
        const vl_config *c = &v->config;
        unsigned n = c->n_points < VL_POINTS ? c->n_points : VL_POINTS;
        bstr(&f, &c->name); bstr(&f, &c->key); blevels(&f, c->n_levels, c->levels);
        b8(&f, (uint8_t)n);
        for (unsigned i = 0; i < n; i++) { b32(&f, (uint32_t)c->points[i].x); b32(&f, (uint32_t)c->points[i].y); }
        break;
    }
    case VL_NESTED: {
        const vl_nested *n = &v->nested;
        b8(&f, n->has_middle ? 1 : 0);
        if (n->has_middle) {
            b8(&f, n->has_inner ? 1 : 0);
            if (n->has_inner) { b32(&f, n->inner_id); bstr(&f, &n->tag); }
            b32(&f, n->count);
        }
        b64(&f, (uint64_t)n->stamp);
        break;
    }
    case VL_CHOICE: {
        const vl_choice *c = &v->choice;
        uint8_t w = c->which >= 1 && c->which <= 3 ? c->which : 0;
        b8(&f, w);
        if (w == 1) b32(&f, c->number);
        else if (w == 2) bstr(&f, &c->text);
        else if (w == 3) { b32(&f, (uint32_t)c->point.x); b32(&f, (uint32_t)c->point.y); }
        break;
    }
    case VL_TABLE: {
        const vl_table *t = &v->table;
        unsigned n = t->n < VL_ENTRIES ? t->n : VL_ENTRIES, done = 0;
        uint64_t last = 0;
        while (done < n) {   /* values.c format(): in key order, a key once */
            unsigned best = n;
            for (unsigned i = 0; i < n; i++)
                if ((done == 0 || t->e[i].key > last) && (best == n || t->e[i].key < t->e[best].key)) best = i;
            if (best == n) break;
            b8(&f, 1); b32(&f, t->e[best].key); bstr(&f, &t->e[best].value);
            last = t->e[best].key; done++;
        }
        b8(&f, 0);
        break;
    }
    case VL_READING2: {
        const vl_reading2 *r = &v->reading2;
        b32(&f, (uint32_t)r->temp); b32(&f, (uint32_t)r->delta);
        b8(&f, r->has_uptime ? 1 : 0);
        if (r->has_uptime) b64(&f, r->uptime);
        b32(&f, r->serial); b8(&f, r->ok ? 1 : 0);
        break;
    }
    case VL_CONFIG2: {
        const vl_config2 *c = &v->config2;
        bstr(&f, &c->name);
        b8(&f, c->has_key ? 1 : 0);
        if (c->has_key) bstr(&f, &c->key);
        blevels(&f, c->n_levels, c->levels);
        break;
    }
    default:
        b8(&f, 0xFF);
    }
    return f.h;
}
