//! Report only public feature inputs applied to a spline stock.
use brep_conformance::generate::{cases, Step};
use std::{collections::BTreeSet, io};

fn main() {
    let mut ids: BTreeSet<_> = io::stdin().lines().map(Result::unwrap).collect();
    for c in cases(1) {
        if ids.remove(&c.id) {
            if let Some(feature) = c.feature {
                println!("{} {}", c.id, feature.to_json());
            }
            for step in c.exact.chain.unwrap_or_default() {
                if let Step::Act(feature) = step {
                    println!("{} {}", c.id, feature.to_json());
                }
            }
        }
    }
    assert!(ids.is_empty());
}
