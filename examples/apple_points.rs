//! Replay B9 measurement queries only on archived half-apple exports.
use brep_conformance::{generate, oracle};
use quiddity::kernel::{
    classify::{Classifier, State},
    read_step,
};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    env, fs,
    io::Write,
    path::Path,
    process::{Command, Stdio},
};
type Point = [f64; 3];
fn vec3(value: &Value) -> Point {
    serde_json::from_value(value.clone()).unwrap()
}

fn main() {
    let args: Vec<_> = env::args().skip(1).collect();
    let [primary, secondary @ ..] = args.as_slice() else {
        panic!("expected primary and secondary session directories")
    };
    let read = |name: &str| -> Value {
        serde_json::from_slice(&fs::read(format!("results/round66/{name}.json")).unwrap()).unwrap()
    };
    let record = read("record");
    let comparison = read("comparison");
    let cases = generate::cases(1);
    let mut results = vec![];
    for (j, row) in comparison["cases"].as_array().unwrap().iter().enumerate() {
        let id = row["id"].as_str().unwrap();
        let (idx, input) = record["cases"]
            .as_array()
            .unwrap()
            .iter()
            .enumerate()
            .find(|(_, v)| v["id"] == id)
            .unwrap();
        let case = cases.iter().find(|c| c.id == id).unwrap();
        let dir = Path::new(primary).join(format!("{idx:05}"));
        let path = dir.join("0004/output.step");
        let bytes = fs::read(&path).unwrap();
        let source = fs::read(format!("suite/cases/{id}/intersection.part")).unwrap();
        for call in ["0004", "0011", "0013", "0014"] {
            assert_eq!(fs::read(dir.join(call).join("input.part")).unwrap(), source);
            assert_eq!(fs::read(dir.join(call).join("output.step")).unwrap(), bytes);
        }
        let matches: Vec<_> = secondary
            .iter()
            .map(|d| Path::new(d).join(format!("{j:05}/0004")))
            .filter(|d| d.is_dir())
            .collect();
        let [other] = matches.as_slice() else {
            panic!("need one matching export for {id}")
        };
        assert_eq!(fs::read(other.join("input.part")).unwrap(), source);
        assert_eq!(fs::read(other.join("output.step")).unwrap(), bytes);
        let hash: String = Sha256::digest(&bytes)
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        let part = read_step(&bytes).unwrap();
        let classifier = Classifier::new(&part);
        let bounds = oracle::overlap(
            oracle::bounds(&case.a).unwrap(),
            oracle::bounds(&case.b).unwrap(),
        )
        .unwrap();
        let points = oracle::samples(bounds, 4096);
        let mut child = Command::new(
            env::current_exe()
                .unwrap()
                .parent()
                .unwrap()
                .parent()
                .unwrap()
                .join("occt-measure"),
        )
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
        let mut pipe = child.stdin.take().unwrap();
        write!(pipe, "{}\nclassify 1e-7 {}", path.display(), points.len()).unwrap();
        for [x, y, z] in &points {
            write!(pipe, " {x} {y} {z}").unwrap();
        }
        writeln!(pipe).unwrap();
        drop(pipe);
        let out = child.wait_with_output().unwrap();
        assert!(out.status.success());
        let mut lines = std::str::from_utf8(&out.stdout).unwrap().lines();
        let version = lines.next().unwrap();
        let states: Vec<i8> = serde_json::from_str(lines.next().unwrap()).unwrap();
        assert_eq!(states.len(), points.len());
        let frame = &input["a"]["frame"];
        let origin = vec3(&frame["origin"]);
        let axes = ["x", "y", "z"].map(|k| vec3(&frame[k]));
        let mut disputed = vec![];
        let mut margin = f64::INFINITY;
        for (index, (p, o)) in points.iter().zip(states).enumerate() {
            let [x, y, z] =
                axes.map(|axis| (0..3).map(|i| (p[i] - origin[i]) * axis[i]).sum::<f64>());
            let d = (x.hypot(y) - 3.).hypot(z);
            let inside = x > 0. && d < 5.;
            assert_eq!(
                inside,
                oracle::contains(&case.a, *p) && oracle::contains(&case.b, *p)
            );
            margin = margin.min(x.abs()).min((d - 5.).abs());
            let q = classifier.classify(*p);
            let occt = match o {
                1 => "In",
                0 => "On",
                -1 => "Out",
                _ => panic!(),
            };
            if q == State::Unknown || (q != State::Out) != inside || (o >= 0) != inside {
                disputed.push(json!({"index":index,"point":p,"expected":if inside{"In"}else{"Out"},"quiddity":format!("{q:?}"),"occt":occt}));
            }
        }
        eprintln!("{id} {} disputed", disputed.len());
        results.push(json!({"id":id,"sha256":hash,"points":points.len(),"min_clearance":margin,"occt_version":version,"disputed":disputed}));
    }
    println!("{}", serde_json::to_string_pretty(&results).unwrap());
}
