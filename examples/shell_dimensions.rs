//! Check canonical closed-shell STEP exports. No model construction or judge marks.
use quiddity::kernel::{
    classify::{Classifier, State},
    read_step,
};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::{env, f64::consts::PI, fs, path::PathBuf};

fn frustum(a: f64, b: f64, h: f64) -> (f64, f64) {
    assert!(a > 0. && b >= 0. && h > 0.);
    (
        PI * h * (a * a + a * b + b * b) / 3.,
        PI * (a * a + b * b + (a + b) * h.hypot(a - b)),
    )
}

fn main() {
    let root = PathBuf::from(env::args().nth(1).expect("STEP directory"));
    let group = env::args().nth(2).unwrap_or_else(|| "pilot124".into());
    assert!(matches!(group.as_str(), "pilot124" | "round124"));
    let record: Value =
        serde_json::from_slice(&fs::read(format!("results/{group}/record.json")).unwrap()).unwrap();
    println!(
        "id,step_sha256,expected_volume,volume,expected_area,area,probe_count,max_boundary_error"
    );
    for case in record["cases"].as_array().unwrap() {
        let id = case["id"].as_str().unwrap();
        let stock = &case["a"];
        let edit = &case["feature"];
        assert_eq!(edit["act"], "shell");
        assert!(edit["points"].as_array().unwrap().is_empty());
        let t = edit["size"].as_f64().unwrap();
        let bytes = fs::read(root.join(format!("{id}.step"))).unwrap();
        let part = read_step(&bytes).unwrap();
        assert_eq!(part.solids.len(), 1);
        assert!(part.solid_is_valid(0) && part.solid_is_geometrically_valid(0));
        assert!(part.unresolved_faces().is_empty());
        let classifier = Classifier::new(&part);
        let mut count = 0;
        let mut max_error = 0f64;
        // Bracket each expected crossing on both sides, away from seams.
        let mut crossing = |r: f64, z: f64, dr: f64, dz: f64| {
            let expected = [0.6 * r, 0.8 * r, z];
            let distance = part
                .faces
                .iter()
                .enumerate()
                .filter_map(|(i, face)| {
                    let (u, v) = face.surface.parameters(expected, None)?;
                    if !part.domain(i)?.contains(u, v) {
                        return None;
                    }
                    Some(quiddity::kernel::geom::dist(
                        face.surface.value(u, v),
                        expected,
                    ))
                })
                .fold(f64::INFINITY, f64::min);
            assert!(distance < 1e-10, "{id} at {expected:?}: {distance}");
            max_error = max_error.max(distance);
            // The classifier has a 1e-6 On band. Test material and void well
            // within their interiors, independently of the distance test.
            for (delta, state) in [
                (-0.1 * t, State::In),
                (0., State::On),
                (0.1 * t, State::Out),
            ] {
                let radius = r + delta * dr;
                let point = [0.6 * radius, 0.8 * radius, z + delta * dz];
                assert_eq!(classifier.classify(point), state, "{id} at {point:?}");
                count += 1;
            }
        };
        let ((vo, ao), (vi, ai)) = match stock["kind"].as_str().unwrap() {
            "sphere" => {
                let a = stock["radius"].as_f64().unwrap();
                assert!(a > t && t > 0.);
                let ball = |r: f64| (4. * PI * r.powi(3) / 3., 4. * PI * r * r);
                for (r, sign) in [(a, 1.), (a - t, -1.)] {
                    for s in [-0.6, 0., 0.6] {
                        let c = (1f64 - s * s).sqrt();
                        crossing(r * c, r * s, c * sign, s * sign);
                    }
                }
                (ball(a), ball(a - t))
            }
            "cone" => {
                let a = stock["bottom"].as_f64().unwrap();
                let b = stock["top"].as_f64().unwrap();
                let h = stock["height"].as_f64().unwrap();
                let slope = (a - b) / h;
                let shift = t * slope.hypot(1.);
                let wall = |z: f64| a - slope * z;
                let top = if b == 0. { (a - shift) / slope } else { h - t };
                let u = wall(t) - shift;
                let v = if b == 0. { 0. } else { wall(top) - shift };
                assert!(t > 0. && top > t && u > 0.);
                for frac in [0.25, 0.5, 0.75] {
                    let z = t + frac * (top - t);
                    crossing(wall(z), z, 1., 0.);
                    crossing(wall(z) - shift, z, -1., 0.);
                }
                crossing(a / 2., 0., 0., -1.);
                crossing(u / 2., t, 0., 1.);
                if b > 0. {
                    crossing(b / 2., h, 0., 1.);
                    crossing(v / 2., top, 0., -1.);
                }
                (frustum(a, b, h), frustum(u, v, top - t))
            }
            _ => panic!("{id}"),
        };
        let (vol, area) = part.solid_mass(0).unwrap();
        let expected = vo - vi;
        assert!(
            (vol - expected).abs() < 1e-7 && (area - ao - ai).abs() < 1e-7,
            "{id}"
        );
        println!(
            "{id},{},{expected},{vol},{},{area},{count},{max_error:e}",
            Sha256::digest(bytes)
                .iter()
                .map(|v| format!("{v:02x}"))
                .collect::<String>(),
            ao + ai
        );
    }
}
