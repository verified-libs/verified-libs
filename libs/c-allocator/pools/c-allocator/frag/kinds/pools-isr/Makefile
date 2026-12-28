000230	CAL   := $(LIBS)/c-allocator/src
000300	INC_CAL  := -I$(CAL) -DALLOC_LOCK_NONE
000310	# C_Allocator's lock option on the host: CMSIS-Core's three functions are the check's flag (cal_lock/cmsis_compiler.h)
000320	INC_CAL_LOCK := -I$(K)/shims/host/cal_lock -I$(CAL) -DALLOC_LOCK_CMSIS_RTOS2
000462	OBJS += $(addprefix $(B)/,adapter_c_allocator.o lib_fb_allocator.o lib_LockGuard.o)
000480-tools-02	PROGS += contract_cal_lock contract_cal_lock_broken
000730	$(B)/contract_cal.o: contract.c verdict.h excl_host.h $(K)/pool.h | $(B)
000740		$(CC) -DCAL_LOCK=1 -c $< -o $@
000750	$(B)/contract_cal_broken.o: contract.c verdict.h excl_host.h $(K)/pool.h | $(B)
000760		$(CC) -DCAL_LOCK=1 -DCAL_LOCK_BROKEN=1 -c $< -o $@
001150	$(B)/adapter_c_allocator.o: $(K)/adapter_c_allocator.c | $(B)
001160		$(CC) $(INC_CAL) -c $< -o $@
001170	$(B)/lib_fb_allocator.o: | $(B)
001180		$(LIBCC) $(INC_CAL) -c $(CAL)/fb_allocator.c -o $@
001190	$(B)/lib_LockGuard.o: | $(B)
001200		g++ -std=c++17 -O2 -g -w -I$(K) $(INC_CAL) -c $(CAL)/LockGuard.cpp -o $@
001210	$(B)/lib_LockGuard_cal.o: $(K)/shims/host/cal_lock/cmsis_compiler.h | $(B)
001220		g++ -std=c++17 -O2 -g -w -I$(K) $(INC_CAL_LOCK) -c $(CAL)/LockGuard.cpp -o $@
001230	$(B)/lib_LockGuard_cal_broken.o: $(K)/shims/host/cal_lock/cmsis_compiler.h | $(B)
001240		g++ -std=c++17 -O2 -g -w -I$(K) $(INC_CAL_LOCK) -DCAL_LOCK_BROKEN=1 -c $(CAL)/LockGuard.cpp -o $@
001450	$(B)/contract_cal_lock: $(B)/contract_cal.o $(B)/adapter_c_allocator.o $(B)/lib_fb_allocator.o $(B)/lib_LockGuard_cal.o
001460		g++ -o $@ $^
001470	$(B)/contract_cal_lock_broken: $(B)/contract_cal_broken.o $(B)/adapter_c_allocator.o $(B)/lib_fb_allocator.o $(B)/lib_LockGuard_cal_broken.o
001480		g++ -o $@ $^
