#!/bin/sh
# the 2026-12-06 reproduction (t.cpp) and the non-trivial compile (nt.cpp) at the pin and the new head; container, no network
cd /tmp
for c in 073139bb 16aaae9; do
  echo "== $c"
  g++ --version | head -1
  g++ -std=c++17 -O2 -Wall -I/c/src-$c/include /c/check/t.cpp -o t_$c && ./t_$c; echo "exit $?"
  g++ -std=c++17 -O2 -I/c/src-$c/include -c /c/check/nt.cpp -o nt_$c.o > nt_$c.log 2>&1; echo "nt.cpp compile exit $?"; head -3 nt_$c.log
done
