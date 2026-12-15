000150	DS=$LIBS/diffstorm-cb-547d0812/src
000160	DSNEW=$LIBS/diffstorm-cb/src
000220	# diffstorm variants (copies; original untouched):
000230	#  ds_ow:     the overwrite-flag load at cb.c:373 uses the library's own
000240	#             CB_ATOMIC_LOAD_OW (1-byte) instead of a 32-bit load
000250	#  ds_ow_acq: ds_ow + one barrier after the consumer's index loads
000260	mkdir -p build/ds_ow build/ds_ow_acq
000270	sed '373s/CB_ATOMIC_LOAD(&cb_ptr->overwrite)/CB_ATOMIC_LOAD_OW(cb_ptr)/' "../../$DS/cb.c" > build/ds_ow/cb.c
000280	grep -q 'CB_ATOMIC_LOAD_OW(cb_ptr)) {' build/ds_ow/cb.c || { echo "ds_ow: patch did not apply" >&2; exit 1; }
000290	awk '/^cb_result_t cb_remove_ex\(/{inr=1}
000300	     inr && /CbIndex current_in = CB_ATOMIC_LOAD\(&cb_ptr->in\);/{print; print "    CB_MEMORY_BARRIER(); /* added: acquire ordering */"; inr=0; next}
000310	     {print}' build/ds_ow/cb.c > build/ds_ow_acq/cb.c
000320	grep -q 'added: acquire ordering' build/ds_ow_acq/cb.c || { echo "ds_ow_acq: patch did not apply" >&2; exit 1; }
000330	for d in ds_ow ds_ow_acq; do cp ../../$DS/*.h build/$d/; done
001110	  echo '== diffstorm cb (findings, see ../findings/)'
001120	  check 'diffstorm 547d0812 as is'                     fail diffstorm_spsc.c -I$DS || ok=1
001130	  check 'diffstorm 3a3df1c (fixed upstream) as is' pass diffstorm_spsc.c -DCB_ATOMIC_INDEX_TYPE=uint32_t -I$DSNEW || ok=1
001140	  check 'diffstorm, 1-byte overwrite load only'        fail diffstorm_spsc.c -Iverify/genmc/build/ds_ow || ok=1
001150	  check 'diffstorm, 1-byte overwrite load + acquire'   pass diffstorm_spsc.c -Iverify/genmc/build/ds_ow_acq || ok=1
001150-diffstorm-cb-01	  check 'diffstorm 3a3df1c block calls, threshold 1' pass cb_block.c -DCB_ATOMIC_INDEX_TYPE=uint32_t -DCB_MEMCPY_THRESHOLD=1 -DBLK=2 -DBUF=4 -I$DSNEW || ok=1
001150-diffstorm-cb-02	  check 'diffstorm 3a3df1c block calls, threshold 8' pass cb_block.c -DCB_ATOMIC_INDEX_TYPE=uint32_t -DBLK=8 -DBUF=16 -I$DSNEW || ok=1
