# The wrap check's build of mbed-ce (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
MB="-I$H/shims/mbed -I$L/mbed-ce/platform/include"
$CXX $MB -c $H/adapters_wave2/adapter_mbed_cb.cpp -o o/adapter_mbed_cb.o
$CXX $MB -c /v/wrap/adapters/mbed_grid.cpp -o o/mbed_grid.o
