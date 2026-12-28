//! {{title}}'s glue for the cryptographic-primitives kind (laid by lab/tools/model/starter.py): the crate
//! {{crate}} {{crateversion}} behind the C interface its adapter calls (adapter's file: {{adapter}}). By hand
//! (RUNBOOK 4.7 step 2): the body, with the crate's own API only, each call with its place in the crate's
//! documentation; then remove the compile_error!.
//!   vl_{{libid}}_ctx_size() -> u32            the bytes of the context kept in the harness's buffer
//!   vl_{{libid}}_oneshot(msg, len, out)       the whole message in one call, 32 bytes to out
//!   vl_{{libid}}_init(ctx), _update(ctx, msg, len), _final(ctx, out)
//! The context lives in the harness's buffer (CRYPTO_CTX_MAX bytes, aligned to 8): written with ptr::write at init,
//! its size and alignment checked at compile time. On a board (target_os = "none") the crate is no_std with a panic
//! handler that stops.
#![cfg_attr(target_os = "none", no_std)]

#[cfg(target_os = "none")]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

compile_error!("{{lib}}: the glue's body is written by hand (RUNBOOK 4.7 step 2)");
