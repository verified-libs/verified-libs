000400	FR="-I$H/shims/freertos -I$H/build/libs/freertos-kernel/include"
000410	gcc $F -std=c11 $FR -c $H/adapters_own/adapter_freertos_sb_crit.c -o $B/adapter_freertos_sb_crit.o
000420	gcc $F -std=c11 $FR -c $H/build/libs/freertos-kernel/stream_buffer.c -o $B/freertos_stream_buffer.o
000430	gcc $F -std=c11 $FR -c $H/shims/freertos/freertos_shim.c -o $B/freertos_shim.o
000450-tools-01-freertos-kernel-01	V="$V; freertos-kernel $(git -C $H/build/libs/freertos-kernel log --oneline -1 | cut -c1-40)"
