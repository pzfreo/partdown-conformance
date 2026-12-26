//! Measure only PartUp's nine qualified-hole controls. No judge calls.
use quiddity::kernel::{
    classify::{Classifier, State},
    read_step,
};
use sha2::{Digest, Sha256};
use std::{env, f64::consts::PI, fs, path::PathBuf};

fn hash(bytes: Vec<u8>) -> String {
    Sha256::digest(bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect()
}

fn main() {
    let root = PathBuf::from(env::args_os().nth(1).expect("STEP directory"));
    println!("control,source_sha256,step_sha256,volume,area,x,y,z,side_probes");
    for kind in ["top", "bottom", "sink"] {
        for i in 1..=3 {
            let name = format!("{kind}-{i}");
            let source = fs::read(format!("pilots/v3/qualified-hole/{name}.part")).unwrap();
            let bytes = fs::read(root.join(format!("{name}.step"))).unwrap();
            let part = read_step(&bytes).unwrap();
            assert_eq!(part.solids.len(), 1);
            assert!(part.solid_is_valid(0) && part.solid_is_geometrically_valid(0));
            assert!(part.unresolved_faces().is_empty());
            let (v, a) = part.solid_mass(0).unwrap();
            let (mass, [x, y, z]) = part.volume_centroid().unwrap();
            let t = f64::from(i);
            let top = kind == "top";
            let n = if top { 1. } else { 2. };
            // Extra volume, first Z moment and net surface change per hole, divided by pi.
            let (extra, moment, change) = if kind == "sink" {
                (20. / 3., 4., 2. + 4. * 8f64.sqrt())
            } else {
                (
                    8. * t,
                    8. * t * if top { 8. - t / 2. } else { t / 2. },
                    14. + 4. * t,
                )
            };
            let removed = (8. + extra) * PI;
            let want = 3456. - n * removed;
            let shift = if top { -removed / want } else { 0. };
            let cz = (3456. * 4. - n * PI * (32. + moment)) / want;
            let checks = [
                (v, want),
                (mass, want),
                (a, 1536. + n * PI * change),
                (x, 5. * shift),
                (y, t * shift),
                (z, cz),
            ];
            for (got, expected) in checks {
                assert!(
                    (got - expected).abs() < 1e-7,
                    "{name} got {got} expected {expected}"
                );
            }
            let reader = Classifier::new(&part);
            let mut count = 0;
            for sign in [1., -1.] {
                if top && sign < 0. {
                    continue;
                }
                let cx = sign * 5.;
                let cy = if top { t } else { -sign * t };
                let entry = if top { 7.75 } else { 0.25 };
                for (point, state) in [
                    ([cx, cy, 4.], State::Out),
                    ([cx, -cy, 4.], State::In),
                    ([cx + 2., cy, entry], State::Out),
                    ([cx + 2., cy, 8. - entry], State::In),
                ] {
                    let observed = reader.classify(point);
                    assert_eq!(observed, state, "{name} {point:?}");
                    count += 1;
                }
            }
            println!(
                "{name},{},{},{v},{a},{x},{y},{z},{count}",
                hash(source),
                hash(bytes)
            );
        }
    }
}
