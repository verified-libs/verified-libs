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
//! This crate: bbqueue alone (one crate per library, the reviewer's ruling of 2026-12-14): an image of it holds no other
//! library's code or constants. The part every crate shares is ../common (head.rs, cs.rs).
#![no_std]
// One instance of each queue lives in a static, as in the C adapters; the
// harness calls push from one context and pop from the other.
#![allow(static_mut_refs)]
#![allow(unused_imports)]

#[path = "../../common/cs.rs"]
mod cs;

include!("../../common/head.rs");

// ---- bbqueue 0.6.1, stream producer/consumer on inline storage, polling
// (no async). Coordination: atomics (the "Churrasco" flavour) where the core
// has compare-and-swap, else critical sections ("Jerk"), as bbqueue selects
// by target_has_atomic.
mod bbq {
    use bbqueue::prod_cons::stream::{StreamGrantR, StreamGrantW};
    #[cfg(target_has_atomic = "ptr")]
    pub type Q = bbqueue::nicknames::Churrasco<{ super::RB_SLOTS - 1 }>;
    #[cfg(not(target_has_atomic = "ptr"))]
    pub type Q = bbqueue::nicknames::Jerk<{ super::RB_SLOTS - 1 }>;
    pub static mut BB: Q = Q::new();
    pub static mut WG: Option<StreamGrantW<&'static Q>> = None;
    pub static mut RG: Option<StreamGrantR<&'static Q>> = None;
    pub fn bb() -> &'static Q {
        unsafe { &*core::ptr::addr_of!(BB) }
    }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn bbq_reset() {
    unsafe {
        // no grant is alive here: forget them, then a fresh queue
        core::mem::forget(bbq::WG.take());
        core::mem::forget(bbq::RG.take());
        addr_of_mut!(bbq::BB).write(bbq::Q::new());
    }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn bbq_push(v: usize, _: usize) -> u32 {
    match bbq::bb().stream_producer().grant_exact(1) {
        Ok(mut g) => {
            g[0] = v as u8;
            g.commit(1);
            1
        }
        Err(_) => 0,
    }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn bbq_pop(p: usize, _: usize) -> u32 {
    match bbq::bb().stream_consumer().read() {
        Ok(g) => {
            unsafe { put(p, g[0]) };
            g.release(1);
            1
        }
        Err(_) => 0,
    }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn bbq_push_n(p: usize, n: usize) -> u32 {
    let s = unsafe { src(p, n) };
    let prod = bbq::bb().stream_producer();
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
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn bbq_pop_n(p: usize, n: usize) -> u32 {
    let d = unsafe { dst(p, n) };
    let cons = bbq::bb().stream_consumer();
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
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn bbq_dma_wr_acquire(pp: usize, max: usize) -> u32 {
    match bbq::bb().stream_producer().grant_max_remaining(max) {
        Ok(mut g) => {
            let n = g.len();
            unsafe {
                *(pp as *mut *mut u8) = g.as_mut_ptr();
                bbq::WG = Some(g);
            }
            n as u32
        }
        Err(_) => 0,
    }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn bbq_dma_wr_commit(n: usize, _: usize) -> u32 {
    match unsafe { bbq::WG.take() } {
        Some(g) => {
            let k = n.min(g.len());
            g.commit(k);
            k as u32
        }
        None => 0,
    }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn bbq_dma_rd_acquire(pp: usize, max: usize) -> u32 {
    match bbq::bb().stream_consumer().read() {
        Ok(g) => {
            let n = g.len().min(max);
            unsafe {
                *(pp as *mut *const u8) = g.as_ptr();
                bbq::RG = Some(g);
            }
            n as u32
        }
        Err(_) => 0,
    }
}
#[unsafe(no_mangle)]
#[inline(never)]
pub extern "C" fn bbq_dma_rd_release(n: usize, _: usize) -> u32 {
    match unsafe { bbq::RG.take() } {
        Some(g) => {
            let k = n.min(g.len());
            g.release(k);
            k as u32
        }
        None => 0,
    }
}
