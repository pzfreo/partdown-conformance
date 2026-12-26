//! Read-only Q10/Q11 diagnostics, never a new judge mark.
use brep_conformance::{
    generate, oracle,
    run::{TOLERANCE, crossings},
    sound,
};
use brep_protocol::{
    Kernel, Refusal,
    model::{Primitive, Vec3},
};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    cell::{OnceCell, RefCell},
    env, fs,
    path::PathBuf,
    rc::Rc,
};
type Point = Vec3;
type Matrix = [Point; 3];
type R<T> = Result<T, Refusal>;
#[allow(dead_code)]
#[path = "../worker/measure.rs"]
mod measure;
#[allow(dead_code)]
#[path = "../worker/occt.rs"]
mod occt;
use measure::Export;

#[derive(Default)]
struct Trace {
    origins: Vec<Point>,
    points: Vec<Point>,
    normals: Vec<Option<Point>>,
    hits: Vec<Vec<f64>>,
}

impl Kernel for Trace {
    type Solid = Export;
    fn name(&self) -> String {
        "point probe".into()
    }
    fn version(&self) -> String {
        "1".into()
    }
    fn supports(&self) -> Vec<String> {
        vec!["raycast".into(), "normal".into()]
    }
    fn tolerance(&self) -> f64 {
        TOLERANCE
    }
    fn make(&mut self, _: &Primitive) -> R<Export> {
        unreachable!()
    }
    fn union(&mut self, _: &Export, _: &Export) -> R<Export> {
        unreachable!()
    }
    fn intersection(&mut self, _: &Export, _: &Export) -> R<Export> {
        unreachable!()
    }
    fn difference(&mut self, _: &Export, _: &Export) -> R<Export> {
        unreachable!()
    }
    fn volume(&mut self, _: &Export) -> R<f64> {
        unreachable!()
    }
    fn area(&mut self, _: &Export) -> R<f64> {
        unreachable!()
    }
    fn check(&mut self, _: &Export) -> R<Vec<String>> {
        unreachable!()
    }
    fn raycasts(&mut self, s: &Export, rays: &[(Point, Point)]) -> R<Vec<Vec<f64>>> {
        let hits = s.hits(rays)?;
        for (&(origin, dir), ts) in rays.iter().zip(&hits) {
            if crossings(ts.clone(), dir).iter().any(|&t| t > 0.) {
                self.origins.push(origin);
                self.hits.push(ts.clone());
            }
        }
        Ok(hits)
    }
    fn normal(&mut self, s: &Export, p: &[Point]) -> R<Vec<Option<Point>>> {
        let values = s.normal(p)?;
        self.points.extend_from_slice(p);
        self.normals.extend_from_slice(&values);
        Ok(values)
    }
}

fn main() {
    let args: Vec<_> = env::args().skip(1).collect();
    let [group, export] = args.as_slice() else {
        panic!("expected results directory and path to STEP")
    };
    let record: Value =
        serde_json::from_slice(&fs::read(format!("{group}/comparison.json")).unwrap()).unwrap();
    let pair = &record["cases"][0];
    let id = pair["id"].as_str().unwrap();
    let bytes = fs::read(export).unwrap();
    let hash: String = Sha256::digest(&bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect();
    assert_eq!(pair["exports"]["0005"]["sha256"], hash);
    let text = std::str::from_utf8(&bytes).unwrap();
    let spindle = text
        .lines()
        .find(|s| s.contains("=DEGENERATE_TOROIDAL_SURFACE("))
        .unwrap()
        .to_owned();
    assert!(spindle.ends_with(",2.0,.T.);"));
    let major: f64 = spindle.split(',').nth(2).unwrap().parse().unwrap();
    let centre = 2. + major;
    assert!(text.contains(&format!("CARTESIAN_POINT('',({centre},{centre},2.0))")));
    let face_entity = text
        .lines()
        .find(|s| s.contains("=ADVANCED_FACE(") && s.ends_with(",#61,.F.);"))
        .unwrap()
        .split_once('=')
        .unwrap()
        .0
        .to_owned();
    let q = Export::parse(bytes);
    let reader = occt::Reader::start().unwrap();
    let version = reader.version.clone();
    let o = Export::Occt {
        text: String::new(),
        file: Box::new(occt::File {
            path: PathBuf::from(export),
            reader: Rc::new(RefCell::new(reader)),
            props: OnceCell::new(),
        }),
    };
    let case = generate::cases(1).into_iter().find(|c| c.id == id).unwrap();
    let sound = case.exact.sound.as_ref().unwrap();
    let limits = sound.limits.as_ref().unwrap();
    let bounds = oracle::bounds(sound.zone.as_ref().unwrap()).unwrap();
    let asked: Vec<_> = oracle::samples(bounds, 8192)
        .into_iter()
        .filter_map(|p| limits.at(p).map(|v| (p, v)))
        .collect();
    let points: Vec<_> = asked.iter().map(|a| a.0).collect();
    let oc = o.classify(&points).unwrap();
    let Export::Step { part, .. } = &q else {
        unreachable!()
    };
    let classifier = quiddity::kernel::classify::Classifier::new(part);
    let mut misses = vec![];
    for (&(p, expected), side) in asked.iter().zip(oc) {
        let a = format!("{:?}", classifier.classify(p));
        let b = format!("{side:?}");
        if a == "Unknown" || (a != "Out") != expected || (b != "Out") != expected {
            misses.push(json!({"point":p,"must_hold":expected,"quiddity":a,"occt":b}));
        }
    }
    let scan = &sound.scans[0];
    let mut scans = vec![];
    for s in [&q, &o] {
        let mut trace = Trace::default();
        let result = sound::scan(&mut trace, s, scan).unwrap();
        assert_eq!(trace.points.len(), trace.origins.len());
        // Count only the original grid here, not the adaptive subdivisions.
        let mut excluded = 0;
        let mut sphere = 0;
        let mut missing = vec![];
        for (i, (&[x, y, z], normal)) in trace
            .points
            .iter()
            .zip(&trace.normals)
            .take(result.seen)
            .enumerate()
        {
            if normal.is_some() {
                continue;
            }
            let rho = (x - centre).hypot(y - centre);
            let inner = (rho + major).hypot(z - 2.);
            let outer = (rho - major).hypot(z - 2.);
            if (inner - 2.).abs() < TOLERANCE && (outer - 2.).abs() > TOLERANCE {
                excluded += 1;
            }
            if (rho.hypot(z - 2.) - 2.).abs() < TOLERANCE
                && (inner - 2.).abs() > TOLERANCE
                && (outer - 2.).abs() > TOLERANCE
            {
                sphere += 1;
            }
            let hits = classifier
                .rays()
                .trimmed_hits(trace.origins[i], scan.along, f64::INFINITY)
                .unwrap();
            let hit = hits
                .iter()
                .filter(|h| h.t > 0.)
                .min_by(|a, b| a.t.total_cmp(&b.t))
                .unwrap();
            assert!(std::ptr::eq(s, &q));
            let source = part.face_source(hit.face).unwrap();
            assert_eq!(format!("#{}", source.entity), face_entity);
            missing.push(json!({"index":i,"point":[x,y,z],"face":hit.face}));
        }
        let mut endpoints = vec![];
        for &crease in &result.creases {
            // The judge reports the midpoint of two final ray hits.
            let candidates: Vec<_> = trace
                .points
                .iter()
                .enumerate()
                .filter(|(_, p)| (0..3).all(|i| (p[i] - crease[i]).abs() <= 0.001 * scan.size))
                .collect();
            for &(i, p) in &candidates {
                for &(j, b) in &candidates {
                    if i >= j || !(0..3).all(|k| (p[k] + b[k]) * 0.5 == crease[k]) {
                        continue;
                    }
                    for n in [i, j] {
                        let origin = trace.origins[n];
                        let floor = origin.map(|v| v - origin[2] - 1.);
                        let ray = (origin, scan.along);
                        endpoints.push(json!({
                            "index":n,"from":origin,"point":trace.points[n],"normal":trace.normals[n],
                            "from_must_hold":limits.at(origin),"below_floor":floor,
                            "below_must_hold":limits.at(floor),
                            "hits":trace.hits[n],"quiddity_hits":q.hits(&[ray]).unwrap()[0],
                            "occt_sides":format!("{:?}",o.classify(&[origin,floor]).unwrap())
                        }));
                    }
                }
            }
        }
        let first = trace.normals.iter().position(Option::is_none).map(|i| {
            json!({
                "point":trace.points[i],"from":trace.origins[i],"hits":trace.hits[i]
            })
        });
        scans.push(json!({
            "rays":result.rays,"seen":result.seen,"blind":result.blind,"creases":result.creases,
            "endpoints":endpoints,"first_missing":first,"excluded_sheet":excluded,"sphere_only":sphere,"missing":missing
        }));
    }
    let report = json!({
        "id":id,"call":"0005","sha256":hash,"occt_version":version,"q10_samples":asked.len(),
        "q10_misses":misses,"along":scan.along,"surface":spindle,"face_entity":face_entity,"quiddity":scans[0],"occt":scans[1]
    });
    println!("{}", serde_json::to_string_pretty(&report).unwrap());
}
