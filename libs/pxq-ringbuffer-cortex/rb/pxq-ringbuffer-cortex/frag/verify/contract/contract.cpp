000500	extern const rb_adapter adapter_pxq_h_mpsc, adapter_pxq_h_spmc, adapter_pxq_h_mpmc, adapter_pxq_h_mpscr;
000570	extern const rb_adapter adapter_pxq_xcore;
004010	    { "pxq SPSC", &adapter_pxq, "spsc", 1 },
004370	    { "pxq MPSC", &adapter_pxq_h_mpsc, "mpsc", 1 },
004380	    { "pxq SPMC", &adapter_pxq_h_spmc, "spmc", 1 },
004390	    { "pxq MPMC", &adapter_pxq_h_mpmc, "mpmc", 1 },
004400	    { "pxq MPSC reserve/commit", &adapter_pxq_h_mpscr, "mpsc", 1, false, UP_TO,
004410	      "pxq README.md:328 (and :255): reserve(max) reserves up to max contiguous slots (stops at the array end)" },
004420	    { "pxq Topology::CrossCore", &adapter_pxq_xcore, "spsc", 1 },   /* its one-core use: an interrupt and main */
