//! hmac-sha256's glue for the cryptographic-primitives kind: the crate hmac-sha256 1.1.17 behind the C interface its
//! adapter (adapter_hmac_sha256.c) calls, with the crate's own API only (src/lib.rs at 1.1.17: `Hash::new` 298,
//! `update` 342, `finalize` 357, "Computes the SHA-256 hash of all previously absorbed content", `Hash::hash` 461):
//!   vl_hmac_sha256_ctx_size() -> u32            the bytes of a Hash kept in the harness's buffer
//!   vl_hmac_sha256_oneshot(msg, len, out)       Hash::hash
//!   vl_hmac_sha256_init(ctx), _update(ctx, msg, len), _final(ctx, out)   new, update, finalize
//! The Hash lives in the harness's buffer (CRYPTO_CTX_MAX bytes, aligned to 8): written at init, read out (moved) at
//! final, its size and alignment checked at compile time. A message of length 0 is the empty slice. The feature
//! opt_size (Cargo.toml: this crate's feature passes it on) is the second configuration's. On a board (target_os =
//! "none") the glue is no_std with a panic handler that stops (the crate itself is no_std, its src/lib.rs:38).
#![cfg_attr(target_os = "none", no_std)]

use core::{mem, ptr, slice};
use hmac_sha256::Hash;

#[cfg(target_os = "none")]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

const _: () = assert!(mem::align_of::<Hash>() <= 8 && mem::size_of::<Hash>() <= 512);

unsafe fn bytes<'a>(p: *const u8, n: usize) -> &'a [u8] {
    if n == 0 {
        &[]
    } else {
        slice::from_raw_parts(p, n)
    }
}

#[no_mangle]
pub extern "C" fn vl_hmac_sha256_ctx_size() -> u32 {
    mem::size_of::<Hash>() as u32
}

#[no_mangle]
pub unsafe extern "C" fn vl_hmac_sha256_oneshot(msg: *const u8, len: usize, out: *mut u8) {
    let d = Hash::hash(bytes(msg, len));
    ptr::copy_nonoverlapping(d.as_ptr(), out, 32);
}

#[no_mangle]
pub unsafe extern "C" fn vl_hmac_sha256_init(ctx: *mut u8) {
    ptr::write(ctx as *mut Hash, Hash::new());
}

#[no_mangle]
pub unsafe extern "C" fn vl_hmac_sha256_update(ctx: *mut u8, msg: *const u8, len: usize) {
    (*(ctx as *mut Hash)).update(bytes(msg, len));
}

#[no_mangle]
pub unsafe extern "C" fn vl_hmac_sha256_final(ctx: *mut u8, out: *mut u8) {
    let d = ptr::read(ctx as *const Hash).finalize();
    ptr::copy_nonoverlapping(d.as_ptr(), out, 32);
}
