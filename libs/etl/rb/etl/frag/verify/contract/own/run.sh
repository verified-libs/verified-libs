000360	g++ $F -std=c++20 -fno-exceptions -fno-rtti -I$H/build/libs/etl/include -c $H/adapters_own/adapter_etl_mp.cpp \
000370	    -o $B/adapter_etl_mp.o
000390-tools-01-etl-01	V="$V; etl $(git -C $H/build/libs/etl log --oneline -1 | cut -c1-40)"
