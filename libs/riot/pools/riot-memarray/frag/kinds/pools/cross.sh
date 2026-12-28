000221	INC_LIB="$INC_LIB -Ishims/riot -I$LIBS/riot/sys/include"
000240-riot-memarray-01	C_CONFIGS="$C_CONFIGS riot"
000240-riot-memarray-02	OWN_C="$OWN_C adapter_riot.c"
000240-riot-memarray-03	LIB_C="$LIB_C $LIBS/riot/sys/memarray/memarray.c"
000810	                riot)        own="$o/adapter_riot.c.o $o/${L}_riot_sys_memarray_memarray.c.o" ;;
