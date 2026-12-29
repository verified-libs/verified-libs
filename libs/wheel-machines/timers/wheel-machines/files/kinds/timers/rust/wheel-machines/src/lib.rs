//! wheel-machines (seuros/wheel_machines, crate wheel-machines 0.8.0, 4ead3f3; periscope-machines 0.5.0, 791415f): a
//! hierarchical timing wheel with no clock and no callbacks, on the test's time.
//!
//! - The wheel holds 128 registrations of an id; its tick is the test's count, 64 bits.
//! - A start is `register(id, now + delay)`. "A deadline at or before the current tick is refused as `Elapsed`"
//!   (README.md:33), so the smallest delay is 1. The handle it returns is kept per alarm.
//! - The expiry is the main loop's work: `tick(now, budget, out)` (advance, then drain) with room for one id in `out`,
//!   again until it is caught up, so that an id is out of the wheel only when its callback runs next.
//! - A stop is `cancel(handle)`: the id (it was registered and is removed), or `Refusal::Stale` ("already cancelled, already
//!   drained, or never issued", src/lib.rs:320-322): both are given as the library's answer. An alarm never started has
//!   no handle: it was not pending.
//! - The wheel and the handles are plain values in static memory, with no lock: everything runs in one context. The empty
//!   wheel is a constant in flash (its table is not zero when empty), and init copies it into place: built at run time it
//!   stands on the stack first, about 8 KB, more than the smallest board has.
#![cfg_attr(target_os = "none", no_std)]

#[cfg(target_os = "none")]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    // a panic is a failed trial, "a crash", as on the host (abort() in bench/main.c); an endless loop in the interrupt's own call would stop the run
    unsafe { core::arch::asm!("udf #0", options(noreturn, nomem, nostack)) }
}

use core::mem::MaybeUninit;
use core::ptr::addr_of_mut;

use wheel_machines::{Due, Handle, Wheel};

extern "C" {
    fn vt_now() -> u64;
    fn timer_fired(id: u32);
}

const N: usize = 128;
static EMPTY: Wheel<u32, N> = Wheel::starting_at(0, 0);
static mut WHEEL: MaybeUninit<Wheel<u32, N>> = MaybeUninit::uninit();
static mut HANDLES: [Option<Handle>; N] = [None; N];

/// The wheel; init has run.
unsafe fn wheel() -> &'static mut Wheel<u32, N> {
    (*addr_of_mut!(WHEEL)).assume_init_mut()
}

#[no_mangle]
pub extern "C" fn vl_wheel_init() {
    unsafe {
        core::ptr::copy_nonoverlapping(&EMPTY, addr_of_mut!(WHEEL).cast(), 1);
        for slot in (*addr_of_mut!(HANDLES)).iter_mut() {
            *slot = None;
        }
        let _ = wheel().advance(vt_now()); // to the test's count: 0 in the board images, also 2^40 in the host tests
    }
}

/// 0: registered; 1: the wheel refused.
#[no_mangle]
pub extern "C" fn vl_wheel_start(id: u32, delay: u32) -> i32 {
    unsafe {
        let wheel = wheel();
        let slot = &mut (*addr_of_mut!(HANDLES))[id as usize];
        if let Some(old) = slot.take() {
            let _ = wheel.cancel(old); // an alarm started again: its old registration, if there is one still
        }
        match wheel.register(id, vt_now() + delay as u64) {
            Ok(handle) => {
                *slot = Some(handle);
                0
            }
            Err(_) => 1,
        }
    }
}

/// 1: the registration was live and is removed; 0: there was none.
#[no_mangle]
pub extern "C" fn vl_wheel_stop(id: u32) -> i32 {
    unsafe {
        let wheel = wheel();
        match (*addr_of_mut!(HANDLES))[id as usize] {
            Some(handle) => wheel.cancel(handle).is_ok() as i32,
            None => 0,
        }
    }
}

/// The main loop's work.
#[no_mangle]
pub extern "C" fn vl_wheel_poll() {
    let mut out = [Due::<u32>::default(); 1];
    loop {
        // the borrow of the wheel ends before the callback, which may start or stop an alarm
        let emitted = unsafe {
            match wheel().tick(vt_now(), usize::MAX, &mut out) {
                Ok(drain) => drain.emitted(),
                Err(_) => 0, // Regressed: the test's count never goes back
            }
        };
        if emitted == 0 {
            return;
        }
        unsafe { timer_fired(out[0].id) };
    }
}
