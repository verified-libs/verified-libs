/* The canonical text of a message's values (values.h): one line, fields in tag order, numbers in decimal, float and
 * double by their bits in hex, strings and bytes in hex, map entries sorted by key, an absent message or field as "-".
 * Written without printf so that the boards can use it too (vl_checksum hashes the same text, FNV-1a). host/cases.py
 * makes the same text from the reference's message (reference_text()). */
#include <string.h>
#include "values.h"

typedef struct { char *p; size_t n, cap; } buf;

static void put(buf *b, const char *s)
{
    for (; *s; s++) { if (b->n + 1 < b->cap) b->p[b->n] = *s; b->n++; }
}
static void put_u64(buf *b, uint64_t v)
{
    char t[21]; int i = 20; t[i] = 0;
    do { t[--i] = (char)('0' + v % 10); v /= 10; } while (v);
    put(b, t + i);
}
static void put_i64(buf *b, int64_t v)
{
    if (v < 0) { put(b, "-"); put_u64(b, (uint64_t)0 - (uint64_t)v); } else put_u64(b, (uint64_t)v);
}
static void put_hex(buf *b, uint64_t v, int digits)
{
    static const char h[] = "0123456789abcdef";
    char t[17]; t[digits] = 0;
    for (int i = digits - 1; i >= 0; i--) { t[i] = h[v & 15]; v >>= 4; }
    put(b, t);
}
static void put_bytes(buf *b, const vl_str *s)
{
    put(b, "<");
    for (unsigned i = 0; i < s->len && i < VL_STR; i++) put_hex(b, (uint8_t)s->s[i], 2);
    put(b, ">");
}
static void kv_i(buf *b, const char *k, int64_t v) { put(b, " "); put(b, k); put(b, "="); put_i64(b, v); }
static void kv_u(buf *b, const char *k, uint64_t v) { put(b, " "); put(b, k); put(b, "="); put_u64(b, v); }
static void kv_s(buf *b, const char *k, const vl_str *s) { put(b, " "); put(b, k); put(b, "="); put_bytes(b, s); }
static void put_point(buf *b, const vl_point *p) { put(b, "("); put_i64(b, p->x); put(b, ","); put_i64(b, p->y); put(b, ")"); }
static void put_levels(buf *b, uint8_t n, const uint32_t *l)
{
    put(b, " levels=[");
    for (unsigned i = 0; i < n && i < VL_LEVELS; i++) { if (i) put(b, ","); put_u64(b, l[i]); }
    put(b, "]");
}

static size_t format(char *out, size_t cap, unsigned msg, const vl_values *v)
{
    buf b = { out, 0, cap };
    switch (msg) {
    case VL_READING: {
        const vl_reading *r = &v->reading;
        uint32_t g; uint64_t o;
        memcpy(&g, &r->gain, 4); memcpy(&o, &r->offset, 8);
        put(&b, "reading");
        kv_i(&b, "temp", r->temp); kv_i(&b, "delta", r->delta); kv_u(&b, "uptime", r->uptime); kv_u(&b, "serial", r->serial);
        put(&b, " gain="); put_hex(&b, g, 8); put(&b, " offset="); put_hex(&b, o, 16);
        kv_u(&b, "ok", r->ok ? 1 : 0); kv_i(&b, "mode", r->mode);
        break;
    }
    case VL_CONFIG: {
        const vl_config *c = &v->config;
        put(&b, "config"); kv_s(&b, "name", &c->name); kv_s(&b, "key", &c->key); put_levels(&b, c->n_levels, c->levels);
        put(&b, " points=[");
        for (unsigned i = 0; i < c->n_points && i < VL_POINTS; i++) { if (i) put(&b, ","); put_point(&b, &c->points[i]); }
        put(&b, "]");
        break;
    }
    case VL_NESTED: {
        const vl_nested *n = &v->nested;
        put(&b, "nested middle=");
        if (!n->has_middle) put(&b, "-");
        else {
            put(&b, "{inner=");
            if (!n->has_inner) put(&b, "-");
            else { put(&b, "{id="); put_u64(&b, n->inner_id); put(&b, " tag="); put_bytes(&b, &n->tag); put(&b, "}"); }
            put(&b, " count="); put_u64(&b, n->count); put(&b, "}");
        }
        kv_i(&b, "stamp", n->stamp);
        break;
    }
    case VL_CHOICE: {
        const vl_choice *c = &v->choice;
        put(&b, "choice");
        if (c->which == 1) kv_u(&b, "number", c->number);
        else if (c->which == 2) kv_s(&b, "text", &c->text);
        else if (c->which == 3) { put(&b, " point="); put_point(&b, &c->point); }
        else put(&b, " -");
        break;
    }
    case VL_TABLE: {
        const vl_table *t = &v->table;
        unsigned n = t->n < VL_ENTRIES ? t->n : VL_ENTRIES, done = 0;
        uint64_t last = 0;
        put(&b, "table entries=[");
        while (done < n) {   /* in key order, without sorting the caller's values */
            unsigned best = n;
            for (unsigned i = 0; i < n; i++)
                if ((done == 0 || t->e[i].key > last) && (best == n || t->e[i].key < t->e[best].key)) best = i;
            if (best == n) break;
            if (done) put(&b, ",");
            put_u64(&b, t->e[best].key); put(&b, ":"); put_bytes(&b, &t->e[best].value);
            last = t->e[best].key; done++;
        }
        put(&b, "]");
        break;
    }
    case VL_READING2: {
        const vl_reading2 *r = &v->reading2;
        put(&b, "reading2"); kv_i(&b, "temp", r->temp); kv_i(&b, "delta", r->delta);
        put(&b, " uptime="); if (r->has_uptime) put_u64(&b, r->uptime); else put(&b, "-");
        kv_u(&b, "serial", r->serial); kv_u(&b, "ok", r->ok ? 1 : 0);
        break;
    }
    case VL_CONFIG2: {
        const vl_config2 *c = &v->config2;
        put(&b, "config2"); kv_s(&b, "name", &c->name);
        put(&b, " key="); if (c->has_key) put_bytes(&b, &c->key); else put(&b, "-");
        put_levels(&b, c->n_levels, c->levels);
        break;
    }
    default:
        put(&b, "?");
    }
    if (cap) out[b.n < cap ? b.n : cap - 1] = 0;
    return b.n;
}

void vl_print(FILE *f, unsigned msg, const vl_values *v)
{
    char line[1024];
    format(line, sizeof line, msg, v);
    fputs(line, f);
}

uint32_t vl_checksum(unsigned msg, const vl_values *v)
{
    char line[1024];
    size_t n = format(line, sizeof line, msg, v);
    uint32_t h = 2166136261u;
    for (size_t i = 0; i < n && i < sizeof line - 1; i++) { h ^= (uint8_t)line[i]; h *= 16777619u; }
    return h;
}
