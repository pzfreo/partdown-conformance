//! Read-only checks for individual Springcraft point classification misses.
//! This is separate from the Springcraft judge and assigns no score.
#[path = "../worker/pole_mass.rs"]
#[allow(dead_code)]
mod pole_mass;
#[path = "../worker/pole_points.rs"]
mod pole_points;
use quiddity::kernel::{classify::Classifier, read_step};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    env, fs,
    io::Write,
    process::{Command, Stdio},
};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = env::args().skip(1).collect::<Vec<_>>();
    if let [mode, pilot, round] = args.as_slice()
        && mode == "--sections"
    {
        return audit(pilot, round);
    }
    let near = args.last().is_some_and(|v| v == "--near-cap");
    if near {
        args.pop();
    }
    let [report, id, path] = args.as_slice() else {
        return Err("expected RECORD_JSON CASE_ID OUTPUT_STEP [--near-cap]".into());
    };
    let data: Value = serde_json::from_slice(&fs::read(report)?)?;
    let case = data["cases"]
        .as_array()
        .unwrap()
        .iter()
        .find(|c| c["id"] == *id)
        .ok_or("missing case")?;
    let size = if near {
        assert!(matches!(
            case["family"].as_str(),
            Some("fillet-spheroid-cap-rim" | "chamfer-spheroid-cap-rim")
        ));
        assert!(case["feature"]["radii"].is_null());
        Some(case["feature"]["size"].as_f64().unwrap())
    } else {
        None
    };
    let mut probes = match case["family"].as_str() {
        Some("fillet-rim-takes-the-whole-end") => rim_samples(case),
        Some("ball-beside-rod") => intersection_samples(case),
        Some("tangent-to-axis" | "lemons-and-apples" | "spheroids") => b9_samples(id),
        Some("chamfer-spheroid-cap-rim" | "fillet-spheroid-cap-rim") => cap_samples(id, size),
        _ => return Err("no analytic control for this family".into()),
    };
    let grid_len = probes.len();
    if case["family"] == "ball-beside-rod" {
        let last = case["ops"].as_array().unwrap().last().unwrap();
        assert_eq!(last["op"], "classify a ∩ b");
        for entry in last["first"].as_array().unwrap() {
            let p = serde_json::from_value(entry["point"].clone()).unwrap();
            probes.push((
                p,
                if entry["inside"].as_bool().unwrap() {
                    "In"
                } else {
                    "Out"
                },
            ));
        }
    }
    let bytes = fs::read(path)?;
    let part = read_step(&bytes).expect("unreadable STEP");
    let classifier = Classifier::new(&part);
    let helper = env::current_exe()?
        .parent()
        .unwrap()
        .parent()
        .unwrap()
        .join("occt-measure");
    let mut child = Command::new(helper)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()?;
    let mut input = child.stdin.take().unwrap();
    write!(input, "{path}\nclassify 1e-7 {}", probes.len())?;
    for ([x, y, z], _) in &probes {
        write!(input, " {x} {y} {z}")?;
    }
    writeln!(input)?;
    drop(input);
    let output = child.wait_with_output()?;
    assert!(output.status.success());
    let reply = std::str::from_utf8(&output.stdout)?;
    let mut lines = reply.lines();
    let version = lines.next().unwrap();
    let states: Vec<i8> = serde_json::from_str(lines.next().unwrap())?;
    assert_eq!(states.len(), probes.len());
    let mut unknowns = 0;
    let mut misses = [0usize; 2];
    let mut examples = [Value::Null, Value::Null];
    let mut judge_points = Vec::new();
    for (i, ((point, expected), state)) in probes.iter().zip(states).enumerate() {
        let q = format!("{:?}", classifier.classify(*point));

        let o = match state {
            1 => "In",
            0 => "On",
            -1 => "Out",
            _ => panic!(),
        };
        if i >= grid_len {
            judge_points.push(json!({"point":point,"expected":expected,"quiddity":q,"occt":o}));
            continue;
        }
        if q == "Unknown" {
            unknowns += 1;
        }
        for (k, got) in [q.as_str(), o].into_iter().enumerate() {
            if got == *expected {
                continue;
            }
            if misses[k] == 0 {
                examples[k] = json!({"point":point,"expected":expected,"quiddity":q,"occt":o,"crossings":classifier.explain(*point)});
            }
            misses[k] += 1;
        }
    }
    let hash: String = Sha256::digest(&bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect();
    let mut result = json!({
        "id":id, "sha256":hash, "points":grid_len, "occt_version":version,
        "quiddity_misses":misses[0], "quiddity_unknown":unknowns, "occt_misses":misses[1],
        "first_quiddity":examples[0], "first_occt":examples[1]
    });
    if !judge_points.is_empty() {
        result["judge_points"] = json!(judge_points);
    }
    println!("{}", serde_json::to_string_pretty(&result)?);
    Ok(())
}

type Sample = ([f64; 3], &'static str);

fn rim_samples(case: &Value) -> Vec<Sample> {
    assert_eq!(case["family"], "fillet-rim-takes-the-whole-end");
    let stock = &case["a"];
    assert_eq!(stock["kind"], "cylinder");
    assert_eq!(stock["frame"]["origin"], json!([0., 0., 0.]));
    assert_eq!(stock["frame"]["z"], json!([0., 0., 1.]));
    let r = stock["radius"].as_f64().unwrap();
    let h = stock["height"].as_f64().unwrap();
    let f = case["feature"]["size"].as_f64().unwrap();
    assert!(f > 0. && f <= r && f < h);
    assert_eq!(case["feature"]["points"][0][2], stock["height"]);
    let mut probes = Vec::new();
    // Sample the interior cylinder and the rounded region at eight azimuths.
    // The test points are independent of the STEP and of the judge's sample.
    for i in 1..24 {
        for j in 1..20 {
            let rho = r * i as f64 / 20.;
            let z = h * j as f64 / 20.;
            let dr = (rho - (r - f)).max(0.);
            let dz = (z - (h - f)).max(0.);
            let distance = dr.hypot(dz);
            // Diagnostic control only. Omit points within 0.01 mm of the surface.
            if (distance - f).abs() < 0.01 {
                continue;
            }
            let expected = if distance < f { "In" } else { "Out" };
            for k in 0..8 {
                let (sin, cos) = (std::f64::consts::FRAC_PI_4 * (k as f64 + 0.5)).sin_cos();
                probes.push(([rho * cos, rho * sin, z], expected));
            }
        }
    }
    probes
}

// Sample a Cartesian grid around the ball. Check point distances to
// both input surfaces analytically, without constructing any geometry.
fn intersection_samples(case: &Value) -> Vec<Sample> {
    let (ball, rod) = (&case["a"], &case["b"]);
    assert_eq!(ball["kind"], "sphere");
    assert_eq!(rod["kind"], "cylinder");
    let point = |v: &Value| serde_json::from_value::<[f64; 3]>(v.clone()).unwrap();
    let centre = point(&ball["frame"]["origin"]);
    let start = point(&rod["frame"]["origin"]);
    let direction = point(&rod["frame"]["z"]);
    let radius = ball["radius"].as_f64().unwrap();
    let height = rod["height"].as_f64().unwrap();
    let rod_radius = rod["radius"].as_f64().unwrap();
    let dot = |u: [f64; 3], v: [f64; 3]| (0..3).map(|axis| u[axis] * v[axis]).sum::<f64>();
    assert!((dot(direction, direction) - 1.).abs() < 1e-12);
    let mut probes = Vec::new();
    for i in -7..=7 {
        for j in -7..=7 {
            for k in -7..=7 {
                let delta = [i, j, k].map(|n| f64::from(n) * radius / 7.);
                let p = std::array::from_fn(|a| centre[a] + delta[a]);
                let v = std::array::from_fn(|a| p[a] - start[a]);
                let height_along = dot(v, direction);
                let radial = (dot(v, v) - height_along * height_along).max(0.).sqrt();
                let margins = [
                    radius - dot(delta, delta).sqrt(),
                    rod_radius - radial,
                    height_along,
                    height - height_along,
                ];
                if margins.iter().any(|m| m.abs() < 0.01) {
                    continue;
                }
                probes.push((
                    p,
                    if margins.iter().all(|m| *m > 0.) {
                        "In"
                    } else {
                        "Out"
                    },
                ));
            }
        }
    }
    probes
}

// Repeat only the judge's sampling coordinates on a saved intersection.
// No compiler invocation. Keep the oracle on the review side of the boundary.
fn b9_samples(id: &str) -> Vec<Sample> {
    use brep_conformance::{generate, oracle};
    static CASES: std::sync::OnceLock<Vec<generate::Case>> = std::sync::OnceLock::new();
    let case = CASES
        .get_or_init(|| generate::cases(1))
        .iter()
        .find(|c| c.id == id)
        .unwrap();
    let bounds = oracle::overlap(
        oracle::bounds(&case.a).unwrap(),
        oracle::bounds(&case.b).unwrap(),
    )
    .unwrap();
    oracle::samples(bounds, 4096)
        .into_iter()
        .map(|p| {
            let inside = oracle::contains(&case.a, p) && oracle::contains(&case.b, p);
            (p, if inside { "In" } else { "Out" })
        })
        .collect()
}

// Global B15 and B43 points or the separate B15 near sample. Turning the stock seam does not
// change membership in the required axisymmetric result.
fn cap_samples(id: &str, size: Option<f64>) -> Vec<Sample> {
    use brep_conformance::{generate, oracle};
    static CASES: std::sync::OnceLock<Vec<generate::Case>> = std::sync::OnceLock::new();
    let case = CASES
        .get_or_init(|| generate::cases(1))
        .iter()
        .find(|c| c.id == id)
        .unwrap();
    assert!(case.exact.truth.is_none());
    let a = oracle::bounds(&case.a).unwrap();
    let b = oracle::bounds(&case.b).unwrap();
    let low = [0, 1, 2].map(|i| a.0[i].min(b.0[i]));
    let high = [0, 1, 2].map(|i| a.1[i].max(b.1[i]));
    // Reproduce the coordinates from suite/src/run.rs::blend_points
    // for constant single-size features. Never pass samples to the compiler.
    let points = if let Some(r) = size {
        let changed: Vec<_> = oracle::samples((low, high), 16 * 4096)
            .into_iter()
            .filter(|&p| oracle::contains(&case.a, p) != oracle::contains(&case.b, p))
            .collect();
        assert!(!changed.is_empty());
        oracle::samples(([-r; 3], [r; 3]), 4096)
            .into_iter()
            .enumerate()
            .map(|(i, d)| {
                let p = changed[(i * 7919) % changed.len()];
                [0, 1, 2].map(|j| p[j] + d[j])
            })
            .collect()
    } else {
        oracle::samples((low, high), 4096)
    };
    points
        .into_iter()
        .map(|p| {
            let inside = oracle::contains(&case.b, p);
            (p, if inside { "In" } else { "Out" })
        })
        .collect()
}

fn audit(pilot: &str, round: &str) -> Result<(), Box<dyn std::error::Error>> {
    println!("id,call,sha256,points,misses");
    for (group, root) in [("pilot90", pilot), ("round90", round)] {
        let ids = fs::read_to_string(format!("{root}/order.ids"))?;
        let report: Value =
            serde_json::from_slice(&fs::read(format!("results/{group}/record.json"))?)?;
        let sessions = fs::read_dir(format!("{root}/session-1"))?
            .map(|e| e.unwrap().path())
            .collect::<Vec<_>>();
        assert_eq!(sessions.len(), 1);
        for name in ["points", "near"] {
            let data: Value =
                serde_json::from_slice(&fs::read(format!("results/pilot90/{name}.json"))?)?;
            for item in data.as_array().unwrap() {
                let id = item["id"].as_str().unwrap();
                let Some(index) = ids.lines().position(|v| v == id) else {
                    continue;
                };
                let case = &report["cases"][index];
                assert_eq!(case["id"], id);
                let call = item["call"].as_str().unwrap_or("0005");
                let bytes = fs::read(sessions[0].join(format!("{index:05}/{call}/output.step")))?;
                let hash: String = Sha256::digest(&bytes)
                    .iter()
                    .map(|b| format!("{b:02x}"))
                    .collect();
                assert_eq!(hash, item["sha256"]);
                let p = read_step(&bytes).unwrap();
                let c = Classifier::new(&p);
                let s = pole_points::Sections::read(&p).unwrap_or_else(|| panic!("{id} {call}"));
                let samples = if id.starts_with("spheroids-") {
                    b9_samples(id)
                } else {
                    cap_samples(
                        id,
                        (name == "near").then(|| case["feature"]["size"].as_f64().unwrap()),
                    )
                };
                let misses = samples
                    .iter()
                    .filter(|&&(point, expected)| {
                        let state = pole_points::measured(Some(&s), point, c.classify(point));
                        format!("{state:?}") != expected
                    })
                    .count();
                println!("{id},{call},{hash},{},{misses}", samples.len());
            }
        }
    }
    Ok(())
}
