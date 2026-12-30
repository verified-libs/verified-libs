//! The host test's one library of both Rust timers: their C interface, linked in.
#![cfg_attr(target_os = "none", no_std)]
extern crate vl_timers_wheel_machines;
extern crate vl_timers_embassy_time_queue;
extern crate vl_timers_rtic_time;
