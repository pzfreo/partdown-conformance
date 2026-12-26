#[path = "../worker/pole_mass.rs"]
mod pole_mass;
#[path = "../worker/pole_points.rs"]
#[allow(dead_code)]
mod pole_points;
use quiddity::kernel::read_step;
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, env, fs, path::PathBuf};
fn main() {
    let mut files = BTreeMap::new();
    let mut args = env::args_os().skip(1).peekable();
    let retest = args.next_if(|a| a == "--retest").is_some();
    for root in args.map(PathBuf::from) {
        let dir = fs::read_dir(root.join("session-1"))
            .unwrap()
            .next()
            .unwrap()
            .unwrap()
            .path();
        for (i, id) in fs::read_to_string(root.join("order.ids"))
            .unwrap()
            .lines()
            .enumerate()
        {
            assert!(
                files
                    .insert(id.to_string(), dir.join(format!("{i:05}")))
                    .is_none()
            );
        }
    }
    if retest {
        for batch in ["pilot90", "round90"] {
            let paired: serde_json::Value = serde_json::from_slice(
                &fs::read(format!("results/{batch}/comparison.json")).unwrap(),
            )
            .unwrap();
            for c in paired["cases"].as_array().unwrap() {
                let Some(dir) = files.get(c["id"].as_str().unwrap()) else {
                    continue;
                };
                for (call, entry) in c["exports"].as_object().unwrap() {
                    let bytes = fs::read(dir.join(call).join("output.step")).unwrap();
                    let hash: String = Sha256::digest(&bytes)
                        .iter()
                        .map(|b| format!("{b:02x}"))
                        .collect();
                    assert_eq!(hash, entry["sha256"]);
                }
            }
        }
    }
    let mut moments = Vec::new();
    for batch in ["pilot90", "round90"] {
        let data: serde_json::Value =
            serde_json::from_slice(&fs::read(format!("results/{batch}/record.json")).unwrap())
                .unwrap();
        for c in data["cases"].as_array().unwrap() {
            moments.push(c.clone());
        }
    }
    println!("id,call,sha256,volume,area,volume_error,area_error,center_error,tensor_error");
    for line in include_str!("../results/pilot90/mass.csv").lines().skip(1) {
        let f: Vec<_> = line.split(',').collect();
        if retest && !files.contains_key(f[0]) {
            continue;
        }
        let bytes = fs::read(files[f[0]].join(f[2]).join("output.step")).unwrap();
        let hash: String = Sha256::digest(&bytes)
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        assert_eq!(hash, f[3]);
        let p = read_step(&bytes).unwrap();
        let mut total = Some((0., 0.));
        for i in 0..p.solids.len() {
            let m = p.solid_mass(i).or_else(|| pole_mass::fallback(&p, i));
            total = total.zip(m).map(|((v, a), (w, b))| (v + w, a + b));
        }
        if retest && f[9] == "point failure" {
            for i in 0..p.solids.len() {
                if p.solid_mass(i).is_none() {
                    assert!(pole_mass::moments(&p, i).is_some(), "{} {}", f[0], f[2]);
                }
            }
        }
        let mut errors = ",".to_owned();
        if matches!(f[1], "a" | "b") && f[0].starts_with("spheroids-") {
            let c = moments.iter().find(|c| c["id"] == f[0]).unwrap();
            let shape = &c[f[1]];
            let a = shape["profile"][0][0]["conic"]["b"][0].as_f64().unwrap();
            let b = shape["profile"][0][0]["conic"]["a"][1]
                .as_f64()
                .unwrap()
                .abs();
            let origin: [f64; 3] =
                serde_json::from_value(shape["frame"]["origin"].clone()).unwrap();
            let z: [f64; 3] = serde_json::from_value(shape["frame"]["z"].clone()).unwrap();
            let volume = 4. * std::f64::consts::PI * a * a * b / 3.;
            let (_, center, tensor) = pole_mass::moments(&p, 0).unwrap();
            let mut delta = 0f64;
            for i in 0..3 {
                for j in 0..3 {
                    let expected = volume / 5.
                        * ((if i == j { a * a + b * b } else { 0. })
                            + (a * a - b * b) * z[i] * z[j]);
                    delta = delta.max((tensor[i][j] - expected).abs());
                }
            }
            errors = format!("{},{}", quiddity::kernel::geom::dist(center, origin), delta);
        }
        print!("{},{},{hash},", f[0], f[2]);
        if let Some((v, a)) = total {
            if retest {
                let log: serde_json::Value = serde_json::from_slice(
                    &fs::read(files[f[0]].join(f[2]).join("measurements.json")).unwrap(),
                )
                .unwrap();
                assert_eq!(log["sha256"], hash);
                assert_eq!(log["quiddity"], serde_json::json!([v, a]));
            }
            println!(
                "{v},{a},{},{},{errors}",
                v - f[5].parse::<f64>().unwrap(),
                a - f[7].parse::<f64>().unwrap()
            );
        } else {
            println!(",,,,,");
        }
    }
}
