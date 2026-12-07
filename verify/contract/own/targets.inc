/* The one-core contract check's table for the own rows of 2026-12-05 (lab/plans/2026-12-04-capability-inventory.md,
 * rule 1). run.sh builds contract.cpp with this table in place of its own and changes nothing else in it, so
 * contract.cpp, its stored run and the results it gave stay as they are. Of the five new rows two are checked:
 *   - pxq CrossCore<SPSC<>>: its one-core use (an interrupt and main of the same core) must hold too;
 *   - ETL queue_lockable with a PRIMASK lock (the user's lock): several producers and consumers, interrupts too.
 * Not checked, as for every row of the same nature: ETL queue_mpmc_mutex (a spin lock, etl::mutex: an interrupt
 * that finds it taken spins forever; its use is threads or cores, which this check does not model) and embassy-sync
 * Pipe with ThreadModeRawMutex or NoopRawMutex (single-context forms by embassy-sync's own words, like the other
 * single-context rows, none of which is in the table).
 * The control and the mutants are contract.cpp's own, so the run shows that the check finds what it should. */
extern "C" {
extern const rb_adapter adapter_pxq_xcore, adapter_etl_lockable;
extern const rb_adapter adapter_broken;
extern const rb_adapter adapter_mut_count_nolock, adapter_mut_count_poplock, adapter_mut_full_nowrap,
                        adapter_mut_drain_reread;
}
static const Target targets[] = {
    { "pxq CrossCore<SPSC<>>", &adapter_pxq_xcore, "spsc", 1 },
    { "ETL queue_lockable + PRIMASK lock", &adapter_etl_lockable, "mpmc", 1 },
    { "control: broken", &adapter_broken, "spsc", 0 },
    { "mutant: count_nolock", &adapter_mut_count_nolock, "spsc", 0 },
    { "mutant: count_poplock", &adapter_mut_count_poplock, "spsc", 0 },
    { "mutant: full_nowrap", &adapter_mut_full_nowrap, "spsc", 0 },
    { "mutant: drain_reread", &adapter_mut_drain_reread, "spsc", 0 },
};
