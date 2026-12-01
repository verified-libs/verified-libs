// pbview's generated views for the message set (lab/plans/2026-11-29-protobuf-kind.md, section 3), by pbview-gen at its
// pinned commit, on a FileDescriptorSet from the image's protoc. pbview decodes with no capacities (its README l.37); the
// bounds file sets the set's sizes for its typed encoders only.
use std::process::Command;

fn main() {
    let schema = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../schema");
    let out = std::path::PathBuf::from(std::env::var("OUT_DIR").unwrap());
    println!("cargo:rerun-if-changed={}", schema.join("vl.proto").display());
    println!("cargo:rerun-if-changed=bounds.txt");
    let desc = out.join("vl.desc");
    let protoc = std::env::var("PROTOC").unwrap_or_else(|_| "protoc".into());
    let st = Command::new(protoc)
        .arg(format!("-I{}", schema.display()))
        .arg(format!("--descriptor_set_out={}", desc.display()))
        .arg("--include_imports")
        .arg("vl.proto")
        .arg("vl_table.proto")
        .current_dir(&schema)
        .status()
        .unwrap();
    assert!(st.success(), "protoc failed");
    let fdset = std::fs::read(&desc).unwrap();
    let bounds = std::fs::read_to_string(std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("bounds.txt")).unwrap();
    let opts = pbview_gen::Options { bounds: pbview_gen::parse_bounds(&bounds).unwrap(), ..Default::default() };
    // the generated file is meant as a module file of its own: its leading inner `#![allow(...)]` cannot stand inside
    // the include! of src/lib.rs, so that one line is taken out and put on the module there as an outer attribute
    let code = pbview_gen::generate(&fdset, &opts).unwrap();
    let lines: Vec<&str> = code.lines().collect();
    let at = lines.iter().take(4).position(|l| l.starts_with("#![allow(")).expect("pbview-gen wrote no #![allow(...)] at its start");
    let allow = lines[at];
    let rest: Vec<&str> = lines.iter().enumerate().filter(|(i, _)| *i != at).map(|(_, l)| *l).collect();
    std::fs::write(out.join("views.rs"), rest.join("\n") + "\n").unwrap();
    std::fs::write(out.join("views_allow.txt"), allow).unwrap();
}
