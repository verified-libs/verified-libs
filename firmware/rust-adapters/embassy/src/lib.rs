//! Adapters for the Rust ring buffers under test, with the C interface of
//! ../nrf5340-rb-bench/bench.h (rb_op: two pointer-sized arguments, u32
//! result). adapters.c builds the rb_adapter tables from these functions, so
//! the harness calls them through the same function pointers as the C and
//! C++ adapters, and they are timed by the same code.
//!
//! Every queue keeps RB_SLOTS - 1 bytes usable, like the other adapters,
//! except heapless's mpmc::Queue, whose size must be a power of two
//! (RB_SLOTS). push_n/pop_n: where a library has no block call, a loop over
//! the adapter's own single-byte push/pop (as BENCH_DEFINE_LOOP_N in C);
//! where a library's block call may move fewer bytes than fit (bbqueue's
//! grants stop at the end of the buffer, embassy-sync's Pipe says to call it
//! in a loop), it is called again until it moves nothing more.
//!
//! This crate: embassy alone (one crate per library, the reviewer's ruling of 2026-12-14): an image of it holds no other
//! library's code or constants. The part every crate shares is ../common (head.rs, cs.rs).
#![no_std]
// One instance of each queue lives in a static, as in the C adapters; the
// harness calls push from one context and pop from the other.
#![allow(static_mut_refs)]
#![allow(unused_imports)]

#[path = "../../common/cs.rs"]
mod cs;

include!("../../common/head.rs");

// ---- embassy-sync 0.9.0 Pipe<CriticalSectionRawMutex, RB_SLOTS - 1>: a byte
// pipe whose state is guarded by a critical section (interrupts masked on
// this core: src/cs.rs). try_write / try_read are its non-async calls.
type Pipe = embassy_sync::pipe::Pipe<embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex, { RB_SLOTS - 1 }>;
static mut EMB: Pipe = Pipe::new();
fn emb() -> &'static Pipe {
    unsafe { &*addr_of!(EMB) }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn emb_reset() {
    unsafe { addr_of_mut!(EMB).write(Pipe::new()) }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn emb_push(v: usize, _: usize) -> u32 {
    emb().try_write(&[v as u8]).unwrap_or(0) as u32
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn emb_pop(p: usize, _: usize) -> u32 {
    let mut b = [0u8; 1];
    match emb().try_read(&mut b) {
        Ok(1) => {
            unsafe { put(p, b[0]) };
            1
        }
        _ => 0,
    }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn emb_push_n(p: usize, n: usize) -> u32 {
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
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn emb_pop_n(p: usize, n: usize) -> u32 {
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

// ---- embassy-sync 0.9.0 Channel<CriticalSectionRawMutex, u8, RB_SLOTS - 1> (tools-v1.10.6): the two-interrupt
// test's library 18 (rb-mp-stress EMBCH=1). An MPMC message queue whose state is guarded by a critical section
// (interrupts masked on this core: src/cs.rs); try_send / try_receive are its non-async calls, one library call per
// adapter call. Capacity RB_SLOTS - 1 messages, as the Pipe above. Compiled only with --cfg vl_embch (../common/rust.mk),
// so every other build of this library is as before.
#[cfg(vl_embch)]
mod embch {
    use super::{put, RB_SLOTS};
    use core::ptr::{addr_of, addr_of_mut};
    type Chan = embassy_sync::channel::Channel<embassy_sync::blocking_mutex::raw::CriticalSectionRawMutex, u8, { RB_SLOTS - 1 }>;
    static mut CHN: Chan = Chan::new();
    fn chn() -> &'static Chan {
        unsafe { &*addr_of!(CHN) }
    }
    #[unsafe(no_mangle)]
    #[inline(never)]
    pub extern "C" fn chn_reset() {
        unsafe { addr_of_mut!(CHN).write(Chan::new()) }
    }
    #[unsafe(no_mangle)]
    #[inline(never)]
    pub extern "C" fn chn_push(v: usize, _: usize) -> u32 {
        chn().try_send(v as u8).is_ok() as u32
    }
    #[unsafe(no_mangle)]
    #[inline(never)]
    pub extern "C" fn chn_pop(p: usize, _: usize) -> u32 {
        match chn().try_receive() {
            Ok(b) => {
                unsafe { put(p, b) };
                1
            }
            Err(_) => 0,
        }
    }
}
