//! Check interpolated knot vertices on two archived 128-turn STEP exports.
//! No surface evaluation, model changes, or replacement mass measurement.
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{env, fs};

fn main() {
    let files: Vec<_> = env::args().skip(1).collect();
    assert_eq!(files.len(), 2);
    let record: Value =
        serde_json::from_slice(&fs::read("results/round85/record.json").unwrap()).unwrap();
    let pairs: Value =
        serde_json::from_slice(&fs::read("results/round85/comparison.json").unwrap()).unwrap();
    let mut report = vec![];
    for (file, pair) in files.iter().zip(pairs["cases"].as_array().unwrap()) {
        let case = record["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|c| c["id"] == pair["id"])
            .unwrap();
        let a = &case["a"];
        let frame =
            |key: &str| serde_json::from_value::<[f64; 3]>(a["frame"][key].clone()).unwrap();
        let origin = frame("origin");
        let axes = ["x", "y", "z"].map(frame);
        let twist = a["twist"].as_f64().unwrap();
        let rise = a["path"]["ctrl"][3][2].as_f64().unwrap();
        let circle = &a["profile"][0][0]["arc"];
        let offset = circle["center"][0].as_f64().unwrap();
        let radius = circle["radius"].as_f64().unwrap();
        let text = fs::read_to_string(file).unwrap();
        let hash: String = Sha256::digest(text.as_bytes())
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        assert_eq!(pair["exports"]["0001"]["sha256"], hash);
        let mut surfaces = text.lines().filter(|s| s.contains(" B_SPLINE_SURFACE("));
        let face = surfaces.next().unwrap();
        assert!(surfaces.next().is_none());
        let tag = face.split_once('=').unwrap().0;
        let side = format!("),{tag},");
        assert!(
            text.lines()
                .any(|l| l.contains("=ADVANCED_FACE(") && l.contains(&side))
        );
        let (refs, rest) = face
            .split_once(" B_SPLINE_SURFACE(7,2,((")
            .unwrap()
            .1
            .split_once(")),.UNSPECIFIED.")
            .unwrap();
        let groups: Vec<_> = rest
            .split_once("B_SPLINE_SURFACE_WITH_KNOTS((")
            .unwrap()
            .1
            .split_once("),.UNSPECIFIED.")
            .unwrap()
            .0
            .split("),(")
            .collect();
        assert_eq!(groups.len(), 4);
        let mult: Vec<_> = groups[0]
            .split(',')
            .map(|s| s.parse::<usize>().unwrap())
            .collect();
        let knots: Vec<_> = groups[2]
            .split(',')
            .map(|s| s.parse::<f64>().unwrap())
            .collect();
        assert_eq!(mult.len(), knots.len());
        assert_eq!((mult[0], mult[mult.len() - 1]), (8, 8));
        assert!(mult[1..mult.len() - 1].iter().all(|&m| m == 7));
        assert_eq!(groups[1], "3,2,2,2,3");
        assert_eq!(groups[3], "0.0,0.25,0.5,0.75,1.0");
        assert_eq!(knots[0], 0.);
        assert_eq!(knots.last(), Some(&twist));
        assert!(knots.windows(2).all(|w| w[0] < w[1]));
        let mut points = std::collections::HashMap::new();
        for line in text.lines() {
            if let Some((n, s)) = line.split_once("=CARTESIAN_POINT('',(") {
                points.insert(n, s.trim_end_matches("));"));
            }
        }
        let rows: Vec<_> = refs.split("),(").collect();
        assert_eq!(rows.len(), 7 * (knots.len() - 1) + 1);
        let weights = rest
            .split_once("RATIONAL_B_SPLINE_SURFACE(((")
            .unwrap()
            .1
            .split_once(")))")
            .unwrap()
            .0;
        assert_eq!(weights.split("),(").count(), rows.len());
        for group in weights.split("),(") {
            let values: Vec<_> = group
                .split(',')
                .map(|w| w.parse::<f64>().unwrap())
                .collect();
            assert_eq!(values.len(), 9);
            assert!(values.iter().all(|w| w.is_finite() && *w > 0.));
        }
        let (mut planar, mut axial) = (0f64, 0f64);
        for (row, &theta) in rows.iter().step_by(7).zip(&knots) {
            let ids: Vec<_> = row.split(',').collect();
            assert_eq!(ids.len(), 9);
            for id in ids.iter().step_by(2) {
                let p: [f64; 3] = points[id]
                    .split(',')
                    .map(|s| s.parse().unwrap())
                    .collect::<Vec<_>>()
                    .try_into()
                    .unwrap();
                let [x, y, z] =
                    axes.map(|axis| (0..3).map(|i| (p[i] - origin[i]) * axis[i]).sum::<f64>());
                let (sin, cos) = theta.sin_cos();
                planar = planar.max(((x - offset * cos).hypot(y - offset * sin) - radius).abs());
                axial = axial.max((z - rise * theta / twist).abs());
            }
        }
        report.push(json!({"id":pair["id"],"sha256":hash,"angular_knots":knots.len(),
            "section_knots":5,"control_references":9*rows.len(),"max_radius_error":planar,"max_axial_error":axial}));
    }
    println!("{}", serde_json::to_string_pretty(&report).unwrap());
}
