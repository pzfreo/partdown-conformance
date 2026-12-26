//! Replay the B9 and B15 witnesses independently audited by apple_points
//! and fillet_points. Only the STEP and query point enter the reader.
#[path = "../worker/spindle.rs"]
mod spindle;
use brep_conformance::{generate, oracle};
use quiddity::kernel::{
    classify::{Classifier, State},
    read_step,
};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::{env, fs, path::Path};
fn main() {
    let cases = generate::cases(1);
    let roots = env::args().skip(1).collect::<Vec<_>>();
    assert_eq!(roots.len(), 3);
    println!("id,call,sha256,points,misses");
    for (batch, root) in ["pilot37", "round37", "round66"].into_iter().zip(roots) {
        let apple = batch == "round66";
        let file = if apple {
            "results/round66/apple-points.json"
        } else {
            "results/pilot37/fillet-points.json"
        };
        let rows: Vec<Value> = serde_json::from_slice(&fs::read(file).unwrap()).unwrap();
        let record: Value =
            serde_json::from_slice(&fs::read(format!("results/{batch}/record.json")).unwrap())
                .unwrap();
        for row in rows {
            let id = row["id"].as_str().unwrap();
            let Some((i, input)) = record["cases"]
                .as_array()
                .unwrap()
                .iter()
                .enumerate()
                .find(|(_, c)| c["id"] == id)
            else {
                continue;
            };
            let call = if apple { "0004" } else { "0002" };
            let bytes =
                fs::read(Path::new(&root).join(format!("{i:05}/{call}/output.step"))).unwrap();
            let hash: String = Sha256::digest(&bytes)
                .iter()
                .map(|b| format!("{b:02x}"))
                .collect();
            assert_eq!(hash, row["sha256"]);
            let part = read_step(&bytes).unwrap();
            let classifier = Classifier::new(&part);
            let shell = spindle::Shell::read(&part).expect(id);
            let case = cases.iter().find(|c| c.id == id).unwrap();
            let holds = |p| {
                if apple {
                    oracle::contains(&case.a, p) && oracle::contains(&case.b, p)
                } else if let Some(t) = &case.exact.truth {
                    t.contains(p)
                } else {
                    oracle::contains(&case.b, p)
                }
            };
            let a = oracle::bounds(&case.a).unwrap();
            let points = if apple {
                oracle::samples(
                    oracle::overlap(a, oracle::bounds(&case.b).unwrap()).unwrap(),
                    4096,
                )
            } else {
                let b = match &case.exact.truth {
                    Some(t) => t.bounds(),
                    None => oracle::bounds(&case.b),
                }
                .unwrap();
                let bounds = (
                    [0, 1, 2].map(|j| a.0[j].min(b.0[j])),
                    [0, 1, 2].map(|j| a.1[j].max(b.1[j])),
                );
                let f = input["feature"]["size"].as_f64().unwrap();
                let changed: Vec<_> = oracle::samples(bounds, 65536)
                    .into_iter()
                    .filter(|&p| oracle::contains(&case.a, p) != holds(p))
                    .collect();
                let mut pts = oracle::samples(bounds, 4096);
                pts.extend(
                    oracle::samples(([-f; 3], [f; 3]), 4096)
                        .into_iter()
                        .enumerate()
                        .map(|(j, d)| {
                            let q = changed[j * 7919 % changed.len()];
                            [0, 1, 2].map(|k| q[k] + d[k])
                        }),
                );
                pts
            };
            let misses = points
                .iter()
                .filter(|&&p| {
                    let native = classifier.classify(p);
                    let got = if native == State::On {
                        native
                    } else {
                        shell.classify(p).unwrap_or(native)
                    };
                    got != if holds(p) { State::In } else { State::Out }
                })
                .count();
            println!("{id},{call},{hash},{},{misses}", points.len());
        }
    }
}
