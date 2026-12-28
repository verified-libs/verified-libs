000253	INC="$INC -I$LIBS/libcrc/include"
000390	    libcrc_*) arm-none-eabi-gcc $CF -c ../adapter_libcrc.c -o "$OUT/adapter.o"
000400	              for f in crc32 crcccitt; do arm-none-eabi-gcc $CF -w -c "$LIBS/libcrc/src/$f.c" -o "$OUT/l$f.o"; objs="$objs $OUT/l$f.o"; done ;;
