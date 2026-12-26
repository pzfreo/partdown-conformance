//! Diagnose Q7 at Springcraft's exact outline points on the archived loft exports.
use brep_conformance::{generate, run::TOLERANCE};
use quiddity::kernel::{geom::dist, read_step};
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, env, fs, path::Path};

fn main() {
    let mut cases: BTreeMap<_, _> = generate::cases(1)
        .into_iter()
        .filter(|c| c.family == "lofts-smooth")
        .map(|c| (c.id, c.exact.loft.unwrap().outline))
        .collect();
    // By default require every smooth loft. For a pilot require exactly
    // the named lofts, including any that a recording might have omitted.
    let mut args = env::args().skip(1).peekable();
    if args.peek().is_some_and(|arg| arg == "--selection") {
        args.next();
        let ids = fs::read_to_string(args.next().expect("selection file")).unwrap();
        let mut selected = BTreeMap::new();
        for id in ids.lines() {
            let entry = cases.remove_entry(id).expect("unknown or repeated loft ID");
            selected.insert(entry.0, entry.1);
        }
        assert!(!selected.is_empty());
        cases = selected;
    }
    println!(
        "id,step_sha256,outline_points,max_edge_gap_mm,max_face_gap_mm,min_normal_change,max_normal_change"
    );
    for dir in args {
        let root = Path::new(&dir);
        let mut sessions = fs::read_dir(root.join("session-1")).unwrap();
        let session = sessions.next().unwrap().unwrap().path();
        assert!(sessions.next().is_none());
        for (i, id) in fs::read_to_string(root.join("order.ids"))
            .unwrap()
            .lines()
            .enumerate()
        {
            if !id.starts_with("lofts-smooth-") {
                continue;
            }
            let points = cases
                .remove(id)
                .unwrap_or_else(|| panic!("unexpected or repeated recorded loft {id}"));
            let folder = session.join(format!("{i:05}/0001"));
            assert_eq!(
                fs::read(folder.join("input.part")).unwrap(),
                fs::read(format!("suite/cases/{id}/loft.part")).unwrap()
            );
            let bytes = fs::read(folder.join("output.step")).unwrap();
            let hash: String = Sha256::digest(&bytes)
                .iter()
                .map(|b| format!("{b:02x}"))
                .collect();
            let part = read_step(&bytes).unwrap();
            let mut edge_gap = 0f64;
            let mut face_gap = 0f64;
            let mut low = f64::INFINITY;
            let mut high = 0f64;
            for &p in &points {
                let (edge, d) = part
                    .edges
                    .iter()
                    .enumerate()
                    .filter(|(_, e)| e.vertices.0 == e.vertices.1)
                    .map(|(k, e)| (k, dist(p, e.curve.value(e.curve.parameter(p)))))
                    .min_by(|a, b| a.1.total_cmp(&b.1))
                    .unwrap();
                edge_gap = edge_gap.max(d);
                let normals: Vec<_> = part
                    .faces
                    .iter()
                    .enumerate()
                    .filter(|(k, _)| part.face_edges(*k).contains(&edge))
                    .map(|(k, f)| {
                        let (u, v) = f.surface.parameters(p, None).unwrap();
                        let gap = dist(p, f.surface.value(u, v));
                        assert!(gap.is_finite());
                        face_gap = face_gap.max(gap);
                        part.face_normal(k, u, v).unwrap()
                    })
                    .collect();
                assert_eq!(normals.len(), 2);
                let change = dist(normals[0], normals[1]);
                assert!(change.is_finite());
                low = low.min(change);
                high = high.max(change);
            }
            println!(
                "{id},{hash},{},{edge_gap},{face_gap},{low},{high}",
                points.len()
            );
            assert!(
                edge_gap <= TOLERANCE && face_gap <= TOLERANCE && low > TOLERANCE,
                "{id}"
            );
        }
    }
    assert!(cases.is_empty());
}
