000180	CAL   := $(LIBS)/c-allocator/src
000250	CAL_SRC  := $(CAL)/fb_allocator.c
000260	CAL_CXX  := $(CAL)/LockGuard.cpp
000320	INC_CAL  := -I$(CAL) -DALLOC_LOCK_NONE
000680	$(1)/adapter_c_allocator.o: adapter_c_allocator.c pool.h | $(1)
000690		gcc -O2 -g $(WARN) $(2) -I. $(INC_CAL) -c $$< -o $$@
000940	$(1)/lib_fb_allocator.o: | $(1)
000950		gcc -O2 -g $(2) -w -I. $(INC_CAL) -c $(CAL_SRC) -o $$@
000960	$(1)/lib_LockGuard.o: | $(1)
000970		g++ -std=c++17 -O2 -g $(2) -w -I. $(INC_CAL) -c $(CAL_CXX) -o $$@
001102	HOST_OBJS += adapter_c_allocator.o lib_fb_allocator.o lib_LockGuard.o
