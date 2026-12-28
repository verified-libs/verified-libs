//! bbqueue in the wrap check, with the calls of the benchmark's adapter (firmware/rust-adapters/bbqueue):
//! the stream producer and consumer, grant_exact(1) for one byte and grant_max_remaining in a
//! loop for a block, read() and release.
#![no_std]
#![allow(static_mut_refs)]

#[path = "../../cs.rs"]
mod cs;
#[macro_use]
#[path = "../../common.rs"]
mod common;
use common::*;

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
