000220	CTK := $(LIBS)/contiki-ng
000740	$(B)/$(1)/adapter_contiki.o: adapter_contiki.c timer.h shims/contiki/contiki-conf.h shims/contiki/sys/log.h shims/contiki/rtimer-arch.h | $(B)/$(1)
000750		$$(CC) -O2 -g -w $(2) -I. -Ishims/contiki -I$(CTK)/os -c $$< -o $$@
000840-contiki-ctimer-01	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_contiki.o)
