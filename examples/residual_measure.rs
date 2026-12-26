use brep_conformance::run::TOLERANCE;
use brep_conformance::run::crossings;
use brep_protocol::Refusal;
use brep_protocol::{Kernel, model::Primitive};
type Point = [f64; 3];
type Matrix = [Point; 3];
type R<T> = Result<T, Refusal>;
#[allow(dead_code)]
#[path = "../worker/measure.rs"]
mod measure;
#[allow(dead_code)]
#[path = "../worker/occt.rs"]
mod occt;
use brep_conformance::{generate, sound};
use measure::Export;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{env, fs};
fn main() {
    let paths = fs::read_to_string(env::args().nth(1).unwrap()).unwrap();
    let cases = generate::cases(1);
    let mut rows = vec![];
    for line in paths.lines() {
        let fields = line.split_whitespace().collect::<Vec<_>>();
        let [id, group, call, file] = fields[..] else {
            panic!()
        };
        let bytes = fs::read(file).unwrap();
        let sha: String = Sha256::digest(&bytes)
            .iter()
            .map(|x| format!("{x:02x}"))
            .collect();
        let e = Export::parse(bytes);
        assert!(e.issues().is_empty());
        let mut row = json!({"id":id,"call":call,"sha256":sha});
        match group {
            "pilot99" | "round99" => {
                let sound = cases
                    .iter()
                    .find(|c| c.id == id)
                    .unwrap()
                    .exact
                    .sound
                    .as_ref()
                    .unwrap();
                let bounds =
                    brep_conformance::oracle::bounds(sound.zone.as_ref().unwrap()).unwrap();
                let limits = sound.limits.as_ref().unwrap();
                let asked: Vec<_> = brep_conformance::oracle::samples(bounds, 8192)
                    .into_iter()
                    .filter_map(|p| limits.at(p).map(|v| (p, v)))
                    .collect();
                let sides = e
                    .classify(&asked.iter().map(|v| v.0).collect::<Vec<_>>())
                    .unwrap();
                let misses = asked
                    .iter()
                    .zip(sides)
                    .filter(|((_, inside), s)| *inside != (format!("{s:?}") != "Out"))
                    .count();
                let result = sound::scan(&mut Trace::default(), &e, &sound.scans[0]).unwrap();
                row["scan"] = json!({"questions":asked.len(),"wrong":misses,"rays":result.rays,"blind":result.blind,"seen":result.seen,"creases":result.creases});
            }
            "round81" => {
                let o = [-9.238782206049514, -26.37047344658316, -24.98086935840155];
                let d = [0.2994524206366138, 0.7116063780905106, 0.635566369811822];
                row["hits"] = json!(e.hits(&[(o, d)]).unwrap()[0]);
            }
            _ => {
                let (v, a) = e.mass().unwrap();
                let (c, m) = e.moments().unwrap();
                row["mass"] = json!({"volume":v,"area":a,"centroid":c,"inertia":m});
                if group == "round90" {
                    let caps: Value =
                        serde_json::from_str(include_str!("../results/pilot90/thin-caps.json"))
                            .unwrap();
                    let cap = caps
                        .as_array()
                        .unwrap()
                        .iter()
                        .find(|r| r["id"] == id && r["call"] == call)
                        .unwrap();
                    let p = serde_json::from_value(cap["midpoint"].clone()).unwrap();
                    row["side"] = json!(format!("{:?}", e.classify(&[p]).unwrap()[0]));
                }
            }
        }
        eprintln!(
            "{id} {call} {}",
            row.get("scan")
                .or(row.get("hits"))
                .or(row.get("side"))
                .unwrap_or(&row["mass"]["volume"])
        );
        rows.push(row);
    }
    println!("{}", serde_json::to_string_pretty(&rows).unwrap());
}
include!("support/trace.rs");
