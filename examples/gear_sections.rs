//! Read-only comparison of the nine Partdown 2 gear controls.
use brep_protocol::profile::{Profile, Seg};
use quiddity::kernel::{
    geom::{Curve, Surface},
    read_step,
};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::{env, fs, path::Path};

// Compare only the gear wire, before bores, joins, bolt holes or twist.
fn request(name: &str) -> (String, Profile) {
    let (prefix, side, inner) = match name {
        "spur-pinion" => ("part-gear-spur-pinion-", "a", 0),
        "spur-wheel" => ("part-gear-spur-wheel-", "a", 0),
        "spur-lightened" => ("part-gear-spur-lightened-", "a", 0),
        "helical-left" => ("part-gear-helical-left-", "a", 0),
        "helical-right" => ("part-gear-helical-right-", "a", 0),
        "internal-space" => ("part-gear-internal-", "a", 1),
        "mesh-pinion" => ("part-gears-meshing-pinion-and-wheel-", "a", 0),
        "mesh-wheel" => ("part-gears-meshing-pinion-and-wheel-", "b", 0),
        "mesh-equal" => ("part-gears-meshing-equal-", "a", 0),
        _ => panic!("unlisted control"),
    };
    let ledger = fs::read_to_string("results/cases.csv").unwrap();
    let mut rows = ledger.lines().filter(|row| row.starts_with(prefix));
    let fields: Vec<_> = rows.next().unwrap().split(',').collect();
    assert!(rows.next().is_none());
    let json: Value =
        serde_json::from_slice(&fs::read(format!("results/{}", fields[5])).unwrap()).unwrap();
    let case = json["cases"]
        .as_array()
        .unwrap()
        .iter()
        .find(|c| c["id"] == fields[0])
        .unwrap();
    let mut profile = Profile::from_json(&case[side]["profile"]).unwrap();
    if name == "mesh-equal" {
        let mate = Profile::from_json(&case["b"]["profile"]).unwrap();
        assert!((mate.area() - profile.area()).abs() < 1e-9);
    }
    assert_eq!(profile.loops.len(), inner + 1);
    profile.loops.drain(..inner);
    (fields[0].into(), profile)
}

fn cross(a: [f64; 2], b: [f64; 2]) -> f64 {
    a[0] * b[1] - a[1] * b[0]
}
fn minus(a: [f64; 2], b: [f64; 2]) -> [f64; 2] {
    [a[0] - b[0], a[1] - b[1]]
}

// Signed chord triangle plus the area between chord and segment.
// The conic coefficient is the integral of w*t²/(1-2(1-w)t(1-t))².
fn signed_area(s: &Seg) -> f64 {
    match *s {
        Seg::Line { a, b } => cross(a, b) / 2.,
        Seg::Arc {
            center: c,
            radius: r,
            start,
            sweep: d,
        } => {
            let p = |t: f64| [c[0] + r * t.cos(), c[1] + r * t.sin()];
            (cross(p(start), p(start + d)) + r * r * (d - d.sin())) / 2.
        }
        Seg::Conic { a, b, apex: p, w } => {
            assert!(w > 0. && w < 1.);
            assert!(cross(minus(p, a), minus(b, a)).abs() > 1e-12);
            let h = (1. - w * w).sqrt();
            let k = w * (w.acos() - w * h) / (2. * h.powi(3));
            cross(a, b) / 2. + k * cross(minus(p, a), minus(b, a))
        }
        _ => panic!("unexpected tooth segment"),
    }
}

fn hash(bytes: &[u8]) -> String {
    Sha256::digest(bytes)
        .iter()
        .map(|v| format!("{v:02x}"))
        .collect()
}
fn main() {
    let dir = env::args().nth(1).expect("STEP directory");
    println!(
        "name,id,conics,requested_mm2,measured_mm2,difference_mm2,loop_mm2,lines,circles,min_arc_radius_mm,max_arc_radius_mm,source_sha256,step_sha256"
    );
    for line in include_str!("../pilots/gear-profiles/inputs.tsv").lines() {
        let [name, teeth, module, backlash]: [&str; 4] =
            line.split('\t').collect::<Vec<_>>().try_into().unwrap();
        let src = fs::read_to_string(format!("pilots/gear-profiles/{name}.part")).unwrap();
        assert!(src.starts_with("partdown 2\n"));
        assert!(src.contains(&format!(
            "gear({teeth}, module: {module}, pressure_angle: 20 deg, backlash: {backlash})"
        )));
        assert!(src.contains("stock = extrude(plan, 1)"));
        let data = fs::read(Path::new(&dir).join(format!("{name}.step"))).unwrap();
        let part = read_step(&data).unwrap();
        assert_eq!(part.solids.len(), 1);
        assert!(
            part.unresolved_faces().is_empty()
                && part.solid_is_valid(0)
                && part.solid_is_geometrically_valid(0),
            "{name}"
        );
        let (volume, _) = part.solid_mass(0).unwrap();
        // Independently integrate the exported bottom loop. All its arcs
        // must be concentric root and tip sectors, each shorter than π.
        let n = teeth.parse::<usize>().unwrap();
        let m = module.parse::<f64>().unwrap();
        let pitch = n as f64 * m / 2.;
        let mut bottom = part.faces.iter().filter(|face| {
            matches!(face.surface, Surface::Plane { frame }
                if frame.origin[2].abs() < 1e-9 && frame.z[2].abs() > 0.999999)
        });
        let [rim] = bottom.next().unwrap().loops.as_slice() else {
            panic!("one outer loop expected")
        };
        assert!(bottom.next().is_none());
        let (mut lines, mut circles) = (0, 0);
        let (mut low, mut high) = (f64::INFINITY, 0f64);
        let mut integral = 0.;
        for &(i, forward) in &rim.edges {
            let edge = &part.edges[i];
            let [x, y, z] = edge.start;
            let [u, v, w] = edge.end;
            assert!(z.abs() < 1e-9 && w.abs() < 1e-9);
            let det = x * v - y * u;
            let twice = match edge.curve {
                Curve::Line { .. } => {
                    lines += 1;
                    det
                }
                Curve::Circle { radius, frame } => {
                    assert!(frame.origin.iter().all(|a| a.abs() < 1e-9));
                    assert!(
                        (radius - (pitch - 1.25 * m)).abs() < 1e-9
                            || (radius - (pitch + m)).abs() < 1e-9
                    );
                    circles += 1;
                    low = low.min(radius);
                    high = high.max(radius);
                    let angle = det.atan2(x * u + y * v);
                    assert_eq!(angle > 0., edge.same_sense == (frame.z[2] > 0.));
                    assert!(angle.abs() < std::f64::consts::TAU / n as f64);
                    radius * radius * angle
                }
                _ => panic!("unexpected flank geometry"),
            };
            integral += if forward { twice } else { -twice };
        }
        let section = integral.abs() / 2.;
        assert!(
            (section - volume).abs() < 1e-8,
            "{name}: {section} {volume}"
        );
        assert_eq!(circles, 2 * n);
        let (id, profile) = request(name);
        let expected = profile.area().abs();
        let direct = profile.loops[0].iter().map(signed_area).sum::<f64>().abs();
        assert!(
            (direct - expected).abs() < 1e-9,
            "{name} {direct} {expected}"
        );
        let count = profile.loops[0]
            .iter()
            .filter(|s| matches!(s, Seg::Conic { .. }))
            .count();
        let delta = volume - expected;
        println!(
            "{name},{id},{count},{expected},{volume},{delta},{section},{lines},{circles},{low},{high},{},{}",
            hash(src.as_bytes()),
            hash(&data)
        );
    }
}

#[test]
fn recorded_sections_match_requests_and_both_readers() {
    use std::collections::BTreeSet;
    let dir = Path::new("pilots/gear-profiles");
    let measured = fs::read_to_string(dir.join("measured.csv")).unwrap();
    let second = fs::read_to_string(dir.join("occt.csv")).unwrap();
    let mut names = BTreeSet::new();
    let mut ids = BTreeSet::new();
    assert_eq!(measured.lines().count(), 10);
    assert_eq!(second.lines().count(), 10);
    for (row, check) in measured.lines().skip(1).zip(second.lines().skip(1)) {
        let [
            name,
            id,
            count,
            area,
            volume,
            delta,
            rim,
            _,
            _,
            _,
            _,
            source,
            step,
        ]: [&str; 13] = row.split(',').collect::<Vec<_>>().try_into().unwrap();
        let [control, digest, version, valid, occt]: [&str; 5] =
            check.split(',').collect::<Vec<_>>().try_into().unwrap();
        assert!(names.insert(name));
        ids.insert(id);
        assert_eq!(
            source,
            hash(&fs::read(dir.join(format!("{name}.part"))).unwrap())
        );
        assert_eq!(
            [control, digest, version, valid],
            [name, step, "OCCT 7.8.1", "valid"]
        );
        let (case, profile) = request(name);
        assert_eq!(case, id);
        let expected = profile.loops[0].iter().map(signed_area).sum::<f64>().abs();
        let n = profile.loops[0]
            .iter()
            .filter(|s| matches!(s, Seg::Conic { .. }))
            .count();
        assert_eq!(n, count.parse::<usize>().unwrap());
        let number = |s: &str| s.parse::<f64>().unwrap();
        assert!((expected - number(area)).abs() < 1e-9);
        assert!((number(volume) - number(rim)).abs() < 1e-8);
        assert!((number(volume) - number(occt)).abs() < 1e-8);
        assert_eq!(number(volume) - number(area), number(delta));
        assert!(number(delta) < -0.1);
    }
    assert_eq!(ids.len(), 8);
}
