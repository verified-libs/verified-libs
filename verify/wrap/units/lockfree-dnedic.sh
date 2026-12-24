# The wrap check's build of lockfree-dnedic (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
LF="-I$L/lockfree-dnedic"
$CXX $LF -DLOCKFREE_CACHE_COHERENT=false -DLOCKFREE_CACHELINE_LENGTH=64 -c $H/adapters_wave2/adapter_lockfree.cpp -o o/adapter_lockfree.o
$CXX $LF -DLF_COHERENT=0 -c /v/wrap/adapters/dnedic_grid.cpp -o o/dnedic_nc.o
$CXX $LF -DLF_COHERENT=1 -c /v/wrap/adapters/dnedic_grid.cpp -o o/dnedic_c.o
$CXX $LF -c /v/wrap/adapters/dnedic_bip_grid.cpp -o o/dnedic_bip.o
