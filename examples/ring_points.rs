//! Diagnostic B15 replay on the saved ring finishes, independent of volume queries.
use brep_conformance::{
    generate::{self, Step},
    oracle,
};
use quiddity::kernel::{
    classify::{Classifier, State},
    read_step,
};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{env, fs};

fn main() {
    let args: Vec<_> = env::args().skip(1).collect();
    let [report, path] = args.as_slice() else {
        panic!("expected COMPARISON_JSON OUTPUT_STEP")
    };
    let record: Value = serde_json::from_slice(&fs::read(report).unwrap()).unwrap();
    let bytes = fs::read(path).unwrap();
    let hash: String = Sha256::digest(&bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect();
    // Earlier ring recordings end at 0004. The turned spline fixtures
    // also construct a plate and join it before the finishing operation.
    let mut rows = record["cases"].as_array().unwrap().iter().filter(|row| {
        let turned = row["id"]
            .as_str()
            .unwrap()
            .starts_with("fillet-turned-spline-rim-");
        row["exports"][if turned { "0006" } else { "0004" }]["sha256"] == hash
    });
    let row = rows.next().expect("unmatched STEP hash");
    assert!(rows.next().is_none(), "ambiguous STEP hash");
    let id = row["id"].as_str().unwrap();
    let case = generate::cases(1).into_iter().find(|c| c.id == id).unwrap();
    let truth = case.exact.truth.as_ref().unwrap();
    let bounds = truth.bounds().unwrap();
    let [Step::Act(feature)] = case.exact.chain.as_deref().unwrap() else {
        panic!()
    };
    let size = feature
        .radii
        .iter()
        .copied()
        .map(f64::abs)
        .fold(feature.size.abs(), f64::max);
    if id.starts_with("fillet-turned-spline-rim-") {
        assert_eq!(size, 0.5);
    } else {
        assert_eq!(size, 1.);
    }
    assert!(case.exact.blend_samples.is_empty());
    let part = read_step(&bytes).unwrap();
    let classifier = Classifier::new(&part);
    // suite/src/run.rs chain result B15 and blend_points, seed 1.
    let mut samples = vec![("global", oracle::samples(bounds, 4096))];
    let changed: Vec<_> = oracle::samples(bounds, 65536)
        .into_iter()
        .filter(|&p| oracle::contains(&case.a, p) != truth.contains(p))
        .collect();
    assert!(!changed.is_empty());
    let near = oracle::samples(([-size; 3], [size; 3]), 4096)
        .into_iter()
        .enumerate()
        .map(|(i, d)| {
            let p = changed[i * 7919 % changed.len()];
            [0, 1, 2].map(|j| p[j] + d[j])
        })
        .collect();
    samples.push(("near", near));
    let mut misses = vec![];
    for (group, points) in samples {
        eprintln!("{id} {group}");
        for (i, p) in points.into_iter().enumerate() {
            let inside = truth.contains(p);
            let expected = if inside { State::In } else { State::Out };
            let actual = classifier.classify(p);
            if actual != expected {
                misses.push(json!({"group":group,"index":i,"point":p,"expected":format!("{expected:?}"),"quiddity":format!("{actual:?}")}));
            }
        }
        eprintln!("{} cumulative discrepancies", misses.len());
    }
    println!(
        "{}",
        serde_json::to_string_pretty(
            &json!({"id":id,"sha256":hash,"changed":changed.len(),"per_group":4096,"misses":misses})
        )
        .unwrap()
    );
}
