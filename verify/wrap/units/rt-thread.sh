# The wrap check's build of rt-thread (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
RTT="-I$H/shims/rtthread -I$L/rt-thread/components/drivers/include"
$CC $RTT -c $H/adapters_wave2/adapter_rtthread_rb.c -o o/adapter_rtthread_plain.o
$CC $RTT -DRTT_LOCKED=1 -c $H/adapters_wave2/adapter_rtthread_rb.c -o o/adapter_rtthread_locked.o
$CC $RTT -c $L/rt-thread/components/drivers/ipc/ringbuffer.c -o o/rtthread_ringbuffer.o
$CC $RTT -c /v/wrap/adapters/rtthread_grid.c -o o/rtthread_grid.o
