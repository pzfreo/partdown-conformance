//! Print only public constructor shapes for IDs passed on stdin.
use brep_conformance::generate;
use std::{collections::BTreeSet, io};

fn main() {
    let second = std::env::args().nth(1).as_deref() == Some("--second");
    let mut requested: BTreeSet<_> = io::stdin().lines().map(Result::unwrap).collect();
    for c in generate::cases(1) {
        if requested.remove(&c.id) {
            let shape = if second { c.b } else { c.a };
            println!("{} {}", c.id, shape.to_json());
        }
    }
    assert!(requested.is_empty());
}
