000162	SHOWN="$SHOWN nanopb"
000340	    nanopb)
000350	        G=$D/g_nanopb; I="-I/k -I$G -I$L/nanopb"
000360	        for s in $G/vl.pb.c $G/vl_table.pb.c $G/vl2.pb.c $L/nanopb/pb_common.c $L/nanopb/pb_decode.c $L/nanopb/pb_encode.c /k/adapter_nanopb.c; do
000370	            clang -std=c11 $OBJ $I -c $s -o $o/$(basename $s .c).o || return 1; done ;;
