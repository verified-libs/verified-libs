# The wrap check's build of rt-spsc (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
RT="-I$L/rt-spsc/include"
$CXX $RT -c $H/adapters_wave2/adapter_rtspsc.cpp -o o/adapter_rtspsc.o
$CXX $RT -c /v/wrap/adapters/rtspsc_grid.cpp -o o/rtspsc_grid.o
