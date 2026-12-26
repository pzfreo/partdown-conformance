//! Independent read-only check of the actual Springcraft conic fillet inputs.
use brep_conformance::{
    generate::{Act, Step, cases},
    model::{Op, Primitive, Shape},
    profile::Seg,
};
use std::collections::BTreeSet;

fn main() {
    let mut pending: BTreeSet<_> = include_str!("../results/cases.csv")
        .lines()
        .filter(|s| s.split(',').nth(9) == Some("fillet_conic"))
        .map(|s| s.split_once(',').unwrap().0)
        .collect();
    assert_eq!(pending.len(), 27);
    let mut inputs = cases(1);
    inputs.sort_by(|a, b| a.id.cmp(&b.id));
    println!("id,selector,setback_mm,rho,circular_rho,shoulder_gap_mm,tangent_length_gap_mm");
    for c in inputs {
        if !pending.remove(c.id.as_str()) {
            continue;
        }
        let f = match (&c.feature, c.exact.chain.as_deref()) {
            (Some(f), None) | (None, Some([Step::Act(f)])) => f,
            _ => panic!("{}", c.id),
        };
        assert_eq!(f.act, Act::FilletConic);
        let &[rho] = f.radii.as_slice() else { panic!() };
        let d = f.size;
        assert!(d > 0. && rho > 0. && rho < 1. && !f.points.is_empty());
        for (i, &[x, y, z]) in f.points.iter().enumerate() {
            let id = &c.id;
            match &c.a {
                Shape::Prim(Primitive::Extrude {
                    profile, height, ..
                }) => {
                    assert!(z > 0. && z < *height);
                    let [wire] = profile.loops.as_slice() else {
                        panic!()
                    };
                    let j = wire
                        .iter()
                        .position(|s| matches!(s,Seg::Line{a,..} if *a==[x,y]))
                        .unwrap();
                    let Seg::Line { a: prev, b: joint } = wire[(j + wire.len() - 1) % wire.len()]
                    else {
                        panic!()
                    };
                    let Seg::Line { b: next, .. } = wire[j] else {
                        panic!()
                    };
                    assert_eq!(joint, [x, y]);
                    let unit = |[a, b]: [f64; 2]| {
                        let len = (a - x).hypot(b - y);
                        assert!(len > d);
                        [(a - x) / len, (b - y) / len]
                    };
                    let [u, v] = unit(prev);
                    let [s, t] = unit(next);
                    // Half the distance between the two unit rays is sin(theta/2).
                    let weight = (u - s).hypot(v - t) / 2.;
                    let circular = weight / (1. + weight);
                    let gap = (rho - circular).abs() * d * (u + s).hypot(v + t) / 2.;
                    assert!(gap > 1e-7, "revisit {id} at selector {i}");
                    println!("{id},{i},{d},{rho},{circular},{gap},");
                }
                Shape::Bool(Op::Difference, a, b) => {
                    let Shape::Prim(Primitive::Sphere { radius: r, .. }) = a.as_ref() else {
                        panic!()
                    };
                    let Shape::Prim(Primitive::Box { frame, .. }) = b.as_ref() else {
                        panic!()
                    };
                    assert_eq!(frame.origin[0], x);
                    let s = y.hypot(z);
                    assert!((x.hypot(s) - r).abs() < 1e-12);
                    let angle = 2. * (d / (2. * r)).asin();
                    let q = s * angle.cos() + x * angle.sin();
                    assert!(q > 0. && q > s - d);
                    let u = d * d / (2. * q);
                    let gap = d + u - (2. * s * u + u * u).sqrt();
                    assert!(gap > 1e-7, "revisit {id}");
                    println!("{id},{i},{d},{rho},,,{gap}");
                }
                _ => panic!("{id}"),
            }
        }
    }
    assert!(pending.is_empty());
}
