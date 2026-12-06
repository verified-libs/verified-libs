//! The critical-section implementation for embassy-sync's CriticalSectionRawMutex on the
//! host: the wrap check's interrupt-mask flag (host_irq.h, through two C functions in
//! rust_grid.c) in place of PRIMASK, as firmware/rust-adapters/src/cs.rs does with
//! `--cfg vl_host` for the contract check. The wrap check runs in one context.
use core::sync::atomic::{Ordering, compiler_fence};

struct Cs;
critical_section::set_impl!(Cs);

unsafe extern "C" {
    fn vl_host_irq_save() -> u32;
    fn vl_host_irq_restore(p: u32);
}

unsafe impl critical_section::Impl for Cs {
    unsafe fn acquire() -> critical_section::RawRestoreState {
        let was_enabled = unsafe { vl_host_irq_save() == 0 };
        compiler_fence(Ordering::SeqCst);
        was_enabled
    }
    unsafe fn release(was_enabled: critical_section::RawRestoreState) {
        compiler_fence(Ordering::SeqCst);
        if was_enabled {
            unsafe { vl_host_irq_restore(0) };
        }
    }
}
