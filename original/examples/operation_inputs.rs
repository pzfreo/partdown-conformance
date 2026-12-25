//! List public modelling inputs for direct-operation tests, never outcomes.
use brep_conformance::generate::{cases, Act};
use serde_json::json;

fn main() {
    let drums = std::env::args().nth(1).as_deref() == Some("--elliptic-drums");
    for c in cases(1) {
        if drums && c.family != "chamfer-two-elliptic-drum" { continue; }
        let Some(f) = c.feature else { continue };
        let op = match f.act {
            Act::Fillet => "fillet",
            Act::Chamfer => "chamfer",
            Act::ChamferTwo if drums => "chamfer_two",
            Act::Shell => "shell",
            Act::Offset => "offset",
            Act::OffsetFaces => "offset_faces",
            Act::Draft => "draft",
            Act::FilletSetback => "fillet_setback",
            Act::FilletRadii => "fillet_radii",
            _ => continue,
        };
        if drums {
            println!("{}", json!({"id": c.id, "stock": c.a.to_json(), "feature": f.to_json(),
                "moved": c.a.moved(&c.motion).to_json(), "placed": f.moved(&c.motion).to_json()}));
            continue;
        }
        println!("{}", json!({"id":c.id, "family":c.family,"stock":c.a.to_json(),
            "op":op,"points":f.points,"size":f.size,"radii":f.radii}));
    }
}
