000510	    mut rigtorp $k $LIBS/rigtorp-spscqueue/include/rigtorp/SPSCQueue.h rigtorp/SPSCQueue.h
001230	    # rigtorp from cd49c7c uses C++20 (requires-clauses); its earlier pin builds the same as C++20
001240	    [ \$def = RIGTORP ] && flags=\"-std=c++20 -fno-exceptions -Iverify/genmc/shims\"
001330	  lib 'rigtorp SPSCQueue $(pin rigtorp-spscqueue)'        RIGTORP    spsc_cxx.cpp -I$LIBS/rigtorp-spscqueue/include
