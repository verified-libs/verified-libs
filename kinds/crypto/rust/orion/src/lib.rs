//! orion's glue for the cryptographic-primitives kind: the crate orion 0.18.2 (its default features less
//! safe_api, which needs std: no_std with zeroize, the "hazardous" layer, src/lib.rs:50-51, 65) behind the C interface its adapter (adapter_orion.c) calls, with the crate's
//! own API only (src/hazardous/hash/sha2/sha256.rs at 0.18.2: `Sha256::new` 168, `update` 181 "Update state with
//! `data`. This can be called multiple times.", `finalize` 192, `Sha256::digest` 201 "Calculate a SHA256 digest of some
//! `data`."):
//!   vl_orion_ctx_size() -> u32            the bytes of a Sha256 kept in the harness's buffer
//!   vl_orion_oneshot(msg, len, out)       Sha256::digest
//!   vl_orion_init(ctx), _update(ctx, msg, len), _final(ctx, out)   new, update, finalize
//! Every call returns a Result; an error writes no digest (the harness's known answers then fail). The Sha256 lives
//! in the harness's buffer (CRYPTO_CTX_MAX bytes, aligned to 8): written at init, dropped in place at the end of final, where the
//! crate clears it (its Drop under the feature zeroize, src/hazardous/hash/sha2/mod.rs:150-166; finalize itself takes
//! &mut self and clears nothing), its size and alignment checked at compile time. Sha256::digest drops its own. A message of length 0 is the empty slice. On a board (target_os = "none") the glue
//! is no_std with a panic handler that stops.
#![cfg_attr(target_os = "none", no_std)]

use core::{mem, ptr, slice};
use orion::hazardous::hash::sha2::sha256::Sha256;

#[cfg(target_os = "none")]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

const _: () = assert!(mem::align_of::<Sha256>() <= 8 && mem::size_of::<Sha256>() <= 512);

unsafe fn bytes<'a>(p: *const u8, n: usize) -> &'a [u8] {
    if n == 0 {
        &[]
    } else {
        slice::from_raw_parts(p, n)
    }
}

#[no_mangle]
pub extern "C" fn vl_orion_ctx_size() -> u32 {
    mem::size_of::<Sha256>() as u32
}

#[no_mangle]
pub unsafe extern "C" fn vl_orion_oneshot(msg: *const u8, len: usize, out: *mut u8) {
    if let Ok(d) = Sha256::digest(bytes(msg, len)) {
        ptr::copy_nonoverlapping(d.as_ref().as_ptr(), out, 32);
    }
}

#[no_mangle]
pub unsafe extern "C" fn vl_orion_init(ctx: *mut u8) {
    ptr::write(ctx as *mut Sha256, Sha256::new());
}

#[no_mangle]
pub unsafe extern "C" fn vl_orion_update(ctx: *mut u8, msg: *const u8, len: usize) {
    let _ = (*(ctx as *mut Sha256)).update(bytes(msg, len));
}

#[no_mangle]
pub unsafe extern "C" fn vl_orion_final(ctx: *mut u8, out: *mut u8) {
    let s = &mut *(ctx as *mut Sha256);
    if let Ok(d) = s.finalize() {
        ptr::copy_nonoverlapping(d.as_ref().as_ptr(), out, 32);
    }
    ptr::drop_in_place(s);
}
