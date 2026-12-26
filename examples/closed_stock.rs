//! Original-stock STEP diagnostics only. No moved-stock substitution or judge marks.
use quiddity::kernel::{
    classify::{Classifier, State},
    read_step,
};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::{env, f64::consts::PI, fs, path::PathBuf};

fn block([x, y, z]: [f64; 3]) -> (f64, f64) {
    assert!(x.min(y).min(z) > 0.);
    (x * y * z, 2. * (x * y + y * z + z * x))
}
// Straight cylinder between two ends with meridian a + sqrt(r²-z²).
fn puck(radius: f64, height: f64, r: f64) -> (f64, f64) {
    let a = radius - r;
    let h = height - 2. * r;
    assert!(r >= 0. && a > 0. && h > 0.);
    let v =
        PI * (radius * radius * h + 2. * (a * a * r + a * PI * r * r / 2. + 2. * r.powi(3) / 3.));
    let area = 2. * PI * (a * a + radius * h + 2. * r * (a * PI / 2. + r));
    (v, area)
}
fn main() {
    let input = PathBuf::from(env::args_os().nth(1).unwrap());
    let cases: Vec<Value> = serde_json::from_slice(&fs::read(&input).unwrap()).unwrap();
    println!("id,step_sha256,expected_volume,volume,expected_area,area,probes");
    for c in cases {
        let id = c["id"].as_str().unwrap();
        let t = c["t"].as_f64().unwrap();
        let s = &c["a"];
        let data = fs::read(input.with_file_name(format!("{id}.step"))).unwrap();
        let part = read_step(&data).unwrap();
        assert_eq!(part.solids.len(), 1);
        assert!(
            part.solid_is_valid(0)
                && part.solid_is_geometrically_valid(0)
                && part.unresolved_faces().is_empty(),
            "{id}"
        );
        let classifier = Classifier::new(&part);
        let mut probes = 0;
        let mut check = |p: [f64; 3], normal: [f64; 3]| {
            for (delta, side) in [(-0.01, State::In), (0., State::On), (0.01, State::Out)] {
                let q = std::array::from_fn(|i| p[i] + delta * t * normal[i]);
                assert_eq!(classifier.classify(q), side, "{id} {q:?}");
                probes += 1;
            }
        };
        let ((vo, ao), (vi, ai)) = match s["kind"].as_str().unwrap() {
            "box" => {
                let d: [f64; 3] = serde_json::from_value(s["size"].clone()).unwrap();
                for i in 0..3 {
                    for (level, sign) in [(0., -1.), (t, 1.), (d[i] - t, -1.), (d[i], 1.)] {
                        let mut mid = d.map(|x| x / 2.);
                        mid[i] = level;
                        let mut normal = [0.; 3];
                        normal[i] = sign;
                        check(mid, normal);
                    }
                }
                (block(d), block(d.map(|x| x - 2. * t)))
            }
            "revolve" | "cylinder" => {
                let (radius, h, r) = if s["kind"] == "revolve" {
                    let p = &s["profile"][0];
                    (
                        p[2]["line"][0][0].as_f64().unwrap(),
                        p[4]["line"][0][1].as_f64().unwrap(),
                        p[1]["arc"]["radius"].as_f64().unwrap(),
                    )
                } else {
                    (
                        s["radius"].as_f64().unwrap(),
                        s["height"].as_f64().unwrap(),
                        0.,
                    )
                };
                for (inset, sign) in [(0., 1.), (t, -1.)] {
                    let rad = radius - inset;
                    let round = (r - inset).max(0.);
                    check([0.6 * rad, 0.8 * rad, h / 2.], [0.6 * sign, 0.8 * sign, 0.]);
                    for dir in [-1., 1.] {
                        let z = if dir < 0. { inset } else { h - inset };
                        let a = rad - round;
                        check([0.3 * a, 0.4 * a, z], [0., 0., dir * sign]);
                        if round > 0. {
                            let b = a + 0.6 * round;
                            check(
                                [0.6 * b, 0.8 * b, z - dir * 0.2 * round],
                                [0.36 * sign, 0.48 * sign, 0.8 * dir * sign],
                            );
                        }
                    }
                }
                (
                    puck(radius, h, r),
                    puck(radius - t, h - 2. * t, (r - t).max(0.)),
                )
            }
            _ => unreachable!(),
        };
        let (v, a) = part.solid_mass(0).unwrap();
        let (expected_v, expected_a) = (vo - vi, ao + ai);
        println!(
            "{id},{},{expected_v},{v},{expected_a},{a},{probes}",
            Sha256::digest(&data)
                .iter()
                .map(|b| format!("{b:02x}"))
                .collect::<String>()
        );
        assert!(
            (v - expected_v).abs() < 1e-7 && (a - expected_a).abs() < 1e-7,
            "{id}"
        );
    }
}
