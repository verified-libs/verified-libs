000240-heapless-pool-01	OWN_C="$OWN_C rust/heapless/adapter_heapless.c"
000610-heapless-pool-01	        [ $core = m0plus ] || crates="heapless $crates"
000660	        rlib_heapless=$d/rust/heapless/$rt/release/libvl_pools_heapless.a
000730	        [ $core = m0plus ] || rust_configs="heapless $rust_configs"
000880	                heapless)    own="$o/rust_heapless_adapter_heapless.c.o $rlib_heapless" ;;
