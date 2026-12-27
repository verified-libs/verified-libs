000180	RIOT  := $(LIBS)/riot
000270	INC_RIOT := -I$(K)/shims/riot -I$(RIOT)/sys/include
000470-riot-memarray-01	OBJS += $(addprefix $(B)/,adapter_riot.o lib_memarray.o)
000870	$(B)/adapter_riot.o: $(K)/adapter_riot.c | $(B)
000880		$(CC) $(INC_RIOT) -c $< -o $@
000890	$(B)/lib_memarray.o: | $(B)
000900		$(LIBCC) $(INC_RIOT) -c $(RIOT)/sys/memarray/memarray.c -o $@
