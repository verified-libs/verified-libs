/* The one-core contract check's table for the bipartite buffers declared on 2026-12-10 (tools-v1.10): DNedic lockfree
 * spsc::BipartiteBuf and ETL bip_buffer_spsc_atomic, each with its benchmark adapter (adapters_own; their zero-copy
 * calls are the libraries' regions). bip/run.sh builds contract.cpp with this table in place of its own and changes
 * nothing else in it, so contract.cpp, its stored run and the results it gave stay as they are.
 * Both are no_ideal, as bbqueue: a push may be refused while there is room, because a region must be contiguous (DNedic
 * WriteAcquire, bipartite_buf.hpp:70-76; ETL get_write_reserve, bip_buffer_spsc_atomic.h:203-257, whose capacity is
 * Size or Size - 1 by where the reader is); each library's own sequential results (linearisability) still decide.
 * The control and the mutants are contract.cpp's own, so the run shows that the check finds what it should. */
extern "C" {
extern const rb_adapter adapter_lockfree_bip, adapter_etl_bip;
extern const rb_adapter adapter_broken;
extern const rb_adapter adapter_mut_count_nolock, adapter_mut_count_poplock, adapter_mut_full_nowrap,
                        adapter_mut_drain_reread;
}
static const Target targets[] = {
    { "DNedic lockfree spsc::BipartiteBuf", &adapter_lockfree_bip, "spsc", 1, true, ALL_OR_NONE,
      "DNedic bipartite_buf.hpp:70-76: WriteAcquire(free_required) returns the region or nullptr" },
    { "ETL bip_buffer_spsc_atomic", &adapter_etl_bip, "spsc", 1, true, UP_TO,
      "ETL bip_buffer_spsc_atomic.h:410-419: write_reserve(max) reserves up to max contiguous elements" },
    { "control: broken", &adapter_broken, "spsc", 0 },
    { "mutant: count_nolock", &adapter_mut_count_nolock, "spsc", 0 },
    { "mutant: count_poplock", &adapter_mut_count_poplock, "spsc", 0 },
    { "mutant: full_nowrap", &adapter_mut_full_nowrap, "spsc", 0 },
    { "mutant: drain_reread", &adapter_mut_drain_reread, "spsc", 0 },
};
