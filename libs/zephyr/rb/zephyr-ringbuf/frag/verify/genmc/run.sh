000620	    mut zephyr $k $LIBS/zephyr-ringbuf/include/zephyr/sys/ring_buffer.h zephyr/sys/ring_buffer.h
001410	  lib 'Zephyr ring_buf v4.5.0 (CONFIG_SMP)' ZEPHYR   spsc_c.c     -Ifirmware/nrf5340-rb-bench/shims/zephyr -I$LIBS/zephyr-ringbuf/include
001790	  ZR=\"-Ifirmware/nrf5340-rb-bench/shims/zephyr -I$LIBS/zephyr-ringbuf/include\"
001800	  blk 'Zephyr put/get, multi-byte (SMP)'    ZEPHYR_BLOCK   block_c.c   zephyr     yes \"\$BIG\" \$ZR
001810	  blk 'Zephyr zero-copy put_ptr/get_ptr (SMP)' ZEPHYR_ZC   block_c.c   zephyr     yes \"\$BIG\" \$ZR
