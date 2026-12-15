000550	    mut polycratia $k $LIBS/polycratia-spscring/include/spscring/spscring.hpp spscring/spscring.hpp
001220	    [ \$def = POLYCRATIA ] && flags=\"-std=c++17 -Iverify/genmc/shims\"   # needs exceptions
001350	  lib 'polycratia spscring $(pin polycratia-spscring)'     POLYCRATIA spsc_cxx.cpp -I$LIBS/polycratia-spscring/include
001560	    [ \$def = POLYCRATIA_N ] && flags=\"-std=c++17 -Iverify/genmc/shims\"   # needs exceptions
001740	  blk 'polycratia try_push_n/try_pop_n'    POLYCRATIA_N   block_cxx.cpp polycratia yes \"\$BIG\" -I$LIBS/polycratia-spscring/include
