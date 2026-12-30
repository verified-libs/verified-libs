//! orion's ChaCha20-Poly1305 glue for the cryptographic-primitives kind: the crate orion 0.18.2 (its default features less
//! safe_api, which needs std) behind the C interface its adapter (adapter_orion_aead.c) calls, with the crate's own API
//! only. A refused tag and any other error are one error type in orion (UnknownCryptoError): open answers "refused" for it.
//! On a board (target_os = "none") the glue is no_std with a panic handler that stops.
#![cfg_attr(target_os = "none", no_std)]

use core::slice;
use orion::hazardous::aead::chacha20poly1305::{ChaCha20Poly1305, Nonce, SecretKey, Tag};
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
unsafe fn array<const N: usize>(p: *const u8) -> [u8; N] {
    let mut a = [0u8; N];
    a.copy_from_slice(slice::from_raw_parts(p, N));
    a
}

unsafe fn ad<'a>(p: *const u8, n: usize) -> Option<&'a [u8]> {
    if p.is_null() { None } else { Some(bytes(p, n)) }
}
unsafe fn keys(key: *const u8, nonce: *const u8) -> Option<(SecretKey, Nonce)> {
    match SecretKey::try_from(bytes(key, 32)) {
        Ok(k) => Some((k, Nonce::from(array::<12>(nonce)))),
        Err(_) => None,
    }
}

#[no_mangle]
pub unsafe extern "C" fn vl_orion_aead_seal(key: *const u8, nonce: *const u8, aad: *const u8, aad_len: usize, len: usize, out: *mut u8, tag: *mut u8) -> u32 {
    let Some((k, n)) = keys(key, nonce) else { return ERROR };
    match ChaCha20Poly1305::seal_inplace(&k, &n, ad(aad, aad_len), bytes_mut(out, len)) {
        Ok(t) => {
            bytes_mut(tag, 16).copy_from_slice(t.unprotected_as_ref());
            OK
        }
        Err(_) => ERROR,
    }
}

#[no_mangle]
pub unsafe extern "C" fn vl_orion_aead_open(key: *const u8, nonce: *const u8, aad: *const u8, aad_len: usize, len: usize, tag: *const u8, out: *mut u8) -> u32 {
    let Some((k, n)) = keys(key, nonce) else { return ERROR };
    let Ok(t) = Tag::try_from(bytes(tag, 16)) else { return ERROR };
    match ChaCha20Poly1305::open_inplace(&k, &n, &t, ad(aad, aad_len), bytes_mut(out, len)) {
        Ok(()) => OK,
        Err(_) => REFUSED,
    }
}

#[cfg(not(target_os = "none"))]
#[no_mangle]
pub unsafe extern "C" fn vl_orion_aead_open_joined(key: *const u8, nonce: *const u8, aad: *const u8, aad_len: usize, input: *const u8, in_len: usize, out: *mut u8) -> u32 {
    let Some((k, n)) = keys(key, nonce) else { return ERROR };
    match ChaCha20Poly1305::open(&k, &n, bytes(input, in_len), ad(aad, aad_len), bytes_mut(out, in_len.saturating_sub(16))) {
        Ok(()) => OK,
        Err(_) => REFUSED,
    }
}

#[cfg(not(target_os = "none"))]
#[no_mangle]
pub unsafe extern "C" fn vl_orion_aead_keystream(key: *const u8, nonce: *const u8, counter: u32, input: *const u8, len: usize, out: *mut u8) -> u32 {
    use orion::hazardous::stream::chacha20::ChaCha20;
    let Some((k, n)) = keys(key, nonce) else { return ERROR };
    let o = bytes_mut(out, len);
    o.copy_from_slice(bytes(input, len));
    let mut c = ChaCha20::new(&k, &n);
    c.set_position(counter);
    if c.xor_keystream_into(o).is_ok() { OK } else { ERROR }
}
