//! The C interface of the Rust timers (../adapter_embassy.c builds the
//! timer_adapter from these functions).
//!
//! embassy-time-queue-utils's generic queue (`Queue` with generic-queue-128)
//! in a time driver of ours, written as embassy-time-driver's documentation
//! describes one ("Implementing the timer queue", embassy-time-driver
//! src/lib.rs): a single queue protected by a critical section (here the
//! test's interrupts off, as a single-core critical-section implementation
//! does); `schedule_wake` puts the waker in the queue and, if that changed the
//! queue, sets the alarm to the next expiration, dequeuing again while the
//! alarm cannot be set because its time has passed; the alarm interrupt does
//! the same. The time is the test's 64-bit count (`vt_now`).
//!
//! An embassy timer is a future whose waker the queue wakes; here each of the
//! test's timers is a waker of its own whose `wake` reports the expiry
//! (`timer_fired`). The queue has no way to remove a waker: a timer whose
//! future is dropped stays in the queue and is woken at its time. So this
//! configuration has no stop.
#![cfg_attr(target_os = "none", no_std)]

#[cfg(target_os = "none")]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

pub mod rtic;

use core::cell::UnsafeCell;
use core::task::{RawWaker, RawWakerVTable, Waker};

use embassy_time_queue_utils::Queue;

extern "C" {
    fn vt_now() -> u64;
    fn vt_set_alarm(t: u64);
    fn vt_cancel();
    fn timer_fired(id: u32);
    fn timer_irq_disable() -> u32;
    fn timer_irq_restore(was: u32);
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
fn waker(id: u32) -> Waker {
    unsafe { Waker::from_raw(RawWaker::new(id as usize as *const (), &VTABLE)) }
}

// ---------------------------------------------------------------- the driver
struct Cell(UnsafeCell<Queue>);
unsafe impl Sync for Cell {}
static QUEUE: Cell = Cell(UnsafeCell::new(Queue::new()));

/// The critical section: the test's interrupts off around `f`.
fn critical<R>(f: impl FnOnce(&mut Queue) -> R) -> R {
    unsafe {
        let was = timer_irq_disable();
        let r = f(&mut *QUEUE.0.get());
        timer_irq_restore(was);
        r
    }
}

/// The driver's set_alarm: false if `at` has passed (then the caller dequeues again), as in the documented example.
fn set_alarm(at: u64) -> bool {
    unsafe {
        vt_cancel();
        if at == u64::MAX {
            return true; // nothing queued: no alarm
        }
        vt_set_alarm(at);
        if vt_now() >= at {
            vt_cancel();
            return false;
        }
        true
    }
}

fn reschedule(q: &mut Queue) {
    let mut next = q.next_expiration(unsafe { vt_now() });
    while !set_alarm(next) {
        next = q.next_expiration(unsafe { vt_now() });
    }
}

#[no_mangle]
pub extern "C" fn vl_embassy_init() {
    critical(|q| *q = Queue::new());
    unsafe { vt_cancel() };
}

/// `schedule_wake(now + delay, waker)`, as embassy-time's `Timer::after` asks of the driver.
#[no_mangle]
pub extern "C" fn vl_embassy_start(id: u32, delay: u32) -> i32 {
    critical(|q| {
        let at = unsafe { vt_now() } + delay as u64;
        if q.schedule_wake(at, &waker(id)) {
            reschedule(q);
        }
    });
    0
}

/// The alarm interrupt.
#[no_mangle]
pub extern "C" fn vl_embassy_expire() {
    critical(reschedule);
}
