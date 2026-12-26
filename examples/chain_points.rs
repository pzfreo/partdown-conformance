//! Direct B9 and B15 queries on archived STEP exports. No geometry construction.
#[path = "support/occt.rs"]
mod occt;
#[path = "support/chain_sections.rs"]
mod sections;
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
use std::{env, fs, path::Path};
fn main() {
    let args: Vec<_> = env::args().skip(1).collect();
    assert_eq!(
        args.len(),
        4,
        "expected case directories from round8, round34, pilot40 and round40"
    );
    let cases = generate::cases(1);
    let mut output = vec![];
    for ((batch, id, call, file), dir) in [
        (
            "round8",
            "random-chains-0e59080274b93a96",
            "0008",
            "intersection.part",
        ),
        (
            "round34",
            "fillet-onto-an-earlier-round-turned-321cdf91dcaa3d74",
            "0003",
            "step-02.part",
        ),
        (
            "pilot40",
            "clear-inside-the-box-eadc16d7a17acb02",
            "0004",
            "intersection.part",
        ),
        (
            "round40",
            "clear-inside-the-box-d3971312fb012d5d",
            "0004",
            "intersection.part",
        ),
    ]
    .into_iter()
    .zip(args)
    {
        let read = |name: &str| -> Value {
            let report: Value =
                serde_json::from_slice(&fs::read(format!("results/{batch}/{name}.json")).unwrap())
                    .unwrap();
            report["cases"]
                .as_array()
                .unwrap()
                .iter()
                .find(|r| r["id"] == id)
                .unwrap()
                .clone()
        };
        let input = read("record");
        let comparison = read("comparison");
        let case = cases.iter().find(|c| c.id == id).unwrap();
        let path = Path::new(&dir).join(call).join("output.step");
        let bytes = fs::read(&path).unwrap();
        let hash: String = Sha256::digest(&bytes)
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        assert_eq!(comparison["exports"][call]["sha256"], hash);
        let mut calls = vec![];
        let source = fs::read(format!("suite/cases/{id}/{file}")).unwrap();
        for (name, row) in comparison["exports"].as_object().unwrap() {
            if row["sha256"] == hash {
                let call_dir = Path::new(&dir).join(name);
                assert_eq!(fs::read(call_dir.join("input.part")).unwrap(), source);
                assert_eq!(fs::read(call_dir.join("output.step")).unwrap(), bytes);
                calls.push(name);
            }
        }
        let boolean = batch != "round34";
        let mut groups = vec![];
        if boolean {
            let bounds = oracle::overlap(
                oracle::bounds(&case.a).unwrap(),
                oracle::bounds(&case.b).unwrap(),
            )
            .unwrap();
            groups.push(("B9", oracle::samples(bounds, 4096)));
        } else {
            assert!(case.exact.truth.is_none() && case.exact.blend_samples.is_empty());
            let bounds = oracle::bounds(&case.b).unwrap();
            let steps = case.exact.chain.as_ref().unwrap();
            assert_eq!(steps.len(), 2);
            let size = steps
                .iter()
                .map(|s| match s {
                    Step::Act(f) => {
                        assert!(f.radii.is_empty());
                        f.size.abs()
                    }
                    _ => panic!(),
                })
                .fold(0., f64::max);
            groups.push(("B15 global", oracle::samples(bounds, 4096)));
            let changed: Vec<_> = oracle::samples(bounds, 65536)
                .into_iter()
                .filter(|&p| oracle::contains(&case.a, p) != oracle::contains(&case.b, p))
                .collect();
            let near = oracle::samples(([-size; 3], [size; 3]), 4096)
                .into_iter()
                .enumerate()
                .map(|(i, d)| {
                    let p = changed[i * 7919 % changed.len()];
                    [0, 1, 2].map(|j| p[j] + d[j])
                })
                .collect();
            groups.push(("B15 near", near));
        }
        let part = read_step(&bytes).unwrap();
        let classifier = Classifier::new(&part);
        let mut results = vec![];
        for (group, points) in groups {
            let (version, states) = occt::classify(&path, &points);
            let mut counts = std::collections::BTreeMap::new();
            let mut margin = f64::INFINITY;
            for (index, (&p, o)) in points.iter().zip(states).enumerate() {
                let gap = match batch {
                    "round8" => sections::chain(&input, p),
                    "round34" => sections::turned(&input, p),
                    _ => sections::clearance(&input, p),
                };
                let inside = gap > 0.;
                assert_eq!(
                    inside,
                    oracle::contains(&case.b, p) && (!boolean || oracle::contains(&case.a, p)),
                    "{id} {group} {index} {p:?}"
                );
                margin = margin.min(gap.abs());
                let q = classifier.classify(p);
                if q == State::Unknown || (q != State::Out) != inside || (o >= 0) != inside {
                    let expected = if inside { "In" } else { "Out" };
                    let occt = match o {
                        1 => "In",
                        0 => "On",
                        -1 => "Out",
                        _ => panic!(),
                    };
                    let entry = counts
                        .entry((expected, format!("{q:?}"), occt))
                        .or_insert((0, index, p, gap));
                    entry.0 += 1;
                }
            }
            let disputed: Vec<_> = counts
                .into_iter()
                .map(|((expected, q, o), (count, index, p, gap))| {
                    json!({"count":count,"first_index":index,"point":p,"signed_margin":gap,
                      "expected":expected,"quiddity":q,"occt":o})
                })
                .collect();
            eprintln!("{id} {group} {} groups margin {margin}", disputed.len());
            results.push(
                json!({"group":group,"occt_version":version,"points":points.len(),
                       "min_margin":margin,"disputed":disputed}),
            );
        }
        output.push(json!({"id":id,"sha256":hash,"calls":calls,"samples":results}));
    }
    println!("{}", serde_json::to_string_pretty(&output).unwrap());
}
