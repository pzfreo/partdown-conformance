//! Non-scoring volume check on the nine round 41 standalone first operands.
use brep_conformance::generate;
use partdown_measure::quiddity::kernel::read_step;
use std::{env, f64::consts::PI, fs, path::PathBuf, process::Command};

fn main() {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("..");
    let pilot = root.join("observed/families/coverage/round41/cases");
    let folder = env::args_os().nth(1).map(PathBuf::from).unwrap_or(pilot);
    let output = root.join("target/screw-volume");
    fs::create_dir_all(&output).unwrap();
    let selected = fs::read_to_string(root.join("observed/families/coverage/selection.csv")).unwrap();
    let ids: Vec<_> = selected.lines()
        .filter(|l| l.starts_with("round41,"))
        .map(|l| l.rsplit(',').next().unwrap()).collect();
    assert_eq!(ids.len(), 9);
    let mut n = 0;
    println!("id,analytic_mm3,reader_mm3,absolute_difference_mm3");
    for case in generate::cases(1) {
        if !ids.contains(&case.id.as_str()) {
            continue;
        }
        assert_eq!(case.family, "helices");
        let p = case.a.to_json();
        let edges = p["profile"][0].as_array().unwrap();
        let moment = match edges.len() {
            1 => {
                let arc = &edges[0]["arc"];
                PI * arc["radius"].as_f64().unwrap().powi(2) * arc["center"][0].as_f64().unwrap()
            }
            4 => {
                let u = edges[0]["line"][0][0].as_f64().unwrap();
                let v = edges[1]["line"][0][0].as_f64().unwrap();
                let h = edges[2]["line"][0][1].as_f64().unwrap() - edges[0]["line"][0][1].as_f64().unwrap();
                h * (v - u) * (v + u) / 2.0
            }
            _ => panic!("unexpected screw section"),
        };
        // Jacobian of (u cos t, u sin t, w + rise*t) is u.
        let want = moment * p["angle"].as_f64().unwrap();
        let part = folder.join(&case.id).join("01-screw.part");
        let step = output.join(format!("{}.step", case.id));
        let status = Command::new(env::var_os("UPPART").expect("set UPPART"))
            .arg("build").arg(part).arg("-o").arg(&step).output().unwrap();
        assert!(status.status.success(), "{}", String::from_utf8_lossy(&status.stderr));
        let shape = read_step(&fs::read(step).unwrap()).expect("parse screw");
        assert_eq!(shape.solids.len(), 1);
        assert!(shape.solid_is_geometrically_valid(0));
        if let Some((got, _)) = shape.solid_mass(0) {
            println!("{},{want},{got},{}", case.id, (want - got).abs());
        } else {
            println!("{},{want},unavailable,", case.id);
        }
        n += 1;
    }
    assert_eq!(n, 9);
}
