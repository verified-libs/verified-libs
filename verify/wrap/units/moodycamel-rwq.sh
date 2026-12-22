# The wrap check's build of moodycamel-rwq (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
# moodycamel: as the benchmark builds it (atomicops.h through its FreeRTOS branch, declaration-only stubs;
# exceptions off)
MC="-DFREERTOS -I$H/shims/moodycamel -I$L/moodycamel-rwq -fno-exceptions"
$CXX $MC -c $H/adapters_wave2/adapter_moodycamel.cpp -o o/adapter_moodycamel.o
$CXX $MC -c /v/wrap/adapters/moodycamel_grid.cpp -o o/moodycamel_grid.o
