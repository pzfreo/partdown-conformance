//! Audit selected feature inputs and stock syntax without a worker or judge.
//! Supply one ID and blocked operation per line. See PROVENANCE.md.
use brep_conformance::generate::{Step, cases};
use partdown_corpus::partdown::{Document, check_commands};
use std::{collections::BTreeMap, io};

fn main() {
    let mut selected = BTreeMap::new();
    for line in io::stdin().lines() {
        let line = line.unwrap();
        let (id, op) = line.split_once(' ').unwrap();
        assert!(selected.insert(id.to_owned(), op.to_owned()).is_none());
    }
    assert!(!selected.is_empty());
    let mut counts = BTreeMap::new();
    for case in cases(1) {
        let Some(op) = selected.remove(&case.id) else {
            continue;
        };
        let mut stock = Document::default();
        stock.shape(&case.a, true).unwrap();
        // Only homogeneous edit chains qualify. Never skip an earlier edit.
        let edits = match (&case.feature, case.exact.chain.as_deref()) {
            (Some(f), None) => vec![f],
            (None, Some(steps)) => steps
                .iter()
                .map(|s| match s {
                    Step::Act(f) => f,
                    _ => panic!("unexpected step in {}", case.id),
                })
                .collect(),
            _ => panic!("unexpected request {}", case.id),
        };
        assert!(!edits.is_empty());
        for f in &edits {
            assert_eq!(f.act.word(), op);
        }
        let files = stock.bundle("base.part", "stock");
        assert!(files.contains_key("base.part"));
        for source in files.values() {
            check_commands(source).unwrap();
        }
        let f = edits[0];
        let requirement = match op.as_str() {
            "fillet_radii" | "chamfer_distances" => {
                assert_eq!(f.points.len(), f.radii.len());
                if f.radii.windows(2).any(|w| w[0] != w[1]) {
                    "unequal"
                } else {
                    "uniform"
                }
            }
            "thicken" if f.size < 0. => "inward",
            "thicken" if f.size > 0. => "outward",
            "thicken" => panic!("zero thickness"),
            "offset" => {
                assert!(edits.iter().all(|e| e.size > 0. && e.points.is_empty()));
                "whole-solid"
            }
            _ => "-",
        };
        let key = (op, edits.len(), f.points.len(), requirement, case.refuse);
        *counts.entry(key).or_insert(0usize) += 1;
    }
    assert!(selected.is_empty(), "unknown IDs {selected:?}");
    println!("operation calls first_selectors requirement refusal IDs");
    for ((op, calls, points, kind, refusal), n) in counts {
        println!("{op} {calls} {points} {kind} {refusal} {n}");
    }
}
