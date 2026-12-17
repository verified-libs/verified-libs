000100-equeue-01	EQ   := $(LIBS)/equeue
000560-equeue-01	$(B)/$(1)/adapter_equeue.o: adapter_equeue.c timer.h | $(B)/$(1)
000560-equeue-02		$$(CC) $$(CFLAGS) $(2) -DEQUEUE_PLATFORM_MBED -I$(EQ) -c $$< -o $$@
000840-equeue-01	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_equeue.o)
