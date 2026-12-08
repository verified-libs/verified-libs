// MicroPB (C++) (v0.5.2, libs.lock) for the proto3 part of the message set (M1-M5; it has no proto2): fixed
// capacities from options/micropb_cpp/*.options (pb::string<32>, pb::bytes<32>, pb::repeated, pb::map), no views
// into the input and no scratch memory. The generated headers (vl.pb.hpp, vl_table.pb.hpp) are made in the toolchain
// image by protoc-gen-micropb (gen/protoc-gen-micropb) and never committed. Errors: pb::encode and pb::decode return
// std::expected<size_t, pb::error>; the adapter returns 1 + the pb::error value (BUFFER_TOO_SMALL is 0 there).
#include <cstring>
#include <span>
#include <micropb/micropb.hpp>
#include "vl.pb.hpp"
#include "vl_table.pb.hpp"
extern "C" {
#include "codec.h"
}

namespace {

vl::Reading s_reading;
vl::Config s_config;
vl::Nested s_nested;
vl::Choice s_choice;
vl::Table s_table;

template <typename S>
void from_str(vl_str* dst, const S& s) {
    size_t n = s.size() < VL_STR ? s.size() : VL_STR;
    std::memcpy(dst->s, s.data(), n);
    dst->len = static_cast<uint8_t>(n);
}
std::string_view sv(const vl_str& s) { return std::string_view(s.s, s.len); }

int load(unsigned msg, const vl_values* v) {
    switch (msg) {
    case VL_READING: {
        const vl_reading& r = v->reading;
        s_reading = vl::Reading{ r.temp, r.delta, r.uptime, r.serial, r.gain, r.offset, r.ok != 0,
                                 static_cast<vl::Mode>(r.mode) };
        return 0;
    }
    case VL_CONFIG: {
        const vl_config& c = v->config;
        s_config = vl::Config{};
        if (!s_config.name.assign(sv(c.name))) return 1;
        if (!s_config.key.assign(std::span<const uint8_t>(reinterpret_cast<const uint8_t*>(c.key.s), c.key.len))) return 1;
        for (unsigned i = 0; i < c.n_levels; i++) if (!s_config.levels.push_back(c.levels[i])) return 1;
        for (unsigned i = 0; i < c.n_points; i++) if (!s_config.points.push_back(vl::Point{ c.points[i].x, c.points[i].y })) return 1;
        return 0;
    }
    case VL_NESTED: {
        const vl_nested& n = v->nested;
        s_nested = vl::Nested{};
        if (n.has_middle) {
            vl::Middle& m = s_nested.middle.emplace();
            if (n.has_inner) {
                vl::Inner& in = m.inner.emplace();
                in.id = n.inner_id;
                if (!in.tag.assign(sv(n.tag))) return 1;
            }
            m.count = n.count;
        }
        s_nested.stamp = n.stamp;
        return 0;
    }
    case VL_CHOICE: {
        const vl_choice& c = v->choice;
        s_choice = vl::Choice{};
        if (c.which == 1) s_choice.value.emplace<1>(c.number);
        else if (c.which == 2) { if (!s_choice.value.emplace<2>().assign(sv(c.text))) return 1; }
        else if (c.which == 3) s_choice.value.emplace<3>(vl::Point{ c.point.x, c.point.y });
        return 0;
    }
    case VL_TABLE: {
        const vl_table& t = v->table;
        s_table = vl::Table{};
        for (unsigned i = 0; i < t.n; i++) {
            pb::string<32> val;
            if (!val.assign(sv(t.e[i].value)) || !s_table.entries.insert_or_assign(t.e[i].key, val)) return 1;
        }
        return 0;
    }
    }
    return 1;
}

template <typename M>
int enc(const M& m, uint8_t* out, size_t cap, size_t* len) {
    auto r = pb::encode(m, std::span<uint8_t>(out, cap));
    if (!r) return 1 + static_cast<int>(r.error());
    *len = *r;
    return 0;
}
template <typename M>
int dec(M& m, const uint8_t* in, size_t len) {
    m = M{};
    auto r = pb::decode(std::span<const uint8_t>(in, len), m);
    return r ? 0 : 1 + static_cast<int>(r.error());
}

int encode(unsigned msg, uint8_t* out, size_t cap, size_t* len) {
    switch (msg) {
    case VL_READING: return enc(s_reading, out, cap, len);
    case VL_CONFIG: return enc(s_config, out, cap, len);
    case VL_NESTED: return enc(s_nested, out, cap, len);
    case VL_CHOICE: return enc(s_choice, out, cap, len);
    case VL_TABLE: return enc(s_table, out, cap, len);
    }
    return 1;
}

int decode(unsigned msg, const uint8_t* in, size_t len) {
    switch (msg) {
    case VL_READING: return dec(s_reading, in, len);
    case VL_CONFIG: return dec(s_config, in, len);
    case VL_NESTED: return dec(s_nested, in, len);
    case VL_CHOICE: return dec(s_choice, in, len);
    case VL_TABLE: return dec(s_table, in, len);
    }
    return 1;
}

void read_all(unsigned msg, vl_values* v) {
    std::memset(v, 0, sizeof *v);
    switch (msg) {
    case VL_READING: {
        vl_reading& r = v->reading;
        r.temp = s_reading.temp; r.delta = s_reading.delta; r.uptime = s_reading.uptime; r.serial = s_reading.serial;
        r.gain = s_reading.gain; r.offset = s_reading.offset; r.ok = s_reading.ok; r.mode = static_cast<int32_t>(s_reading.mode);
        break;
    }
    case VL_CONFIG: {
        vl_config& c = v->config;
        from_str(&c.name, s_config.name.view());
        c.key.len = static_cast<uint8_t>(s_config.key.size() < VL_STR ? s_config.key.size() : VL_STR);
        std::memcpy(c.key.s, s_config.key.data(), c.key.len);
        c.n_levels = static_cast<uint8_t>(s_config.levels.size());
        for (unsigned i = 0; i < c.n_levels && i < VL_LEVELS; i++) c.levels[i] = s_config.levels[i];
        c.n_points = static_cast<uint8_t>(s_config.points.size());
        for (unsigned i = 0; i < c.n_points && i < VL_POINTS; i++) c.points[i] = vl_point{ s_config.points[i].x, s_config.points[i].y };
        break;
    }
    case VL_NESTED: {
        vl_nested& n = v->nested;
        n.has_middle = s_nested.middle.has_value();
        if (n.has_middle) {
            const vl::Middle& m = s_nested.middle.value();
            n.has_inner = m.inner.has_value();
            if (n.has_inner) { n.inner_id = m.inner.value().id; from_str(&n.tag, m.inner.value().tag.view()); }
            n.count = m.count;
        }
        n.stamp = s_nested.stamp;
        break;
    }
    case VL_CHOICE: {
        vl_choice& c = v->choice;
        if (const uint32_t* x = s_choice.value.get_if<1>()) { c.which = 1; c.number = *x; }
        else if (const pb::string<32>* t = s_choice.value.get_if<2>()) { c.which = 2; from_str(&c.text, t->view()); }
        else if (const vl::Point* p = s_choice.value.get_if<3>()) { c.which = 3; c.point = vl_point{ p->x, p->y }; }
        break;
    }
    case VL_TABLE: {
        vl_table& t = v->table;
        t.n = static_cast<uint8_t>(s_table.entries.size());
        unsigned i = 0;
        for (const auto& e : s_table.entries) {
            if (i >= VL_ENTRIES) break;
            t.e[i].key = e.key; from_str(&t.e[i].value, e.value.view());
            i++;
        }
        break;
    }
    }
}

}  // namespace

extern "C" const pb_codec pb_micropb_cpp = { "MicroPB 0.5.2 (C++23)", VL_ALL_PROTO3, load, encode, decode, read_all };
