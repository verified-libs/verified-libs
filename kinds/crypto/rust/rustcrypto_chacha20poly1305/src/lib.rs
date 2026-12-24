//! RustCrypto's ChaCha20-Poly1305 glue for the cryptographic-primitives kind: the crate chacha20poly1305 0.11.0 (without
//! its default features alloc and getrandom) behind the C interface its adapter (adapter_rustcrypto_chacha20poly1305.c)
//! calls, with the crate's own API only. The cipher lives in the harness's buffer, its size and alignment checked at
//! compile time. On the host the portable back ends are forced (build.txt hostcfg), since a Cortex-M has no other. On a
//! board (target_os = "none") the glue is no_std with a panic handler that stops.
#![cfg_attr(target_os = "none", no_std)]

use core::slice;
use chacha20poly1305::{aead::inout::InOutBuf, AeadInOut, ChaCha20Poly1305, KeyInit, Key, Nonce, Tag};
use core::{mem, ptr};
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

const _: () = assert!(mem::align_of::<ChaCha20Poly1305>() <= 16 && mem::size_of::<ChaCha20Poly1305>() <= 8192);

/* input and output as the library takes them: one buffer, or two of one length that do not overlap */
unsafe fn buf<'a>(input: *const u8, out: *mut u8, len: usize) -> InOutBuf<'a, 'a, u8> {
    if len == 0 {
        InOutBuf::from(&mut [][..])
    } else {
        InOutBuf::from_raw(input, out, len)
    }
}

#[no_mangle]
pub extern "C" fn vl_rustcrypto_chacha20poly1305_ctx_size() -> u32 {
    mem::size_of::<ChaCha20Poly1305>() as u32
}

#[no_mangle]
pub unsafe extern "C" fn vl_rustcrypto_chacha20poly1305_setup(ctx: *mut u8, key: *const u8) -> u32 {
    ptr::write(ctx as *mut ChaCha20Poly1305, ChaCha20Poly1305::new(&Key::from(array::<32>(key))));
    OK
}

#[no_mangle]
pub unsafe extern "C" fn vl_rustcrypto_chacha20poly1305_seal(ctx: *const u8, nonce: *const u8, aad: *const u8, aad_len: usize, input: *const u8, len: usize, out: *mut u8, tag: *mut u8) -> u32 {
    let c = &*(ctx as *const ChaCha20Poly1305);
    match c.encrypt_inout_detached(&Nonce::from(array::<12>(nonce)), bytes(aad, aad_len), buf(input, out, len)) {
        Ok(t) => {
            bytes_mut(tag, 16).copy_from_slice(&t);
            OK
        }
        Err(_) => ERROR,
    }
}

#[no_mangle]
pub unsafe extern "C" fn vl_rustcrypto_chacha20poly1305_open(ctx: *const u8, nonce: *const u8, aad: *const u8, aad_len: usize, input: *const u8, len: usize, tag: *const u8, out: *mut u8) -> u32 {
    let c = &*(ctx as *const ChaCha20Poly1305);
    let t = Tag::from(array::<16>(tag));
    match c.decrypt_inout_detached(&Nonce::from(array::<12>(nonce)), bytes(aad, aad_len), buf(input, out, len), &t) {
        Ok(()) => OK,
        Err(_) => REFUSED,
    }
}

#[cfg(not(target_os = "none"))]
#[no_mangle]
pub unsafe extern "C" fn vl_rustcrypto_chacha20poly1305_keystream(key: *const u8, nonce: *const u8, counter: u32, input: *const u8, len: usize, out: *mut u8) -> u32 {
    use chacha20::cipher::{KeyIvInit, StreamCipher, StreamCipherSeek};
    let mut c = chacha20::ChaCha20::new(&array::<32>(key).into(), &array::<12>(nonce).into());
    if c.try_seek(64 * counter as u64).is_err() {
        return ERROR;
    }
    if c.try_apply_keystream_b2b(bytes(input, len), bytes_mut(out, len)).is_ok() { OK } else { ERROR }
}
