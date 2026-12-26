//! Inspect Springcraft requests only. No worker calls or judge execution.
use brep_conformance::generate::{Act, Step, cases};
use std::collections::BTreeMap;

fn main() {
    let ledger = include_str!("../results/cases.csv");
    let mut index: BTreeMap<_, _> = ledger
        .lines()
        .skip(1)
        .filter_map(|line| {
            let fields: Vec<_> = line.split(',').collect();
            matches!(
                fields[9],
                "fillet_radii" | "chamfer_distances" | "chamfer_two" | "fillet_variable"
            )
            .then(|| (fields[0], (fields[9], fields[11], fields[10])))
        })
        .collect();
    let mut inputs = cases(1);
    inputs.sort_by(|a, b| a.id.cmp(&b.id));
    println!("id,operation,stock,refusal_requested,selectors,lengths,distinct,values");
    for c in inputs {
        let Some((op, gap, programs)) = index.remove(c.id.as_str()) else {
            continue;
        };
        let f = match (c.feature, c.exact.chain.as_deref()) {
            (Some(f), None) => f,
            (None, Some([Step::Act(f)])) => f.clone(),
            _ => panic!("{}", c.id),
        };
        let mut values = match f.act {
            Act::ChamferTwo | Act::FilletVariable => {
                assert_eq!(f.points.len(), 2);
                assert_eq!(f.radii.len(), 1);
                vec![f.size, f.radii[0]]
            }
            Act::FilletRadii | Act::ChamferDistances => f.radii,
            _ => panic!("{}", c.id),
        };
        assert_eq!(op, f.act.word());
        let stock = if gap.is_empty() {
            assert_eq!(programs, "2");
            match op {
                "fillet_radii" => {
                    assert_eq!(f.points.len(), 1);
                    assert_eq!(values.len(), 1);
                }
                "fillet_variable" => {
                    assert_eq!(c.family, "equal-variable-fillet-on-a-closed-chain");
                    assert_eq!(values[0], values[1]);
                }
                _ => panic!("{}", c.id),
            }
            "translated"
        } else if gap == format!("no direct {op} mapping") {
            assert_eq!(programs, "1");
            "available"
        } else {
            assert_eq!(programs, "0");
            gap
        };
        let lengths = values.len();
        let original = values
            .iter()
            .map(f64::to_string)
            .collect::<Vec<_>>()
            .join(" ");
        values.sort_by(f64::total_cmp);
        values.dedup();
        println!(
            "{},{op},{stock},{},{},{lengths},{},{original}",
            c.id,
            c.refuse,
            f.points.len(),
            values.len()
        );
    }
    assert!(index.is_empty());
}
