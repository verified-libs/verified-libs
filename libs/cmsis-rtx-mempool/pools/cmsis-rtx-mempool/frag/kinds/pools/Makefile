000150	RTX   := $(LIBS)/cmsis-rtx
000160	CMSIS := $(LIBS)/cmsis6
000340	INC_RTX  := -Ishims -I$(RTX)/Include -I$(RTX)/Source -I$(RTX)/Config -I$(CMSIS)/CMSIS/RTOS2/Include -DOS_EVR_MEMORY=0
000350	# The host build of CMSIS-RTX: its three pool functions cut out unchanged (extract.py), the Armv6-M
000360	# variant (interrupts off; the LDREX/STREX variant is Arm inline assembly), the host device header.
000370	HOST_RTX := $(INC_RTX) -Ishims/host -D__ARM_ARCH_6M__=1 -DCMSIS_device_header=\"ARMCM_host.h\"
000820	$(1)/adapter_cmsis_rtx.o: adapter_cmsis_rtx.c pool.h | $(1)
000830		gcc -O2 -g $(WARN) $(2) -I. $(HOST_RTX) -c $$< -o $$@
000840	$(1)/rtx_mempool_pool.c: $(RTX)/Source/rtx_mempool.c extract.py | $(1)
000850		python3 -I extract.py $$< $$@
000860	$(1)/rtx_mempool_pool.o: $(1)/rtx_mempool_pool.c | $(1)
000870		gcc -O2 -g $(2) -w -I. $(HOST_RTX) -c $$< -o $$@
001120-cmsis-rtx-mempool-01	HOST_OBJS += adapter_cmsis_rtx.o rtx_mempool_pool.o
