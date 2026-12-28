000252	INC="$INC -I$LIBS/zlib"
000370	    zlib_*)   arm-none-eabi-gcc $CF -c ../adapter_zlib.c -o "$OUT/adapter.o"
000380	              arm-none-eabi-gcc $CF -w -c "$LIBS/zlib/crc32.c" -o "$OUT/zcrc32.o"; objs="$objs $OUT/zcrc32.o" ;;
