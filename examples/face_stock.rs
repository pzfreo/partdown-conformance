//! Read-only checks of Partdown 2 stock for incomplete face edits.
use quiddity::kernel::{
    classify::{Classifier, State},
    geom::{Curve, dist},
    read_step,
};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::{collections::BTreeSet, env, fs, path::PathBuf};

fn hash(bytes: &[u8]) -> String {
    Sha256::digest(bytes)
        .iter()
        .map(|v| format!("{v:02x}"))
        .collect()
}
// Distance to the bounded segment, including its endpoints.
fn segment_distance(p: [f64; 3], a: [f64; 3], b: [f64; 3]) -> f64 {
    let delta: [f64; 3] = std::array::from_fn(|i| b[i] - a[i]);
    let norm2 = delta.iter().map(|v| v * v).sum::<f64>();
    assert!(norm2 > 0.);
    let t = (delta
        .iter()
        .enumerate()
        .map(|(i, v)| v * (p[i] - a[i]))
        .sum::<f64>()
        / norm2)
        .clamp(0., 1.);
    dist(p, std::array::from_fn(|i| a[i] + t * delta[i]))
}
fn main() {
    let finish = env::args().nth(2).as_deref() == Some("--finishes");
    let dir = PathBuf::from(env::args_os().nth(1).expect("recording directory"));
    let binary = fs::read_to_string(dir.join("cli.sha256")).unwrap();
    assert_eq!(
        binary.trim(),
        "b3bc084a53d772f301a624726a04931e99ab3a4b01e6e5d6baa957657dfebaba"
    );
    let inputs = fs::read_to_string(dir.join("inputs.sha256")).unwrap();
    let ledger = include_str!("../results/cases.csv");
    let mut seen = BTreeSet::new();
    let curved = env::args().nth(3).as_deref() == Some("--rim");
    let suffix = if curved {
        ",role,entity,reference"
    } else if finish {
        ",role,entity"
    } else {
        ""
    };
    println!(
        "id,record,stock,source_sha256,step_sha256,volume,area,witness,x,y,z,state,hits,min_distance{suffix}"
    );
    for input in inputs.lines() {
        let (sha, path) = input.split_once("  ").unwrap();
        let id = path
            .strip_prefix("suite/cases/")
            .unwrap()
            .strip_suffix("/base.part")
            .unwrap();
        assert!(seen.insert(id));
        assert_eq!(hash(&fs::read(path).unwrap()), sha);
        let fields: Vec<_> = ledger
            .lines()
            .find(|row| row.starts_with(&format!("{id},")))
            .unwrap()
            .split(',')
            .collect();
        let op = fields[9];
        if finish {
            assert!(matches!(
                op,
                "fillet_radii"
                    | "fillet_faces"
                    | "fillet_variable"
                    | "fillet_g2"
                    | "fillet_conic"
                    | "fillet_setback"
                    | "fillet_setback_g2"
                    | "full_round"
                    | "chamfer_two"
                    | "chamfer_distances"
            ));
        } else {
            assert!(matches!(op, "delete_faces" | "move_faces" | "thicken"));
        }
        assert_eq!(fields[4], "B - No public evidence either way");
        let file = fields[5];
        let report: Value =
            serde_json::from_slice(&fs::read(format!("results/{file}")).unwrap()).unwrap();
        let case = report["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|c| c["id"] == id)
            .unwrap();
        assert_eq!(case["feature"]["act"], fields[9]);
        let stock = case["a"]["kind"].as_str().unwrap();
        let points: Vec<[f64; 3]> =
            serde_json::from_value(case["feature"]["points"].clone()).unwrap();
        assert!(!points.is_empty());
        let bytes = fs::read(dir.join(format!("{id}.step"))).unwrap();
        let step = hash(&bytes);
        let part = read_step(&bytes).unwrap();
        assert_eq!(part.solids.len(), 1, "{id}");
        assert!(
            part.solid_is_valid(0)
                && part.solid_is_geometrically_valid(0)
                && part.unresolved_faces().is_empty(),
            "{id}"
        );
        let (v, a) = match part.solid_mass(0) {
            Some((v, a)) => {
                assert!(v > 0. && a > 0.);
                (v.to_string(), a.to_string())
            }
            None if curved && fields[8] == "chamfer-spheroid-cap-rim" => {
                ("missing".to_string(), "missing".to_string())
            }
            None => panic!("{id} no mass"),
        };
        let classifier = Classifier::new(&part);
        let mut edges = BTreeSet::new();
        let mut faces = Vec::new();
        let mut first_edge = None;
        for (k, p) in points.into_iter().enumerate() {
            let [x, y, z] = p;
            let state = classifier.classify(p);
            let mut reference = "-";
            let mut hits = 0;
            let mut min = f64::INFINITY;
            let mut entity = usize::MAX;
            let role = match (op, k) {
                ("fillet_variable", 1) => "endpoint",
                ("chamfer_two", 1) | ("fillet_faces" | "full_round", _) => "face",
                _ if finish => "edge",
                _ => "face",
            };
            if role == "endpoint" {
                let index: usize = first_edge.unwrap();
                let edge = &part.edges[index];
                for (i, q) in [edge.start, edge.end].into_iter().enumerate() {
                    let d = dist(p, q);
                    if d <= 1e-6 {
                        hits += 1;
                        entity = i;
                    }
                    min = min.min(d);
                }
            } else if role == "edge" {
                for (i, e) in part.edges.iter().enumerate() {
                    let d = match &e.curve {
                        Curve::Line { .. } => segment_distance(p, e.start, e.end),
                        curve @ (Curve::Circle { .. } | Curve::Ellipse { .. }) => {
                            // Orient the trim in increasing parameter order, including seams.
                            let (a, b) = if e.same_sense {
                                (e.start, e.end)
                            } else {
                                (e.end, e.start)
                            };
                            let start = curve.parameter(a);
                            let period = curve.period().unwrap();
                            let t = curve.parameter(p);
                            let span = (curve.parameter(b) - start).rem_euclid(period);
                            let mut d = dist(p, a).min(dist(p, b));
                            if e.vertices.0 == e.vertices.1
                                || (t - start).rem_euclid(period) <= span
                            {
                                d = d.min(dist(p, curve.value(t)));
                            }
                            d
                        }
                        Curve::Nurbs(n) => {
                            assert_eq!((n.degree(), n.control_points().len()), (2, 3));
                            let (lo, hi) = n.domain();
                            let (a, b) = if e.same_sense {
                                (e.start, e.end)
                            } else {
                                (e.end, e.start)
                            };
                            assert!(
                                dist(a, e.curve.value(lo)) <= 1e-6
                                    && dist(b, e.curve.value(hi)) <= 1e-6
                            );
                            dist(p, e.curve.value(e.curve.parameter(p).clamp(lo, hi)))
                        }
                        _ => panic!("{id} unsupported trim"),
                    };
                    if d <= 1e-6 {
                        hits += 1;
                        entity = i;
                    }
                    min = min.min(d);
                }
                assert_eq!(hits, 1, "{id} edge {k}");
                assert!(edges.insert(entity), "{id} repeated edge");
                if k == 0 {
                    first_edge = Some(entity)
                }
            } else {
                for (i, f) in part.faces.iter().enumerate() {
                    let Some((u, w)) = f.surface.parameters(p, None) else {
                        continue;
                    };
                    if !part.domain(i).unwrap().contains(u, w) {
                        continue;
                    }
                    let d = dist(f.surface.value(u, w), p);
                    if d <= 1e-6 {
                        entity = i;
                        hits += 1
                    }
                    min = min.min(d);
                }
                if finish {
                    assert_eq!(hits, 1, "{id} face {k}");
                    assert!(!faces.contains(&entity), "{id} repeated face");
                    faces.push(entity);
                    if op == "chamfer_two" {
                        let selected = first_edge.unwrap();
                        let boundary = part.face_edges(entity);
                        if boundary.contains(&selected) {
                            reference = "direct";
                        } else {
                            assert!(
                                curved && fields[8] == "chamfer-two-elliptic-drum" && z == 4.,
                                "{id} nonincident reference"
                            );
                            // The exported planar top cap bounds the whole rim.
                            let caps: Vec<_> = (0..part.faces.len())
                                .map(|i| part.face_edges(i))
                                .filter(|es| {
                                    es.len() == 4
                                        && es.contains(&selected)
                                        && es.iter().all(|&i| {
                                            let e = &part.edges[i];
                                            matches!(e.curve, Curve::Nurbs(_))
                                                && (e.start[2] - 8.).abs() < 1e-6
                                                && (e.end[2] - 8.).abs() < 1e-6
                                        })
                                })
                                .collect();
                            assert_eq!(caps.len(), 1);
                            assert_eq!(caps[0].iter().filter(|e| boundary.contains(e)).count(), 1);
                            reference = "other_quarter";
                        }
                    }
                }
            }
            let suffix = if curved {
                format!(",{role},{entity},{reference}")
            } else if finish {
                format!(",{role},{entity}")
            } else {
                String::new()
            };
            println!(
                "{id},{file},{stock},{sha},{step},{v},{a},{k},{x},{y},{z},{state:?},{hits},{min:e}{suffix}"
            );
            if hits != 1 || state != State::On {
                eprintln!("{id} witness {k}: {state:?} {hits} hits {min:e}")
            }
        }
        // These are properties of the selected inputs, not generic requirements on an edit.
        let adjacent = |i: usize, j: usize| {
            let a = part.face_edges(faces[i]);
            let b = part.face_edges(faces[j]);
            a.iter().any(|e| b.contains(e))
        };
        match op {
            "full_round" => assert!(adjacent(0, 1) && adjacent(1, 2) && !adjacent(0, 2), "{id}"),
            "fillet_faces" => assert!(!adjacent(0, 1), "{id}"),
            "fillet_setback" | "fillet_setback_g2" | "chamfer_distances" | "fillet_radii"
                if stock == "box" =>
            {
                assert_eq!(edges.len(), 3);
                let (u, v) = part.edges[first_edge.unwrap()].vertices;
                assert!(
                    [u, v].into_iter().any(|vertex| edges.iter().all(|&index| {
                        let (a, b) = part.edges[index].vertices;
                        a == vertex || b == vertex
                    })),
                    "{id} missing shared corner"
                );
            }
            _ => {}
        }
    }
}
