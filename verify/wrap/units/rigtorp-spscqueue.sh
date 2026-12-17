# The wrap check's build of rigtorp-spscqueue (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
RT="-I$L/rigtorp-spscqueue/include"
$CXX $RT -c $H/adapters_wave2/adapter_rigtorp.cpp -o o/adapter_rigtorp.o
$CXX $RT -c /v/wrap/adapters/rigtorp_grid.cpp -o o/rigtorp_grid.o
