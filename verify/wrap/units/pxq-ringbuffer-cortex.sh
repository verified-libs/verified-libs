# The wrap check's build of pxq-ringbuffer-cortex (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
PXQ="-I$L/pxq-ringbuffer-cortex/RingBuffer_PackedState"
$CXX $PXQ -DRB_ATOMIC_INDEX=1 -DPXQ_SUFFIX=ai1 -c /v/wrap/adapters/pxq_grid.cpp -o o/pxq_grid_ai1.o
$CXX $PXQ -DRB_ATOMIC_INDEX=0 -DPXQ_SUFFIX=ai0 -c /v/wrap/adapters/pxq_grid.cpp -o o/pxq_grid_ai0.o
$CXX $PXQ -c $H/adapter_pxq.cpp -o o/adapter_pxq.o
