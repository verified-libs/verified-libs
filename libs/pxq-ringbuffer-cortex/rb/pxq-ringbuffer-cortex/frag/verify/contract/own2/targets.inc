000040	 *   - pxq CrossCore<MPSC<OneCoreLock<PrimaskLock>>>: its one-core use, several producers (main and an interrupt);
000050	 *   - pxq CrossCore<SPMC<OneCoreLock<PrimaskLock>>>: its one-core use, several consumers;
000080	 * The two pxq rows are built from own2/pxq_xcore_host.cpp (HostLock for PrimaskLock, as ../pxq_host.cpp).
000120	extern const rb_adapter adapter_pxq_h_xcore_mpsc, adapter_pxq_h_xcore_spmc;
000180	    { "pxq CrossCore<MPSC<OneCoreLock>>", &adapter_pxq_h_xcore_mpsc, "mpsc", 1 },
000190	    { "pxq CrossCore<SPMC<OneCoreLock>>", &adapter_pxq_h_xcore_spmc, "spmc", 1 },
