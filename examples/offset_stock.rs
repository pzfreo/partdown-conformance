//! Read-only mass and reference checks before pending offsets and drafts.
//! Never invokes the Springcraft judge or constructs an edited solid.
use brep_conformance::generate::cases;
use brep_protocol::model::Shape;
use quiddity::kernel::{classify::Classifier, geom::dist, read_step};
use serde_json::json;
use sha2::{Digest, Sha256};
use std::{collections::BTreeSet, env, fs, path::PathBuf};
fn main() {
    let mut args = env::args_os().skip(1);
    let ids = fs::read_to_string(args.next().unwrap()).unwrap();
    let mut selected = ids.lines().collect::<BTreeSet<_>>();
    assert_eq!(selected.len(), ids.lines().count());
    let dir = args.next().map(PathBuf::from);
    for c in cases(1) {
        if !selected.remove(c.id.as_str()) {
            continue;
        }
        let Shape::Prim(a) = &c.a else {
            panic!("{}", c.id)
        };
        let Some(folder) = &dir else {
            println!("{}", json!([c.id, a.to_json(), a.volume(), a.area()]));
            continue;
        };
        let bytes = fs::read(folder.join(format!("{}.step", c.id))).unwrap();
        let part = read_step(&bytes).unwrap();
        let valid = part.solids.len() == 1
            && part.solid_is_valid(0)
            && part.solid_is_geometrically_valid(0)
            && part.unresolved_faces().is_empty();
        let mass = if valid { part.solid_mass(0) } else { None };
        let mut witnesses = vec![];
        if let Some(feature) = &c.feature {
            let classifier = Classifier::new(&part);
            for &p in &feature.points {
                let mut hits = vec![];
                for (i, f) in part.faces.iter().enumerate() {
                    let Some((u, v)) = f.surface.parameters(p, None) else {
                        continue;
                    };
                    let d = dist(f.surface.value(u, v), p);
                    if d <= 1e-6 && part.domain(i).unwrap().contains(u, v) {
                        hits.push((i, d));
                    }
                }
                witnesses.push(json!([p, format!("{:?}", classifier.classify(p)), hits]));
            }
        }
        println!(
            "{}",
            json!([
                c.id,
                Sha256::digest(&bytes)
                    .iter()
                    .map(|v| format!("{v:02x}"))
                    .collect::<String>(),
                valid,
                mass,
                witnesses
            ])
        );
    }
    assert!(selected.is_empty());
}
