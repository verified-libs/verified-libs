/* The configurations of one build of the wrap check (wrap.cpp), in order.
 * WRAP_SET selects them: 1 = the first three libraries (pxq, RIOT tsrb,
 * Contiki-NG) with the benchmark's own adapters at RB_SLOTS and the grids; 2 = lwrb,
 * AndersKaloer, ETL, QP LFRB, rigtorp; 3 = wizard97, EmbeddedArtistry cbuf,
 * micoring, polycratia; 4 = rt-spsc, diffstorm cb, DNedic lockfree, Zephyr ring_buf; 5 = FreeRTOS stream buffer,
 * Arduino RingBufferN / SafeRingBufferN, RT-Thread rt_ringbuffer, Mbed CE CircularBuffer, moodycamel
 * ReaderWriterQueue; 6 = the Rust libraries (heapless spsc::Queue, bbqueue, embassy-sync Pipe), from the static
 * library of verify/wrap/rust, with the set's own Rust controls (rust/rust_grid.c). The
 * controls are in every set. WITH_HELD adds the held control. */
#include "wrap.h"

extern "C" {
extern const rb_adapter wrap_mut_wrap_mod, wrap_mut_cross_end, wrap_mut_one_free, wrap_ref_mod16;
extern const rb_adapter wrap_mut_mod6, wrap_mut_mod255, wrap_mut_mod641;
extern const rb_adapter wrap_mut_ow_twice, wrap_ref_vary, wrap_mut_vary_lose;
#if defined(__SANITIZE_ADDRESS__)
extern const rb_adapter wrap_mut_oob;
#endif
extern const wrap_extra wrap_mut_ow_twice_x;
extern const rb_adapter adapter_pxq, adapter_riot_tsrb, adapter_contiki;
extern const wrap_target pxq_grid_ai1[], pxq_grid_ai0[], riot_grid[], contiki_grid[];
extern const int pxq_grid_n_ai1, pxq_grid_n_ai0, riot_grid_n, contiki_grid_n;
#if WRAP_SET == 2
extern const rb_adapter adapter_lwrb, adapter_anders, adapter_etl_isr, adapter_etl_atomic, adapter_etl_locked,
    adapter_qp_lfrb, adapter_rigtorp;
extern const wrap_target lwat_grid[], lwna_grid[], anders_grid[], etl_grid[], qp8_grid[], qp16_grid[], qp32_grid[],
    qp16e32_grid[], rigtorp_grid[], etlbip_grid[];
extern const int lwat_grid_n, lwna_grid_n, anders_grid_n, etl_grid_n, qp8_grid_n, qp16_grid_n, qp32_grid_n,
    qp16e32_grid_n, rigtorp_grid_n, etlbip_grid_n;
#endif
#if WRAP_SET == 3
extern const rb_adapter adapter_wizard97_plain, adapter_wizard97_primask, adapter_ea_cbuf, adapter_micoring, adapter_polycratia;
extern const wrap_target w97_plain_grid[], w97_locked_grid[], eam_grid[], ean_grid[], eat_grid[], mis_grid[], mia_grid[],
    polycratia_grid[];
extern const int w97_plain_grid_n, w97_locked_grid_n, eam_grid_n, ean_grid_n, eat_grid_n, mis_grid_n, mia_grid_n,
    polycratia_grid_n;
#endif
#if WRAP_SET == 4
extern const rb_adapter adapter_rtspsc, adapter_diffstorm, adapter_lockfree, adapter_zephyr, adapter_zephyr_smp;
extern const wrap_target rtspsc_grid[], dsb_grid[], dsw_grid[], dsc_grid[], lf_noncoherent_grid[],
    lf_coherent_grid[], zg_grid[], zgs_grid[], zgl_grid[], zgsl_grid[], zgi_grid[], lfb_grid[];
extern const int rtspsc_grid_n, dsb_grid_n, dsw_grid_n, dsc_grid_n, lf_noncoherent_grid_n, lf_coherent_grid_n,
    zg_grid_n, zgs_grid_n, zgl_grid_n, zgsl_grid_n, zgi_grid_n, lfb_grid_n;
#endif
#if WRAP_SET == 5
extern const rb_adapter adapter_freertos_sb, adapter_arduino_plain, adapter_arduino_safe, adapter_rtthread_plain,
    adapter_rtthread_locked, adapter_mbed_cb, adapter_moodycamel;
extern const wrap_target freertos_grid[], arduino_grid[], rtthread_grid[], mbed_grid[], moodycamel_grid[];
extern const int freertos_grid_n, arduino_grid_n, rtthread_grid_n, mbed_grid_n, moodycamel_grid_n;
#endif
#if WRAP_SET == 6
extern const wrap_target rust_grid[], rust_controls[];
extern const int rust_grid_n, rust_controls_n;
#endif
#ifdef WITH_HELD
extern const wrap_target wrap_held_row;   /* its row: in held/ (an embargo path) */
/* held configurations of this set, if any (held/set<N>/, an embargo path) */
extern wrap_target wrap_held_grid[] __attribute__((weak));
extern int wrap_held_grid_n __attribute__((weak));
#endif
}
#define STR2(x) #x
#define STR(x) STR2(x)

static void add(std::vector<wrap_target> &o, const wrap_target *t, int n) { for (int i = 0; i < n; i++) o.push_back(t[i]); }

void wrap_collect(std::vector<wrap_target> &o)
{
    /* controls: the reference FIFO must pass, the mutants must be caught */
    o.push_back({ "control: reference FIFO (capacity 15)", &wrap_ref_mod16, 15, 'p', 0, 1, 1, nullptr });
    o.push_back({ "control: wrap_mod", &wrap_mut_wrap_mod, 100, 'p', 32, 0, 1, nullptr, "crossing 2^32, level C-1" });
    /* the fill levels at the 2^32 crossing: each control is caught first at its own level */
    o.push_back({ "control: mod_255 (level one)", &wrap_mut_mod255, 255, 'p', 32, 0, 1, nullptr, "crossing 2^32, level one" });
    o.push_back({ "control: mod_6 (level C-1)", &wrap_mut_mod6, 6, 'p', 32, 0, 1, nullptr, "crossing 2^32, level C-1" });
    o.push_back({ "control: mod_641 (level full)", &wrap_mut_mod641, 641, 'p', 32, 0, 1, nullptr, "crossing 2^32, level full" });
    o.push_back({ "control: cross_end", &wrap_mut_cross_end, 15, 'p', 0, 0, 1, nullptr });
    o.push_back({ "control: one_free", &wrap_mut_one_free, 15, 'p', 0, 0, 1, nullptr });
    o.push_back({ "control: ow_twice (overwrites)", &wrap_mut_ow_twice, 15, 'p', 0, 0, 1, &wrap_mut_ow_twice_x, "after overwrite at" });
    /* a capacity range (cap_hi): a FIFO whose room depends on the position must pass, one that loses an element
       beyond the least must be caught */
    o.push_back({ "control: vary_ref (capacity 15 to 20)", &wrap_ref_vary, 15, 'p', 0, 1, 0, nullptr, nullptr, 20 });
    o.push_back({ "control: vary_lose (capacity 15 to 20)", &wrap_mut_vary_lose, 15, 'p', 0, 0, 0, nullptr, nullptr, 20 });
#if defined(__SANITIZE_ADDRESS__)
    /* the sanitizer run's own control: an out-of-bounds write AddressSanitizer must report */
    o.push_back({ "control: sanitizer (a write one past its storage)", &wrap_mut_oob, 15, 'p', 0, 0, 0, nullptr, "sanitizer report" });
#endif
#ifdef WITH_HELD
    o.push_back(wrap_held_row);
#endif
#if WRAP_SET == 1
    /* the benchmark's adapters as built for the boards (RB_SLOTS) */
    o.push_back({ "pxq SPSC benchmark adapter, Size " STR(RB_SLOTS), &adapter_pxq, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    o.push_back({ "RIOT tsrb benchmark adapter, size " STR(RB_SLOTS), &adapter_riot_tsrb, RB_SLOTS, 'p', 32, 1, 1, nullptr });
    o.push_back({ "Contiki-NG ringbuf benchmark adapter, size " STR(RB_SLOTS), &adapter_contiki, RB_SLOTS - 1, 'p', 8, 1, 1, nullptr });
    add(o, pxq_grid_ai1, pxq_grid_n_ai1);
    add(o, pxq_grid_ai0, pxq_grid_n_ai0);
    add(o, riot_grid, riot_grid_n);
    add(o, contiki_grid, contiki_grid_n);
#endif
#if WRAP_SET == 2
    /* lwrb, AndersKaloer Ring-Buffer, ETL, QP LFRB, rigtorp SPSCQueue: the benchmark's adapters, then the grids */
    o.push_back({ "lwrb benchmark adapter, size " STR(RB_SLOTS), &adapter_lwrb, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    o.push_back({ "AndersKaloer Ring-Buffer benchmark adapter, size " STR(RB_SLOTS), &adapter_anders, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    o.push_back({ "ETL queue_spsc_isr benchmark adapter, SIZE " STR(RB_SLOTS), &adapter_etl_isr, RB_SLOTS, 'p', 0, 1, 1, nullptr });
    o.push_back({ "ETL queue_spsc_atomic benchmark adapter, SIZE " STR(RB_SLOTS), &adapter_etl_atomic, RB_SLOTS, 'p', 0, 1, 1, nullptr });
    o.push_back({ "ETL queue_spsc_locked benchmark adapter, SIZE " STR(RB_SLOTS), &adapter_etl_locked, RB_SLOTS, 'p', 0, 1, 1, nullptr });
    o.push_back({ "QP LFRB benchmark adapter, sto_len " STR(RB_SLOTS), &adapter_qp_lfrb, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    o.push_back({ "rigtorp SPSCQueue benchmark adapter, capacity " STR(RB_SLOTS), &adapter_rigtorp, RB_SLOTS, 'p', 0, 1, 1, nullptr });
    add(o, lwat_grid, lwat_grid_n);
    add(o, lwna_grid, lwna_grid_n);
    add(o, anders_grid, anders_grid_n);
    add(o, etl_grid, etl_grid_n);
    add(o, etlbip_grid, etlbip_grid_n);   /* tools-v1.10: ETL bip_buffer_spsc_atomic */
    add(o, qp8_grid, qp8_grid_n);
    add(o, qp16_grid, qp16_grid_n);
    add(o, qp32_grid, qp32_grid_n);
    add(o, qp16e32_grid, qp16e32_grid_n);
    add(o, rigtorp_grid, rigtorp_grid_n);
#endif
#if WRAP_SET == 3
    /* wizard97 RingBufCPP, EmbeddedArtistry circular_buffer, micoring, polycratia spscring: the benchmark's adapters,
       then the grids. The micoring adapter does not pass a block count through unchanged (micoring refuses a range
       that overlaps its storage, mring.c mring_ranges_overlap), so no count near SIZE_MAX is tried on it. */
    o.push_back({ "wizard97 RingBufCPP benchmark adapter (as shipped), MaxElements " STR(RB_SLOTS), &adapter_wizard97_plain, RB_SLOTS, 'p', 0, 1, 1, nullptr });
    o.push_back({ "wizard97 RingBufCPP benchmark adapter (PRIMASK), MaxElements " STR(RB_SLOTS), &adapter_wizard97_primask, RB_SLOTS, 'p', 0, 1, 1, nullptr });
    o.push_back({ "EmbeddedArtistry circular_buffer benchmark adapter (threadsafe), size " STR(RB_SLOTS), &adapter_ea_cbuf, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    o.push_back({ "micoring benchmark adapter (SPSC_ATOMIC), capacity " STR(RB_SLOTS), &adapter_micoring, RB_SLOTS, 'p', 32, 1, 0, nullptr });
    o.push_back({ "polycratia spscring benchmark adapter, ring<uint8_t, " STR(RB_SLOTS) ">", &adapter_polycratia, RB_SLOTS, 'p',
                  sizeof(void *) == 8 ? 64 : 32, 1, 1, nullptr });
    add(o, w97_plain_grid, w97_plain_grid_n);
    add(o, w97_locked_grid, w97_locked_grid_n);
    add(o, eam_grid, eam_grid_n);
    add(o, ean_grid, ean_grid_n);
    add(o, eat_grid, eat_grid_n);
    add(o, mis_grid, mis_grid_n);
    add(o, mia_grid, mia_grid_n);
    add(o, polycratia_grid, polycratia_grid_n);
#endif
#if WRAP_SET == 4
    /* rt-spsc, diffstorm cb, DNedic lockfree, Zephyr ring_buf: the benchmark's adapters, then the grids. The Zephyr
       adapter casts a block count to uint32_t, so no count near SIZE_MAX is tried on it. */
    o.push_back({ "rt-spsc benchmark adapter, SpscQueue<uint8_t, " STR(RB_SLOTS) ">", &adapter_rtspsc, RB_SLOTS, 'p',
                  sizeof(void *) == 8 ? 64 : 32, 1, 1, nullptr });
    o.push_back({ "diffstorm cb benchmark adapter, size " STR(RB_SLOTS), &adapter_diffstorm, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    o.push_back({ "DNedic lockfree benchmark adapter, RingBuf<uint8_t, " STR(RB_SLOTS) ">", &adapter_lockfree, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    o.push_back({ "Zephyr ring_buf benchmark adapter, size " STR(RB_SLOTS) " - 1", &adapter_zephyr, RB_SLOTS - 1, 'p', 0, 1, 0, nullptr });
    o.push_back({ "Zephyr ring_buf benchmark adapter (CONFIG_SMP), size " STR(RB_SLOTS) " - 1", &adapter_zephyr_smp, RB_SLOTS - 1, 'p', 0, 1, 0, nullptr });
    add(o, rtspsc_grid, rtspsc_grid_n);
    add(o, dsb_grid, dsb_grid_n);
    add(o, dsw_grid, dsw_grid_n);
    add(o, dsc_grid, dsc_grid_n);
    add(o, lf_noncoherent_grid, lf_noncoherent_grid_n);
    add(o, lf_coherent_grid, lf_coherent_grid_n);
    add(o, lfb_grid, lfb_grid_n);   /* tools-v1.10: DNedic lockfree spsc::BipartiteBuf */
    add(o, zg_grid, zg_grid_n);
    add(o, zgs_grid, zgs_grid_n);
    add(o, zgl_grid, zgl_grid_n);
    add(o, zgsl_grid, zgsl_grid_n);
    add(o, zgi_grid, zgi_grid_n);
#endif
#if WRAP_SET == 5
    /* FreeRTOS stream buffer, Arduino RingBufferN / SafeRingBufferN, RT-Thread rt_ringbuffer, Mbed CE CircularBuffer,
       moodycamel ReaderWriterQueue: the benchmark's adapters, then the grids. The FreeRTOS adapter makes its buffer
       with xStreamBufferCreateStatic(RB_SLOTS - 1), which holds RB_SLOTS - 2 bytes (stream_buffer.c:779-787, :1651);
       RT-Thread's size RB_SLOTS is a multiple of RT_ALIGN_SIZE (8), all of it usable. The RT-Thread and Mbed adapters
       cast a block count to 32 bits, so no count near SIZE_MAX is tried on them. */
    o.push_back({ "FreeRTOS stream buffer benchmark adapter, xStreamBufferCreateStatic(" STR(RB_SLOTS) " - 1)", &adapter_freertos_sb,
                  RB_SLOTS - 2, 'p', 0, 1, 1, nullptr });
    o.push_back({ "Arduino RingBufferN benchmark adapter (as shipped), N " STR(RB_SLOTS) " - 1", &adapter_arduino_plain, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    o.push_back({ "Arduino SafeRingBufferN benchmark adapter, N " STR(RB_SLOTS) " - 1", &adapter_arduino_safe, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    o.push_back({ "RT-Thread rt_ringbuffer benchmark adapter (no lock), size " STR(RB_SLOTS), &adapter_rtthread_plain, RB_SLOTS, 'p', 0, 1, 0, nullptr });
    o.push_back({ "RT-Thread rt_ringbuffer benchmark adapter (interrupt lock), size " STR(RB_SLOTS), &adapter_rtthread_locked, RB_SLOTS, 'p', 0, 1, 0, nullptr });
    o.push_back({ "Mbed CE CircularBuffer benchmark adapter, BufferSize " STR(RB_SLOTS) " - 1", &adapter_mbed_cb, RB_SLOTS - 1, 'p', 0, 1, 0, nullptr });
    o.push_back({ "moodycamel ReaderWriterQueue benchmark adapter, size " STR(RB_SLOTS) " - 1", &adapter_moodycamel, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    add(o, freertos_grid, freertos_grid_n);
    add(o, arduino_grid, arduino_grid_n);
    add(o, rtthread_grid, rtthread_grid_n);
    add(o, mbed_grid, mbed_grid_n);
    add(o, moodycamel_grid, moodycamel_grid_n);
#endif
#if WRAP_SET == 6
    /* the Rust libraries: the same calls as the benchmark's adapters (firmware/rust-adapters), at the benchmark's
       sizes and the grid's, after the set's own controls through the Rust side's path */
    add(o, rust_controls, rust_controls_n);
    add(o, rust_grid, rust_grid_n);
#endif
#ifdef WITH_HELD
    if (&wrap_held_grid_n) add(o, wrap_held_grid, wrap_held_grid_n);
#endif
}
