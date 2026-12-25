//! Adapter for the upstream in-process runner. No local scoring formulas.
use brep_conformance::{generate, run};
use brep_protocol::{
    Kernel, Refusal,
    model::{Primitive, Side},
};
use partdown_measure::quiddity::kernel::{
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

#[cfg(any(feature = "supplement", feature = "observed"))]
mod extended;
#[cfg(any(feature = "supplement", feature = "observed"))]
use extended::*;
type R<T> = Result<T, Refusal>;
type Point = [f64; 3];
type Matrix = [Point; 3];
#[derive(Clone)]
struct Solid {
    recipe: Value,
    part: Rc<OnceCell<R<Export>>>,
}
struct Export {
    part: Option<Part>,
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
    fn new(cli: &str, negative: bool, session: Option<(&str, &str)>) -> Result<Self, String> {
        let mut command = Command::new("python3");
        if let Some((_, order)) = session {
            command.env("PARTDOWN_ORDER", order);
        }
        let mut worker = command
            .args([
                "-B",
                if let Some((script, _)) = session {
                    script
                } else if cfg!(feature = "observed") {
                    "observed/worker.py"
                } else if cfg!(feature = "supplement") {
                    "experimental/worker.py"
                } else {
                    "tools/live_build.py"
                },
                cli,
            ])
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()
            .map_err(|e| e.to_string())?;
        let output = BufReader::new(worker.stdout.take().unwrap());
        Ok(Self {
            occt: !cfg!(any(feature = "supplement", feature = "observed"))
                && env::var("PARTDOWN_OCCT_POINTS").as_deref() == Ok("1"),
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
        self.cached(s)?
            .part
            .as_ref()
            .ok_or_else(|| Refusal::failed("empty set has no STEP representation"))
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
        if let Some(msg) = reply["timeout"].as_str() {
            std::panic::panic_any(brep_protocol::TimedOut(msg.into()));
        }
        if let Some(msg) = reply["crash"].as_str() {
            panic!("{msg}");
        }
        if let Some(msg) = reply["unsupported"].as_str() {
            return Err(Refusal::unsupported(msg));
        }
        if let Some(msg) = reply["invalid"].as_str() {
            return Err(Refusal::invalid(msg));
        }
        #[cfg(any(feature = "supplement", feature = "observed"))]
        if reply["empty"] == true {
            return Ok(Export {
                part: None,
                path: String::new(),
            });
        }
        #[cfg(any(feature = "supplement", feature = "observed"))]
        if let Some(msg) = reply["geometry_refused"].as_str() {
            return Err(Refusal::failed(msg));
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
            part: Some(part),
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
        if cfg!(feature = "observed") {
            "partdown-observed"
        } else if cfg!(feature = "supplement") {
            "partup-experimental"
        } else if self.occt {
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
        let mut capabilities = String::from(
            "box cylinder cone sphere torus extrude revolve union intersection difference volume area check classify centroid inertia bounding_box raycast union_all difference_all fillet chamfer shell transform",
        );
        if cfg!(feature = "supplement") {
            capabilities.push_str(" screw loft loft_through sweep sweep_path slab fillet_radii fillet_variable fillet_conic fillet_g2 fillet_setback fillet_setback_g2 fillet_faces full_round chamfer_two chamfer_distances offset offset_faces delete_faces move_faces thicken draft affine read_step write_step sew closest normal curvature project display section distance interference split");
        }
        if cfg!(feature = "observed") {
            capabilities.push_str(
                " split chamfer_two offset offset_faces move_faces draft closest normal curvature project display section distance interference",
            );
        }
        if cfg!(feature = "observed") && env::var("PARTDOWN_EXCHANGE").as_deref() == Ok("read") {
            capabilities.push_str(" read_step");
        }
        if cfg!(feature = "observed") && env::var("PARTDOWN_EXCHANGE").as_deref() == Ok("roundtrip") {
            capabilities.push_str(" read_step write_step");
        }
        // Scope new request types to the separately recorded family trial.
        if cfg!(feature = "observed") && env::var("PARTDOWN_SECTIONS_TRIAL").as_deref() == Ok("1") {
            capabilities.push_str(" loft loft_through fillet_variable chamfer_distances fillet_conic fillet_g2 fillet_setback fillet_setback_g2");
        }
        if cfg!(feature = "observed") && env::var("PARTDOWN_HEALING_TRIAL").as_deref() == Ok("1") {
            capabilities.push_str(" delete_faces slab sweep sweep_path");
        }
        if cfg!(feature = "observed") && env::var("PARTDOWN_CONTACTS_TRIAL").as_deref() == Ok("1") {
            capabilities.push_str(" affine");
        }
        if cfg!(feature = "observed") {
            capabilities.push_str(match env::var("PARTDOWN_COVERAGE_TRIAL").as_deref() {
                Ok("direct") if env::var("PARTDOWN_DIRECT_BATCH").as_deref() == Ok("bevels022") => {
                    " slab chamfer_distances"
                }
                Ok("direct") if env::var("PARTDOWN_DIRECT_BATCH").as_deref().is_ok_and(|name| matches!(name, "junctions022" | "edges023" | "complements")) => {
                    " slab fillet_radii fillet_setback"
                }
                Ok("direct") if env::var("PARTDOWN_DIRECT_BATCH").as_deref() == Ok("reductions") => {
                    " slab fillet_faces fillet_variable fillet_radii"
                }
                Ok("direct") if env::var("PARTDOWN_DIRECT_BATCH").as_deref() == Ok("components022") => " slab screw",
                Ok("direct") => " slab",
                Ok("round88" | "round89") => " sew",
                Ok("round1") => " fillet_faces full_round",
                Ok("round2") => " thicken",
                Ok("round3") => " slab fillet_g2 fillet_radii chamfer_distances",
                Ok("round4") => " screw fillet_radii",
                Ok("round41" | "round42" | "round43" | "round73" | "round75") => " screw",
                Ok("round5") => " affine",
                Ok("round32" | "round84" | "round85" | "round86" | "round87" | "round91") => " fillet_radii fillet_setback",
                _ => "",
            });
        }
        capabilities.split_whitespace().map(str::to_owned).collect()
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

    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn read_step(&mut self, text: &str) -> R<Solid> {
        if cfg!(feature = "observed")
            && !matches!(env::var("PARTDOWN_EXCHANGE").as_deref(), Ok("read" | "roundtrip"))
        {
            return Err(Refusal::unsupported("STEP input requires the exchange adapter"));
        }
        self.compile(json!({"op":"read","text":text}))
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn sew(&mut self, text: &str, t: f64) -> R<Solid> {
        self.compile(json!({"op":"read","text":text,"sew":t}))
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn write_step(&mut self, s: &Solid) -> R<String> {
        if cfg!(feature = "observed") && env::var("PARTDOWN_EXCHANGE").as_deref() != Ok("roundtrip") {
            return Err(Refusal::unsupported("STEP write requires the round-trip adapter"));
        }
        self.output_text(s)
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn loft_through(
        &mut self,
        f: &brep_protocol::model::Frame,
        profiles: &[brep_protocol::profile::Profile],
        heights: &[f64],
    ) -> R<Solid> {
        self.compile(json!({"kind":"through","frame":{"origin":f.origin,"x":f.x,"y":f.y,"z":f.z},"profiles":profiles.iter().map(|p|p.to_json()).collect::<Vec<_>>(),"heights":heights}))
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn affine(&mut self, s: &Solid, m: [[f64; 4]; 3]) -> R<Solid> {
        self.direct(s, "affine", &[], m.as_flattened())
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn move_faces(&mut self, s: &Solid, p: &[Point], m: [[f64; 4]; 3]) -> R<Solid> {
        self.direct(s, "move_faces", p, m.as_flattened())
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn draft(&mut self, s: &Solid, p: &[Point], o: Point, d: Point, a: f64) -> R<Solid> {
        self.direct(s, "draft", p, &[o[0], o[1], o[2], d[0], d[1], d[2], a])
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn delete_faces(&mut self, s: &Solid, p: &[Point]) -> R<Solid> {
        self.direct(s, "delete_faces", p, &[])
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn offset(&mut self, s: &Solid, d: f64) -> R<Solid> {
        self.direct(s, "offset", &[], &[d])
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn offset_faces(&mut self, s: &Solid, p: &[Point], d: f64) -> R<Solid> {
        self.direct(s, "offset_faces", p, &[d])
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn thicken(&mut self, s: &Solid, p: &[Point], d: f64) -> R<Solid> {
        self.direct(s, "thicken", p, &[d])
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn fillet_faces(&mut self, s: &Solid, a: Point, b: Point, d: f64) -> R<Solid> {
        self.direct(s, "fillet_faces", &[a, b], &[d])
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn full_round(&mut self, s: &Solid, a: Point, m: Point, b: Point) -> R<Solid> {
        self.direct(s, "full_round", &[a, m, b], &[])
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn chamfer_two(&mut self, s: &Solid, a: Point, b: Point, d: f64, e: f64) -> R<Solid> {
        self.direct(s, "chamfer_two", &[a, b], &[d, e])
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn fillet_variable(&mut self, s: &Solid, a: Point, b: Point, d: f64, e: f64) -> R<Solid> {
        self.direct(s, "fillet_variable", &[a, b], &[d, e])
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn fillet_radii(&mut self, s: &Solid, p: &[Point], r: &[f64]) -> R<Solid> {
        self.direct(s, "fillet_radii", p, r)
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn chamfer_distances(&mut self, s: &Solid, p: &[Point], r: &[f64]) -> R<Solid> {
        self.direct(s, "chamfer_distances", p, r)
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn fillet_conic(&mut self, s: &Solid, p: &[Point], r: f64, t: f64) -> R<Solid> {
        self.direct(s, "fillet_conic", p, &[r, t])
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn fillet_g2(&mut self, s: &Solid, p: &[Point], r: f64, t: f64) -> R<Solid> {
        self.direct(s, "fillet_g2", p, &[r, t])
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn fillet_setback(&mut self, s: &Solid, p: &[Point], r: f64, t: f64) -> R<Solid> {
        self.direct(s, "fillet_setback", p, &[r, t])
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn fillet_setback_g2(&mut self, s: &Solid, p: &[Point], r: f64, t: f64) -> R<Solid> {
        self.direct(s, "fillet_setback_g2", p, &[r, t])
    }
    #[cfg(all(feature = "observed", not(feature = "supplement")))]
    fn split(&mut self, s: &Solid, o: Point, d: Point) -> R<(Solid, Solid)> {
        let side = |sign: f64| {
            json!({
                "op":"half", "a":s.recipe, "origin":o, "normal":d.map(|v| v * sign)
            })
        };
        Ok((self.compile(side(1.))?, self.compile(side(-1.))?))
    }
    #[cfg(feature = "supplement")]
    fn split(&mut self, s: &Solid, o: Point, d: Point) -> R<(Solid, Solid)> {
        let values = [o[0], o[1], o[2], d[0], d[1], d[2]];
        Ok((
            self.direct(s, "split_positive", &[], &values)?,
            self.direct(s, "split_negative", &[], &values)?,
        ))
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn interference(&mut self, a: &Solid, b: &Solid) -> R<brep_protocol::Meeting> {
        self.meeting(a, b)
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn distance(&mut self, a: &Solid, b: &Solid) -> R<f64> {
        Ok(self.meeting(a, b)?.gap)
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn normal(&mut self, s: &Solid, p: &[Point]) -> R<Vec<Option<Point>>> {
        let body = self.exported_brep(s)?;
        Ok(p.iter()
            .map(|&q| springrep::measure::normal_at(&body, v(q), run::TOLERANCE).map(xyz))
            .collect())
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn curvature(&mut self, s: &Solid, p: &[Point]) -> R<Vec<Option<[f64; 2]>>> {
        let body = self.exported_brep(s)?;
        Ok(p.iter()
            .map(|&q| springrep::measure::curvature(&body, v(q)))
            .collect())
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn closest(&mut self, s: &Solid, p: &[Point]) -> R<Vec<Point>> {
        let body = self.exported_brep(s)?;
        let near = springrep::distance::Nearest::solid(&body).map_err(failed)?;
        p.iter()
            .map(|&q| near.to(v(q)).map(|r| xyz(r.on_b)).map_err(failed))
            .collect()
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn section(&mut self, s: &Solid, o: Point, d: Point, t: f64) -> R<Vec<Vec<Point>>> {
        Ok(
            springrep::measure::section(&self.exported_brep(s)?, v(o), v(d), t)
                .map_err(failed)?
                .into_iter()
                .map(|mut line| {
                    // SpringRep returns a closed cycle without the repeated endpoint.
                    // The protocol encodes the closing chord explicitly.
                    if let Some(&start) = line.first() {
                        line.push(start);
                    }
                    line.into_iter().map(xyz).collect()
                })
                .collect(),
        )
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn project(&mut self, s: &Solid, d: Point, t: f64) -> R<brep_protocol::Projection> {
        let drawing =
            springrep::draw::hidden_lines(&self.exported_brep(s)?, v(d), t).map_err(failed)?;
        let (x, y) = brep_protocol::view_axes(d);
        let project = |lines: Vec<Vec<Vec3>>| {
            lines
                .into_iter()
                .map(|line| {
                    line.into_iter()
                        .map(|q| [q.dot(v(x)), q.dot(v(y))])
                        .collect()
                })
                .collect()
        };
        Ok(brep_protocol::Projection::new(
            project(drawing.visible),
            project(drawing.hidden),
        ))
    }
    #[cfg(any(feature = "supplement", feature = "observed"))]
    fn display(&mut self, s: &Solid, t: f64) -> R<brep_protocol::Display> {
        let model = springrep::mesh::display::display_within(&self.exported_brep(s)?, t, t)
            .map_err(failed)?;
        let convert = |ps: Vec<[f32; 3]>| ps.into_iter().map(|p| p.map(f64::from)).collect();
        let faces = model
            .faces
            .into_iter()
            .map(|f| {
                brep_protocol::DisplayFace::new(
                    convert(f.positions),
                    convert(f.normals),
                    f.triangles,
                )
            })
            .collect();
        let edges = model
            .edges
            .into_iter()
            .enumerate()
            .map(|(i, line)| {
                brep_protocol::DisplayEdge::new(
                    line.into_iter().map(xyz).collect(),
                    model.edge_faces[i].iter().map(|&j| j as u32).collect(),
                    model.edge_turns[i],
                    model.edge_split[i],
                )
            })
            .collect();
        Ok(brep_protocol::Display::new(
            faces,
            edges,
            model
                .seams
                .into_iter()
                .map(|line| line.into_iter().map(xyz).collect())
                .collect(),
        ))
    }

    fn volume(&mut self, s: &Solid) -> R<f64> {
        #[cfg(any(feature = "supplement", feature = "observed"))]
        if self.cached(s)?.part.is_none() {
            return Ok(0.);
        }
        Ok(mass(self.read(s)?)?.0)
    }
    fn area(&mut self, s: &Solid) -> R<f64> {
        #[cfg(any(feature = "supplement", feature = "observed"))]
        if self.cached(s)?.part.is_none() {
            return Ok(0.);
        }
        Ok(mass(self.read(s)?)?.1)
    }
    fn centroid(&mut self, s: &Solid) -> R<Option<Point>> {
        #[cfg(any(feature = "supplement", feature = "observed"))]
        if self.cached(s)?.part.is_none() {
            return Ok(None);
        }
        Ok(Some(moments(self.read(s)?)?.0))
    }
    fn inertia(&mut self, s: &Solid) -> R<Matrix> {
        #[cfg(any(feature = "supplement", feature = "observed"))]
        if self.cached(s)?.part.is_none() {
            return Ok([[0.; 3]; 3]);
        }
        Ok(moments(self.read(s)?)?.1)
    }
    fn check(&mut self, s: &Solid) -> R<Vec<String>> {
        #[cfg(any(feature = "supplement", feature = "observed"))]
        if self.cached(s)?.part.is_none() {
            return Ok(vec![]);
        }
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
        #[cfg(any(feature = "supplement", feature = "observed"))]
        if self.cached(s)?.part.is_none() {
            return Ok(vec![Side::Out; points.len()]);
        }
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
                _ => {
                    if env::var("PARTDOWN_TRACE_AMBIGUITY").as_deref() == Ok("1") {
                        eprintln!("ambiguous point {p:?} in {}", self.cached(s)?.path);
                    }
                    Err(Refusal::failed("ambiguous STEP point"))
                }
            })
            .collect()
    }
    fn raycast(&mut self, s: &Solid, o: Point, d: Point) -> R<Vec<f64>> {
        #[cfg(any(feature = "supplement", feature = "observed"))]
        if self.cached(s)?.part.is_none() {
            return Ok(vec![]);
        }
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
        #[cfg(any(feature = "supplement", feature = "observed"))]
        assert_eq!(self.request(&json!({"reset":true})), json!(true));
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
    if cfg!(all(feature = "observed", feature = "supplement")) {
        return Err("choose one adapter".into());
    }
    let args = env::args().collect::<Vec<_>>();
    if args.len() != 5 {
        return Err("usage: partdown-original COMPILER ID_FILE THREADS NEW_REPORT".into());
    }
    let input = fs::read_to_string(&args[2]).map_err(|e| e.to_string())?;
    let ids: std::collections::HashSet<_> = input.lines().collect();
    let threads = args[3].parse::<usize>().map_err(|e| e.to_string())?;
    let mut corpus = generate::cases(1);
    if cfg!(any(feature = "supplement", feature = "observed"))
        && ids.iter().any(|id| id.starts_with("step-nist-"))
    {
        corpus.extend(generate::nist_cases(std::path::Path::new("upstream/nist"))?);
    }
    let cases = corpus
        .into_iter()
        .filter(|c| ids.contains(c.id.as_str()))
        .collect::<Vec<_>>();
    if cases.len() != ids.len() || cases.is_empty() || threads == 0 {
        return Err("invalid selection".into());
    }
    let negative = cases[0].refuse;
    // Opt-in B18 recordings have their own worker and never mix with geometry.
    let rejection = cfg!(feature = "observed")
        && env::var("PARTDOWN_B18").as_deref() == Ok("dimensions");
    if rejection && (!negative || threads != 1) {
        return Err("dimension probes require one thread and rejected inputs".into());
    }
    if cfg!(feature = "observed") && negative && !rejection {
        return Err("no observed rejection contract".into());
    }
    if cases.iter().any(|c| c.refuse != negative) {
        return Err("run rejection cases separately".into());
    }
    // Springcraft starts a separate calibration kernel, then dispatches
    // cases in corpus order with exactly one reset after each case.
    let script = match env::var("PARTDOWN_SUITE_MODE").as_deref() {
        Err(_) if !rejection => None,
        Ok("record" | "replay") if !cfg!(feature = "observed") || threads != 1 => {
            return Err("suite requires --features observed and one thread".into());
        }
        Ok("record" | "replay") if rejection => Some("suite/dimensions.py"),
        Err(_) if rejection => return Err("missing B18 session mode".into()),
        Ok("record" | "replay") if env::var("PARTDOWN_EXCHANGE").as_deref() == Ok("roundtrip") => {
            Some("suite/roundtrip.py")
        }
        Ok("record") => Some("suite/record.py"),
        Ok("replay") => Some("suite/replay.py"),
        _ => return Err("unknown suite mode".into()),
    };
    let order = cases
        .iter()
        .map(|c| c.id.as_str())
        .collect::<Vec<_>>()
        .join("\n");
    let sessions = AtomicUsize::new(0);
    let result = run::run(
        || {
            let session = script.map(|path| {
                let ids = if sessions.fetch_add(1, Ordering::Relaxed) == 0 {
                    ""
                } else {
                    &order
                };
                (path, ids)
            });
            Bridge::new(&args[1], negative, session)
        },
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
