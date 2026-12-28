000320	P=$H/build/libs/pxq-ringbuffer-cortex/RingBuffer_PackedState
000350	g++ $F -std=c++20 -fno-exceptions -fno-rtti -I$P -c $H/adapters_own/adapter_pxq_crosscore.cpp -o $B/adapter_pxq_xcore.o
000390-tools-01-0-pxq-ringbuffer-cortex-01	V="$V; pxq $(git -C $H/build/libs/pxq-ringbuffer-cortex log --oneline -1 | cut -c1-60)"
