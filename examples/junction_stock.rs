//! Read the STEP exports and original Springcraft feature or one-act chain.
use brep_conformance::generate::{Step, cases};
use quiddity::kernel::{classify::Classifier, geom::dist, read_step, sampling::edge_interval};
use serde_json::json;
use sha2::{Digest, Sha256};
use std::{env, fs, path::PathBuf};
fn main() {
    let dir = PathBuf::from(env::args_os().nth(1).unwrap());
    assert_eq!(
        fs::read_to_string(dir.join("cli.sha256")).unwrap().trim(),
        "b3bc084a53d772f301a624726a04931e99ab3a4b01e6e5d6baa957657dfebaba"
    );
    let inputs = cases(1);
    for line in fs::read_to_string(dir.join("inputs.sha256"))
        .unwrap()
        .lines()
    {
        let (sha, path) = line.split_once("  ").unwrap();
        let id = path
            .strip_prefix("suite/cases/")
            .unwrap()
            .strip_suffix("/base.part")
            .unwrap();
        assert_eq!(sha, hash(&fs::read(path).unwrap()));
        let c = inputs.iter().find(|c| c.id == id).unwrap();
        let f = match (&c.feature, c.exact.chain.as_deref()) {
            (Some(f), None) | (None, Some([Step::Act(f)])) => f,
            _ => panic!("{id}"),
        };
        let op = f.act.word();
        let bytes = fs::read(dir.join(format!("{id}.step"))).unwrap();
        let part = read_step(&bytes).unwrap();
        let classifier = Classifier::new(&part);
        let mut points: Vec<serde_json::Value> = vec![];
        for (j, &p) in f.points.iter().enumerate() {
            let role = match (op, j) {
                ("chamfer_two", 1) => "face",
                ("fillet_variable", 1) => "from",
                _ => "edge",
            };
            let mut hits = vec![];
            let mut min = f64::INFINITY;
            if role == "face" {
                for (i, face) in part.faces.iter().enumerate() {
                    let Some((u, v)) = face.surface.parameters(p, None) else {
                        continue;
                    };
                    if !part.domain(i).is_some_and(|d| d.contains(u, v)) {
                        continue;
                    }
                    let d = dist(p, face.surface.value(u, v));
                    min = min.min(d);
                    if d <= 1e-6 {
                        hits.push(i)
                    }
                }
            } else {
                for (i, e) in part.edges.iter().enumerate() {
                    let d = edge_distance(e, p);
                    min = min.min(d);
                    if d <= 1e-6 {
                        hits.push(i)
                    }
                }
            }
            let mut boundary = None;
            if role == "face" && hits.is_empty() {
                for (i, e) in part.edges.iter().enumerate() {
                    let d = edge_distance(e, p);
                    if d <= 1e-6 {
                        boundary = Some(i);
                        min = min.min(d);
                        hits.extend_from_slice(&part.edge_faces()[i]);
                    }
                }
                hits.sort_unstable();
                hits.dedup();
            }
            let endpoint = if role == "from" {
                let e = &part.edges[points[0]["hits"][0].as_u64().unwrap() as usize];
                Some(dist(p, e.start).min(dist(p, e.end)))
            } else {
                None
            };
            points.push(json!({"boundary":boundary,"endpoint":endpoint,"p":p,"role":role,"state":format!("{:?}",classifier.classify(p)),"hits":hits,"distance":min}));
        }
        let incident = if op == "chamfer_two" {
            let edge = points[0]["hits"].as_array().unwrap();
            Some(points[1]["hits"].as_array().unwrap().iter().any(|i| {
                part.face_edges(i.as_u64().unwrap() as usize)
                    .iter()
                    .any(|e| edge.contains(&json!(e)))
            }))
        } else {
            None
        };
        let valid = part.solids.len() == 1
            && part.solid_is_valid(0)
            && part.solid_is_geometrically_valid(0)
            && part.unresolved_faces().is_empty();
        println!(
            "{}",
            json!({"id":id,"op":op,"refusal":c.refuse,"size":f.size,"radii":f.radii,"source":sha,"step":hash(&bytes),"valid":valid,"mass":part.solid_mass(0),"points":points,"incident":incident})
        );
    }
}
fn hash(bytes: &[u8]) -> String {
    Sha256::digest(bytes)
        .iter()
        .map(|v| format!("{v:02x}"))
        .collect()
}

fn edge_distance(e: &quiddity::kernel::brep::Edge, p: [f64; 3]) -> f64 {
    let curve = &e.curve;
    let (a, b) = edge_interval(
        curve,
        e.start,
        e.end,
        e.same_sense,
        e.vertices.0 == e.vertices.1,
    );
    let lo = a.min(b);
    let t = curve.parameter(p);
    let t = curve
        .period()
        .map_or(t, |period| lo + (t - lo).rem_euclid(period));
    let mut d = dist(p, e.start).min(dist(p, e.end));
    if t <= a.max(b) && t >= lo {
        d = d.min(dist(p, curve.value(t)))
    }
    d
}
