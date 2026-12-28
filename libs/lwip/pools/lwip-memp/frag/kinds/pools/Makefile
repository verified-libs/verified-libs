000190	LWIP  := $(LIBS)/lwip/src
000330	INC_LWIP := -Ishims/lwip -I$(LWIP)/include
000720	$(1)/adapter_lwip.o: adapter_lwip.c pool.h | $(1)
000730		gcc -O2 -g $(WARN) $(2) -I. $(INC_LWIP) -c $$< -o $$@
000740	$(1)/sys_arch.o: shims/lwip/sys_arch.c pool.h | $(1)
000750		gcc -O2 -g $(WARN) $(2) -I. $(INC_LWIP) -c $$< -o $$@
000760	$(1)/lib_memp.o: | $(1)
000770		gcc -O2 -g $(2) -w -I. $(INC_LWIP) -c $(LWIP)/core/memp.c -o $$@
001103	HOST_OBJS += adapter_lwip.o sys_arch.o lib_memp.o
