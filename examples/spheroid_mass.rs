//! Independent scalar checks of explicit mass failures in round 90.
//! No model construction or changes to either reader's marks.
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::{env, f64::consts::PI, fs, path::Path};

fn num(x: &Value) -> f64 {
    x.as_f64().unwrap()
}

fn integral(lo: f64, hi: f64, f: impl Fn(f64) -> f64) -> f64 {
    let sum = |n: usize| {
        let h = (hi - lo) / n as f64;
        let middle: f64 = (1..n)
            .map(|i| {
                let weight = if i % 2 == 0 { 2. } else { 4. };
                weight * f(lo + i as f64 * h)
            })
            .sum();
        (f(lo) + middle + f(hi)) * h / 3.
    };
    let fine = sum(8192);
    assert!((fine - sum(4096)).abs() < 1e-10);
    fine
}

// Cap height h measured from the pole. Skin excludes the closing disc.
fn cap(a: f64, c: f64, h: f64) -> (f64, f64) {
    let v = PI * a * a * h * h / c * (1. - h / (3. * c));
    let skin = integral(0., h, |s| {
        let u = 1. - s / c;
        2. * PI * a * (1. + (a * a / (c * c) - 1.) * u * u).sqrt()
    });
    (v, skin)
}

fn boolean(case: &Value, call: usize) -> (f64, f64) {
    let apex = &case["a"]["profile"][0][0]["conic"]["apex"];
    let (a, c) = (num(&apex[0]), -num(&apex[1]));
    let (v, s) = cap(a, c, 2. * c);
    if call <= 2 {
        if call == 2 {
            assert_eq!(case["b"]["profile"][0][0]["conic"]["apex"], *apex);
        }
        return (v, s);
    }
    let b = &case["b"];
    let frame = &case["a"]["frame"];
    let offset = |axis: &str| {
        (0..3)
            .map(|i| {
                (num(&b["frame"]["origin"][i]) - num(&frame["origin"][i])) * num(&frame[axis][i])
            })
            .sum::<f64>()
    };
    assert_eq!(b["frame"]["z"], frame["z"]);
    if b["kind"] == "revolve" {
        assert_eq!(b["profile"][0][0]["conic"]["apex"], *apex);
        // Equal, parallel spheroids touch at one point when the
        // separation in unit-sphere coordinates is two.
        let separation = (offset("x") / a)
            .hypot(offset("y") / a)
            .hypot(offset("z") / c);
        let tangent = separation > 0.;
        if tangent {
            assert!((separation - 2.).abs() < 1e-12);
        }
        return match (call, tangent) {
            (3, true) => (2. * v, 2. * s),
            (3, false) | (6 | 7, true) => (v, s),
            _ => panic!("unexpected operation {call}"),
        };
    }
    assert_eq!(b["kind"], "box");
    let size = &b["size"];
    let (x, y, z) = (num(&size[0]), num(&size[1]), num(&size[2]));
    assert_eq!(b["frame"]["x"], frame["x"]);
    assert!(x.min(y) > 2. * a && x / 2. > c);
    assert!((offset("x") + x / 2.).abs() < 1e-12 && (offset("y") + y / 2.).abs() < 1e-12);
    assert!((offset("z") + z - x / 2.).abs() < 1e-12);
    // The box top is at +x/2 along the common axis.
    let h = (c - (x / 2. - z)).min(2. * c);
    assert!(h > 0.);
    let (cv, skin) = cap(a, c, h);
    let disc = PI * a * a * (h / c) * (2. - h / c);
    match call {
        4 | 5 | 10 | 11 => (cv, skin + disc),
        7 => (x * y * z - cv, 2. * (x * y + x * z + y * z) + skin - disc),
        _ => panic!("unexpected box operation {call}"),
    }
}

fn finish(case: &Value) -> (f64, f64) {
    let line = &case["a"]["profile"][0][0]["line"];
    let base = num(&line[0][1]);
    let rim = num(&line[1][0]);
    let (a, c) = (rim / 0.75_f64.sqrt(), 2. * base);
    let d = num(&case["feature"]["size"]);
    let round = case["feature"]["act"] == "fillet";
    let contact = |z: f64| {
        let r = a * (1. - (z / c).powi(2)).sqrt();
        let angle = (z / (c * c)).atan2(r / (a * a));
        (r, angle)
    };
    let (mut lower, mut upper) = (base, c);
    for _ in 0..60 {
        let z = (lower + upper) / 2.;
        let (r, angle) = contact(z);
        let delta = if round {
            z - base - d * (1. + angle.sin())
        } else {
            (r - rim).hypot(z - base) - d
        };
        if delta < 0. {
            lower = z;
        } else {
            upper = z;
        }
    }
    let (r, angle) = contact(upper);
    let (mut v, mut area) = cap(a, c, c - upper);
    let foot = if round { r - d * angle.cos() } else { rim - d };
    area += PI * foot * foot;
    if round {
        v += integral(-PI / 2., angle, |t| {
            PI * (foot + d * t.cos()).powi(2) * d * t.cos()
        });
        area += integral(-PI / 2., angle, |t| 2. * PI * (foot + d * t.cos()) * d);
    } else {
        v += PI * (upper - base) * (foot * foot + foot * r + r * r) / 3.;
        area += PI * (foot + r) * (upper - base).hypot(foot - r);
    }
    (v, area)
}

fn check_export(session: &Path, index: usize, call: &str, digest: &str) {
    let path = session.join(format!("{index:05}/{call}/output.step"));
    let bytes = fs::read(&path).unwrap();
    assert_eq!(
        Sha256::digest(&bytes)
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect::<String>(),
        digest
    );
    let part = quiddity::kernel::read_step(&bytes).unwrap();
    assert!(
        (0..part.solids.len()).any(|i| part.solid_mass(i).is_none()),
        "{}",
        path.display()
    );
}

fn main() {
    let sessions = env::args().skip(1).collect::<Vec<_>>();
    assert!(sessions.is_empty() || sessions.len() == 2);
    println!(
        "id,op,call,sha256,quiddity,formula_volume,occt_volume,formula_area,occt_area,other_evidence"
    );
    for (i, group) in ["pilot90", "round90"].iter().enumerate() {
        let read = |name: &str| -> Value {
            serde_json::from_slice(&fs::read(format!("results/{group}/{name}.json")).unwrap())
                .unwrap()
        };
        let record = read("record");
        let comparison = read("comparison");
        for (idx, case) in record["cases"].as_array().unwrap().iter().enumerate() {
            if case["outcome"] != "fail" {
                continue;
            }
            let id = case["id"].as_str().unwrap();
            let paired = comparison["cases"]
                .as_array()
                .unwrap()
                .iter()
                .find(|p| p["id"] == id)
                .unwrap();
            let exports = &paired["exports"];
            let mut points = false;
            for check in case["checks"]
                .as_array()
                .unwrap()
                .iter()
                .filter(|c| c["ok"] == false)
            {
                let detail = check["detail"].as_str().unwrap();
                if detail.contains("sample points") || detail.contains("ambiguous STEP point") {
                    points = true;
                } else if detail == "operand volumes after the operations" {
                    assert!(
                        case["ops"][0]["volume"].is_null() || case["ops"][1]["volume"].is_null()
                    );
                } else {
                    assert!(
                        detail.contains("NaN") || detail.contains("STEP mass unavailable"),
                        "{detail}"
                    );
                }
            }
            let evidence = if points {
                "point failure"
            } else if paired["occt"]["outcome"] == "pass" {
                "mass only"
            } else {
                "secondary miss"
            };
            for op in case["ops"].as_array().unwrap() {
                if op["issues"][0] != "volume: failed: STEP mass unavailable" {
                    continue;
                }
                assert_eq!(op["issues"][1], "area: failed: STEP mass unavailable");
                let label = op["op"].as_str().unwrap();
                let call = match label {
                    "a" => 1,
                    "b" | "fillet" | "chamfer" => 2,
                    "a ∪ b" => 3,
                    "a ∩ b" | "moved" => 4,
                    "b ∩ a" => 5,
                    "a ∖ b" => 6,
                    "b ∖ a" => 7,
                    "moved a ∩ moved b" => 10,
                    "a ∩ b again" => 11,
                    _ => panic!("{label}"),
                };
                let (v, s) = if case["family"] == "spheroids" {
                    boolean(case, call)
                } else {
                    finish(case)
                };
                let key = format!("{call:04}");
                let entry = &exports[&key];
                let hash = entry["sha256"].as_str().unwrap();
                assert!(entry["quiddity"].is_null());
                if let Some(path) = sessions.get(i) {
                    check_export(Path::new(path), idx, &key, hash);
                }
                let pair = &entry["occt"];
                println!(
                    "{id},{label},{key},{hash},unavailable,{v},{},{s},{},{evidence}",
                    pair[0], pair[1]
                );
            }
        }
    }
}
