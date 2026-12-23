//! RustCrypto sha2's glue for the cryptographic-primitives kind: the crate sha2 0.11.3 behind the C interface its
//! adapter (adapter_rustcrypto_sha2.c) calls, with the crate's own API only (README.md at 0.11.3, "Usage" 25-31:
//! `Sha256::digest(data)`; "Incremental API" 35-44: `Sha256::new()`, `update`, `finalize`):
//!   vl_rustcrypto_sha2_ctx_size() -> u32            the bytes of a Sha256 kept in the harness's buffer
//!   vl_rustcrypto_sha2_oneshot(msg, len, out)       Sha256::digest
//!   vl_rustcrypto_sha2_init(ctx), _update(ctx, msg, len), _final(ctx, out)   new, update, finalize
//! The Sha256 lives in the harness's buffer (CRYPTO_CTX_MAX bytes, aligned to 8): written at init, read out (moved) at
//! final, its size and alignment checked at compile time. A message of length 0 is the empty slice (the crate takes
//! slices; it never sees a pointer). The backend is the crate's own choice on a board (soft on Cortex-M) and forced
//! by --cfg on the host (build.txt). On a board (target_os = "none") the crate is no_std with a panic handler that
//! stops.
#![cfg_attr(target_os = "none", no_std)]

use core::{mem, ptr, slice};
use sha2::{Digest, Sha256};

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
pub extern "C" fn vl_rustcrypto_sha2_ctx_size() -> u32 {
    mem::size_of::<Sha256>() as u32
}

#[no_mangle]
pub unsafe extern "C" fn vl_rustcrypto_sha2_oneshot(msg: *const u8, len: usize, out: *mut u8) {
    let d = Sha256::digest(bytes(msg, len));
    ptr::copy_nonoverlapping(d.as_ptr(), out, 32);
}

#[no_mangle]
pub unsafe extern "C" fn vl_rustcrypto_sha2_init(ctx: *mut u8) {
    ptr::write(ctx as *mut Sha256, Sha256::new());
}

#[no_mangle]
pub unsafe extern "C" fn vl_rustcrypto_sha2_update(ctx: *mut u8, msg: *const u8, len: usize) {
    (*(ctx as *mut Sha256)).update(bytes(msg, len));
}

#[no_mangle]
pub unsafe extern "C" fn vl_rustcrypto_sha2_final(ctx: *mut u8, out: *mut u8) {
    let d = ptr::read(ctx as *const Sha256).finalize();
    ptr::copy_nonoverlapping(d.as_ptr(), out, 32);
}
