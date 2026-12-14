//! rtic-time's timer queue (rtic-rs/rtic, rtic-time 3.1.0, fdb6fdb) with a
//! backend of ours (`TimerQueueBackend`) on the test's time, 32-bit ticks
//! (u32: the queue compares with wrapping, so the wrap is tested).
//!
//! - The backend: `now` is the test's count, `set_compare` its compare,
//!   `pend_interrupt` makes the timer interrupt pending; `clear_compare_flag`
//!   is nothing (taking the test's interrupt clears its pending bit).
//! - The queue's critical sections (critical-section 1) are the test's
//!   interrupts off, as a single-core implementation does (`set_impl!`).
//! - A timer is rtic-time's `Delay` future of `TimerQueue::delay`, in a fixed
//!   slot, polled once with a waker of its own; the expiry is the wake, which
//!   `on_monotonic_interrupt` (the timer interrupt) does. A stop drops the
//!   future, which takes its link out of the queue (`Delay::drop`).
//! - init writes a new queue and empty slots in place, without dropping the
//!   old ones, so that a trial of the concurrency check that broke the list
//!   does not reach the next one.
#![cfg_attr(target_os = "none", no_std)]

#[cfg(target_os = "none")]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

use core::pin::Pin;
use core::ptr::addr_of_mut;
use core::task::{Context, Poll, RawWaker, RawWakerVTable, Waker};

use rtic_time::timer_queue::{Delay, TimerQueue, TimerQueueBackend};

extern "C" {
    fn vt_now() -> u64;
    fn vt_set_alarm(t: u64);
    fn vt_pend();
    fn timer_fired(id: u32);
    fn timer_irq_disable() -> u32;
    fn timer_irq_restore(was: u32);
}

// ---------------------------------------------------------------- critical sections: interrupts off
struct Cs;
critical_section::set_impl!(Cs);
unsafe impl critical_section::Impl for Cs {
    unsafe fn acquire() -> u32 {
        timer_irq_disable()
    }
    unsafe fn release(was: u32) {
        timer_irq_restore(was)
    }
}

// ---------------------------------------------------------------- the backend
pub struct Mono;
static mut TQ: TimerQueue<Mono> = TimerQueue::new();

impl TimerQueueBackend for Mono {
    type Ticks = u32;
    fn now() -> u32 {
        unsafe { vt_now() as u32 }
    }
    fn set_compare(instant: u32) {
        unsafe { vt_set_alarm(instant as u64) }
    }
    fn clear_compare_flag() {}
    fn pend_interrupt() {
        unsafe { vt_pend() }
    }
    fn timer_queue() -> &'static TimerQueue<Self> {
        unsafe { &*addr_of_mut!(TQ) }
    }
}

// ---------------------------------------------------------------- the wakers: one per timer id
static VTABLE: RawWakerVTable = RawWakerVTable::new(w_clone, w_wake, w_wake, w_drop);
unsafe fn w_clone(p: *const ()) -> RawWaker {
    RawWaker::new(p, &VTABLE)
}
unsafe fn w_wake(p: *const ()) {
    timer_fired(p as usize as u32);
}
unsafe fn w_drop(_: *const ()) {}

// ---------------------------------------------------------------- the timers
const N: usize = 128;
static mut SLOTS: [Option<Delay<'static, Mono>>; N] = [const { None }; N];

#[no_mangle]
pub extern "C" fn vl_rtic_init() {
    unsafe {
        // in place, without running the old values' drops (see above)
        addr_of_mut!(SLOTS).write([const { None }; N]);
        addr_of_mut!(TQ).write(TimerQueue::new());
        Mono::timer_queue().initialize(Mono);
    }
}

/// `TimerQueue::delay(delay)`, polled once: it is in the queue (or ready at once, for a delay of 0).
#[no_mangle]
pub extern "C" fn vl_rtic_start(id: u32, delay: u32) -> i32 {
    unsafe {
        let slot = &mut (*addr_of_mut!(SLOTS))[id as usize];
        *slot = None; // a timer started again: the old future is dropped first
        *slot = Some(Mono::timer_queue().delay(delay));
        let waker = Waker::from_raw(RawWaker::new(id as usize as *const (), &VTABLE));
        let fut = Pin::new_unchecked(slot.as_mut().unwrap());
        if let Poll::Ready(()) = Future::poll(fut, &mut Context::from_waker(&waker)) {
            timer_fired(id);
        }
    }
    0
}

/// The stop: the future is dropped. rtic-time gives no answer.
#[no_mangle]
pub extern "C" fn vl_rtic_stop(id: u32) -> i32 {
    unsafe { (*addr_of_mut!(SLOTS))[id as usize] = None };
    -1
}

/// The timer interrupt.
#[no_mangle]
pub extern "C" fn vl_rtic_expire() {
    unsafe { Mono::timer_queue().on_monotonic_interrupt() };
}

use core::future::Future;
