//! Separate source candidates for requests without an evidenced Partdown 2 edit.
//! No scoring or construction of the expected shape.
use brep_conformance::generate::{self, Act};
use std::{env, fs, path::PathBuf};

fn point(p: [f64; 3]) -> String {
    format!("[{} mm, {} mm, {} mm]", p[0], p[1], p[2])
}

// These stock profiles contain lengths only. Only annotate literal
// dimensions inside the known profile expression, never names or indices.
fn profile(expr: &str) -> String {
    assert!(
        ["path(", "ellipse("]
            .iter()
            .any(|prefix| expr.starts_with(prefix))
    );
    let mut out = String::new();
    for word in expr.split_inclusive(|c: char| !c.is_ascii_digit() && c != '.' && c != '-') {
        let (value, sep) = word.split_at(word.len() - 1);
        out.push_str(value);
        if !value.is_empty() {
            value.parse::<f64>().unwrap();
            out.push_str(" mm");
        }
        out.push_str(sep);
    }
    out
}

fn main() {
    let out = PathBuf::from(env::args().nth(1).expect("output directory"));
    let followup = env::args().nth(2).is_some_and(|s| {
        assert_eq!(s, "--remaining-shells");
        true
    });
    fs::create_dir_all(&out).unwrap();
    let mut cases = generate::cases(1);
    cases.sort_by(|a, b| a.id.cmp(&b.id));
    for family in [
        "chamfer-uneven",
        "chamfer-two-elliptic-drum",
        "chamfer-half-cylinder-straight-distances",
        "ball-shells",
        "cone-shells-closed",
        "frustum-shells-closed",
        "closing-drafts",
        "draft-inside-its-limit",
        "drafts",
    ] {
        let shell = family.contains("shells");
        if followup && !shell {
            continue;
        }
        let group = cases
            .iter()
            .filter(|c| {
                c.family == family
                    && c.feature.as_ref().is_some_and(|f| {
                        if family.contains("draft") {
                            f.act == Act::Draft
                        } else if shell {
                            f.act == Act::Shell && f.points.is_empty()
                        } else {
                            f.act == Act::ChamferTwo
                        }
                    })
            })
            .collect::<Vec<_>>();
        assert!(group.len() >= 3);
        let pilots = [0, group.len() / 2, group.len() - 1];
        for i in (0..group.len()).filter(|i| pilots.contains(i) != followup) {
            let c = group[i];
            let f = c.feature.as_ref().unwrap();
            let source = fs::read_to_string(format!("suite/cases/{}/base.part", c.id)).unwrap();
            let lines = source.lines().collect::<Vec<_>>();
            let [
                "partdown 2",
                "part \"Springcraft\" {",
                plane,
                outline,
                "  }",
                extrusion,
                "}",
            ] = lines.as_slice()
            else {
                panic!("{}", c.id)
            };
            let shape = profile(outline.strip_prefix("    loop0_0_0 = ").unwrap());
            let (kind, text) = if shell {
                assert_eq!(
                    *plane,
                    "  sketch plan0_0 on place(origin: [0, 0, 0], z: [-0, -1, -0], x: [1, 0, 0]) {"
                );
                assert_eq!(*extrusion, "  solid0 = revolve(plan0_0, axis: y, at: 0)");
                (
                    "shells",
                    format!(
                        "partdown 3\npart \"Springcraft\" {{\n  sketch plan on xz {{\n    outline = {shape}\n  }}\n  stock = revolve(plan, axis: y)\n  hollow = shell(wall: {} mm)\n}}\n",
                        f.size
                    ),
                )
            } else if f.act == Act::Draft {
                assert_eq!(*plane, "  sketch plan0_0 on xy(0) {");
                assert_eq!(f.pull, Some(([0.; 3], [0., 0., 1.])));
                let h = extrusion
                    .strip_prefix("  solid0 = extrude(plan0_0, ")
                    .unwrap()
                    .strip_suffix(')')
                    .unwrap()
                    .parse::<f64>()
                    .unwrap();
                let faces = f
                    .points
                    .iter()
                    .map(|&p| format!("stock.near({})", point(p)))
                    .collect::<Vec<_>>()
                    .join(" + ");
                assert!(!faces.is_empty());
                let text = format!(
                    "partdown 3\npart \"Springcraft\" {{\n  sketch plan on xy {{\n    outline = {shape}\n  }}\n  stock = extrude(plan, {h} mm)\n  taper = draft({faces}, angle: {} deg, from: xy(0 mm))\n}}\n",
                    f.size.to_degrees()
                );
                ("drafts", text)
            } else {
                assert_eq!(*plane, "  sketch plan0_0 on xy(0) {");
                let (&[edge, face], &[d2]) = (f.points.as_slice(), f.radii.as_slice()) else {
                    panic!("{}", c.id)
                };
                let h = extrusion
                    .strip_prefix("  solid0 = extrude(plan0_0, ")
                    .unwrap()
                    .strip_suffix(')')
                    .unwrap()
                    .parse::<f64>()
                    .unwrap();
                let text = format!(
                    "partdown 3\npart \"Springcraft\" {{\n  sketch plan on xy {{\n    outline = {shape}\n  }}\n  stock = extrude(plan, {h} mm)\n  bevel = chamfer(edges(near: {}), [{} mm, {d2} mm], along: stock.near({}))\n}}\n",
                    point(edge),
                    f.size,
                    point(face)
                );
                ("chamfers", text)
            };
            fs::create_dir_all(out.join(kind)).unwrap();
            fs::write(out.join(kind).join(format!("{}.part", c.id)), text).unwrap();
            println!("{}", c.id);
        }
    }
}
