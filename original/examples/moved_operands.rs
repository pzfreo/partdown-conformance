//! Print moved constructor inputs for selected sweep/box cases, without a judge.
use brep_conformance::generate;
use serde_json::json;
use std::{collections::BTreeSet, io};

fn main() {
    let mut ids: BTreeSet<_> = io::stdin().lines().map(Result::unwrap).collect();
    for case in generate::cases(1) {
        if ids.remove(&case.id) {
            assert!(case.id.starts_with("sweeps-twisted-"));
            let a = case.a.moved(&case.motion).to_json();
            let b = case.b.moved(&case.motion).to_json();
            assert_eq!(a["kind"], "sweep_path");
            assert_eq!(b["kind"], "box");
            println!("{}", json!({"id":case.id,"a":a,"b":b}));
        }
    }
    assert!(ids.is_empty());
}
