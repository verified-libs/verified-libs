//! What every Rust unit of the wrap check shares (verify/wrap/rust/<lib>/src/lib.rs takes it as its module `common`):
//! the element types, the panic handler, the block loop of a library without block calls, and the controls. The C
//! interface is bench.h's (rb_op: two pointer-sized arguments, u32 result). Each row is a module with its own queue in a
//! static and its own C symbols, wrap_<row>_<call>; ../rust_grid.c and the crate's grid.inc build the rb_adapter and
//! wrap_extra tables and the rows from them.
//!
//! The controls (rust_grid.c names them) are a reference FIFO written here, and two mutants of it, cross_end and
//! one_free, so that the Rust side's own path (a C pointer and count made into a slice, a block split at the end of the
//! storage, a full test) is checked by the same harness that must catch them.
//!
//! A block count is never near SIZE_MAX here (the rows have huge = 0): a slice of that length cannot be made.
#![allow(dead_code)]

pub use core::ptr::{addr_of, addr_of_mut};
use core::sync::atomic::{AtomicIsize, Ordering};

unsafe extern "C" {
    fn abort() -> !;
    /// wrap.cpp: counted when a popped element is not the pushed byte in every one of its bytes
    static mut wrap_torn: u32;
}

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    // a panic is a failure the harness sees as an abnormal end (signal 6)
    unsafe { abort() }
}

pub unsafe fn put(p: usize, v: u8) {
    unsafe { *(p as *mut u8) = v }
}
pub unsafe fn src<'a>(p: usize, n: usize) -> &'a [u8] {
    unsafe { core::slice::from_raw_parts(p as *const u8, n) }
}
pub unsafe fn dst<'a>(p: usize, n: usize) -> &'a mut [u8] {
    unsafe { core::slice::from_raw_parts_mut(p as *mut u8, n) }
}
pub fn torn() {
    unsafe {
        let t = core::ptr::read_volatile(addr_of!(wrap_torn));
        core::ptr::write_volatile(addr_of_mut!(wrap_torn), t.wrapping_add(1));
    }
}

/// The element types: each made from one byte, read back as that byte, and
/// whether every one of its bytes is the pushed one.
pub trait El: Sized {
    fn make(b: u8) -> Self;
    fn get(&self) -> (u8, bool);
}
impl El for u8 {
    fn make(b: u8) -> Self {
        b
    }
    fn get(&self) -> (u8, bool) {
        (*self, true)
    }
}
impl El for u32 {
    fn make(b: u8) -> Self {
        0x0101_0101u32 * b as u32
    }
    fn get(&self) -> (u8, bool) {
        let b = *self as u8;
        (b, *self == 0x0101_0101u32 * b as u32)
    }
}
/// A 12-byte struct.
pub struct S12([u8; 12]);
impl El for S12 {
    fn make(b: u8) -> Self {
        S12([b; 12])
    }
    fn get(&self) -> (u8, bool) {
        let b = self.0[0];
        (b, self.0.iter().all(|&x| x == b))
    }
}
/// A type that counts its objects: one more when made, one fewer when dropped.
pub static ALIVE: AtomicIsize = AtomicIsize::new(0);
pub struct Counted(u8);
impl El for Counted {
    fn make(b: u8) -> Self {
        ALIVE.fetch_add(1, Ordering::Relaxed);
        Counted(b)
    }
    fn get(&self) -> (u8, bool) {
        (self.0, true)
    }
}
impl Drop for Counted {
    fn drop(&mut self) {
        ALIVE.fetch_sub(1, Ordering::Relaxed);
    }
}
#[unsafe(no_mangle)]
pub extern "C" fn wrap_rust_alive() -> core::ffi::c_long {
    ALIVE.load(Ordering::Relaxed) as core::ffi::c_long
}

/// push_n / pop_n for a library without block calls: its own push and pop, one at a time.
macro_rules! loop_n {
    ($row:ident) => {
        #[unsafe(export_name = concat!("wrap_", stringify!($row), "_push_n"))]
        pub extern "C" fn push_n(p: usize, n: usize) -> u32 {
            let s = unsafe { src(p, n) };
            let mut i = 0;
            while i < n && push(s[i] as usize, 0) == 1 {
                i += 1;
            }
            i as u32
        }
        #[unsafe(export_name = concat!("wrap_", stringify!($row), "_pop_n"))]
        pub extern "C" fn pop_n(p: usize, n: usize) -> u32 {
            let mut i = 0;
            while i < n && pop(p + i, 0) == 1 {
                i += 1;
            }
            i as u32
        }
    };
}

// ---- the controls of this set: a FIFO of capacity 15 (storage 16, indices reduced modulo
// 16, one slot reserved), with block calls that copy through slices in at most two parts
// as a library would. MUT = 0: the reference, must pass; 1: cross_end, a block write that
// continues at slot 1 instead of slot 0 where it crosses the end; 2: one_free, full one
// element early (at 14).
macro_rules! control_row {
    ($row:ident, $mut:expr) => {
        pub mod $row {
            use super::*;
            const S: usize = 16;
            static mut BUF: [u8; S] = [0; S];
            static mut H: usize = 0; // write slot
            static mut T: usize = 0; // read slot
            fn fill() -> usize {
                unsafe { (H + S - T) % S }
            }
            fn room() -> usize {
                (S - 1 - if $mut == 2 { 1 } else { 0 }) - fill()
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_reset"))]
            pub extern "C" fn reset() {
                unsafe {
                    H = 0;
                    T = 0;
                }
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_push"))]
            pub extern "C" fn push(v: usize, _: usize) -> u32 {
                if room() == 0 {
                    return 0;
                }
                unsafe {
                    BUF[H] = v as u8;
                    H = (H + 1) % S;
                }
                1
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_pop"))]
            pub extern "C" fn pop(p: usize, _: usize) -> u32 {
                unsafe {
                    if H == T {
                        return 0;
                    }
                    put(p, BUF[T]);
                    T = (T + 1) % S;
                }
                1
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_push_n"))]
            pub extern "C" fn push_n(p: usize, n: usize) -> u32 {
                let k = n.min(room());
                let s = unsafe { src(p, k) };
                unsafe {
                    let first = k.min(S - H);
                    BUF[H..H + first].copy_from_slice(&s[..first]);
                    let rest = k - first;
                    let at = if $mut == 1 && rest > 0 { 1 } else { 0 };
                    BUF[at..at + rest].copy_from_slice(&s[first..]);
                    H = (H + k) % S;
                }
                k as u32
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_pop_n"))]
            pub extern "C" fn pop_n(p: usize, n: usize) -> u32 {
                let k = n.min(fill());
                let d = unsafe { dst(p, k) };
                unsafe {
                    let first = k.min(S - T);
                    d[..first].copy_from_slice(&BUF[T..T + first]);
                    let rest = k - first;
                    d[first..].copy_from_slice(&BUF[..rest]);
                    T = (T + k) % S;
                }
                k as u32
            }
        }
    };
}

control_row!(ctl_ref, 0);
control_row!(ctl_cross_end, 1);
control_row!(ctl_one_free, 2);
