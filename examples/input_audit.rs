//! Describe the relevant original parameters without invoking a compiler or judge.
use brep_conformance::generate;
use brep_protocol::model::{PathSeg, Primitive, Shape};

fn main() {
    let mut cases = generate::cases(1);
    cases.sort_by(|a, b| a.id.cmp(&b.id));
    println!("id,family,property,values");
    for c in cases {
        let id = c.id;
        let family = c.family;
        match family {
            "sweeps" => {
                let Shape::Prim(Primitive::Sweep { path, .. }) = c.a else {
                    panic!("{id}")
                };
                let radii = path
                    .iter()
                    .filter_map(|p| match p {
                        PathSeg::Arc { radius, .. } => Some(*radius),
                        _ => None,
                    })
                    .collect::<Vec<_>>();
                if let [r1, r2] = radii.as_slice() {
                    assert_ne!(r1, r2);
                    println!("{id},{family},distinct bend radii,{r1} {r2}");
                }
            }
            "sweeps-spline" | "sweeps-twisted" => {
                let Shape::Prim(Primitive::SweepPath { path, twist, .. }) = c.a else {
                    panic!("{id}")
                };
                let straight = path.ctrl.iter().all(|v| v[0] == 0. && v[1] == 0.);
                assert_eq!(straight, family == "sweeps-twisted");
                assert_eq!(path.degree, 3);
                let property = if straight { "axial" } else { "curved" };
                println!(
                    "{id},{family},{property} cubic controls and twist radians,{} {twist}",
                    path.ctrl.len()
                );
            }
            "transforms" | "mirror-joins" | "stretches" => {
                let m = c.matrix.unwrap_or_else(|| c.exact.mirror.unwrap().matrix);
                // A translation or reflection across a principal plane has zero off-diagonal entries.
                assert!((0..3).any(|i| (0..3).any(|j| i != j && m[i][j] != 0.)));
                let values = m
                    .iter()
                    .flatten()
                    .map(|n| n.to_string())
                    .collect::<Vec<_>>()
                    .join(" ");
                println!("{id},{family},matrix rows,{values}");
            }
            _ => {}
        }
    }
}
