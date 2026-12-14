// The part both pools crates share (one crate per library, the reviewer's ruling of 2026-12-14), included at
// each crate's root by include!, as it stood in the one crate before.
#[cfg(target_os = "none")]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

use core::mem::MaybeUninit;
use core::ptr::NonNull;

pub const POOL_BLOCKS: usize = 32;
pub const POOL_BLOCK_SIZE: usize = 32;
const CANARY_WORDS: usize = 4;
type Block = MaybeUninit<[u8; POOL_BLOCK_SIZE]>;

#[repr(C)]
pub struct Guarded<T> {
    pub canary_lo: [u32; CANARY_WORDS],
    pub v: T,
    pub canary_hi: [u32; CANARY_WORDS],
}

