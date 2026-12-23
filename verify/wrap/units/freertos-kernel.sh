# The wrap check's build of freertos-kernel (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
# FreeRTOS stream buffer: the benchmark's shim, and for the library and the grid its config with dynamic
# allocation on as well (adapters/freertos_cfg, first on the include path)
FRS="-I$H/shims/freertos -I$L/freertos-kernel/include"
FRD="-I/v/wrap/adapters/freertos_cfg $FRS"
$CC $FRS -c $H/adapters_wave2/adapter_freertos_sb.c -o o/adapter_freertos_sb.o
$CC $FRD -c $L/freertos-kernel/stream_buffer.c -o o/freertos_stream_buffer.o
$CC $FRS -c $H/shims/freertos/freertos_shim.c -o o/freertos_shim.o
$CC $FRD -c /v/wrap/adapters/freertos_grid.c -o o/freertos_grid.o
