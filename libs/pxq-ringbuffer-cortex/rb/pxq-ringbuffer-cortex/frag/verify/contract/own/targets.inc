000040	 *   - pxq CrossCore<SPSC<>>: its one-core use (an interrupt and main of the same core) must hold too;
000120	extern const rb_adapter adapter_pxq_xcore;
000180	    { "pxq CrossCore<SPSC<>>", &adapter_pxq_xcore, "spsc", 1 },
