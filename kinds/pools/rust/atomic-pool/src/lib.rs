//! The C interface of the Rust pool atomic-pool (one crate per library) (adapter_atomic_pool.c beside it builds the pool_adapter
//! of each from these functions). One pool of POOL_BLOCKS blocks of
//! POOL_BLOCK_SIZE bytes each, as pool.h; the block type is
//! `MaybeUninit<[u8; 32]>`, so that neither library copies a value into a block
//! when it hands it out. Each pool's state and blocks lie between two canary
//! arrays (`Guarded`), as POOL_GUARDED in pool.h.
#![cfg_attr(target_os = "none", no_std)]

include!("../../common.rs");

// ------------------------------------------------------------- atomic-pool
//
// atomic-pool's Pool, with its storage in a guarded static of ours instead of
// the one `pool!` declares: the macro expands to exactly this impl
// (src/lib.rs, `pool!`). Box::into_raw and Box::from_raw carry a block across
// the C interface; no table is needed.

mod ap {
    use super::*;
    use atomic_pool::{Box, Pool, PoolStorageImpl};

    pub struct ApPool;
    type Storage = PoolStorageImpl<Block, POOL_BLOCKS, { POOL_BLOCKS.div_ceil(atomic_pool::ATOMICU32_BITS) }>;
    pub static mut G: Guarded<Storage> = Guarded { canary_lo: [0; CANARY_WORDS], v: Storage::new(), canary_hi: [0; CANARY_WORDS] };
    impl Pool for ApPool {
        type Item = Block;
        type Storage = Storage;
        fn get() -> &'static Storage {
            unsafe { &(*core::ptr::addr_of!(G)).v }
        }
    }
    pub fn alloc() -> usize {
        Box::<ApPool>::new(MaybeUninit::uninit()).map_or(0, |b| Box::into_raw(b).as_ptr() as usize)
    }
    pub fn free(p: usize) -> u32 {
        match NonNull::new(p as *mut Block) {
            Some(nn) => {
                drop(unsafe { Box::<ApPool>::from_raw(nn) });
                1
            }
            None => 0,
        }
    }
    pub fn region() -> (usize, usize) {
        let lo = unsafe { core::ptr::addr_of!(G.v) } as usize;
        (lo, lo + core::mem::size_of::<Storage>())
    }
    pub const ALIGN: usize = core::mem::align_of::<Block>();
}

/// atomic-pool has no reset: init() is empty; the test gives every block back
/// at the end of each run, before the next init.
#[no_mangle]
pub extern "C" fn vl_atomic_pool_init() {}
#[no_mangle]
pub extern "C" fn vl_atomic_pool_alloc(_a: usize, _b: usize) -> usize {
    ap::alloc()
}
#[no_mangle]
pub extern "C" fn vl_atomic_pool_free(a: usize, _b: usize) -> u32 {
    ap::free(a)
}
#[no_mangle]
pub extern "C" fn vl_atomic_pool_region(lo: &mut usize, hi: &mut usize) {
    (*lo, *hi) = ap::region();
}
#[no_mangle]
pub extern "C" fn vl_atomic_pool_align() -> u32 {
    ap::ALIGN as u32
}
#[no_mangle]
pub extern "C" fn vl_atomic_pool_canaries(lo: &mut *mut u32, hi: &mut *mut u32) {
    unsafe {
        *lo = core::ptr::addr_of_mut!(ap::G.canary_lo) as *mut u32;
        *hi = core::ptr::addr_of_mut!(ap::G.canary_hi) as *mut u32;
    }
}


#[cfg(test)]
mod tests {
    use super::*;

    include!("../../test_common.rs");

    #[test]
    fn atomic_pool() {
        exercise(vl_atomic_pool_init, vl_atomic_pool_alloc, vl_atomic_pool_free);
    }
}
