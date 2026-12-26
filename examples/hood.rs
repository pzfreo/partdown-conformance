//! Measurement of the four relevant planes on the pinned published hood.
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, env, fs};

fn main() {
    let path = env::args().nth(1).expect("expected hood.step");
    let text = fs::read_to_string(path).unwrap();
    let sha: String = Sha256::digest(text.as_bytes())
        .iter()
        .map(|x| format!("{x:02x}"))
        .collect();
    assert_eq!(
        sha,
        "41eb7f3b44e196dcbc0172358325bec395e80e7d45b03ec0c767b658ec8f4f8e"
    );
    let e: BTreeMap<usize, _> = text
        .lines()
        .filter_map(|l| l.strip_prefix('#')?.split_once('='))
        .map(|(k, v)| (k.parse().unwrap(), v))
        .collect();
    let refs = |k: usize| {
        e[&k]
            .split('#')
            .skip(1)
            .map(|r| {
                r.split(|c: char| !c.is_ascii_digit())
                    .next()
                    .unwrap()
                    .parse::<usize>()
                    .unwrap()
            })
            .collect::<Vec<_>>()
    };
    let point = |k: usize| -> [f64; 3] {
        e[&k]
            .split_once("',(")
            .unwrap()
            .1
            .strip_suffix("));")
            .unwrap()
            .split(',')
            .map(|s| s.parse().unwrap())
            .collect::<Vec<_>>()
            .try_into()
            .unwrap()
    };
    assert!(e[&9].contains("SI_UNIT(.MILLI.,.METRE.)"));
    println!("face,plane,side,tilt_degrees,x_at_z26_mm,dx_dz,normal_wall_mm");
    for (outer, inner, sign) in [(6289, 5873, -1.), (6309, 5810, 1.)] {
        let mut offsets = vec![];
        for face in [outer, inner] {
            assert!(refs(7121).contains(&face));
            assert_eq!(e[&face].ends_with(",.T.);"), face == outer);
            let plane = *refs(face).last().unwrap();
            assert!(e[&plane].starts_with("PLANE("));
            let frame = refs(refs(plane)[0]);
            let [x, _, z] = point(frame[0]);
            let [nx, ny, nz] = point(frame[1]);
            assert_eq!(ny, 0.);
            assert!((nx.hypot(nz) - 1.).abs() < 1e-14);
            let slope = -nz / nx;
            let tilt = (-sign * slope).atan().to_degrees();
            let intercept = x + (26. - z) * slope;
            offsets.push(nx * intercept);
            let thickness = offsets[0] - offsets.last().unwrap();
            assert!((tilt - 7.).abs() < 1e-12);
            if face == outer {
                assert!((intercept - sign * 55.).abs() < 1e-12);
            } else {
                assert!((thickness - 3.6).abs() < 1e-12);
            }
            println!(
                "{face},{plane},{},{tilt:.10},{intercept:.12},{slope:.12},{thickness:.10}",
                if face == outer { "outer" } else { "inner" }
            );
        }
    }
}
