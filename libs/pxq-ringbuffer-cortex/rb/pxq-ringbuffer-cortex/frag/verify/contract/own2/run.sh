000330	P=$H/build/libs/pxq-ringbuffer-cortex/RingBuffer_PackedState
000360	g++ $F -std=c++20 -fno-exceptions -fno-rtti -I$P -c own2/pxq_xcore_host.cpp -o $B/pxq_xcore_host.o   # the benchmark adapter with HostLock
000450-tools-01-0-pxq-ringbuffer-cortex-01	V="$V; pxq $(git -C $H/build/libs/pxq-ringbuffer-cortex log --oneline -1 | cut -c1-60)"
