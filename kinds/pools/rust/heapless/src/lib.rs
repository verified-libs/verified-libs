//! The C interface of the Rust pool heapless (one crate per library) (adapter_heapless.c beside it builds the pool_adapter
//! of each from these functions). One pool of POOL_BLOCKS blocks of
//! POOL_BLOCK_SIZE bytes each, as pool.h; the block type is
//! `MaybeUninit<[u8; 32]>`, so that neither library copies a value into a block
//! when it hands it out. Each pool's state and blocks lie between two canary
//! arrays (`Guarded`), as POOL_GUARDED in pool.h.
#![cfg_attr(target_os = "none", no_std)]

include!("../../common.rs");

// ---------------------------------------------------------------- heapless
//
// heapless's BoxPool, with its singleton (BoxPoolImpl) and its blocks in a
// guarded static of ours instead of the one `box_pool!` declares: the macro
// expands to exactly this impl (src/pool/boxed.rs, `box_pool!`). Since 0.9.4 a
// heapless Box can be turned into a raw pointer and back (Box::into_raw,
// Box::from_raw, src/pool/boxed.rs:188 and :200): alloc hands out the pointer,
// free takes it back; no table of live Boxes (tools-v1.18, the adapter changed
// with the pin). init gives the pool a new singleton and every block to it
// again, so that a run starts with all blocks free whatever the last one held.

mod hl {
    use super::*;
    use heapless::pool::boxed::{Box, BoxBlock, BoxPool, BoxPoolImpl};

    pub struct HlPool;
    #[repr(C)]
    pub struct State {
        pub pool: BoxPoolImpl<Block>,
        pub blocks: [BoxBlock<Block>; POOL_BLOCKS],
    }
    pub static mut G: Guarded<State> = Guarded {
        canary_lo: [0; CANARY_WORDS],
        v: State {
            pool: BoxPoolImpl::new(),
            blocks: [const { BoxBlock::new() }; POOL_BLOCKS],
        },
        canary_hi: [0; CANARY_WORDS],
    };
    impl BoxPool for HlPool {
        type Data = Block;
        fn singleton() -> &'static BoxPoolImpl<Block> {
            unsafe { &(*core::ptr::addr_of!(G)).v.pool }
        }
    }
    pub fn init() {
        unsafe {
            let g = &mut *core::ptr::addr_of_mut!(G);
            g.v.pool = BoxPoolImpl::new();
            for b in g.v.blocks.iter_mut() {
                HlPool::manage(&mut *(b as *mut BoxBlock<Block>));
            }
        }
    }
    pub fn alloc() -> usize {
        match HlPool::alloc(MaybeUninit::uninit()) {
            Ok(b) => Box::into_raw(b) as usize,
            Err(_) => 0,
        }
    }
    pub fn free(p: usize) -> u32 {
        let (lo, hi) = region();
        if p < lo || p >= hi {
            return 0;
        }
        // SAFETY: the harness frees only what alloc handed out, once
        drop(unsafe { Box::<HlPool>::from_raw(p as *mut Block) });
        1
    }
    pub fn region() -> (usize, usize) {
        let lo = unsafe { core::ptr::addr_of!(G.v.blocks) } as usize;
        (lo, lo + core::mem::size_of::<[BoxBlock<Block>; POOL_BLOCKS]>())
    }
    pub const ALIGN: usize = core::mem::align_of::<BoxBlock<Block>>();
}

// ------------------------------------------------------------- C interface

#[no_mangle]
pub extern "C" fn vl_heapless_init() {
    hl::init()
}
#[no_mangle]
pub extern "C" fn vl_heapless_alloc(_a: usize, _b: usize) -> usize {
    hl::alloc()
}
#[no_mangle]
pub extern "C" fn vl_heapless_free(a: usize, _b: usize) -> u32 {
    hl::free(a)
}
#[no_mangle]
pub extern "C" fn vl_heapless_region(lo: &mut usize, hi: &mut usize) {
    (*lo, *hi) = hl::region();
}
#[no_mangle]
pub extern "C" fn vl_heapless_align() -> u32 {
    hl::ALIGN as u32
}
#[no_mangle]
pub extern "C" fn vl_heapless_canaries(lo: &mut *mut u32, hi: &mut *mut u32) {
    unsafe {
        *lo = core::ptr::addr_of_mut!(hl::G.canary_lo) as *mut u32;
        *hi = core::ptr::addr_of_mut!(hl::G.canary_hi) as *mut u32;
    }
}


#[cfg(test)]
mod tests {
    use super::*;

    include!("../../test_common.rs");

    // Not under Miri: there heapless's pool reaches its LL/SC path (Arm inline
    // assembly, src/pool/treiber/llsc.rs line 133, "ldrex"), which Miri cannot
    // run; the native host build takes its CAS path (treiber/cas.rs). Seen on
    // 2026-11-26; the likely cause is heapless's build-script probe for `clrex`
    // (build.rs), which is not code-generated under cargo-miri.
    #[test]
    #[cfg_attr(miri, ignore)]
    fn heapless_pool() {
        exercise(vl_heapless_init, vl_heapless_alloc, vl_heapless_free);
    }

}
