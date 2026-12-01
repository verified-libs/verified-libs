#![cfg_attr(not(feature = "host"), no_std)]
//! pbview (b03fbf6615e8) for the message set: the generated views (build.rs), which declare `pub mod vl`, and the
//! adapter's C interface (../values.rs, ../../adapter_rust.c). M1-M5 (proto3; pbview has no proto2 here).
//! pbview-gen's leading `#![allow(clippy::all, dead_code, non_camel_case_types, unused_imports, unused_mut,
//! unused_variables)]` is applied here, to the including module, as an outer attribute (build.rs).
//!
//! pbview decodes into views on the input, with no copy and no capacities: decode() validates (View::parse) and keeps
//! the view until read_all() reads it, while the harness keeps the input alive (codec.h's order). Encoding is its typed
//! encoder writing straight into the output; load() keeps a copy of the values for it. Errors: decode returns 1 + the
//! Error's variant (lib.rs's order), encode 1 for any EncodeError.
#![allow(static_mut_refs)]

// On a board (step B): a panic stops the image the way a failed assert does (bench/pbmain.c abort(): interrupts off,
// "done" stays 0, the host sees it). The host build (feature "host") has std's.
#[cfg(target_os = "none")]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    extern "C" {
        fn abort() -> !;
    }
    unsafe { abort() }
}

#[allow(clippy::all, dead_code, non_camel_case_types, unused_imports, unused_mut, unused_variables)]
mod generated {
    include!(concat!(env!("OUT_DIR"), "/views.rs"));
}
pub use generated::vl;
#[path = "../../values.rs"]
pub mod values;

use values::*;
use vl::{choice, ChoiceEnc, ChoiceView, ConfigEnc, ConfigView, NestedEnc, NestedView, ReadingEnc, ReadingView, TableEnc,
         TableView};

const EMPTY_STR: vl_str = vl_str { len: 0, s: [0; VL_STR] };
static mut VALS: vl_values = vl_values { table: vl_table { n: 0, e: [vl_entry { key: 0, value: EMPTY_STR }; VL_ENTRIES] } };
static mut LOADED: u32 = u32::MAX;
static mut V_READING: Option<ReadingView<'static>> = None;
static mut V_CONFIG: Option<ConfigView<'static>> = None;
static mut V_NESTED: Option<NestedView<'static>> = None;
static mut V_CHOICE: Option<ChoiceView<'static>> = None;
static mut V_TABLE: Option<TableView<'static>> = None;

fn derr(e: pbview::Error) -> i32 {
    use pbview::Error::*;
    1 + match e {
        Truncated => 0,
        Overlong => 1,
        BadTag => 2,
        WireMismatch { .. } => 3,
        BadUtf8 { .. } => 4,
        TooDeep => 5,
        BadPacked { .. } => 6,
        #[allow(unreachable_patterns)]
        _ => 7,
    }
}
fn st(v: &vl_str) -> Result<&str, pbview::EncodeError> {
    // a string that is not UTF-8 cannot be given to pbview's encoder (&str): no case of ours has one
    core::str::from_utf8(v.bytes()).map_err(|_| pbview::EncodeError::Duplicate { field: 0 })
}

/// # Safety
/// `v` points to a vl_values of the message `msg` (codec.h).
#[no_mangle]
pub unsafe extern "C" fn vl_pbview_load(msg: u32, v: *const vl_values) -> i32 {
    if msg > VL_TABLE { return 1; }
    VALS = *v;
    LOADED = msg;
    0
}

unsafe fn enc_inner(msg: u32, out: &mut [u8]) -> Result<usize, pbview::EncodeError> {
    let v = &*core::ptr::addr_of!(VALS);
    match msg {
        VL_READING => {
            let r = &v.reading;
            ReadingEnc::encode(out, |e| {
                e.temp(r.temp)?.delta(r.delta)?.uptime(r.uptime)?.serial(r.serial)?.gain(r.gain)?.offset(r.offset)?
                    .ok(r.ok)?.mode(r.mode)?;
                Ok(())
            })
        }
        VL_CONFIG => {
            let c = &v.config;
            ConfigEnc::encode(out, |e| {
                e.name(st(&c.name)?)?.key(c.key.bytes())?.levels(&c.levels[..(c.n_levels as usize).min(VL_LEVELS)])?;
                for p in &c.points[..(c.n_points as usize).min(VL_POINTS)] {
                    e.add_points(|pe| {
                        pe.x(p.x)?.y(p.y)?;
                        Ok(())
                    })?;
                }
                Ok(())
            })
        }
        VL_NESTED => {
            let n = &v.nested;
            NestedEnc::encode(out, |e| {
                if n.has_middle {
                    e.middle(|me| {
                        if n.has_inner {
                            me.inner(|ie| {
                                ie.id(n.inner_id)?.tag(st(&n.tag)?)?;
                                Ok(())
                            })?;
                        }
                        me.count(n.count)?;
                        Ok(())
                    })?;
                }
                e.stamp(n.stamp)?;
                Ok(())
            })
        }
        VL_CHOICE => {
            let c = &v.choice;
            ChoiceEnc::encode(out, |e| {
                match c.which {
                    1 => { e.number(c.number)?; }
                    2 => { e.text(st(&c.text)?)?; }
                    3 => {
                        e.point(|pe| {
                            pe.x(c.point.x)?.y(c.point.y)?;
                            Ok(())
                        })?;
                    }
                    _ => {}
                }
                Ok(())
            })
        }
        VL_TABLE => {
            let t = &v.table;
            TableEnc::encode(out, |e| {
                for x in &t.e[..(t.n as usize).min(VL_ENTRIES)] {
                    e.add_entries(|ee| {
                        ee.key(x.key)?.value(st(&x.value)?)?;
                        Ok(())
                    })?;
                }
                Ok(())
            })
        }
        _ => Err(pbview::EncodeError::Duplicate { field: 0 }),
    }
}

/// # Safety
/// `out` points to `cap` writable bytes, `len` to a size_t.
#[no_mangle]
pub unsafe extern "C" fn vl_pbview_encode(msg: u32, out: *mut u8, cap: usize, len: *mut usize) -> i32 {
    if msg != LOADED { return 1; }
    let out = core::slice::from_raw_parts_mut(out, cap);
    match enc_inner(msg, out) {
        Ok(n) => {
            *len = n;
            0
        }
        Err(_) => 1,
    }
}

fn keep<V>(slot: &mut Option<V>, r: pbview::Result<V>) -> i32 {
    match r {
        Ok(v) => {
            *slot = Some(v);
            0
        }
        Err(e) => {
            *slot = None;
            derr(e)
        }
    }
}

/// # Safety
/// `input` points to `len` bytes that stay valid until the next read_all (see the module's comment).
#[no_mangle]
pub unsafe extern "C" fn vl_pbview_decode(msg: u32, input: *const u8, len: usize) -> i32 {
    let input: &'static [u8] = if len == 0 { &[] } else { core::slice::from_raw_parts(input, len) };
    match msg {
        VL_READING => keep(&mut *core::ptr::addr_of_mut!(V_READING), ReadingView::parse(input)),
        VL_CONFIG => keep(&mut *core::ptr::addr_of_mut!(V_CONFIG), ConfigView::parse(input)),
        VL_NESTED => keep(&mut *core::ptr::addr_of_mut!(V_NESTED), NestedView::parse(input)),
        VL_CHOICE => keep(&mut *core::ptr::addr_of_mut!(V_CHOICE), ChoiceView::parse(input)),
        VL_TABLE => keep(&mut *core::ptr::addr_of_mut!(V_TABLE), TableView::parse(input)),
        _ => 1,
    }
}

/// # Safety
/// `v` points to a writable vl_values.
#[no_mangle]
pub unsafe extern "C" fn vl_pbview_read_all(msg: u32, v: *mut vl_values) {
    core::ptr::write_bytes(v, 0, 1);
    let v = &mut *v;
    match msg {
        VL_READING => {
            if let Some(m) = &*core::ptr::addr_of!(V_READING) {
                v.reading = vl_reading { temp: m.temp(), delta: m.delta(), uptime: m.uptime(), serial: m.serial(),
                                         gain: m.gain(), offset: m.offset(), ok: m.ok(), mode: m.mode() };
            }
        }
        VL_CONFIG => {
            if let Some(m) = &*core::ptr::addr_of!(V_CONFIG) {
                let c = &mut v.config;
                c.name.set(m.name().as_bytes());
                c.key.set(m.key());
                let mut n = 0usize;
                for x in m.levels() {
                    if n < VL_LEVELS { c.levels[n] = x; }
                    n += 1;
                }
                c.n_levels = n.min(255) as u8;
                let mut k = 0usize;
                for p in m.points() {
                    if k < VL_POINTS { c.points[k] = vl_point { x: p.x(), y: p.y() }; }
                    k += 1;
                }
                c.n_points = k.min(255) as u8;
            }
        }
        VL_NESTED => {
            if let Some(m) = &*core::ptr::addr_of!(V_NESTED) {
                let n = &mut v.nested;
                if let Some(mid) = m.middle() {
                    n.has_middle = true;
                    if let Some(inn) = mid.inner() {
                        n.has_inner = true;
                        n.inner_id = inn.id();
                        n.tag.set(inn.tag().as_bytes());
                    }
                    n.count = mid.count();
                }
                n.stamp = m.stamp();
            }
        }
        VL_CHOICE => {
            if let Some(m) = &*core::ptr::addr_of!(V_CHOICE) {
                let c = &mut v.choice;
                match m.value() {
                    Some(choice::Value::Number(x)) => { c.which = 1; c.number = x; }
                    Some(choice::Value::Text(t)) => { c.which = 2; c.text.set(t.as_bytes()); }
                    Some(choice::Value::Point(p)) => { c.which = 3; c.point = vl_point { x: p.x(), y: p.y() }; }
                    #[allow(unreachable_patterns)]
                    _ => {}
                }
            }
        }
        VL_TABLE => {
            if let Some(m) = &*core::ptr::addr_of!(V_TABLE) {
                let t = &mut v.table;
                let mut n = 0usize;
                for e in m.entries() {
                    if n < VL_ENTRIES {
                        t.e[n].key = e.key();
                        t.e[n].value.set(e.value().as_bytes());
                    }
                    n += 1;
                }
                t.n = n.min(255) as u8;
            }
        }
        _ => {}
    }
}
