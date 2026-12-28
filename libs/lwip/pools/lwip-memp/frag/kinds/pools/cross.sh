000226	C_CONFIGS="$C_CONFIGS lwip"; INC_LIB="$INC_LIB -Ishims/lwip -I$LIBS/lwip/src/include"; OWN_C="$OWN_C adapter_lwip.c shims/lwip/sys_arch.c"; LIB_C="$LIB_C $LIBS/lwip/src/core/memp.c"
000860	                lwip)        own="$o/adapter_lwip.c.o $o/shims_lwip_sys_arch.c.o $o/${L}_lwip_src_core_memp.c.o" ;;
