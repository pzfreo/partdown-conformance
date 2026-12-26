//! Replay the as-sent B15 samples on the untransformed edit exports of round 37.
#[path = "support/occt.rs"]
mod occt;
use brep_conformance::{generate, oracle};
use quiddity::kernel::{
    classify::{Classifier, State},
    read_step,
};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, env, fs, path::Path};

#[path = "support/fillet.rs"]
mod fillet;
use fillet::{distance, section};
fn main() {
    let args: Vec<_> = env::args().skip(1).collect();
    assert_eq!(args.len(), 2, "expected pilot37 and round37 session paths");
    let cases = generate::cases(1);
    let mut rows = vec![];
    for (batch, session) in ["pilot37", "round37"].into_iter().zip(args) {
        let read = |file: &str| -> Value {
            serde_json::from_slice(&fs::read(format!("results/{batch}/{file}.json")).unwrap())
                .unwrap()
        };
        let record = read("record");
        for pair in read("comparison")["cases"].as_array().unwrap() {
            let id = pair["id"].as_str().unwrap();
            let (i, input) = record["cases"]
                .as_array()
                .unwrap()
                .iter()
                .enumerate()
                .find(|(_, v)| v["id"] == id)
                .unwrap();
            let dir = Path::new(&session).join(format!("{i:05}"));
            let path = dir.join("0002/output.step");
            let bytes = fs::read(&path).unwrap();
            let hash: String = Sha256::digest(&bytes)
                .iter()
                .map(|b| format!("{b:02x}"))
                .collect();
            let source = fs::read(format!("suite/cases/{id}/edit.part")).unwrap();
            let mut calls = vec![];
            for (call, export) in pair["exports"].as_object().unwrap() {
                if export["sha256"] == hash {
                    assert_eq!(fs::read(dir.join(call).join("input.part")).unwrap(), source);
                    assert_eq!(fs::read(dir.join(call).join("output.step")).unwrap(), bytes);
                    calls.push(call);
                }
            }
            assert!(calls.len() >= 3 && calls[0] == "0002");
            let case = cases.iter().find(|c| c.id == id).unwrap();
            let ((lo, hi), (l, h)) = (
                oracle::bounds(&case.a).unwrap(),
                match &case.exact.truth {
                    Some(t) => t.bounds(),
                    None => oracle::bounds(&case.b),
                }
                .unwrap(),
            );
            let bounds = (
                [0, 1, 2].map(|i| lo[i].min(l[i])),
                [0, 1, 2].map(|i| hi[i].max(h[i])),
            );
            let holds = |p| match &case.exact.truth {
                Some(t) => t.contains(p),
                None => oracle::contains(&case.b, p),
            };
            let f = input["feature"]["size"].as_f64().unwrap();
            let height = input["a"]["height"].as_f64().unwrap();
            let (r, poly) = section(&input["a"]);
            assert!(f < r && f < height);
            let tori: Vec<_> = std::str::from_utf8(&bytes)
                .unwrap()
                .lines()
                .filter(|s| s.contains("=DEGENERATE_TOROIDAL_SURFACE("))
                .collect();
            assert_eq!(tori.len(), poly.len());
            for line in tori {
                let fields: Vec<_> = line.split(",").collect();
                assert!((fields[2].parse::<f64>().unwrap() - (r - f)).abs() < 1e-10);
                assert!((fields[3].parse::<f64>().unwrap() - f).abs() < 1e-10);
                assert_eq!(fields[4], ".T.);");
            }
            let changed: Vec<_> = oracle::samples(bounds, 65536)
                .into_iter()
                .filter(|&p| oracle::contains(&case.a, p) != holds(p))
                .collect();
            let mut points = oracle::samples(bounds, 4096);
            points.extend(
                oracle::samples(([-f; 3], [f; 3]), 4096)
                    .into_iter()
                    .enumerate()
                    .map(|(i, d)| {
                        let p = changed[i * 7919 % changed.len()];
                        [0, 1, 2].map(|j| p[j] + d[j])
                    }),
            );
            let part = read_step(&bytes).unwrap();
            let classifier = Classifier::new(&part);
            let (version, states) = occt::classify(&path, &points);
            let mut groups = BTreeMap::new();
            let mut margin = f64::INFINITY;
            for (index, (&p, o)) in points.iter().zip(states).enumerate() {
                let [x, y, z] = p;
                let d = distance(&poly, x, y);
                let gap = f - (d - (r - f)).max(0.).hypot((z - (height - f)).max(0.));
                let inside = z > 0. && gap > 0.;
                assert_eq!(inside, holds(p), "{id} {index} {p:?} gap={gap}");
                margin = margin.min(z.abs()).min(gap.abs());
                let q = classifier.classify(p);
                if q == State::Unknown || (q != State::Out) != inside || (o >= 0) != inside {
                    let group = if index < 4096 { "global" } else { "near" };
                    let expected = if inside { "In" } else { "Out" };
                    let occt = match o {
                        1 => "In",
                        0 => "On",
                        -1 => "Out",
                        _ => panic!(),
                    };
                    let key = (group, expected, format!("{q:?}"), occt);
                    let entry = groups.entry(key).or_insert((0, index % 4096, p));
                    entry.0 += 1;
                }
            }
            let disputes: Vec<_> = groups
                .into_iter()
                .map(|((group, expected, q, o), (count, index, p))| {
                    json!({"group":group, "expected":expected, "quiddity":q, "occt":o,
                    "count":count, "first_index":index,"point":p})
                })
                .collect();
            eprintln!("{id} {} groups, margin {margin}", disputes.len());
            rows.push(json!({
                "id":id,"sha256":hash,"calls":calls,"occt_version":version,
                "per_group":4096,"min_margin":margin,"disputes":disputes
            }));
        }
    }
    println!("{}", serde_json::to_string_pretty(&rows).unwrap());
}
