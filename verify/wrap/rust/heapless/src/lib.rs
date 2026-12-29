//! heapless spsc::Queue in the wrap check, with the calls of the benchmark's adapter (firmware/rust-adapters/heapless):
//! split into a Producer and a Consumer, enqueue and dequeue one element at a
//! time (no block calls: push_n/pop_n loop).
#![no_std]
#![allow(static_mut_refs)]

#[macro_use]
#[path = "../../common.rs"]
mod common;
use common::*;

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
