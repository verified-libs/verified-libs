000540-wheel-machines-01	$(B)/$(1)/adapter_wheel_machines.o: adapter_wheel_machines.c timer.h | $(B)/$(1)
000540-wheel-machines-02		$$(CC) $$(CFLAGS) $(2) -DVL_HOST -c $$< -o $$@
000820-wheel-machines-01	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_wheel_machines.o)
