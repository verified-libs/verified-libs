//! rust-bitcoin's ChaCha20-Poly1305 glue for the cryptographic-primitives kind: the crate chacha20-poly1305 0.3.0 (without
//! its default feature std) behind the C interface its adapter (adapter_bitcoin_chacha20_poly1305.c) calls, with the
//! crate's own API only. On x86_64 the crate takes its SSE2 code for each full 256 bytes, which cannot be switched off
//! there; the rest of a message, and everything on a board, is its portable code. On a board (target_os = "none") the glue
//! is no_std with a panic handler that stops.
#![cfg_attr(target_os = "none", no_std)]

use core::slice;
use chacha20_poly1305::{ChaCha20Poly1305, Key, Nonce};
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

#[no_mangle]
pub unsafe extern "C" fn vl_bitcoin_chacha20_poly1305_seal(key: *const u8, nonce: *const u8, aad: *const u8, aad_len: usize, len: usize, out: *mut u8, tag: *mut u8) -> u32 {
    let c = ChaCha20Poly1305::new(Key::new(array::<32>(key)), Nonce::new(array::<12>(nonce)));
    let t = c.encrypt(bytes_mut(out, len), ad(aad, aad_len));
    bytes_mut(tag, 16).copy_from_slice(&t);
    OK
}

#[no_mangle]
pub unsafe extern "C" fn vl_bitcoin_chacha20_poly1305_open(key: *const u8, nonce: *const u8, aad: *const u8, aad_len: usize, len: usize, tag: *const u8, out: *mut u8) -> u32 {
    let c = ChaCha20Poly1305::new(Key::new(array::<32>(key)), Nonce::new(array::<12>(nonce)));
    match c.decrypt(bytes_mut(out, len), array::<16>(tag), ad(aad, aad_len)) {
        Ok(()) => OK,
        Err(_) => REFUSED,
    }
}

#[cfg(not(target_os = "none"))]
#[no_mangle]
pub unsafe extern "C" fn vl_bitcoin_chacha20_poly1305_keystream(key: *const u8, nonce: *const u8, counter: u32, input: *const u8, len: usize, out: *mut u8) -> u32 {
    let o = bytes_mut(out, len);
    o.copy_from_slice(bytes(input, len));
    let mut c = chacha20_poly1305::chacha20::ChaCha20::new_from_block(Key::new(array::<32>(key)), Nonce::new(array::<12>(nonce)), counter);
    c.apply_keystream(o);
    OK
}
