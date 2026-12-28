//! kevy-crypto's ChaCha20-Poly1305 glue for the cryptographic-primitives kind: the crate kevy-crypto 7.0.0 (no features) behind
//! the C interface its adapter (adapter_kevy_crypto.c) calls, with the crate's own API only. On a board (target_os =
//! "none") the glue is no_std with a panic handler that stops.
#![cfg_attr(target_os = "none", no_std)]

use core::slice;
use kevy_crypto::aead;
const OK: u32 = 0;
const REFUSED: u32 = 1;
#[allow(dead_code)]
const ERROR: u32 = 2;

#[cfg(target_os = "none")]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

unsafe fn bytes<'a>(p: *const u8, n: usize) -> &'a [u8] {
    if n == 0 { &[] } else { slice::from_raw_parts(p, n) }
}
unsafe fn bytes_mut<'a>(p: *mut u8, n: usize) -> &'a mut [u8] {
    if n == 0 { &mut [] } else { slice::from_raw_parts_mut(p, n) }
}

#[no_mangle]
pub unsafe extern "C" fn vl_kevy_crypto_seal(key: *const u8, nonce: *const u8, aad: *const u8, aad_len: usize, len: usize, out: *mut u8, tag: *mut u8) -> u32 {
    let t = aead::seal(&*(key as *const [u8; 32]), &*(nonce as *const [u8; 12]), bytes(aad, aad_len), bytes_mut(out, len));
    bytes_mut(tag, 16).copy_from_slice(&t);
    OK
}

#[no_mangle]
pub unsafe extern "C" fn vl_kevy_crypto_open(key: *const u8, nonce: *const u8, aad: *const u8, aad_len: usize, len: usize, tag: *const u8, out: *mut u8) -> u32 {
    match aead::open(&*(key as *const [u8; 32]), &*(nonce as *const [u8; 12]), bytes(aad, aad_len), bytes_mut(out, len), &*(tag as *const [u8; 16])) {
        Ok(()) => OK,
        Err(_) => REFUSED,
    }
}
