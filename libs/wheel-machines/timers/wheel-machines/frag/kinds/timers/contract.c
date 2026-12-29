000510-wheel-machines-01	extern const timer_adapter adapter_wheel_machines;
000590-wheel-machines-01	    /* its expiry is a drain in the main loop, behind one &mut borrow; nothing about interrupts (README.md, src/lib.rs) */
000590-wheel-machines-02	    { &adapter_wheel_machines, NA, OUTSIDE },
