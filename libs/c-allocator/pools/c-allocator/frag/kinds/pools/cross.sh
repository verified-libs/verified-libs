000224	C_CONFIGS="$C_CONFIGS c_allocator"; INC_LIB="$INC_LIB -I$LIBS/c-allocator/src -DALLOC_LOCK_NONE"; OWN_C="$OWN_C adapter_c_allocator.c"
000225	LIB_C="$LIB_C $LIBS/c-allocator/src/fb_allocator.c"; LIB_CXX="$LIB_CXX $LIBS/c-allocator/src/LockGuard.cpp"
000850	                c_allocator) own="$o/adapter_c_allocator.c.o $o/${L}_c-allocator_src_fb_allocator.c.o $o/${L}_c-allocator_src_LockGuard.cpp.o" ;;
