//! Confirm both poses separately using only Quiddity on unchanged PartUp exports.
use brep_conformance::{
    generate::{self, Step},
    run::TOLERANCE,
};
use quiddity::kernel::{geom::dist, read_step};
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, env, fs, path::Path};
fn main() {
    let cases: BTreeMap<_, _> = generate::cases(1)
        .into_iter()
        .filter(|c| c.family == "chain-move-and-back")
        .map(|c| (c.id, c.exact.chain.unwrap()))
        .collect();
    println!("id,call,step_sha256,volume,area,cx,cy,cz,centroid_error_mm");
    for dir in env::args().skip(1) {
        let root = Path::new(&dir);
        let mut sessions = fs::read_dir(root.join("session-1")).unwrap();
        let session = sessions.next().unwrap().unwrap().path();
        assert!(sessions.next().is_none());
        for (i, id) in fs::read_to_string(root.join("order.ids"))
            .unwrap()
            .lines()
            .enumerate()
        {
            let Some(steps) = cases.get(id) else { continue };
            let mut previous = None;
            let mut initial = None;
            let mut centroid = [0.; 3];
            for k in 0..=steps.len() {
                let folder = session.join(format!("{i:05}/{:04}", k + 1));
                if let Some(bytes) = previous {
                    assert!(bytes == fs::read(folder.join("input.step")).unwrap());
                }
                let bytes = fs::read(folder.join("output.step")).unwrap();
                let hash: String = Sha256::digest(&bytes)
                    .iter()
                    .map(|b| format!("{b:02x}"))
                    .collect();
                let q = read_step(&bytes).unwrap();
                assert_eq!(q.solids.len(), 1);
                assert!(q.solid_is_valid(0));
                let (v, a) = q.solid_mass(0).unwrap();
                let (_, p) = q.volume_centroid().unwrap();
                let expected = if k == 0 {
                    initial = Some((v, a, p));
                    p
                } else {
                    let Step::Move(m) = steps[k - 1] else {
                        panic!()
                    };
                    let (v0, a0, p0) = initial.unwrap();
                    assert!((v0 - v).abs() <= TOLERANCE && (a0 - a).abs() <= TOLERANCE);
                    if k == 1 {
                        assert!(dist(p0, p) > TOLERANCE)
                    } else {
                        assert!(dist(p0, p) <= TOLERANCE)
                    }
                    m.map(|r| r[3] + (0..3).map(|j| r[j] * centroid[j]).sum::<f64>())
                };
                let error = dist(p, expected);
                println!(
                    "{id},{:04},{hash},{v},{a},{},{},{},{error}",
                    k + 1,
                    p[0],
                    p[1],
                    p[2]
                );
                assert!(error <= TOLERANCE);
                centroid = p;
                previous = Some(bytes);
            }
        }
    }
}
