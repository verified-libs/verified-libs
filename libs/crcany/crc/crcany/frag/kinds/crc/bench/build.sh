000251	INC="$INC -I$GEN"
000330	    crcany_*) arm-none-eabi-gcc $CF -c ../adapter_crcany.c -o "$OUT/adapter.o"
000340	              for f in crc32iso_hdlc crc16ibm_3740 crc8smbus; do arm-none-eabi-gcc $CF -w -c "$GEN/$f.c" -o "$OUT/$f.o"; objs="$objs $OUT/$f.o"; done ;;
