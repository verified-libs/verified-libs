/* The one-core contract check's table for the configurations measured on 2026-12-08/09 (the owner's go for that
 * night): run.sh builds contract.cpp with this table in place of its own and changes nothing else in it, so
 * contract.cpp, its stored runs (../run.sh, ../own/run.sh) and the results they gave stay as they are.
 *   - pxq CrossCore<MPSC<OneCoreLock<PrimaskLock>>>: its one-core use, several producers (main and an interrupt);
 *   - pxq CrossCore<SPMC<OneCoreLock<PrimaskLock>>>: its one-core use, several consumers;
 *   - lwrb + PRIMASK lock (the application's lock, every write and read): several producers and consumers;
 *   - FreeRTOS stream buffer in critical sections, block time 0 (include/stream_buffer.h:41-47): the same.
 * The two pxq rows are built from own2/pxq_xcore_host.cpp (HostLock for PrimaskLock, as ../pxq_host.cpp).
 * The control and the mutants are contract.cpp's own, as in ../own/targets.inc, so the run shows that the check
 * finds what it should. */
extern "C" {
extern const rb_adapter adapter_pxq_h_xcore_mpsc, adapter_pxq_h_xcore_spmc;
extern const rb_adapter adapter_freertos_sb_crit;
extern const rb_adapter adapter_lwrb_lock;
extern const rb_adapter adapter_broken;
extern const rb_adapter adapter_mut_count_nolock, adapter_mut_count_poplock, adapter_mut_full_nowrap,
                        adapter_mut_drain_reread;
}
static const Target targets[] = {
    { "pxq CrossCore<MPSC<OneCoreLock>>", &adapter_pxq_h_xcore_mpsc, "mpsc", 1 },
    { "pxq CrossCore<SPMC<OneCoreLock>>", &adapter_pxq_h_xcore_spmc, "spmc", 1 },
    { "lwrb + PRIMASK lock", &adapter_lwrb_lock, "mpmc", 1 },
    { "FreeRTOS stream buffer in critical sections", &adapter_freertos_sb_crit, "mpmc", 1 },
    { "control: broken", &adapter_broken, "spsc", 0 },
    { "mutant: count_nolock", &adapter_mut_count_nolock, "spsc", 0 },
    { "mutant: count_poplock", &adapter_mut_count_poplock, "spsc", 0 },
    { "mutant: full_nowrap", &adapter_mut_full_nowrap, "spsc", 0 },
    { "mutant: drain_reread", &adapter_mut_drain_reread, "spsc", 0 },
};
