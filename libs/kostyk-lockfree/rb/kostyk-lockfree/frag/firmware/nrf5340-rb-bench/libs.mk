000180	WAVE2_OBJS += build/w2_kostyk.o
000720	build/w2_kostyk.o: $(W2)/adapter_kostyk.c | build
000730		$(CC_LIB) $(CFLAGS) -I$(L)/kostyk-lockfree/include -c $< -o $@
