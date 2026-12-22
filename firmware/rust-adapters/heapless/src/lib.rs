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
//! This crate: heapless alone (one crate per library, the reviewer's ruling of 2026-12-14): an image of it holds no other
//! library's code or constants. The part every crate shares is ../common (head.rs, cs.rs).
#![no_std]
// One instance of each queue lives in a static, as in the C adapters; the
// harness calls push from one context and pop from the other.
#![allow(static_mut_refs)]
#![allow(unused_imports)]

#[path = "../../common/cs.rs"]
mod cs;

include!("../../common/head.rs");

// ---- heapless 0.9.4 spsc::Queue<u8, RB_SLOTS> (capacity N - 1), split into
// Producer (push side) and Consumer (pop side) as its documentation shows.
mod hl {
    use super::*;
    use heapless::spsc::{Consumer, Producer, Queue};
    pub static mut Q: Queue<u8, RB_SLOTS> = Queue::new();
    pub static mut P: MaybeUninit<Producer<'static, u8>> = MaybeUninit::uninit();
    pub static mut C: MaybeUninit<Consumer<'static, u8>> = MaybeUninit::uninit();
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn hl_reset() {
    unsafe {
        addr_of_mut!(hl::Q).write(heapless::spsc::Queue::new());
        let (p, c) = (*addr_of_mut!(hl::Q)).split();
        hl::P.write(p);
        hl::C.write(c);
    }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn hl_push(v: usize, _: usize) -> u32 {
    unsafe { hl::P.assume_init_mut().enqueue(v as u8).is_ok() as u32 }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn hl_pop(p: usize, _: usize) -> u32 {
    match unsafe { hl::C.assume_init_mut().dequeue() } {
        Some(b) => {
            unsafe { put(p, b) };
            1
        }
        None => 0,
    }
}
loop_n!(hl_push_n, hl_pop_n, hl_push, hl_pop);

// ---- heapless 0.9.4 mpmc::Queue<u8, RB_SLOTS> (N a power of two, capacity
// N). Lock-free with compare-and-swap; on Cortex-M0+ through portable-atomic
// (feature portable-atomic-critical-section), as heapless documents.
static HLM: heapless::mpmc::Queue<u8, RB_SLOTS> = heapless::mpmc::Queue::new();
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn hlm_reset() {
    unsafe { (addr_of!(HLM) as *mut heapless::mpmc::Queue<u8, RB_SLOTS>).write(heapless::mpmc::Queue::new()) }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn hlm_push(v: usize, _: usize) -> u32 {
    HLM.enqueue(v as u8).is_ok() as u32
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn hlm_pop(p: usize, _: usize) -> u32 {
    match HLM.dequeue() {
        Some(b) => {
            unsafe { put(p, b) };
            1
        }
        None => 0,
    }
}
loop_n!(hlm_push_n, hlm_pop_n, hlm_push, hlm_pop);
