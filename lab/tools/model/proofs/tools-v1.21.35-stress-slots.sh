# main.c of both tools versions preprocessed for every board, flag set and library: the text must be the same
n=0; d=0
for b in nrf5340 stm32g0b1 stm32g474 stm32h723 samd20 rp2350; do
  case $b in nrf5340|rp2350) A="-mcpu=cortex-m33";; stm32g474) A="-mcpu=cortex-m4";; stm32h723) A="-mcpu=cortex-m7";; *) A="-mcpu=cortex-m0plus";; esac
  for f in "" "-DWITH_NORDIC" "-DWITH_OWN" "-DWITH_OWN -DWITH_NORDIC" "-DWITH_BIP" "-DWITH_BIP -DWITH_OWN" "-DWITH_DQ"; do
    [ $b != nrf5340 ] && case "$f" in *NORDIC*) continue;; esac
    for o in none 0 1 9 20 35 40 42 45 47; do
      D="$f"; [ $o = none ] || D="$D -DONLY_LIB=${o}u"
      h=$(for t in /a /b; do cd $t/firmware/nrf5340-rb-stress; arm-none-eabi-gcc $A -mthumb -std=c11 -ffreestanding -E -P -I. -I/j/firmware/nrf5340-rb-bench -I../common/$b $D main.c 2>/tmp/err | sha256sum; done | sort -u | wc -l)
      n=$((n+1)); [ "$h" = 1 ] || { d=$((d+1)); echo "DIFFERS $b $D"; }
    done; done; done
echo "$n forms of main.c, $d differ; last error text: $(head -c 100 /tmp/err)"
cd /b/firmware/nrf5340-rb-stress; arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -std=c11 -ffreestanding -E -P -I. -I/j/firmware/nrf5340-rb-bench -I../common/nrf5340 -DWITH_MI -DONLY_LIB=49u main.c | grep -c adapter_micoring_shadow
