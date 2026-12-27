000350	g++ $F -std=c++20 -fno-exceptions -fno-rtti -DLOCKFREE_CACHE_COHERENT=false -DLOCKFREE_CACHELINE_LENGTH=64 \
000360	    -I$H/build/libs/lockfree-dnedic -c $H/adapters_own/adapter_lockfree_bip.cpp -o $B/adapter_lockfree_bip.o
000400-tools-01-a-lockfree-dnedic-01	V="$V; lockfree $(git -C $H/build/libs/lockfree-dnedic log --oneline -1 | cut -c1-40)"
