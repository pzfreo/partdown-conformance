//! Build as an example of the pinned brep-conformance crate. See README.md.
use brep_conformance::{
    generate,
    model::{Primitive, Shape},
    run::TOLERANCE,
};
use serde_json::json;
use std::{env, fs, path::PathBuf};

fn vector([x, y, z]: [f64; 3]) -> String {
    format!("[{x},{y},{z}]")
}

fn sweep<'a>(shape: &'a Shape, name: &str) -> Option<(String, f64, &'a Primitive)> {
    let Shape::Prim(p) = shape else { return None };
    let (frame, profile, height) = match p {
        Primitive::Box {
            frame,
            size: [w, d, h],
        } => (
            frame,
            format!("rect({w},{d},center:[{},{}])", w / 2., d / 2.),
            *h,
        ),
        Primitive::Cylinder {
            frame,
            radius,
            height,
        } => (frame, format!("circle(d:{})", 2. * radius), *height),
        _ => return None,
    };
    let (o, z, x) = (vector(frame.origin), vector(frame.z), vector(frame.x));
    Some((
        format!("sketch {name} on place(origin:{o},z:{z},x:{x}) {{ profile = {profile} }}"),
        height,
        p,
    ))
}

fn main() {
    let out = PathBuf::from(env::args_os().nth(1).expect("new output directory"));
    fs::create_dir(&out).unwrap();
    let seed = 1;
    let cases = generate::cases(seed);
    let mut entries = vec![];
    for c in &cases {
        if c.refuse || c.feature.is_some() || c.step || c.matrix.is_some() || c.nist.is_some() {
            continue;
        }
        let Some(volume) = c.exact.intersection_volume.filter(|v| *v > 0.) else {
            continue;
        };
        let (Some((sa, ha, a)), Some((sb, hb, b))) = (sweep(&c.a, "first"), sweep(&c.b, "second"))
        else {
            continue;
        };
        let stem = format!("case-{:04}", entries.len());
        let source = format!(
            "partdown 2\npart \"Intersection\" {{\n  {sa}\n  stock = extrude(first,{ha})\n  {sb}\n  common = cut(second,from:0,depth:{hb},outside:true)\n}}\n"
        );
        fs::write(out.join(format!("{stem}.part")), source).unwrap();
        let area = c.exact.intersection_area;
        let (s, v) = match (c.exact.small_intersection, area) {
            (true, Some(s)) => (s, volume),
            _ => (a.area() + b.area(), a.volume() + b.volume()),
        };
        let volume_limit = 10. * TOLERANCE * s + 1e-9 * v;
        let area_limit = area.map(|s| 10. * TOLERANCE * s * s / volume + 1e-6 * s + 1e-9);
        entries.push(json!({"stem":stem,"id":c.id,"family":c.family,"test":c.test,"volume":volume,"area":area,"volume_limit":volume_limit,"area_limit":area_limit}));
    }
    assert!(!entries.is_empty());
    let manifest = json!({"seed":seed,"generated":cases.len(),"entries":entries});
    fs::write(
        out.join("manifest.json"),
        serde_json::to_string_pretty(&manifest).unwrap(),
    )
    .unwrap();
}
