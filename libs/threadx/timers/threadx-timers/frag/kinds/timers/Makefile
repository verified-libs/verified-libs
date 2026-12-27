000210	TX := $(LIBS)/threadx
000720	$(B)/$(1)/adapter_threadx.o: adapter_threadx.c timer.h ports/host/tx_port.h | $(B)/$(1)
000730		$$(CC) -O2 -g -w $(2) -I. -I$(TX) -I$(TX)/common/inc -Iports/host -DTX_TIMER_PROCESS_IN_ISR -DTX_DISABLE_ERROR_CHECKING -c $$< -o $$@
000840-threadx-timers-01	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_threadx.o)
