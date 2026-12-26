//! Locate missing measurements on hash-checked exports, without scoring them.
use quiddity::kernel::read_step;
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, env, fs, path::Path};

fn main() {
    let mut files = BTreeMap::new();
    for dir in env::args().skip(1) {
        let root = Path::new(&dir);
        let mut sessions = fs::read_dir(root.join("session-1")).unwrap();
        let path = sessions.next().unwrap().unwrap().path();
        assert!(sessions.next().is_none());
        for (i, id) in fs::read_to_string(root.join("order.ids"))
            .unwrap()
            .lines()
            .enumerate()
        {
            assert!(
                files
                    .insert(id.to_string(), path.join(format!("{i:05}")))
                    .is_none()
            );
        }
    }
    println!(
        "id,call,sha256,solid,solid_refused,shell_available,face_entity,geometry,face_available,integration_refused,edge_uses,repeated_uses,meridian_pole,net_refusal"
    );
    let mut seen = std::collections::BTreeSet::new();
    for batch in ["pilot90", "round90"] {
        let records: serde_json::Value =
            serde_json::from_slice(&fs::read(format!("results/{batch}/comparison.json")).unwrap())
                .unwrap();
        for case in records["cases"].as_array().unwrap() {
            let id = case["id"].as_str().unwrap();
            for (call, mark) in case["exports"].as_object().unwrap() {
                let hash = mark["sha256"].as_str().unwrap();
                let bytes = fs::read(files[id].join(call).join("output.step")).unwrap();
                let actual: String = Sha256::digest(&bytes)
                    .iter()
                    .map(|b| format!("{b:02x}"))
                    .collect();
                assert_eq!(actual, hash, "{id} {call}");
                if !seen.insert(hash.to_owned()) {
                    continue;
                }
                let entities: BTreeMap<_, _> = std::str::from_utf8(&bytes)
                    .unwrap()
                    .lines()
                    .filter_map(|s| s.strip_prefix('#')?.split_once('='))
                    .collect();
                let part = read_step(&bytes).unwrap();
                for (i, solid) in part.solids.iter().enumerate() {
                    let refused = part.solid_volume_refused(i);
                    let shell = part.shell_mass(&solid.faces).is_some();
                    for &face in &solid.faces {
                        let entity = part.face_source(face).unwrap().entity.to_string();
                        let record = entities[entity.as_str()];
                        assert!(record.starts_with("ADVANCED_FACE("));
                        let surface = record
                            .rsplit_once('#')
                            .unwrap()
                            .1
                            .split_once(',')
                            .unwrap()
                            .0;
                        let geometry = entities[surface].split_once('(').unwrap().0;
                        let available = part.face_mass(face).is_some();
                        let budget = part.integration_refused(face);
                        let boundary = &part.faces[face].loops;
                        let edges: Vec<_> = boundary
                            .iter()
                            .flat_map(|l| l.edges.iter().map(|&(edge, _)| edge))
                            .collect();
                        let distinct: std::collections::BTreeSet<_> =
                            edges.iter().copied().collect();
                        let repeated = edges.len() - distinct.len();
                        let ends = if geometry == "SURFACE_OF_REVOLUTION" {
                            let vector = |s: &str| -> [f64; 3] {
                                entities[s]
                                    .split_once("',(")
                                    .unwrap()
                                    .1
                                    .strip_suffix("));")
                                    .unwrap()
                                    .split(',')
                                    .map(|x| x.parse().unwrap())
                                    .collect::<Vec<_>>()
                                    .try_into()
                                    .unwrap()
                            };
                            let placement = entities[surface]
                                .rsplit_once('#')
                                .unwrap()
                                .1
                                .strip_suffix(");")
                                .unwrap();
                            let axis: Vec<_> = entities[placement]
                                .split('#')
                                .skip(1)
                                .map(|s| vector(s.split([',', ')']).next().unwrap()))
                                .collect();
                            let curve = entities[surface]
                                .split('#')
                                .nth(1)
                                .unwrap()
                                .split(',')
                                .next()
                                .unwrap();
                            let controls: Vec<_> = entities[curve]
                                .split('#')
                                .skip(1)
                                .map(|s| vector(s.split([',', ')']).next().unwrap()))
                                .collect();
                            let radius = |p: [f64; 3]| {
                                let [x, y, z] = [0, 1, 2].map(|k| p[k] - axis[0][k]);
                                let [u, v, w] = axis[1];
                                (y * w - z * v).hypot(z * u - x * w).hypot(x * v - y * u)
                            };
                            let start = radius(controls[0]);
                            let end = radius(*controls.last().unwrap());
                            match (start < 1e-10, end < 1e-10) {
                                (true, false) => "start",
                                (false, true) => "end",
                                (false, false) => "neither",
                                (true, true) => "both",
                            }
                        } else {
                            ""
                        };
                        println!(
                            "{id},{call},{hash},{i},{refused},{shell},{entity},{geometry},{available},{budget},{},{repeated},{ends},{}",
                            edges.len(),
                            part.net_refusal(face).unwrap_or("")
                        );
                    }
                }
            }
        }
    }
}
