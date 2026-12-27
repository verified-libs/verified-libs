000370	LW=$H/build/libs/lwrb/lwrb/src
000380	gcc $F -std=c11 -I$LW/include -c $H/adapters_own/adapter_lwrb_lock.c -o $B/adapter_lwrb_lock.o
000390	gcc $F -std=c11 -I$LW/include -c $LW/lwrb/lwrb.c -o $B/lwrb.o
000450-tools-01-a-lwrb-01	V="$V; lwrb $(git -C $H/build/libs/lwrb log --oneline -1 | cut -c1-40)"
