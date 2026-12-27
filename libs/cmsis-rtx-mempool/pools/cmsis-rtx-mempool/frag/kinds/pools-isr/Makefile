000200	RTX   := $(LIBS)/cmsis-rtx
000210	CMSIS := $(LIBS)/cmsis6
000340	INC_RTX  := -I$(K)/shims -I$(RTX)/Include -I$(RTX)/Source -I$(RTX)/Config -I$(CMSIS)/CMSIS/RTOS2/Include -DOS_EVR_MEMORY=0
000350	# CMSIS-RTX on the host: as the kind's host test, but with this directory's device header (ARMCM_isr.h: PRIMASK
000360	# is the check's flag)
000370	HOST_RTX := $(INC_RTX) -I$(K)/shims/host -D__ARM_ARCH_6M__=1 -DCMSIS_device_header=\"ARMCM_isr.h\"
000470-cmsis-rtx-mempool-01	OBJS += $(addprefix $(B)/,adapter_cmsis_rtx.o rtx_mempool_pool.o)
000480-tools-01-cmsis-rtx-mempool-01	PROGS += contract_rtx_excl contract_rtx_excl_broken
000690	$(B)/contract_rtx.o: contract.c verdict.h excl_host.h $(K)/pool.h | $(B)
000700		$(CC) -DRTX_EXCL=1 -c $< -o $@
000710	$(B)/contract_rtx_broken.o: contract.c verdict.h excl_host.h $(K)/pool.h | $(B)
000720		$(CC) -DRTX_EXCL=1 -DRTX_EXCL_BROKEN=1 -c $< -o $@
000970	$(B)/adapter_cmsis_rtx.o: $(K)/adapter_cmsis_rtx.c ARMCM_isr.h | $(B)
000980		$(CC) $(HOST_RTX) -c $< -o $@
000990	$(B)/rtx_mempool_pool.c: $(RTX)/Source/rtx_mempool.c $(K)/extract.py | $(B)
001000		python3 -I $(K)/extract.py $< $@
001010	$(B)/rtx_mempool_pool.o: $(B)/rtx_mempool_pool.c ARMCM_isr.h | $(B)
001020		$(LIBCC) $(HOST_RTX) -c $< -o $@
001030	# the LDREX/STREX variant: RTX's functions, cut out unchanged, after the prelude (rtx_excl_prelude.h)
001040	$(B)/rtx_mempool_excl.c: $(B)/rtx_mempool_pool.c rtx_excl_prelude.h
001050		sed '0,/#include "rtx_lib.h"/s//#include "rtx_lib.h"\n#include "rtx_excl_prelude.h"/' $< > $@
001060		grep -c 'rtx_excl_prelude.h' $@ | grep -qx 1
001070	$(B)/rtx_mempool_excl.o: $(B)/rtx_mempool_excl.c rtx_excl_prelude.h excl_host.h
001080		$(LIBCC) $(HOST_RTX) -c $< -o $@
001090	$(B)/rtx_mempool_excl_broken.o: $(B)/rtx_mempool_excl.c rtx_excl_prelude.h excl_host.h
001100		$(LIBCC) $(HOST_RTX) -DRTX_EXCL_BROKEN=1 -c $< -o $@
001410	$(B)/contract_rtx_excl: $(B)/contract_rtx.o $(B)/adapter_cmsis_rtx.o $(B)/rtx_mempool_excl.o
001420		gcc -o $@ $^
001430	$(B)/contract_rtx_excl_broken: $(B)/contract_rtx_broken.o $(B)/adapter_cmsis_rtx.o $(B)/rtx_mempool_excl_broken.o
001440		gcc -o $@ $^
