//! The Rust ring buffers in the wrap check (WRAP_SET=6), with the C interface of
//! bench.h (rb_op: two pointer-sized arguments, u32 result). Each grid row is a
//! module with its own queue in a static and its own C symbols,
//! wrap_<row>_<call>; rust_grid.c builds the rb_adapter and wrap_extra tables
//! and the rows from them.
//!
//! The calls are those of the benchmark's adapters (firmware/rust-adapters):
//! - heapless spsc::Queue: split into a Producer and a Consumer, enqueue and
//!   dequeue one element at a time (no block calls: push_n/pop_n loop);
//! - bbqueue: the stream producer and consumer, grant_exact(1) for one byte and
//!   grant_max_remaining in a loop for a block, read() and release;
//! - embassy-sync Pipe with CriticalSectionRawMutex: try_write and try_read,
//!   again until they move nothing more.
//!
//! The controls of this set (rust_grid.c names them): a reference FIFO written
//! here, and two mutants of it, cross_end and one_free, so that the Rust side's
//! own path (a C pointer and count made into a slice, a block split at the end
//! of the storage, a full test) is checked by the same harness that must catch
//! them.
//!
//! A block count is never near SIZE_MAX here (the rows have huge = 0): a slice
//! of that length cannot be made.
#![no_std]
#![allow(static_mut_refs)]

mod cs;

use core::ptr::{addr_of, addr_of_mut};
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

unsafe fn put(p: usize, v: u8) {
    unsafe { *(p as *mut u8) = v }
}
unsafe fn src<'a>(p: usize, n: usize) -> &'a [u8] {
    unsafe { core::slice::from_raw_parts(p as *const u8, n) }
}
unsafe fn dst<'a>(p: usize, n: usize) -> &'a mut [u8] {
    unsafe { core::slice::from_raw_parts_mut(p as *mut u8, n) }
}
fn torn() {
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

// ---- heapless spsc::Queue<T, N> (capacity N - 1, spsc.rs:129-130)
macro_rules! heapless_row {
    ($row:ident, $t:ty, $n:expr) => {
        pub mod $row {
            use super::*;
            use core::mem::MaybeUninit;
            use heapless::spsc::{Consumer, Producer, Queue};
            static mut Q: Queue<$t, $n> = Queue::new();
            static mut P: MaybeUninit<Producer<'static, $t>> = MaybeUninit::uninit();
            static mut C: MaybeUninit<Consumer<'static, $t>> = MaybeUninit::uninit();
            static mut MADE: bool = false;
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_reset"))]
            pub extern "C" fn reset() {
                unsafe {
                    // the old queue is dropped with the elements still in it (a type that counts
                    // its objects then counts them gone), then a new one is split
                    if MADE {
                        core::ptr::drop_in_place(addr_of_mut!(Q));
                    }
                    addr_of_mut!(Q).write(Queue::new());
                    MADE = true;
                    let (p, c) = (*addr_of_mut!(Q)).split();
                    P.write(p);
                    C.write(c);
                }
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_push"))]
            pub extern "C" fn push(v: usize, _: usize) -> u32 {
                unsafe { P.assume_init_mut().enqueue(<$t as El>::make(v as u8)).is_ok() as u32 }
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_pop"))]
            pub extern "C" fn pop(p: usize, _: usize) -> u32 {
                match unsafe { C.assume_init_mut().dequeue() } {
                    Some(e) => {
                        let (b, whole) = e.get();
                        unsafe { put(p, b) };
                        if !whole {
                            torn();
                        }
                        1
                    }
                    None => 0,
                }
            }
            loop_n!($row);
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_size"))]
            pub extern "C" fn size(_: usize, _: usize) -> u32 {
                unsafe { C.assume_init_ref().len() as u32 }
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_room"))]
            pub extern "C" fn room(_: usize, _: usize) -> u32 {
                let c = unsafe { C.assume_init_ref() };
                (c.capacity() - c.len()) as u32
            }
        }
    };
}

heapless_row!(hl_u8_2, u8, 2);
heapless_row!(hl_u8_3, u8, 3);
heapless_row!(hl_u8_128, u8, 128);
heapless_row!(hl_u8_1000, u8, 1000);
heapless_row!(hl_u32_3, u32, 3);
heapless_row!(hl_u32_128, u32, 128);
heapless_row!(hl_u32_1000, u32, 1000);
heapless_row!(hl_s12_3, S12, 3);
heapless_row!(hl_s12_128, S12, 128);
heapless_row!(hl_s12_1000, S12, 1000);
heapless_row!(hl_cnt_3, Counted, 3);
heapless_row!(hl_cnt_128, Counted, 128);
heapless_row!(hl_cnt_1000, Counted, 1000);

// ---- bbqueue: the stream producer and consumer on inline storage, polling, with the
// atomic coordination (Churrasco, nicknames.rs:47), as the benchmark adapter on every core
// that has compare-and-swap (x86_64 and i386 have it)
macro_rules! bbqueue_row {
    ($row:ident, $n:expr) => {
        pub mod $row {
            use super::*;
            type Q = bbqueue::nicknames::Churrasco<{ $n }>;
            static mut BB: Q = Q::new();
            fn bb() -> &'static Q {
                unsafe { &*addr_of!(BB) }
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_reset"))]
            pub extern "C" fn reset() {
                unsafe { addr_of_mut!(BB).write(Q::new()) }
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_push"))]
            pub extern "C" fn push(v: usize, _: usize) -> u32 {
                match bb().stream_producer().grant_exact(1) {
                    Ok(mut g) => {
                        g[0] = v as u8;
                        g.commit(1);
                        1
                    }
                    Err(_) => 0,
                }
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_pop"))]
            pub extern "C" fn pop(p: usize, _: usize) -> u32 {
                match bb().stream_consumer().read() {
                    Ok(g) => {
                        unsafe { put(p, g[0]) };
                        g.release(1);
                        1
                    }
                    Err(_) => 0,
                }
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_push_n"))]
            pub extern "C" fn push_n(p: usize, n: usize) -> u32 {
                let s = unsafe { src(p, n) };
                let prod = bb().stream_producer();
                let mut done = 0;
                while done < n {
                    match prod.grant_max_remaining(n - done) {
                        Ok(mut g) => {
                            let k = g.len();
                            g.copy_from_slice(&s[done..done + k]);
                            g.commit(k);
                            done += k;
                        }
                        Err(_) => break,
                    }
                }
                done as u32
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_pop_n"))]
            pub extern "C" fn pop_n(p: usize, n: usize) -> u32 {
                let d = unsafe { dst(p, n) };
                let cons = bb().stream_consumer();
                let mut done = 0;
                while done < n {
                    match cons.read() {
                        Ok(g) => {
                            let k = g.len().min(n - done);
                            d[done..done + k].copy_from_slice(&g[..k]);
                            g.release(k);
                            done += k;
                        }
                        Err(_) => break,
                    }
                }
                done as u32
            }
        }
    };
}

bbqueue_row!(bbq_2, 2);
bbqueue_row!(bbq_3, 3);
bbqueue_row!(bbq_127, 127);
bbqueue_row!(bbq_128, 128);
bbqueue_row!(bbq_1000, 1000);

// ---- embassy-sync Pipe<CriticalSectionRawMutex, N> (capacity N, pipe.rs:236, :450-455):
// try_write and try_read, which move at most the contiguous part (pipe.rs:331-352, :277-298)
macro_rules! embassy_row {
    ($row:ident, $n:expr) => {
        pub mod $row {
            use super::*;
            type Pipe = embassy_sync::pipe::Pipe<embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex, { $n }>;
            static mut EMB: Pipe = Pipe::new();
            fn emb() -> &'static Pipe {
                unsafe { &*addr_of!(EMB) }
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_reset"))]
            pub extern "C" fn reset() {
                unsafe { addr_of_mut!(EMB).write(Pipe::new()) }
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_clear"))]
            pub extern "C" fn clear() {
                emb().clear()
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_push"))]
            pub extern "C" fn push(v: usize, _: usize) -> u32 {
                emb().try_write(&[v as u8]).unwrap_or(0) as u32
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_pop"))]
            pub extern "C" fn pop(p: usize, _: usize) -> u32 {
                let mut b = [0u8; 1];
                match emb().try_read(&mut b) {
                    Ok(1) => {
                        unsafe { put(p, b[0]) };
                        1
                    }
                    _ => 0,
                }
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_push_n"))]
            pub extern "C" fn push_n(p: usize, n: usize) -> u32 {
                let s = unsafe { src(p, n) };
                let mut done = 0;
                while done < n {
                    match emb().try_write(&s[done..]) {
                        Ok(k) => done += k,
                        Err(_) => break,
                    }
                }
                done as u32
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_pop_n"))]
            pub extern "C" fn pop_n(p: usize, n: usize) -> u32 {
                let d = unsafe { dst(p, n) };
                let mut done = 0;
                while done < n {
                    match emb().try_read(&mut d[done..]) {
                        Ok(k) => done += k,
                        Err(_) => break,
                    }
                }
                done as u32
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_size"))]
            pub extern "C" fn size(_: usize, _: usize) -> u32 {
                emb().len() as u32
            }
            #[unsafe(export_name = concat!("wrap_", stringify!($row), "_room"))]
            pub extern "C" fn room(_: usize, _: usize) -> u32 {
                emb().free_capacity() as u32
            }
        }
    };
}

embassy_row!(emb_1, 1);
embassy_row!(emb_2, 2);
embassy_row!(emb_127, 127);
embassy_row!(emb_128, 128);
embassy_row!(emb_1000, 1000);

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
