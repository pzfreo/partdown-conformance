//! Read-only diagnostics. Report the unmodified Quiddity curves and
//! nearest other endpoint distances before Springcraft attempts chaining.
use brep_conformance::{
    generate,
    run::{SAME, chained},
};
use quiddity::kernel::{geom::dist, hlr, read_step};
use sha2::{Digest, Sha256};
use std::{env, fs, path::Path};
fn main() {
    let cases = generate::cases(1);
    println!(
        "id,step_sha256,origin,normal,pieces,closed_loops,total_length_mm,max_plane_error_mm,isolated_ends,max_nearest_end_mm"
    );
    for arg in env::args().skip(1) {
        let dir = Path::new(&arg);
        let ids = fs::read_to_string(dir.join("order.ids")).unwrap();
        for (i, id) in ids.lines().enumerate() {
            let case = cases.iter().find(|c| c.id == id).unwrap();
            let Some(s) = &case.exact.section else {
                continue;
            };
            let files: Vec<_> = fs::read_dir(dir.join("session-1"))
                .unwrap()
                .map(|p| p.unwrap().path().join(format!("{i:05}/0001/output.step")))
                .filter(|p| p.is_file())
                .collect();
            assert_eq!(files.len(), 1);
            let bytes = fs::read(&files[0]).unwrap();
            let hash: String = Sha256::digest(&bytes)
                .iter()
                .map(|x| format!("{x:02x}"))
                .collect();
            let p = read_step(&bytes).unwrap();
            let plane = hlr::Plane::new(s.origin, s.normal).unwrap();
            let curves = hlr::section(&p, &plane).unwrap();
            let total: f64 = curves
                .iter()
                .flat_map(|c| c.windows(2))
                .map(|a| dist(a[0], a[1]))
                .fold(0.0, |a, b| a + b);
            let deviation = curves
                .iter()
                .flatten()
                .map(|&q| plane.distance(q).abs())
                .reduce(f64::max);
            let ends: Vec<_> = curves.iter().flat_map(|c| [c[0], c[c.len() - 1]]).collect();
            let gaps: Vec<_> = ends
                .iter()
                .enumerate()
                .map(|(i, &x)| {
                    ends.iter()
                        .enumerate()
                        .filter(|(j, _)| i != *j)
                        .map(|(_, &y)| dist(x, y))
                        .reduce(f64::min)
                        .unwrap()
                })
                .collect();
            let isolated = gaps.iter().filter(|&&x| x > SAME).count();
            let show = |x: Option<f64>| x.map(|v| v.to_string()).unwrap_or_default();
            let xyz = |p: [f64; 3]| p.map(|v| v.to_string()).join(" ");
            let loops = chained(curves.clone())
                .map(|v| v.len().to_string())
                .unwrap_or_else(|_| "open".into());
            println!(
                "{id},{hash},{},{},{},{loops},{total},{},{isolated},{}",
                xyz(s.origin),
                xyz(s.normal),
                curves.len(),
                show(deviation),
                show(gaps.into_iter().reduce(f64::max))
            );
        }
    }
}
