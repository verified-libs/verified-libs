// The canonical values of ../values.h for the Rust adapters, field for field (repr(C)), and the C interface every Rust
// adapter exports: vl_<lib>_load, _encode, _decode, _read_all (../adapter_rust.c makes a pb_codec of them). Kept in
// step with values.h by hand; a layout check is in each crate's host test (size_of against vl_sizes in adapter_rust.c).
#![allow(dead_code, non_camel_case_types)]

pub const VL_READING: u32 = 0;
pub const VL_CONFIG: u32 = 1;
pub const VL_NESTED: u32 = 2;
pub const VL_CHOICE: u32 = 3;
pub const VL_TABLE: u32 = 4;
pub const VL_READING2: u32 = 5;
pub const VL_CONFIG2: u32 = 6;
pub const VL_STR: usize = 32;
pub const VL_LEVELS: usize = 16;
pub const VL_POINTS: usize = 4;
pub const VL_ENTRIES: usize = 8;

#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct vl_point {
    pub x: i32,
    pub y: i32,
}
#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct vl_str {
    pub len: u8,
    pub s: [u8; VL_STR],
}
impl vl_str {
    pub fn bytes(&self) -> &[u8] {
        &self.s[..(self.len as usize).min(VL_STR)]
    }
    pub fn set(&mut self, b: &[u8]) {
        let n = b.len().min(VL_STR);
        self.s[..n].copy_from_slice(&b[..n]);
        self.len = n as u8;
    }
}
#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct vl_reading {
    pub temp: i32,
    pub delta: i32,
    pub uptime: u64,
    pub serial: u32,
    pub gain: f32,
    pub offset: f64,
    pub ok: bool,
    pub mode: i32,
}
#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct vl_config {
    pub name: vl_str,
    pub key: vl_str,
    pub n_levels: u8,
    pub levels: [u32; VL_LEVELS],
    pub n_points: u8,
    pub points: [vl_point; VL_POINTS],
}
#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct vl_nested {
    pub has_middle: bool,
    pub has_inner: bool,
    pub inner_id: u32,
    pub tag: vl_str,
    pub count: u32,
    pub stamp: i64,
}
#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct vl_choice {
    pub which: u8,
    pub number: u32,
    pub text: vl_str,
    pub point: vl_point,
}
#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct vl_entry {
    pub key: u32,
    pub value: vl_str,
}
#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct vl_table {
    pub n: u8,
    pub e: [vl_entry; VL_ENTRIES],
}
#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct vl_reading2 {
    pub temp: i32,
    pub delta: i32,
    pub has_uptime: bool,
    pub uptime: u64,
    pub serial: u32,
    pub ok: bool,
}
#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct vl_config2 {
    pub name: vl_str,
    pub has_key: bool,
    pub key: vl_str,
    pub n_levels: u8,
    pub levels: [u32; VL_LEVELS],
}
#[repr(C)]
#[derive(Clone, Copy)]
pub union vl_values {
    pub reading: vl_reading,
    pub config: vl_config,
    pub nested: vl_nested,
    pub choice: vl_choice,
    pub table: vl_table,
    pub reading2: vl_reading2,
    pub config2: vl_config2,
}

/// The sizes the C side checks against its own (adapter_rust.c, vl_rust_layout_ok).
#[no_mangle]
pub static VL_RUST_SIZES: [u32; 8] = [
    core::mem::size_of::<vl_reading>() as u32,
    core::mem::size_of::<vl_config>() as u32,
    core::mem::size_of::<vl_nested>() as u32,
    core::mem::size_of::<vl_choice>() as u32,
    core::mem::size_of::<vl_table>() as u32,
    core::mem::size_of::<vl_reading2>() as u32,
    core::mem::size_of::<vl_config2>() as u32,
    core::mem::size_of::<vl_values>() as u32,
];
