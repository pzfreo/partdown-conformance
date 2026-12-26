//! Check isolated display meshes on recorded STEP bytes, without changing the meshes.
use quiddity::kernel::{geom::Surface, read_step};
use sha2::{Digest, Sha256};
use std::{env, fs, path::PathBuf};

fn digest(bytes: &[u8]) -> String {
    Sha256::digest(bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect()
}

fn main() {
    println!(
        "id,step_sha256,chord_mm,angular_rad,triangles,converged,max_sample_deviation_mm,opposed_normals"
    );
    for dir in env::args_os().skip(1).map(PathBuf::from) {
        let report: serde_json::Value =
            serde_json::from_slice(&fs::read(dir.join("report.json")).unwrap()).unwrap();
        for (i, c) in report["cases"].as_array().unwrap().iter().enumerate() {
            let id = c["id"].as_str().unwrap();
            let paths: Vec<_> = fs::read_dir(dir.join("session-1"))
                .unwrap()
                .map(|p| p.unwrap().path().join(format!("{i:05}/0001")))
                .filter(|p| p.exists())
                .collect();
            assert_eq!(paths.len(), 1);
            let bytes = fs::read(paths[0].join("output.step")).unwrap();
            let hash = digest(&bytes);
            let source = fs::read(paths[0].join("input.part")).unwrap();
            let row = format!("{id},a,{},{hash}", digest(&source));
            assert!(
                include_str!("../results/measurement-inputs.csv")
                    .lines()
                    .any(|r| r == row)
            );
            if c["test"] != "queries/display-of-a-sphere" {
                continue;
            }
            let p = read_step(&bytes).unwrap();
            assert_eq!(p.faces.len(), 1);
            assert!(matches!(p.faces[0].surface, Surface::Sphere { .. }));
            let mut accepted = false;
            let mut m = p.mesh(0.01, 0.15).remove(0).unwrap();
            for (t, a) in [(0.01, 0.15), (0.005, 0.15), (0.0025, 0.15)] {
                if t < 0.01 {
                    m = p.triangulate_for_deviation(0, t, a).unwrap();
                }
                use quiddity::kernel::geom::{cross, dot, sub};
                let bad = m
                    .triangles
                    .iter()
                    .map(|tri| {
                        let [x, y, z] = tri.map(|j| m.points[j]);
                        let normal = cross(sub(y, x), sub(z, x));
                        tri.iter()
                            .filter(|&&j| {
                                let (u, v) = m.uv[j];
                                dot(normal, p.face_normal(0, u, v).unwrap()) <= 0.
                            })
                            .count()
                    })
                    .sum::<usize>();
                let deviation = p.mesh_deviation(0, &m).unwrap().max();
                println!(
                    "{id},{hash},{t},{a},{},{},{deviation},{bad}",
                    m.triangles.len(),
                    m.converged
                );
                if m.converged && deviation <= 0.01 && bad == 0 {
                    accepted = true;
                    break;
                }
            }
            assert!(accepted);
        }
    }
}
