# The wrap check's build of etl (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
ET="-I$L/etl/include"
$CXX $ET -c $H/adapter_etl.cpp -o o/adapter_etl.o
$CXX $ET -c $H/adapters_wave2/adapter_etl_locked.cpp -o o/adapter_etl_locked.o
$CXX $ET -c /v/wrap/adapters/etl_grid.cpp -o o/etl_grid.o
$CXX $ET -c /v/wrap/adapters/etl_bip_grid.cpp -o o/etl_bip_grid.o
