000140	LWRB=$LIBS/lwrb/lwrb/src
000180	# lwrb mutant: every release store becomes relaxed (copy; original untouched)
000190	mkdir -p build/mutant/lwrb
000200	sed 's/memory_order_release/memory_order_relaxed/g' "../../$LWRB/lwrb/lwrb.c" > build/mutant/lwrb/lwrb.c
000610	    mut lwrb $k $LWRB/lwrb/lwrb.c lwrb/lwrb.c
001010	  echo '== lwrb'
001020	  check 'lwrb v3.4.0 (C11 atomics)'                    pass lwrb_spsc.c -I$LWRB/include -I$LWRB || ok=1
001030	  check 'control: LWRB_DISABLE_ATOMIC'                 fail lwrb_spsc.c -DLWRB_DISABLE_ATOMIC -I$LWRB/include -I$LWRB || ok=1
001040	  check 'control: release -> relaxed mutant'           fail lwrb_spsc.c -I$LWRB/include -Iverify/genmc/build/mutant || ok=1
001050	  check 'lwrb v3.4.0 lwrb_write_byte/lwrb_read_byte'   pass lwrb_spsc.c -DBYTE_API -I$LWRB/include -I$LWRB || ok=1
001060	  check 'control: byte API, LWRB_DISABLE_ATOMIC'       fail lwrb_spsc.c -DBYTE_API -DLWRB_DISABLE_ATOMIC -I$LWRB/include -I$LWRB || ok=1
001070	  check 'control: byte API, release -> relaxed mutant' fail lwrb_spsc.c -DBYTE_API -I$LWRB/include -Iverify/genmc/build/mutant || ok=1
001080	  check 'control: byte API, acquire -> relaxed mutant' fail lwrb_spsc.c -DBYTE_API -I$LWRB/include -Iverify/genmc/build/mut/lwrb-acq || ok=1
001090	  check 'probe FULL reachable: byte API'               fail lwrb_spsc.c -DBYTE_API -DPROBE_FULL -I$LWRB/include -I$LWRB || ok=1
001100	  check 'probe EMPTY reachable: byte API'              fail lwrb_spsc.c -DBYTE_API -DPROBE_EMPTY -I$LWRB/include -I$LWRB || ok=1
001660	  LW=\"-I$LWRB/include -I$LWRB\"
001680	  blk 'lwrb write/read, multi-byte'        LWRB_BLOCK     block_c.c   lwrb       yes \"\$BIG\" \$LW
001690	  check 'probe WRAP reachable: lwrb write/read'   fail block_c.c \$BIG -DLIB_LWRB_BLOCK -DPROBE_WRAP \$LW || ok=1
001700	  blk 'lwrb zero-copy (linear block)'      LWRB_ZC        block_c.c   lwrb       yes \"\$BIG\" \$LW
001710	  check 'probe WRAP reachable: lwrb zero-copy'    fail block_c.c \$BIG -DLIB_LWRB_ZC -DPROBE_WRAP \$LW || ok=1
