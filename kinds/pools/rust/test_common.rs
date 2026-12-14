// The Miri tests' exercise, shared by both pools crates (included in each crate's tests module).
    fn exercise(init: extern "C" fn(), alloc: extern "C" fn(usize, usize) -> usize, free: extern "C" fn(usize, usize) -> u32) {
        init();
        let mut held: [(usize, u8); POOL_BLOCKS] = [(0, 0); POOL_BLOCKS];
        let mut n = 0usize;
        let mut rng: u32 = 0x9E37_79B9;
        let mut stamp: u8 = 0;
        for _ in 0..600 {
            rng ^= rng << 13;
            rng ^= rng >> 17;
            rng ^= rng << 5;
            if n == 0 || (n <= POOL_BLOCKS && rng & 1 == 1) {
                let p = alloc(0, 0);
                if n == POOL_BLOCKS {
                    assert_eq!(p, 0, "a block beyond POOL_BLOCKS");
                    continue;
                }
                assert_ne!(p, 0, "no block although fewer than POOL_BLOCKS are held");
                assert!(held[..n].iter().all(|&(q, _)| q != p), "a block handed out twice");
                stamp = stamp.wrapping_add(1);
                unsafe { core::ptr::write_bytes(p as *mut u8, stamp, POOL_BLOCK_SIZE) };
                held[n] = (p, stamp);
                n += 1;
            } else {
                let k = (rng as usize / 2) % n;
                let (p, s) = held[k];
                let ok = unsafe { core::slice::from_raw_parts(p as *const u8, POOL_BLOCK_SIZE) }.iter().all(|&b| b == s);
                assert!(ok, "a held block was changed");
                assert_eq!(free(p, 0), 1);
                held[k] = held[n - 1];
                n -= 1;
            }
        }
        while n > 0 {
            n -= 1;
            assert_eq!(free(held[n].0, 0), 1);
        }
        for i in 0..POOL_BLOCKS {
            held[i].0 = alloc(0, 0);
            assert_ne!(held[i].0, 0, "a block lost");
        }
        assert_eq!(alloc(0, 0), 0);
        for h in held.iter() {
            assert_eq!(free(h.0, 0), 1);
        }
    }

