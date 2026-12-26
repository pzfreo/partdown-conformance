#[path = "../worker/membership.rs"]
mod membership;
#[path = "../worker/torus_hits.rs"]
mod torus_hits;
use brep_conformance::{
    generate::{self, Step},
    oracle,
};
use quiddity::kernel::{
    classify::{Classifier, State},
    read_step,
};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::{env, fs};
fn main() {
    let cases = generate::cases(1);
    println!("id,call,sha256,points,misses,unknown,native_misses,wrong_on");
    for line in fs::read_to_string(env::args().nth(1).unwrap())
        .unwrap()
        .lines()
    {
        let f = line.split_whitespace().collect::<Vec<_>>();
        let [id, g, call, path] = f[..] else { panic!() };
        let bytes = fs::read(path).unwrap();
        let hash: String = Sha256::digest(&bytes)
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        if matches!(g, "native-rod" | "native-pin") {
            let dir = std::path::Path::new(path).parent().unwrap();
            assert!(id.starts_with(if g == "native-rod" {
                "ball-beside-rod-"
            } else {
                "clear-inside-the-box-"
            }));
            assert_eq!(call, "0004");
            assert_eq!(
                fs::read(dir.join("input.part")).unwrap(),
                if g == "native-rod" {
                    fs::read(format!("suite/cases/{id}/intersection.part")).unwrap()
                } else {
                    fs::read("pilots/cylinders/voids/ring.part").unwrap()
                }
            );
            let measurement: Value =
                serde_json::from_slice(&fs::read(dir.join("measurements.json")).unwrap()).unwrap();
            assert_eq!(measurement["sha256"], hash);
        } else {
            let report: Value =
                serde_json::from_slice(&fs::read(format!("results/{g}/comparison.json")).unwrap())
                    .unwrap();
            let original = report["cases"]
                .as_array()
                .unwrap()
                .iter()
                .find(|c| c["id"] == id)
                .unwrap();
            assert_eq!(original["exports"][call]["sha256"], hash);
        }
        let part = read_step(&bytes).unwrap();
        let c = Classifier::new(&part);
        let reader = membership::Reader::read(&part).unwrap();
        let case = cases.iter().find(|c| c.id == id).unwrap();
        let blend = id.starts_with("shell-round-an-inside-corner-")
            || id.starts_with("fillet-")
            || id.starts_with("chamfer-");
        let holds = |p| {
            if blend {
                if let Some(t) = &case.exact.truth {
                    t.contains(p)
                } else {
                    oracle::contains(&case.b, p)
                }
            } else {
                oracle::contains(&case.a, p) && oracle::contains(&case.b, p)
            }
        };
        let points = if blend {
            let bounds = match &case.exact.truth {
                Some(t) => t.bounds(),
                None => oracle::bounds(&case.b),
            }
            .unwrap();
            let size = case
                .exact
                .chain
                .as_ref()
                .unwrap()
                .iter()
                .map(|s| match s {
                    Step::Act(f) => f
                        .radii
                        .iter()
                        .copied()
                        .map(f64::abs)
                        .fold(f.size.abs(), f64::max),
                    _ => panic!(),
                })
                .fold(0., f64::max);
            assert!(case.exact.blend_samples.is_empty());
            let changed: Vec<_> = oracle::samples(bounds, 65536)
                .into_iter()
                .filter(|&p| oracle::contains(&case.a, p) != holds(p))
                .collect();
            let mut pts = oracle::samples(bounds, 4096);
            pts.extend(
                oracle::samples(([-size; 3], [size; 3]), 4096)
                    .into_iter()
                    .enumerate()
                    .map(|(i, d)| {
                        let q = changed[i * 7919 % changed.len()];
                        [0, 1, 2].map(|j| q[j] + d[j])
                    }),
            );
            pts
        } else {
            oracle::samples(
                oracle::overlap(
                    oracle::bounds(&case.a).unwrap(),
                    oracle::bounds(&case.b).unwrap(),
                )
                .unwrap(),
                4096,
            )
        };
        let (mut misses, mut unknown, mut native_misses, mut on) = (0, 0, 0, 0);
        for &p in &points {
            let native = c.classify(p);
            let expected = if holds(p) { State::In } else { State::Out };
            native_misses += usize::from(native != expected);
            on += usize::from(native == State::On);
            let side = reader.side(&c, p);
            unknown += usize::from(side.is_none());
            if side.unwrap_or(native) != expected {
                if misses == 0 {
                    eprintln!("{id} {p:?} {expected:?} {native:?} {side:?}");
                }
                misses += 1;
            }
        }
        println!(
            "{id},{call},{hash},{},{misses},{unknown},{native_misses},{on}",
            points.len()
        );
    }
}
