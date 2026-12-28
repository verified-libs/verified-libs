000220	try lwip -Ishims/lwip -I$L/lwip/src/include -I$L/lwip/src -c adapter_lwip.c
000230	try lwip_port -Ishims/lwip -I$L/lwip/src/include -c shims/lwip/sys_arch.c
000240	try lwip_memp -w -Ishims/lwip -I$L/lwip/src/include -c $L/lwip/src/core/memp.c
