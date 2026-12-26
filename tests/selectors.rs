//! Compare the actual arguments in the published files with Springcraft's
//! requests. This test does not compile parts or infer topology.
use brep_conformance::generate::{self, Act, Feature, Step};
use std::{collections::BTreeSet, fs};

fn check(id: &str, name: &str, f: &Feature) -> usize {
    let op = match f.act {
        Act::Fillet => "fillet(",
        Act::Chamfer => "chamfer(",
        _ => return 0,
    };
    let file = format!("suite/cases/{id}/{name}.part");
    let source = fs::read_to_string(&file).unwrap();
    let args = source
        .lines()
        .rev()
        .find_map(|line| line.split_once(" = ").map(|(_, rhs)| rhs))
        .and_then(|s| s.strip_prefix(op))
        .and_then(|s| s.strip_suffix(')'))
        .unwrap_or_else(|| panic!("{file}"));
    let (selectors, size) = args.rsplit_once(", ").unwrap();
    assert_eq!(size.parse::<f64>().unwrap(), f.size, "{file}");
    let points = selectors
        .split(" + ")
        .map(|s| {
            let point = s
                .strip_prefix("edges(near: ")
                .and_then(|s| s.strip_suffix(')'))
                .unwrap_or_else(|| panic!("{file}"));
            serde_json::from_str::<[f64; 3]>(point).unwrap()
        })
        .collect::<Vec<_>>();
    assert_eq!(points, f.points, "{file}");
    points.len()
}

#[test]
fn historical_edge_requests_preserve_every_point_and_size() {
    let csv = include_str!("../evidence/discovery/syntax-audit/translations.csv");
    let mut ids: BTreeSet<_> = csv
        .lines()
        .filter_map(|s| {
            let mut fields = s.split(',');
            let id = fields.next()?;
            (fields.nth(1)? == "edges(near:").then_some(id)
        })
        .collect();
    assert_eq!(ids.len(), 453);
    let mut edits = 0;
    let mut points = 0;
    let mut multiple = 0;
    for c in generate::cases(1) {
        let id = c.id.as_str();
        if !ids.remove(id) {
            continue;
        }
        let before = edits;
        let mut verify = |name: &str, f: &Feature| {
            let n = check(id, name, f);
            if n > 0 {
                edits += 1;
                points += n;
                multiple += usize::from(n > 1);
            }
        };
        if let Some(f) = &c.feature {
            verify("edit", f);
        }
        if let Some(chain) = &c.exact.chain {
            for (i, step) in chain.iter().enumerate() {
                if let Step::Act(f) = step {
                    verify(&format!("step-{:02}", i + 1), f);
                }
            }
        }
        assert!(edits > before, "{id}");
    }
    assert!(ids.is_empty());
    println!("{edits} edits, {points} selectors, {multiple} multi-edge edits");
}
