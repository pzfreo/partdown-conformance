//! Read the individual cylinder exports made while evaluating Boolean operands.
//! Walk the recorded input tree in the worker's postorder, before moved requests.
use quiddity::kernel::read_step;
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::{env, fs, path::Path};

fn hash(bytes: &[u8]) -> String {
    Sha256::digest(bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect()
}

fn visit(id: &str, shape: &Value, dir: &Path, call: &mut usize) {
    if shape["kind"] == "boolean" {
        visit(id, &shape["a"], dir, call);
        visit(id, &shape["b"], dir, call);
    }
    *call += 1;
    if shape["kind"] != "cylinder" {
        return;
    }
    let path = dir.join(format!("{call:04}"));
    let input = fs::read_to_string(path.join("input.part")).unwrap();
    let source = input.lines().collect::<Vec<_>>();
    let ["partdown 2", "part \"Springcraft\" {", tube, "}"] = source[..] else {
        panic!("{id}/{call}")
    };
    let (ends, diameter) = tube
        .strip_prefix("  solid0 = tube(along: ")
        .unwrap()
        .strip_suffix(')')
        .unwrap()
        .split_once(", d: ")
        .unwrap();
    let [a, b]: [[f64; 3]; 2] = serde_json::from_str(ends).unwrap();
    let frame = &shape["frame"];
    let h = shape["height"].as_f64().unwrap();
    assert_eq!(
        diameter.parse::<f64>().unwrap(),
        2. * shape["radius"].as_f64().unwrap()
    );
    for j in 0..3 {
        assert_eq!(a[j], frame["origin"][j].as_f64().unwrap());
        assert_eq!(b[j], a[j] + h * frame["z"][j].as_f64().unwrap());
    }
    report(id, &format!("{call:04}"), &input, &path.join("output.step"));
}

fn report(id: &str, call: &str, input: &str, step: &Path) {
    let bytes = fs::read(step).unwrap();
    let part = read_step(&bytes).unwrap();
    assert_eq!(part.solids.len(), 1);
    assert!(
        part.solid_is_valid(0)
            && part.solid_is_geometrically_valid(0)
            && part.unresolved_faces().is_empty()
    );
    let (volume, area) = part.solid_mass(0).unwrap();
    let (_, [x, y, z]) = part.volume_centroid().unwrap();
    println!(
        "{id},{call},{},{},{volume},{area},{x},{y},{z}",
        hash(input.as_bytes()),
        hash(&bytes)
    );
}

fn main() {
    println!("id,call,input_sha256,step_sha256,volume,area,x,y,z");
    if env::args().nth(1).as_deref() == Some("--stock") {
        let args = env::args().skip(2).collect::<Vec<_>>();
        let [ids, suite, steps] = args.as_slice() else {
            panic!("expected IDS SUITE STEPS")
        };
        for id in fs::read_to_string(ids).unwrap().lines() {
            let input =
                fs::read_to_string(Path::new(suite).join("cases").join(id).join("base.part"))
                    .unwrap();
            report(
                id,
                "base",
                &input,
                &Path::new(steps).join(format!("{id}.step")),
            );
        }
        return;
    }
    let edit = env::args().nth(1).as_deref() == Some("--edit");
    let rim = env::args().nth(1).as_deref() == Some("--rim");
    let query = env::args().nth(1).as_deref() == Some("--query");
    for group in env::args().skip(if edit || rim || query { 2 } else { 1 }) {
        let group = Path::new(&group);
        let sessions = fs::read_dir(group.join("session-1"))
            .unwrap()
            .map(|e| e.unwrap().path())
            .collect::<Vec<_>>();
        assert_eq!(sessions.len(), 1);
        let data: Value =
            serde_json::from_slice(&fs::read(group.join("report.json")).unwrap()).unwrap();
        for (i, case) in data["cases"].as_array().unwrap().iter().enumerate() {
            let dir = sessions[0].join(format!("{i:05}"));
            let mut call = 0;
            let id = case["id"].as_str().unwrap();
            if query {
                if case["family"] == "self-booleans" {
                    for (n, name) in [(1, "a"), (2, "union"), (3, "intersection")] {
                        let path = dir.join(format!("{n:04}"));
                        let input = fs::read_to_string(path.join("input.part")).unwrap();
                        assert_eq!(input, fs::read_to_string(format!("suite/cases/{id}/{name}.part")).unwrap());
                        report(id, name, &input, &path.join("output.step"));
                    }
                    continue;
                }
                let (name, n) = match case["family"].as_str().unwrap() {
                    "normals" => ("solid", 1),
                    "nearest-points" | "boundary-points" => ("a", 1),
                    "nearest-in-holes" => ("a", 3),
                    _ => panic!("{id}"),
                };
                let path = dir.join(format!("{n:04}"));
                let input = fs::read_to_string(path.join("input.part")).unwrap();
                assert_eq!(input, fs::read_to_string(format!("suite/cases/{id}/{name}.part")).unwrap());
                report(id, name, &input, &path.join("output.step"));
                continue;
            }
            if rim {
                assert_eq!(case["a"]["kind"], "cylinder");
                for (n, name) in [(1, "base"), (2, "edit")] {
                    let path = dir.join(format!("{n:04}"));
                    let input = fs::read_to_string(path.join("input.part")).unwrap();
                    assert_eq!(
                        input,
                        fs::read_to_string(format!("suite/cases/{id}/{name}.part")).unwrap()
                    );
                    report(id, name, &input, &path.join("output.step"));
                }
                continue;
            }
            if edit {
                let steps = if case["family"] == "fillet-crowned-bar-on-a-hub-in-two-calls" { 3 } else { 1 };
                let declined = include_str!("../pilots/cylinders/junctions/declined.ids").lines().any(|v| v == id);
                if declined {
                    assert_eq!(case["outcome"], "unsupported");
                    assert!(case["why"].as_str().unwrap().starts_with("3 fillet: unsupported: PartUp declined source:"));
                } else {
                    assert_eq!(case["steps"], steps);
                }
                // A chain builds only the stock (a). The judge owns its comparison.
                visit(id, &case["a"], &dir, &mut call);
                for step in 0..=steps {
                    let name = if step == 0 { "base".to_owned() } else { format!("step-{step:02}") };
                    let path = dir.join(format!("{call:04}"));
                    let input = fs::read_to_string(path.join("input.part")).unwrap();
                    assert_eq!(
                        input,
                        fs::read_to_string(format!("suite/cases/{id}/{name}.part")).unwrap()
                    );
                    if declined && step == steps {
                        assert!(!path.join("output.step").exists());
                        assert!(fs::read_to_string(path.join("stderr.txt")).unwrap().contains("rolling-ball fillet"));
                        println!("{id},{name},{},,,,,,", hash(input.as_bytes()));
                        break;
                    }
                    report(id, &name, &input, &path.join("output.step"));
                    call += 1;
                }
                continue;
            }
            for key in ["a", "b"] {
                visit(id, &case[key], &dir, &mut call);
            }
        }
    }
}
