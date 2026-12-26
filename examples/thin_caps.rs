//! Read-only diagnostics for four archived round 90 STEP files.
//! The field locations below apply only to these hash-pinned exports.
use quiddity::kernel::{classify::Classifier, read_step};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    env, fs,
    io::Write,
    path::Path,
    process::{Command, Stdio},
};

type Point = [f64; 3];

fn coords(s: &str) -> Point {
    let v = s.split(['[', ']']).nth(1).unwrap();
    serde_json::from_str(&format!("[{v}]")).unwrap()
}

fn dot(a: Point, b: Point) -> f64 {
    (0..3).map(|i| a[i] * b[i]).sum()
}
fn delta(a: Point, b: Point) -> Point {
    [0, 1, 2].map(|i| a[i] - b[i])
}
fn distance(a: Point, b: Point) -> f64 {
    let d = delta(a, b);
    dot(d, d).sqrt()
}

fn examine(path: &Path, id: &str, call: &str, entry: &Value) -> Value {
    let file = path.join("output.step");
    let bytes = fs::read(&file).unwrap();
    let hash: String = Sha256::digest(&bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect();
    assert_eq!(entry["sha256"], hash);
    let source = fs::read_to_string(path.join("input.part")).unwrap();
    let mut plans = source.lines().filter(|s| s.contains(" on place("));
    let meridian = plans.next().unwrap();
    let plane = plans.next().unwrap();
    let origin = coords(meridian);
    let axis = coords(plane.split_once("z: ").unwrap().1);
    let radial = coords(meridian.split_once("x: ").unwrap().1);
    assert!(source.contains("ellipse(6, 12)") && source.contains("intersection(solid0, solid1)"));
    assert!((dot(axis, axis) - 1.).abs() < 1e-14 && dot(radial, axis).abs() < 1e-14);
    let at = |r: f64, z: f64| [0, 1, 2].map(|i| origin[i] + radial[i] * r + axis[i] * z);
    // Preserve Springcraft’s evaluation order for the marked point.
    let h = 6. - 6. * (1. - 1e-6);
    let middle = at(0., 6. - h / 2.);
    let text = std::str::from_utf8(&bytes).unwrap();
    let entity = |tag: &str| text.lines().find(|s| s.starts_with(tag)).unwrap();
    let point = |tag: &str| {
        let data = entity(tag)
            .split_once("',(")
            .unwrap()
            .1
            .strip_suffix("));")
            .unwrap();
        coords(&format!("[{data}]"))
    };
    assert!(entity("#22=").contains("B_SPLINE_CURVE(2,(#19,#20,#21)"));
    assert!(entity("#22=").contains("RATIONAL_B_SPLINE_CURVE((1.0,0.7071067811865476,1.0))"));
    assert!(entity("#26=").contains("SURFACE_OF_REVOLUTION('',#22,#25)"));
    let control_error = [
        distance(point("#19="), at(3., 0.)),
        distance(point("#20="), at(3., 6.)),
        distance(point("#21="), at(0., 6.)),
        distance(point("#23="), origin),
        distance(point("#24="), axis),
        distance(point("#27="), coords(plane)),
        distance(point("#28="), axis),
    ]
    .into_iter()
    .fold(0., f64::max);
    let pole = point("#21=");
    let centre = point("#54=");
    let plane_height = dot(delta(pole, point("#27=")), axis);
    let radius: f64 = text
        .lines()
        .find(|s| s.contains("=CIRCLE('',#5"))
        .unwrap()
        .rsplit_once(',')
        .unwrap()
        .1
        .strip_suffix(");")
        .unwrap()
        .parse()
        .unwrap();
    let q = read_step(&bytes).unwrap();
    assert_eq!(q.solids.len(), 1);
    assert!(q.solid_is_valid(0) && q.solid_is_geometrically_valid(0));
    let faces: Vec<_> = q.solids[0]
        .faces
        .iter()
        .map(|&i| q.face_mass(i).map(|m| m[0]))
        .collect();
    let inside = format!("{:?}", Classifier::new(&q).classify(middle));
    let helper = env::current_exe()
        .unwrap()
        .parent()
        .unwrap()
        .parent()
        .unwrap()
        .join("occt-measure");
    let mut child = Command::new(helper)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    let mut input = child.stdin.take().unwrap();
    let name = file.display();
    writeln!(
        input,
        "{name}\nmass_trace\n{name}\nclassify 1e-7 1 {} {} {}",
        middle[0], middle[1], middle[2]
    )
    .unwrap();
    drop(input);
    let out = child.wait_with_output().unwrap();
    assert!(out.status.success());
    let mut lines = std::str::from_utf8(&out.stdout).unwrap().lines();
    let version = lines.next().unwrap();
    let trace: Value = serde_json::from_str(lines.next().unwrap()).unwrap();
    let state = match lines.next().unwrap() {
        "[1]" => "In",
        "[-1]" => "Out",
        "[0]" => "On",
        s => panic!("{s}"),
    };
    json!({"id":id,"call":call,"sha256":hash,"control_error":control_error,
        "height":plane_height,"pole_to_rim_centre":distance(pole,centre),
        "rim_radius":radius,"rim_at_seam_error":distance(point("#32="),at(radius,6.-h)),
        "midpoint":middle,"quiddity_midpoint":inside,"quiddity_areas":faces,
        "quiddity_mass":q.solid_mass(0),"occt":version,"occt_trace":trace,"occt_midpoint":state})
}

fn main() {
    let root = env::args()
        .nth(1)
        .expect("expected round90 session directory");
    let report: Value =
        serde_json::from_str(include_str!("../results/round90/comparison.json")).unwrap();
    let mut audit = vec![];
    for (idx, id) in include_str!("../results/round90/selection.ids")
        .lines()
        .enumerate()
    {
        if !matches!(
            id,
            "spheroids-2046dd0e32e52398" | "spheroids-a02fa00c033cfef6"
        ) {
            continue;
        }
        let pair = report["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|p| p["id"] == id)
            .unwrap();
        for call in ["0004", "0010"] {
            let dir = Path::new(&root).join(format!("{idx:05}/{call}"));
            audit.push(examine(&dir, id, call, &pair["exports"][call]));
        }
    }
    assert_eq!(audit.len(), 4);
    println!("{}", serde_json::to_string_pretty(&audit).unwrap());
}
