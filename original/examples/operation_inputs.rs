//! List public modelling inputs for direct-operation tests, never outcomes.
use brep_conformance::generate::{cases, Act};
use serde_json::json;

fn main() {
    for c in cases(1) {
        let Some(f) = c.feature else { continue };
        let op = match f.act {
            Act::Fillet => "fillet",
            Act::Chamfer => "chamfer",
            Act::Shell => "shell",
            Act::Offset => "offset",
            Act::OffsetFaces => "offset_faces",
            Act::Draft => "draft",
            Act::FilletSetback => "fillet_setback",
            Act::FilletRadii => "fillet_radii",
            _ => continue,
        };
        println!("{}", json!({"id":c.id, "family":c.family,"stock":c.a.to_json(),
            "op":op,"points":f.points,"size":f.size,"radii":f.radii}));
    }
}
