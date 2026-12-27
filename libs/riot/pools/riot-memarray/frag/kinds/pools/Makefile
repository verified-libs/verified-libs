000130	RIOT  := $(LIBS)/riot
000230	RIOT_SRC := $(RIOT)/sys/memarray/memarray.c
000290	INC_RIOT := -Ishims/riot -I$(RIOT)/sys/include
000600	$(1)/adapter_riot.o: adapter_riot.c pool.h | $(1)
000610		gcc -O2 -g $(WARN) $(2) -I. $(INC_RIOT) -c $$< -o $$@
000900	$(1)/lib_memarray.o: | $(1)
000910		gcc -O2 -g $(2) -w -I. $(INC_RIOT) -c $(RIOT_SRC) -o $$@
001120-riot-memarray-01	HOST_OBJS += adapter_riot.o lib_memarray.o
