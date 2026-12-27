000370	g++ $F -std=c++20 -fno-exceptions -fno-rtti -I$H/build/libs/etl/include -c $H/adapters_own/adapter_etl_bip.cpp \
000380	    -o $B/adapter_etl_bip.o
000400-tools-01-etl-01	V="$V; etl $(git -C $H/build/libs/etl log --oneline -1 | cut -c1-40)"
