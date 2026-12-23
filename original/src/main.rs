//! Adapter for the upstream in-process runner. No local scoring formulas.
use brep_conformance::{generate, run};
use brep_protocol::{
    Kernel, Refusal,
    model::{Primitive, Side},
};
use quiddity::kernel::{
    Part,
    classify::{Classifier, State},
    read_step,
};
use serde_json::{Value, json};
use std::{
    cell::OnceCell,
    env, fs,
    io::{BufRead, BufReader, Write},
    process::{Child, ChildStdout, Command, Stdio},
    rc::Rc,
    sync::atomic::{AtomicUsize, Ordering},
};

type R<T> = Result<T, Refusal>;
type Point = [f64; 3];
type Matrix = [Point; 3];
#[derive(Clone)]
struct Solid {
    recipe: Value,
    part: Rc<OnceCell<R<Export>>>,
}
struct Export {
    part: Part,
    path: String,
}
struct Bridge {
    occt: bool,
    worker: Child,
    output: BufReader<ChildStdout>,
    negative: bool,
    pattern: bool,
}
static DONE: AtomicUsize = AtomicUsize::new(0);
static BUILDS: AtomicUsize = AtomicUsize::new(0);
impl Drop for Bridge {
    fn drop(&mut self) {
        drop(self.worker.stdin.take());
        let _ = self.worker.wait();
    }
}
impl Bridge {
    fn new(cli: &str, negative: bool) -> Result<Self, String> {
        let mut worker = Command::new("python3")
            .args(["-B", "tools/live_build.py", cli])
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()
            .map_err(|e| e.to_string())?;
        let output = BufReader::new(worker.stdout.take().unwrap());
        Ok(Self {
            occt: env::var("PARTDOWN_OCCT_POINTS").as_deref() == Ok("1"),
            worker,
            output,
            negative,
            pattern: false,
        })
    }
    fn compile(&mut self, recipe: Value) -> R<Solid> {
        let part = self.export(&recipe)?;
        Ok(Solid {
            recipe,
            part: Rc::new(OnceCell::from(Ok(part))),
        })
    }
    fn read<'a>(&mut self, s: &'a Solid) -> R<&'a Part> {
        Ok(&self.cached(s)?.part)
    }
    fn cached<'a>(&mut self, s: &'a Solid) -> R<&'a Export> {
        s.part
            .get_or_init(|| self.export(&s.recipe))
            .as_ref()
            .map_err(Clone::clone)
    }
    fn request(&mut self, recipe: &Value) -> Value {
        let input = self.worker.stdin.as_mut().unwrap();
        writeln!(input, "{recipe}").unwrap();
        input.flush().unwrap();
        let mut line = String::new();
        self.output.read_line(&mut line).unwrap();
        serde_json::from_str(&line).expect("build worker stopped")
    }
    fn export(&mut self, recipe: &Value) -> R<Export> {
        let reply = self.request(recipe);
        if let Some(msg) = reply["unsupported"].as_str() {
            return Err(Refusal::unsupported(msg));
        }
        if let Some(msg) = reply["invalid"].as_str() {
            return Err(Refusal::invalid(msg));
        }
        if let Some(msg) = reply["failed"].as_str() {
            // A compiler crash or unrelated failure is never evidence of proper rejection.
            assert!(!self.negative, "unexpected rejection: {msg}");
            return Err(Refusal::failed(msg));
        }
        let path = reply["path"]
            .as_str()
            .unwrap_or_else(|| panic!("worker error: {reply}"));
        let bytes = fs::read(path).unwrap();
        let part = read_step(&bytes).expect("unreadable STEP");
        BUILDS.fetch_add(1, Ordering::Relaxed);
        Ok(Export {
            part,
            path: path.to_owned(),
        })
    }
    fn pair(&mut self, op: &str, a: &Solid, b: &Solid) -> R<Solid> {
        let recipe = json!({"op":op,"a":a.recipe,"b":b.recipe});
        // B28 measures only the end of the incremental chain. Accumulate its
        // Partdown history, then compile on first read, separately from the batch.
        if self.pattern {
            return Ok(Solid {
                recipe,
                part: Rc::default(),
            });
        }
        self.compile(recipe)
    }
    fn edit(&mut self, act: &str, s: &Solid, points: &[Point], size: f64) -> R<Solid> {
        self.compile(
            json!({"op":act,"a":s.recipe,"feature":{"act":act,"points":points,"size":size}}),
        )
    }
    fn many(&mut self, target: Option<&Solid>, tools: &[&Solid]) -> R<Solid> {
        self.pattern = true;
        self.compile(json!({"op":"many","a":target.map(|s|&s.recipe),"tools":tools.iter().map(|s|&s.recipe).collect::<Vec<_>>() }))
    }
}
fn mass(s: &Part) -> R<(f64, f64)> {
    let mut volume = 0.;
    let mut area = 0.;
    for i in 0..s.solids.len() {
        let (v, a) = s
            .solid_mass(i)
            .ok_or_else(|| Refusal::failed("STEP mass unavailable"))?;
        if !v.is_finite() || !a.is_finite() || v <= 0. || a <= 0. {
            return Err(Refusal::failed("invalid STEP mass"));
        }
        volume += v;
        area += a;
    }
    Ok((volume, area))
}
fn moments(s: &Part) -> R<(Point, Matrix)> {
    let mut center = [0.; 3];
    let mut volume = 0.;
    let mut parts = vec![];
    for i in 0..s.solids.len() {
        let m = s
            .solid_inertia(i)
            .ok_or_else(|| Refusal::failed("no STEP inertia"))?;
        volume += m.volume;
        for (v, c) in center.iter_mut().zip(m.centroid) {
            *v += m.volume * c
        }
        parts.push(m);
    }
    if volume <= 0. || !volume.is_finite() {
        return Err(Refusal::failed("bad inertia volume"));
    }
    center = center.map(|v| v / volume);
    let mut tensor = [[0.; 3]; 3];
    for m in parts {
        let d: Point = std::array::from_fn(|i| m.centroid[i] - center[i]);
        let r2 = d.iter().map(|x| x * x).sum::<f64>();
        for i in 0..3 {
            for j in 0..3 {
                tensor[i][j] +=
                    m.tensor[i][j] + m.volume * ((if i == j { r2 } else { 0. }) - d[i] * d[j]);
            }
        }
    }
    Ok((center, tensor))
}
impl Kernel for Bridge {
    type Solid = Solid;
    fn name(&self) -> String {
        if self.occt {
            "partdown-step-occt-points"
        } else {
            "partdown-step-local"
        }
        .into()
    }
    fn version(&self) -> String {
        env!("CARGO_PKG_VERSION").into()
    }
    fn tolerance(&self) -> f64 {
        run::TOLERANCE
    }
    fn supports(&self) -> Vec<String> {
        "box cylinder cone sphere torus extrude revolve union intersection difference volume area check classify centroid inertia bounding_box raycast union_all difference_all fillet chamfer shell transform".split_whitespace().map(str::to_owned).collect()
    }
    fn make(&mut self, p: &Primitive) -> R<Solid> {
        self.compile(p.to_json())
    }
    fn union(&mut self, a: &Solid, b: &Solid) -> R<Solid> {
        self.pair("union", a, b)
    }
    fn intersection(&mut self, a: &Solid, b: &Solid) -> R<Solid> {
        self.pair("intersection", a, b)
    }
    fn difference(&mut self, a: &Solid, b: &Solid) -> R<Solid> {
        self.pair("difference", a, b)
    }
    fn union_all(&mut self, ss: &[&Solid]) -> R<Solid> {
        self.many(None, ss)
    }
    fn difference_all(&mut self, a: &Solid, ss: &[&Solid]) -> R<Solid> {
        self.many(Some(a), ss)
    }
    fn fillet(&mut self, s: &Solid, p: &[Point], r: f64) -> R<Solid> {
        self.edit("fillet", s, p, r)
    }
    fn chamfer(&mut self, s: &Solid, p: &[Point], r: f64) -> R<Solid> {
        self.edit("chamfer", s, p, r)
    }
    fn shell(&mut self, s: &Solid, p: &[Point], r: f64) -> R<Solid> {
        self.edit("shell", s, p, r)
    }
    fn transform(&mut self, s: &Solid, m: [[f64; 4]; 3]) -> R<Solid> {
        self.compile(json!({"op":"transform","a":s.recipe,"matrix":m}))
    }
    fn volume(&mut self, s: &Solid) -> R<f64> {
        Ok(mass(self.read(s)?)?.0)
    }
    fn area(&mut self, s: &Solid) -> R<f64> {
        Ok(mass(self.read(s)?)?.1)
    }
    fn centroid(&mut self, s: &Solid) -> R<Option<Point>> {
        Ok(Some(moments(self.read(s)?)?.0))
    }
    fn inertia(&mut self, s: &Solid) -> R<Matrix> {
        Ok(moments(self.read(s)?)?.1)
    }
    fn check(&mut self, s: &Solid) -> R<Vec<String>> {
        let s = self.read(s)?;
        let mut issues = vec![];
        if s.solids.is_empty() || !s.unresolved_faces().is_empty() {
            issues.push("empty or unresolved STEP".into())
        }
        for i in 0..s.solids.len() {
            if !s.solid_is_geometrically_valid(i) {
                issues.push(format!("invalid solid {i}"))
            }
        }
        Ok(issues)
    }
    fn classify(&mut self, s: &Solid, points: &[Point]) -> R<Vec<Side>> {
        // Use one reader for the entire batch, never vote or retry on disagreement.
        if self.occt {
            let path = &self.cached(s)?.path;
            let reply = self.request(&json!({"classify_step":path,"points":points}));
            let states = reply["states"]
                .as_str()
                .unwrap_or_else(|| panic!("point reader failed: {reply}"));
            assert_eq!(states.len(), points.len());
            return states
                .bytes()
                .map(|state| match state {
                    b'i' => Ok(Side::In),
                    b'o' => Ok(Side::Out),
                    b'b' => Ok(Side::On),
                    b'?' => Err(Refusal::failed("ambiguous OCCT point")),
                    _ => panic!("bad classifier response"),
                })
                .collect();
        }
        let c = Classifier::new(self.read(s)?);
        points
            .iter()
            .map(|&p| match c.classify(p) {
                State::In => Ok(Side::In),
                State::Out => Ok(Side::Out),
                State::On => Ok(Side::On),
                _ => Err(Refusal::failed("ambiguous STEP point")),
            })
            .collect()
    }
    fn raycast(&mut self, s: &Solid, o: Point, d: Point) -> R<Vec<f64>> {
        let c = Classifier::new(self.read(s)?);
        let hits = c
            .rays()
            .trimmed_hits(o, d, f64::INFINITY)
            .ok_or_else(|| Refusal::failed("ray unavailable"))?;
        Ok(hits.into_iter().map(|h| h.t).collect())
    }
    fn bounding_box(&mut self, s: &Solid) -> R<[Point; 2]> {
        let s = self.read(s)?;
        let mut lo = [f64::INFINITY; 3];
        let mut hi = [f64::NEG_INFINITY; 3];
        for i in 0..s.solids.len() {
            let b = s.solid_bounds(i);
            for k in 0..3 {
                lo[k] = lo[k].min(b.min[k]);
                hi[k] = hi[k].max(b.max[k]);
            }
        }
        Ok([lo, hi])
    }
    fn reset(&mut self) {
        self.pattern = false;
        let n = DONE.fetch_add(1, Ordering::Relaxed) + 1;
        if n.is_multiple_of(25) {
            eprintln!(
                "{n} cases completed, {} STEP reads",
                BUILDS.load(Ordering::Relaxed)
            )
        }
    }
}

fn main() -> Result<(), String> {
    let args = env::args().collect::<Vec<_>>();
    if args.len() != 5 {
        return Err("usage: partdown-original COMPILER ID_FILE THREADS NEW_REPORT".into());
    }
    let input = fs::read_to_string(&args[2]).map_err(|e| e.to_string())?;
    let ids: std::collections::HashSet<_> = input.lines().collect();
    let threads = args[3].parse::<usize>().map_err(|e| e.to_string())?;
    let cases = generate::cases(1)
        .into_iter()
        .filter(|c| ids.contains(c.id.as_str()))
        .collect::<Vec<_>>();
    if cases.len() != ids.len() || cases.is_empty() || threads == 0 {
        return Err("invalid selection".into());
    }
    let negative = cases[0].refuse;
    if cases.iter().any(|c| c.refuse != negative) {
        return Err("run rejection cases separately".into());
    }
    let result = run::run(
        || Bridge::new(&args[1], negative),
        &cases,
        threads,
        None,
        &run::Exports::default(),
        None,
    )?;
    let mut out = fs::File::create_new(&args[4]).map_err(|e| e.to_string())?;
    serde_json::to_writer(&mut out, &result).map_err(|e| e.to_string())?;
    eprintln!(
        "{} STEP reads including calibration",
        BUILDS.load(Ordering::Relaxed)
    );
    Ok(())
}
