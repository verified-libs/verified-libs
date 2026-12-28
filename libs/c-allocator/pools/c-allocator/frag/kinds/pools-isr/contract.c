000690	#elif CAL_LOCK
000700	/* C_Allocator with its interrupt-masking lock option ALLOC_LOCK_CMSIS_RTOS2, no kernel linked
000710	 * (site/content/method-pools.md, "C_Allocator twice"): the library's LockGuard.cpp built against
000720	 * ../pools/shims/host/cal_lock/cmsis_compiler.h, whose __get_PRIMASK, __disable_irq and __set_PRIMASK are this
000730	 * check's interrupts-off flag. The control: the same build with __disable_irq doing nothing (CAL_LOCK_BROKEN). */
000740	extern const pool_adapter adapter_c_allocator;
000750	static const target TARGETS[] = {
000760	#if CAL_LOCK_BROKEN
000770	    { &adapter_c_allocator, CONTROL, "broken: C_Allocator, its lock's __disable_irq does nothing" },
000780	#else
000790	    { &adapter_c_allocator, WITHIN, "C_Allocator fb_allocator, ALLOC_LOCK_CMSIS_RTOS2 (C)" },
000800	#endif
000810	};
000842	extern const pool_adapter adapter_c_allocator;
000990	    { &adapter_c_allocator, OUTSIDE, 0 },
