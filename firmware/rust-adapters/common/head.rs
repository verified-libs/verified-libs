// The part every Rust adapter crate shares (one crate per library, the reviewer's ruling of 2026-12-14),
// included at each crate's root by include!, so that its items are where they were in the one library before.

use core::mem::MaybeUninit;
use core::ptr::{addr_of, addr_of_mut};

/// RB_SLOTS of the C build (bench.h), passed by the Makefile.
const RB_SLOTS: usize = parse(match option_env!("VL_RB_SLOTS") {
    Some(s) => s,
    None => "128",
});
const fn parse(s: &str) -> usize {
    let b = s.as_bytes();
    let mut i = 0;
    let mut v = 0;
    while i < b.len() {
        v = v * 10 + (b[i] - b'0') as usize;
        i += 1;
    }
    v
}

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    // The harness notices a board that stops answering ("stalled").
    loop {}
}

unsafe fn put(p: usize, v: u8) {
    unsafe { *(p as *mut u8) = v }
}
unsafe fn src<'a>(p: usize, n: usize) -> &'a [u8] {
    unsafe { core::slice::from_raw_parts(p as *const u8, n) }
}
unsafe fn dst<'a>(p: usize, n: usize) -> &'a mut [u8] {
    unsafe { core::slice::from_raw_parts_mut(p as *mut u8, n) }
}

macro_rules! loop_n {
    ($push_n:ident, $pop_n:ident, $push:ident, $pop:ident) => {
        #[unsafe(no_mangle)]
        #[inline(never)]
        pub extern "C" fn $push_n(p: usize, n: usize) -> u32 {
            let s = unsafe { src(p, n) };
            let mut i = 0;
            while i < n && $push(s[i] as usize, 0) != 0 {
                i += 1;
            }
            i as u32
        }
        #[unsafe(no_mangle)]
        #[inline(never)]
        pub extern "C" fn $pop_n(p: usize, n: usize) -> u32 {
            let mut i = 0;
            while i < n && $pop(p + i, 0) != 0 {
                i += 1;
            }
            i as u32
        }
    };
}
