//! Read the original witness coordinates and amounts. No selector substitutions.
use brep_conformance::generate::{Act, Step, cases};
use brep_protocol::model::{Frame, Primitive, Shape};
use std::collections::BTreeMap;

fn main() {
    let mut index: BTreeMap<_, _> = include_str!("../results/cases.csv")
        .lines()
        .skip(1)
        .filter_map(|line| {
            let row: Vec<_> = line.split(',').collect();
            matches!(row[9], "chamfer_two" | "chamfer_distances")
                .then_some((row[0], (row[9], row[10])))
        })
        .collect();
    let mut inputs = cases(1);
    inputs.sort_by(|a, b| a.id.cmp(&b.id));
    println!(
        "id,operation,base_programs,refusal,point_count,unique_points,amount_count,unique_amounts,reference,ordered_points,ordered_amounts"
    );
    for c in inputs {
        let Some((op, stock)) = index.remove(c.id.as_str()) else {
            continue;
        };
        let f = match (&c.feature, c.exact.chain.as_deref()) {
            (Some(f), None) | (None, Some([Step::Act(f)])) => f,
            _ => panic!("{}", c.id),
        };
        assert_eq!(f.act.word(), op);
        let (reference, amounts) = match f.act {
            Act::ChamferDistances => {
                assert_eq!(f.radii.len(), f.points.len());
                // The three witnesses lie on the three different edges
                // incident at the high corner, one per coordinate axis.
                let Shape::Prim(Primitive::Box { frame, size }) = &c.a else {
                    panic!("{}", c.id)
                };
                assert_eq!(*frame, Frame::at([0.; 3]));
                assert_eq!(f.points.len(), 3);
                for (i, p) in f.points.iter().enumerate() {
                    for j in 0..3 {
                        if i == j {
                            assert!(0. < p[j] && p[j] < size[j])
                        } else {
                            assert_eq!(p[j], size[j])
                        }
                    }
                }
                ("per chain", f.radii.clone())
            }
            Act::ChamferTwo => {
                let [edge, face] = f.points.as_slice() else {
                    panic!()
                };
                let [second] = f.radii.as_slice() else {
                    panic!()
                };
                let label = match &c.a {
                    Shape::Prim(Primitive::Extrude { frame, height, .. })
                        if *frame == Frame::at([0.; 3]) =>
                    {
                        if edge[2] == *height && face[2] == *height {
                            "same top plane"
                        } else if edge[2] == 0. && face[2] == 0. {
                            "same bottom plane"
                        } else {
                            "other on XY extrusion"
                        }
                    }
                    _ => "other stock",
                };
                (label, vec![f.size, *second])
            }
            _ => unreachable!(),
        };
        let points = f
            .points
            .iter()
            .map(|p| format!("{} {} {}", p[0], p[1], p[2]))
            .collect::<Vec<_>>()
            .join(" / ");
        let distances = amounts
            .iter()
            .map(|x| x.to_string())
            .collect::<Vec<_>>()
            .join(" ");
        let unique_points = f
            .points
            .iter()
            .enumerate()
            .filter(|(i, p)| !f.points[..*i].contains(p))
            .count();
        let unique_amounts = amounts
            .iter()
            .enumerate()
            .filter(|(i, x)| !amounts[..*i].contains(x))
            .count();
        println!(
            "{},{op},{stock},{},{},{unique_points},{},{unique_amounts},{reference},{points},{distances}",
            c.id,
            c.refuse,
            f.points.len(),
            amounts.len()
        );
    }
    assert!(index.is_empty());
}
