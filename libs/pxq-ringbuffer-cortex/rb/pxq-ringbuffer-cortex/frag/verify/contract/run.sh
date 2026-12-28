000307	V="$V; pxq $(git -C $H/build/libs/pxq-ringbuffer-cortex log --oneline -1 | cut -c1-60)"
000430	g++ \$F -std=c++20 -I$H/build/libs/pxq-ringbuffer-cortex/RingBuffer_PackedState -c pxq_host.cpp -o build/pxq_host.o
000440	g++ \$F -std=c++20 -fno-exceptions -fno-rtti -I$H/build/libs/pxq-ringbuffer-cortex/RingBuffer_PackedState -c $H/adapters_own/adapter_pxq_crosscore.cpp -o build/adapter_pxq_xcore.o
