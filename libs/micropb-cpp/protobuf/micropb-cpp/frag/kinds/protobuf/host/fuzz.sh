000163	SHOWN="$SHOWN micropb_cpp"
000380	    micropb_cpp)
000390	        clang++ -std=c++23 $OBJ -fno-exceptions -fno-rtti -I/k -I$D/micropb_cpp3/1 -I$L/micropb_cpp/src -c /k/adapter_micropb_cpp.cpp -o $o/adapter.o || return 1 ;;
