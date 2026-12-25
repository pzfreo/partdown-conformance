//! Print only public constructor shapes for IDs passed on stdin.
use brep_conformance::generate;
use std::{collections::BTreeSet, io};

fn main() {
    let mut requested: BTreeSet<_> = io::stdin().lines().map(Result::unwrap).collect();
    for c in generate::cases(1) {
        if requested.remove(&c.id) {
            println!("{} {}", c.id, c.a.to_json());
        }
    }
    assert!(requested.is_empty());
}
