//! RustCrypto's AES-CCM glue for the cryptographic-primitives kind: the crate ccm 0.6.1 (without its default features
//! alloc and getrandom) with the crate aes 0.9.4 behind the C interface its adapter (adapter_rustcrypto_ccm.c) calls, with the
//! crates' own API only: the type Ccm with AES of a 128- or a 256-bit key, a tag of 16 and a nonce of 13 bytes. The keyed cipher lives in the harness's buffer, its size and alignment checked at
//! compile time. On the host the portable back ends are forced (build.txt hostcfg), since a Cortex-M has no other. On a
//! board (target_os = "none") the glue is no_std with a panic handler that stops.
#![cfg_attr(target_os = "none", no_std)]

use aes::{Aes128, Aes256};
use ccm::{aead::inout::InOutBuf, consts::{U13, U16}, AeadInOut, Ccm, KeyInit, Nonce, Tag};
use core::{mem, ptr, slice};

type Aes128Ccm = Ccm<Aes128, U16, U13>;
type Aes256Ccm = Ccm<Aes256, U16, U13>;
const OK: u32 = 0;
const REFUSED: u32 = 1;
const ERROR: u32 = 2;

#[cfg(target_os = "none")]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

unsafe fn bytes<'a>(p: *const u8, n: usize) -> &'a [u8] {
    if n == 0 { &[] } else { slice::from_raw_parts(p, n) }
}
unsafe fn array<const N: usize>(p: *const u8) -> [u8; N] {
    let mut a = [0u8; N];
    a.copy_from_slice(slice::from_raw_parts(p, N));
    a
}

enum Keyed {
    K128(Aes128Ccm),
    K256(Aes256Ccm),
}
const _: () = assert!(mem::align_of::<Keyed>() <= 16 && mem::size_of::<Keyed>() <= 8192);

/* input and output as the library takes them: one buffer, or two of one length that do not overlap */
unsafe fn buf<'a>(input: *const u8, out: *mut u8, len: usize) -> InOutBuf<'a, 'a, u8> {
    if len == 0 {
        InOutBuf::from(&mut [][..])
    } else {
        InOutBuf::from_raw(input, out, len)
    }
}

#[no_mangle]
pub extern "C" fn vl_rustcrypto_ccm_ctx_size() -> u32 {
    mem::size_of::<Keyed>() as u32
}

#[no_mangle]
pub unsafe extern "C" fn vl_rustcrypto_ccm_setup(ctx: *mut u8, key: *const u8, key_len: usize) -> u32 {
    let k = match key_len {
        16 => Keyed::K128(Aes128Ccm::new(&array::<16>(key).into())),
        32 => Keyed::K256(Aes256Ccm::new(&array::<32>(key).into())),
        _ => return ERROR,
    };
    ptr::write(ctx as *mut Keyed, k);
    OK
}

#[no_mangle]
pub unsafe extern "C" fn vl_rustcrypto_ccm_seal(ctx: *const u8, nonce: *const u8, aad: *const u8, aad_len: usize, input: *const u8, len: usize, out: *mut u8, tag: *mut u8) -> u32 {
    let (n, a, b) = (Nonce::<U13>::from(array::<13>(nonce)), bytes(aad, aad_len), buf(input, out, len));
    let r = match &*(ctx as *const Keyed) {
        Keyed::K128(c) => c.encrypt_inout_detached(&n, a, b),
        Keyed::K256(c) => c.encrypt_inout_detached(&n, a, b),
    };
    match r {
        Ok(t) => {
            slice::from_raw_parts_mut(tag, 16).copy_from_slice(&t);
            OK
        }
        Err(_) => ERROR,
    }
}

#[no_mangle]
pub unsafe extern "C" fn vl_rustcrypto_ccm_open(ctx: *const u8, nonce: *const u8, aad: *const u8, aad_len: usize, input: *const u8, len: usize, tag: *const u8, out: *mut u8) -> u32 {
    let (n, a, b, t) = (Nonce::<U13>::from(array::<13>(nonce)), bytes(aad, aad_len), buf(input, out, len), Tag::<U16>::from(array::<16>(tag)));
    let r = match &*(ctx as *const Keyed) {
        Keyed::K128(c) => c.decrypt_inout_detached(&n, a, b, &t),
        Keyed::K256(c) => c.decrypt_inout_detached(&n, a, b, &t),
    };
    if r.is_ok() { OK } else { REFUSED }
}
