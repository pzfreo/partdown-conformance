//! Audit archived section measurements and source and export identities without invoking a compiler.
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, env, fs, path::PathBuf};
fn digest(path: PathBuf) -> String {
    Sha256::digest(fs::read(path).unwrap())
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect()
}
fn main() {
    let mut rows = BTreeMap::new();
    let mut args = env::args_os().skip(1).peekable();
    let straight = args.next_if(|arg| arg == "--straight").is_some();
    for root in args.map(PathBuf::from) {
        let ids = fs::read_to_string(root.join("order.ids")).unwrap();
        for (i, id) in ids.lines().enumerate() {
            let sessions: Vec<_> = fs::read_dir(root.join("session-1"))
                .unwrap()
                .map(|s| s.unwrap().path().join(format!("{i:05}/0001")))
                .filter(|d| d.is_dir())
                .collect();
            assert_eq!(sessions.len(), 1);
            let d = &sessions[0];
            let step = digest(d.join("output.step"));
            let source = digest(d.join("input.part"));
            let key = format!("{id},a,{source},{step}");
            assert!(
                include_str!("../results/measurement-inputs.csv")
                    .lines()
                    .any(|l| l == key),
                "{id}"
            );
            let data: serde_json::Value =
                serde_json::from_slice(&fs::read(d.join("measurements.json")).unwrap()).unwrap();
            assert_eq!(data["sha256"], step);
            if straight {
                let r = &data["quiddity_straight_section"];
                assert!(r["pieces"].is_array(), "{id}");
                let row = serde_json::json!({"step_sha256":step,"section":r});
                assert!(rows.insert(id.to_owned(), row).is_none());
                continue;
            }
            let r = &data["quiddity_radial_section"];
            let angle = std::f64::consts::TAU / r["rays"].as_f64().unwrap();
            let limit = r["radius"].as_f64().unwrap() * angle.powi(2)
                / (8. * r["cosine"].as_f64().unwrap().powi(3));
            assert!(limit <= 0.001 && (limit - r["bound"].as_f64().unwrap()).abs() < 1e-15);
            let row = serde_json::json!({"step_sha256":step,"sampling":r});
            assert!(rows.insert(id.to_owned(), row).is_none());
        }
    }
    println!("{}", serde_json::to_string_pretty(&rows).unwrap());
}
