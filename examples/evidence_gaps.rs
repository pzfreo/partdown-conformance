//! Group reviewed B cases by the first incomplete operation and source coverage.
use std::{
    collections::{BTreeMap, BTreeSet},
    fs,
};
fn main() {
    let cases = fs::read_to_string("results/cases.csv").unwrap();
    let mut families = BTreeSet::new();
    let mut gaps = BTreeMap::new();
    let mut total = [0usize; 4];
    for line in cases.lines().skip(1) {
        let fields: Vec<_> = line.split(',').collect();
        let [
            _,
            _,
            _,
            judge,
            review,
            _,
            _,
            probe,
            family,
            _,
            programs,
            reason,
        ] = fields[..]
        else {
            panic!("{line}")
        };
        if !review.starts_with("B - ") {
            continue;
        }
        families.insert(family);
        let (label, col) = match (reason, programs, judge) {
            ("", "0", _) => panic!("{line}"),
            ("", _, "fail") if family == "lofts-smooth" => {
                ("[Loft continuity](pilot44/README.md)", 2)
            }
            ("", _, "unsupported")
                if matches!(
                    family,
                    "blend-on-a-self-touching-edge" | "blend-beside-a-self-touching-edge"
                ) =>
            {
                ("[Point contact in outline](pilot82/README.md)", 2)
            }
            (_, "0", "unsupported") => (reason, 0),
            (_, _, "unsupported") if !reason.is_empty() => (reason, 1),
            _ => panic!("{line}"),
        };
        let counts = gaps.entry(label).or_insert([0usize; 4]);
        for target in [counts, &mut total] {
            target[col] += 1;
            target[3] += usize::from(!probe.is_empty());
        }
    }
    let mut rows: Vec<_> = gaps.into_iter().collect();
    rows.sort_by_key(|(_, n)| std::cmp::Reverse(n[..3].iter().sum::<usize>()));
    println!("# Cases awaiting public language evidence\n");
    println!(
        "{} IDs across {} families remain in B. The public evidence leaves a faithful translation unresolved. This is an open question about each request. A missing mapping in the [inventory](../suite/inventory.csv) alone cannot establish a language restriction.\n",
        total[..3].iter().sum::<usize>(),
        families.len()
    );
    println!(
        "The first three counts partition the [case index](cases.csv) by source availability. Partial cases have some programs, such as stock before a requested edit. The two rows with full programs still have a review gap. The [Partdown 3 probes](../pilots/v3/README.md) overlap those primary IDs and add no passes. A case may need more operations after the first gap is resolved.\n"
    );
    println!(
        "| First inventory gap or review question | None | Partial | Full | Total | Also tried v3 |\n|---|---:|---:|---:|---:|---:|"
    );
    for (label, [a, b, c, d]) in std::iter::once(("**All B**", total)).chain(rows) {
        println!("| {label} | {a} | {b} | {c} | {} | {d} |", a + b + c);
    }
}
