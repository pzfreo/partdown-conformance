//! Audit every archived assembly operand and common-volume program. Supply
//! one or more recording roots. The worker never receives these audit rows.
use sha2::{Digest, Sha256};
use std::{
    collections::{BTreeMap, BTreeSet},
    env, fs,
    path::Path,
};
fn hash(path: &Path) -> String {
    Sha256::digest(fs::read(path).unwrap())
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect()
}
fn main() {
    let mut stock = BTreeMap::<&str, Vec<_>>::new();
    for row in include_str!("../results/measurement-inputs.csv")
        .lines()
        .skip(1)
    {
        let f: Vec<_> = row.split(',').collect();
        if f[0].starts_with("assemblies-") {
            let operands = stock.entry(f[0]).or_default();
            assert_eq!(f[1], format!("part-{:03}", operands.len()));
            operands.push((f[2], f[3]));
        }
    }
    println!("id,i,j,intersection_call,part_sha256,step_sha256,volume,projected_lower,ray_upper");
    let mut rows = BTreeSet::new();
    for arg in env::args().skip(1) {
        let d = Path::new(&arg);
        for (idx, id) in fs::read_to_string(d.join("order.ids"))
            .unwrap()
            .lines()
            .enumerate()
        {
            let inputs = stock.remove(id).unwrap();
            let sessions: Vec<_> = fs::read_dir(d.join("session-1"))
                .unwrap()
                .map(|s| s.unwrap().path().join(format!("{idx:05}")))
                .filter(|p| p.is_dir())
                .collect();
            assert_eq!(sessions.len(), 1);
            let mut calls = BTreeSet::new();
            let root = &sessions[0];
            for (i, (src, step)) in inputs.iter().enumerate() {
                let dir = root.join(format!("{:04}", i + 1));
                assert_eq!(hash(&dir.join("input.part")), *src, "{id} {i}");
                assert_eq!(hash(&dir.join("output.step")), *step, "{id} {i}");
                let file = dir.join("measurements.json");
                if !file.exists() {
                    continue;
                }
                let log: serde_json::Value =
                    serde_json::from_slice(&fs::read(file).unwrap()).unwrap();
                assert_eq!(log["sha256"], *step);
                for (key, pair) in log.as_object().unwrap() {
                    let Some(b) = key.strip_prefix("quiddity_pair_") else {
                        continue;
                    };
                    let j = b.parse::<usize>().unwrap() - 1;
                    assert!(i < j && j < inputs.len());
                    let data = if let Some(call) = pair["intersection"].as_u64() {
                        assert!(call > inputs.len() as u64 && calls.insert(call));
                        let common = root.join(format!("{call:04}"));
                        let volume = pair["volume"].as_f64().unwrap();
                        assert!(volume > 0.);
                        let src = hash(&common.join("input.part"));
                        let step = hash(&common.join("output.step"));
                        format!("{call},{src},{step},{volume},,")
                    } else {
                        let lo = pair["projected_lower"].as_f64().unwrap();
                        let hi = pair["ray_upper"].as_f64().unwrap();
                        assert!(
                            hi >= 0. && (hi - lo).abs() <= brep_conformance::run::TOLERANCE / 100.
                        );
                        format!(",,,0,{lo},{hi}")
                    };
                    assert!(rows.insert((id.to_owned(), i, j, data)));
                }
            }
            assert_eq!(
                fs::read_dir(root).unwrap().count(),
                inputs.len() + calls.len(),
                "{id}"
            );
        }
    }
    for (id, i, j, data) in rows {
        println!("{id},{i},{j},{data}");
    }
}
