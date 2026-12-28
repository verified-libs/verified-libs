000165	SHOWN="$SHOWN roo_pb"
000420	    roo_pb)
000430	        G=$D/g_roo/out; I="-I/k -I$G -I$L/roo_pb/src -I$L/roo_io/src -I$L/roo_logging/src -I$L/roo_backport/src -I$L/roo_time/src -I$L/roo_threads/src -I$L/roo_flags/src"
000440	        clang++ -std=c++17 $OBJ -fno-exceptions -fno-rtti $I -c /k/adapter_roo_pb.cpp -o $o/adapter.o || return 1
000450	        clang++ -std=c++17 $OBJ -fno-exceptions -fno-rtti $I -c $L/roo_pb/src/roo_pb/wire.cpp -o $o/wire.o || return 1
000460	        clang++ -std=c++17 $OBJ -fno-exceptions -fno-rtti $I -c $L/roo_io/src/roo_io/text/unicode.cpp -o $o/unicode.o || return 1 ;;
