/* heapless spsc::Queue<T, N>: capacity N - 1 (spsc.rs:129-130), indices modulo N (:178-189); size and room from the
 * Consumer's len() and capacity(). No index is free-running (idx_bits 0). */
/* heapless: size and room; the counted type adds the objects alive */
#define HL(r)  RS_DECL(r) RS_SIZE(r) static const wrap_extra x_##r = { 0, 0, 0, 0, wrap_##r##_size, wrap_##r##_room, 0, 0, 0 };
#define HLC(r) RS_DECL(r) RS_SIZE(r) static const wrap_extra x_##r = { 0, 0, 0, 0, wrap_##r##_size, wrap_##r##_room, 0, wrap_rust_alive, 0 };
HL(hl_u8_2) HL(hl_u8_3) HL(hl_u8_128) HL(hl_u8_1000)
HL(hl_u32_3) HL(hl_u32_128) HL(hl_u32_1000)
HL(hl_s12_3) HL(hl_s12_128) HL(hl_s12_1000)
HLC(hl_cnt_3) HLC(hl_cnt_128) HLC(hl_cnt_1000)

#define HROW(r, name, cap) { name, &a_##r, cap, 'p', 0, 1, 0, &x_##r, 0, 0 }
const wrap_target rust_grid[] = {
    HROW(hl_u8_2, "heapless spsc::Queue<u8, 2>", 1),
    HROW(hl_u8_3, "heapless spsc::Queue<u8, 3>", 2),
    HROW(hl_u8_128, "heapless spsc::Queue<u8, 128>", 127),
    HROW(hl_u8_1000, "heapless spsc::Queue<u8, 1000>", 999),
    HROW(hl_u32_3, "heapless spsc::Queue<u32, 3>", 2),
    HROW(hl_u32_128, "heapless spsc::Queue<u32, 128>", 127),
    HROW(hl_u32_1000, "heapless spsc::Queue<u32, 1000>", 999),
    HROW(hl_s12_3, "heapless spsc::Queue<a 12-byte struct, 3>", 2),
    HROW(hl_s12_128, "heapless spsc::Queue<a 12-byte struct, 128>", 127),
    HROW(hl_s12_1000, "heapless spsc::Queue<a 12-byte struct, 1000>", 999),
    HROW(hl_cnt_3, "heapless spsc::Queue<a type that counts its objects, 3>", 2),
    HROW(hl_cnt_128, "heapless spsc::Queue<a type that counts its objects, 128>", 127),
    HROW(hl_cnt_1000, "heapless spsc::Queue<a type that counts its objects, 1000>", 999),
};
const int rust_grid_n = sizeof rust_grid / sizeof rust_grid[0];
