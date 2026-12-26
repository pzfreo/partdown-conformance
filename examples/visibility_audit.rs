//! Independent 2D checks on archived visibility transitions and final STEP identities.
use quiddity::kernel::{
    geom::{Curve, dot, scale},
    hlr::View,
    read_step,
};
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, env, fs, path::PathBuf};
fn hash(bytes: &[u8]) -> String {
    Sha256::digest(bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect()
}
fn main() {
    let mut rows = BTreeMap::new();
    for root in env::args_os().skip(1).map(PathBuf::from) {
        let ids = fs::read_to_string(root.join("order.ids")).unwrap();
        for (i, id) in ids.lines().enumerate() {
            let sessions: Vec<_> = fs::read_dir(root.join("session-1"))
                .unwrap()
                .map(|e| e.unwrap().path().join(format!("{i:05}")))
                .filter(|d| d.is_dir())
                .collect();
            assert_eq!(sessions.len(), 1);
            let dir = fs::read_dir(&sessions[0])
                .unwrap()
                .map(|e| e.unwrap().path())
                .max()
                .unwrap();
            let bytes = fs::read(dir.join("output.step")).unwrap();
            let step = hash(&bytes);
            let source = hash(&fs::read(dir.join("input.part")).unwrap());
            let key = format!("{id},a,{source},{step}");
            assert!(
                include_str!("../results/measurement-inputs.csv")
                    .lines()
                    .any(|l| l == key)
            );
            let mut row = serde_json::json!({"step_sha256":step});
            let path = dir.join("measurements.json");
            if path.exists() {
                let data: serde_json::Value =
                    serde_json::from_slice(&fs::read(path).unwrap()).unwrap();
                assert_eq!(data["sha256"], step);
                if let Some(r) = data.get("quiddity_rim_visibility") {
                    let p = read_step(&bytes).unwrap();
                    let toward: [f64; 3] = serde_json::from_value(r["toward"].clone()).unwrap();
                    let (_, up) = brep_protocol::view_axes(scale(toward, -1.));
                    let view = View::new(toward, up).unwrap();
                    let i = r["edge"].as_u64().unwrap() as usize;
                    let Curve::Circle { frame, radius } = &p.edges[i].curve else {
                        panic!()
                    };
                    let far = view.map(frame.origin);
                    let near = p
                        .edges
                        .iter()
                        .enumerate()
                        .find_map(|(j, e)| match &e.curve {
                            Curve::Circle { frame, .. } if j != i => Some(view.map(frame.origin)),
                            _ => None,
                        })
                        .unwrap();
                    let dx = near[0] - far[0];
                    let dy = near[1] - far[1];
                    let d = dx.hypot(dy);
                    let target = if r["bore"] == true { d / 2. } else { 0. };
                    let minor = radius * dot(toward, frame.z).abs();
                    let ends: [[f64; 2]; 2] =
                        serde_json::from_value(r["transitions"].clone()).unwrap();
                    let mut offsets = vec![];
                    for [x, y] in ends {
                        let (x, y) = (x - far[0], y - far[1]);
                        let along = (dx * x + dy * y) / d;
                        let across = (dy * x - dx * y) / d;
                        assert!((along - target).abs() < 1e-9);
                        assert!(
                            ((along / minor).powi(2) + (across / radius).powi(2) - 1.).abs() < 1e-9
                        );
                        offsets.push(across);
                    }
                    assert!(offsets[0] * offsets[1] < 0.);
                    row["visibility"] = r.clone();
                    row["near_center"] = serde_json::json!(near);
                    row["far_center"] = serde_json::json!(far);
                    row["semiaxes"] = serde_json::json!([radius, minor]);
                }
            }
            assert!(rows.insert(id.to_owned(), row).is_none());
        }
    }
    println!("{}", serde_json::to_string_pretty(&rows).unwrap());
}
