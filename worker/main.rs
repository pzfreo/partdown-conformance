//! Springcraft calls become complete Partdown documents. The only geometry
//! builder is the normal PartUp CLI. Quiddity scores builds. OCCT can remeasure saved misses.
mod linear_sections;
mod measure;
mod occt;
use brep_conformance::{
    generate::{Act, Feature},
    run::TOLERANCE,
};
use brep_protocol::{
    Kernel, Refusal,
    model::{Frame, Op, Primitive, Side, Vec3},
    profile::Profile,
};
use measure::Export;
use partdown_corpus::partdown::Document;
use std::{
    env,
    ffi::OsString,
    fs,
    path::{Path, PathBuf},
    process::{Command, Stdio},
    rc::Rc,
    time::{SystemTime, UNIX_EPOCH},
};

type R<T> = Result<T, Refusal>;
type Point = Vec3;
type Matrix = [Point; 3];

enum Source {
    Make(Primitive),
    Loft(Frame, Vec<Profile>, Vec<f64>),
    Boolean(Op, Rc<Source>, Rc<Source>),
    Edit(Rc<Source>, Feature),
    Import(String),
    Split(String, Frame, bool),
    Placed(String, [[f64; 4]; 3]),
    // Keep the actual standalone recipe even when its previous build was empty.
    KnownEmpty(Rc<Source>),
}

impl Source {
    fn write<'a>(
        &'a self,
        doc: &mut Document,
        input: &mut Option<&'a str>,
    ) -> Result<String, String> {
        match self {
            Self::KnownEmpty(recipe) => recipe.write(doc, input),
            Self::Make(p) => doc.direct(p),
            Self::Loft(frame, profiles, heights) => {
                let sections = profiles
                    .iter()
                    .zip(heights.iter().copied())
                    .collect::<Vec<_>>();
                doc.loft(frame, &sections)
            }
            Self::Boolean(op, a, b) => {
                let left = a.write(doc, input)?;
                let right = if Rc::ptr_eq(a, b) {
                    left.clone()
                } else {
                    b.write(doc, input)?
                };
                Ok(doc.boolean(*op, &left, &right))
            }
            Self::Edit(s, f) => {
                if f.act == Act::OffsetFaces
                    && let Self::Make(p) = s.as_ref()
                {
                    return doc.local_offset(p, f);
                }
                let stock = s.write(doc, input)?;
                doc.edit(&stock, f)
            }
            Self::Split(text, plane, positive) => {
                if input.replace(text).is_some() {
                    return Err("multiple STEP inputs in a single document".into());
                }
                Ok(doc.split_input(plane, *positive))
            }
            Self::Import(text) | Self::Placed(text, _) => {
                if input.is_some() {
                    return Err("multiple STEP inputs in a single document".into());
                }
                *input = Some(text);
                if let Self::Placed(_, matrix) = self {
                    doc.placed_input(*matrix)
                } else {
                    Ok(doc.input())
                }
            }
        }
    }
}

struct Solid {
    source: Rc<Source>,
    export: Export,
    dir: PathBuf,
    log: std::cell::RefCell<serde_json::Value>,
    logged_mass: std::cell::Cell<bool>,
}

impl Solid {
    // Persist only queries that actually returned. A worker killed by a
    // timeout leaves the previous complete JSON record in place.
    fn record(&self, suffix: &str, value: serde_json::Value) {
        let reader = match &self.export {
            Export::Empty => return,
            Export::Occt { .. } => "occt",
            Export::Step { .. } => "quiddity",
        };
        let mut log = self.log.borrow_mut();
        log[format!("{reader}{suffix}")] = value;
        let tmp = self.dir.join("measurements.tmp");
        fs::write(&tmp, serde_json::to_vec(&*log).unwrap()).unwrap();
        fs::rename(tmp, self.dir.join("measurements.json")).unwrap();
    }

    fn mass(&self) -> R<(f64, f64)> {
        let value = self.export.mass();
        if !self.logged_mass.replace(true) {
            self.record("", serde_json::json!(value.as_ref().ok()));
        }
        value
    }
}

fn export_record(bytes: &[u8], original: Option<&Path>) -> serde_json::Value {
    use sha2::{Digest, Sha256};
    let digest = Sha256::digest(bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect::<String>();
    if let Some(dir) = original {
        let path = dir.join("measurements.json");
        if path.is_file() {
            let mut log: serde_json::Value =
                serde_json::from_slice(&fs::read(path).unwrap()).unwrap();
            assert_eq!(log["sha256"], digest, "primary measurement bytes changed");
            log["occt"] = serde_json::Value::Null;
            return log;
        }
    }
    serde_json::json!({"sha256":digest,"quiddity":null,"occt":null})
}

struct Compiler {
    cli: OsString,
    secondary: Option<Rc<std::cell::RefCell<occt::Reader>>>,
    reader_name: String,
    positions: Option<Vec<usize>>,
    version: String,
    root: PathBuf,
    replay: Option<Recording>,
    case: usize,
    call: usize,
    step_input: bool,
    normals: bool,
    closest: bool,
    interference: bool,
    drawings: bool,
    screw: bool,
    sweep: bool,
    cylinder: bool,
    curvature: bool,
    raw_profiles: bool,
    sweep_path: bool,
}

struct Recording {
    metadata: String,
    cases: std::collections::BTreeMap<usize, PathBuf>,
}

impl Recording {
    fn open(session: &Path) -> std::io::Result<Self> {
        let mut metadata = None;
        let mut cases = std::collections::BTreeMap::new();
        for worker in fs::read_dir(session)? {
            let root = worker?.path();
            let version = fs::read_to_string(root.join("version.txt"))?;
            if metadata.get_or_insert_with(|| version.clone()) != &version {
                return Err(std::io::Error::other("mixed recording configurations"));
            }
            for entry in fs::read_dir(root)? {
                let entry = entry?;
                if !entry.file_type()?.is_dir() {
                    continue;
                }
                let index = entry
                    .file_name()
                    .to_string_lossy()
                    .parse::<usize>()
                    .map_err(|_| std::io::Error::other("unexpected case folder"))?;
                if cases.insert(index, entry.path()).is_some() {
                    return Err(std::io::Error::other("ambiguous recorded case index"));
                }
            }
        }
        Ok(Self {
            metadata: metadata.ok_or_else(|| std::io::Error::other("empty recording"))?,
            cases,
        })
    }
}

// The upstream Remote starts a replacement with a reset command. Resume at
// the *last* case, so that this reset advances exactly once. The single
// worker's case folders are already persisted before any measurement.
fn last_recorded_case(parent: &Path) -> std::io::Result<usize> {
    let mut last = 0;
    if parent.exists() {
        for worker in fs::read_dir(parent)? {
            for entry in fs::read_dir(worker?.path())? {
                let entry = entry?;
                if entry.file_type()?.is_dir() {
                    let name = entry.file_name();
                    let index = name
                        .to_string_lossy()
                        .parse::<usize>()
                        .map_err(|_| std::io::Error::other("unexpected case folder"))?;
                    last = last.max(index);
                }
            }
        }
    }
    Ok(last)
}

impl Compiler {
    fn new() -> Result<Self, String> {
        let cli = env::var_os("PARTUP").unwrap_or_else(|| "partup".into());
        let mut parent = PathBuf::from("target/partdown-runs");
        let mut step_input = false;
        let mut normals = false;
        let mut closest = false;
        let mut interference = false;
        let mut drawings = false;
        let mut screw = false;
        let mut sweep = false;
        let mut cylinder = false;
        let mut curvature = false;
        let mut raw_profiles = false;
        let mut sweep_path = false;
        let mut replay = None;
        let mut secondary = None;
        let mut positions = None;
        let mut args = env::args_os().skip(1);
        while let Some(arg) = args.next() {
            if arg == "--archive" {
                parent = args.next().ok_or("missing archive directory")?.into();
            } else if arg == "--replay" {
                let session = PathBuf::from(args.next().ok_or("missing replay directory")?);
                replay = Some(Recording::open(&session).map_err(|e| e.to_string())?);
            } else if arg == "--occt-recording" {
                let map = args.next().ok_or("missing index map")?;
                positions = Some(
                    fs::read_to_string(map)
                        .map_err(|e| e.to_string())?
                        .lines()
                        .map(|n| n.parse().unwrap())
                        .collect(),
                );
                secondary = Some(Rc::new(std::cell::RefCell::new(
                    occt::Reader::start().map_err(|e| format!("OCCT helper: {e}"))?,
                )));
            } else if arg == "--cylinder" {
                cylinder = true;
            } else if arg == "--raw-profiles" {
                raw_profiles = true;
            } else if arg == "--curvature" {
                curvature = true;
            } else if arg == "--sweep-path" {
                sweep_path = true;
            } else if arg == "--sweep" {
                sweep = true;
            } else if arg == "--screw" {
                screw = true;
            } else if arg == "--interference" {
                interference = true;
            } else if arg == "--drawings" {
                drawings = true;
            } else if arg == "--closest" {
                closest = true;
            } else if arg == "--normals" {
                normals = true;
            } else if arg == "--step-input" {
                step_input = true;
            } else {
                return Err(
                    "usage: partup-springcraft [--archive DIR] [--replay DIR] [--step-input] [--normals] [--closest] [--drawings] [--interference] [--screw] [--sweep] [--sweep-path] [--cylinder] [--curvature] [--raw-profiles]"
                        .into(),
                );
            }
        }
        let (version, reader_name) = if let Some(helper) = &secondary {
            let metadata = &replay.as_ref().ok_or("OCCT requires a recording")?.metadata;
            let mut lines = metadata.lines();
            let version = lines.next().ok_or("missing compiler version")?.to_owned();
            if lines.next() != Some("Quiddity 0.7.3") {
                return Err("expected a Quiddity recording".into());
            }
            step_input = match lines.next() {
                Some("STEP input enabled: true") => true,
                Some("STEP input enabled: false") => false,
                _ => return Err("unknown recording configuration".into()),
            };
            normals = false;
            closest = false;
            interference = false;
            drawings = false;
            screw = false;
            sweep = false;
            cylinder = false;
            curvature = false;
            raw_profiles = false;
            sweep_path = false;
            for flag in lines {
                match flag {
                    "Normals enabled: true" => normals = true,
                    "Screw enabled: true" => screw = true,
                    "Sweep enabled: true" => sweep = true,
                    "Cylinder enabled: true" => cylinder = true,
                    "Curvature enabled: true" => curvature = true,
                    "Raw profiles: true" => raw_profiles = true,
                    "Sweep path enabled: true" => sweep_path = true,
                    "Closest enabled: true" => closest = true,
                    "Drawings enabled: true" => drawings = true,
                    "Interference enabled: true" => interference = true,
                    _ => return Err("unknown recording configuration".into()),
                }
            }
            (
                version,
                format!("{} (Gauss-Kronrod)", helper.borrow().version),
            )
        } else {
            let v = Command::new(&cli)
                .arg("--version")
                .stdin(Stdio::null())
                .output()
                .map_err(|e| format!("cannot run {cli:?}: {e}"))?;
            let version = String::from_utf8_lossy(&v.stdout).trim().to_string();
            if !v.status.success() || version.is_empty() {
                return Err("PartUp --version failed".into());
            }
            (version, "Quiddity 0.7.3".to_owned())
        };
        let case = last_recorded_case(&parent).map_err(|e| e.to_string())?;
        let root = parent.join(format!(
            "{}-{}",
            std::process::id(),
            SystemTime::now()
                .duration_since(UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        fs::create_dir_all(&parent)
            .and_then(|_| fs::create_dir(&root))
            .map_err(|e| e.to_string())?;
        fs::write(
            root.join("version.txt"),
            format!(
                "{version}\n{reader_name}\nSTEP input enabled: {step_input}\n{}{}{}{}{}{}{}{}{}{}",
                if interference {
                    "Interference enabled: true\n"
                } else {
                    ""
                },
                if drawings {
                    "Drawings enabled: true\n"
                } else {
                    ""
                },
                if raw_profiles {
                    "Raw profiles: true\n"
                } else {
                    ""
                },
                if curvature {
                    "Curvature enabled: true\n"
                } else {
                    ""
                },
                if cylinder {
                    "Cylinder enabled: true\n"
                } else {
                    ""
                },
                if sweep_path {
                    "Sweep path enabled: true\n"
                } else {
                    ""
                },
                if sweep { "Sweep enabled: true\n" } else { "" },
                if screw { "Screw enabled: true\n" } else { "" },
                if closest {
                    "Closest enabled: true\n"
                } else {
                    ""
                },
                if normals {
                    "Normals enabled: true\n"
                } else {
                    ""
                }
            ),
        )
        .map_err(|e| e.to_string())?;
        Ok(Self {
            cli,
            secondary,
            reader_name,
            positions,
            version,
            root,
            replay,
            case,
            call: 0,
            step_input,
            normals,
            closest,
            interference,
            drawings,
            screw,
            sweep,
            cylinder,
            curvature,
            raw_profiles,
            sweep_path,
        })
    }

    fn compile(&mut self, recipe: Source) -> R<Solid> {
        self.call += 1;
        let relative = format!("{:05}/{:04}", self.case, self.call);
        let dir = self.root.join(&relative);
        let prior = self.replay.as_ref().map(|base| {
            let index = self
                .positions
                .as_ref()
                .map_or(self.case, |map| map[self.case]);
            base.cases[&index].join(format!("{:04}", self.call))
        });
        fs::create_dir_all(&dir).expect("cannot create build directory");
        let mut doc = Document::default();
        let mut input = None;
        let written =
            if matches!(&recipe, Source::Make(Primitive::Cylinder { .. })) && !self.cylinder {
                Err("no direct cylinder constructor".into())
            } else {
                let guard = match &recipe {
                    Source::Make(p) if self.raw_profiles => {
                        partdown_corpus::partdown::check_raw_profile(p)
                    }
                    _ => Ok(()),
                };
                guard.and_then(|_| recipe.write(&mut doc, &mut input))
            };
        if let Err(reason) = written {
            if let Some(record) = &prior {
                assert_eq!(
                    fs::read_to_string(record.join("unsupported.txt")).unwrap(),
                    reason
                );
            }
            fs::write(dir.join("unsupported.txt"), &reason).unwrap();
            return Err(Refusal::unsupported(reason));
        }
        let file = dir.join("input.part");
        if let Some(record) = &prior {
            // Recompile the archived bytes only if the live request is identical.
            // A missing or mismatched file is a harness fault, never a refusal.
            let saved = fs::read(record.join("input.part")).unwrap();
            assert!(saved == doc.finish().as_bytes(), "replay source mismatch");
            fs::write(&file, saved).unwrap();
            let sibling = record.join("input.step");
            assert_eq!(sibling.exists(), input.is_some());
            if let Some(text) = input {
                let bytes = fs::read(sibling).unwrap();
                assert!(bytes == text.as_bytes(), "replay STEP mismatch");
                fs::write(dir.join("input.step"), bytes).unwrap();
            }
        } else {
            fs::write(&file, doc.finish()).unwrap();
            if let Some(text) = input {
                fs::write(dir.join("input.step"), text).unwrap();
            }
        }
        let output = dir.join("output.step");
        let mut log = serde_json::Value::Null;
        let export = if let Some(reader) = &self.secondary {
            let record = prior.unwrap();
            let old = record.join("output.step");
            if old.is_file() {
                let bytes = fs::read(&old).unwrap();
                fs::write(&output, &bytes).unwrap();
                let file = occt::File {
                    path: output,
                    reader: reader.clone(),
                    props: Default::default(),
                };
                // The OCCT worker must never time a second Quiddity read
                // or precompute a later volume query during construction.
                log = export_record(&bytes, Some(&record));
                fs::write(
                    dir.join("measurements.json"),
                    serde_json::to_vec(&log).unwrap(),
                )
                .unwrap();
                Export::Occt {
                    text: String::from_utf8(bytes).unwrap(),
                    file: Box::new(file),
                }
            } else {
                let msg = fs::read_to_string(record.join("stderr.txt"))
                    .expect("missing recorded diagnostic");
                assert!(
                    msg.starts_with("error:"),
                    "missing export without a compiler diagnostic"
                );
                fs::write(dir.join("stderr.txt"), &msg).unwrap();
                refusal(&recipe, &record.join("input.part"), &msg)?
            }
        } else {
            let result = Command::new(&self.cli)
                .arg("build")
                .arg(&file)
                .arg("-o")
                .arg(&output)
                .stdin(Stdio::null())
                .output()
                .expect("cannot launch PartUp");
            fs::write(dir.join("stderr.txt"), &result.stderr).unwrap();
            fs::write(dir.join("stdout.txt"), &result.stdout).unwrap();
            if result.status.success() {
                let bytes = fs::read(output).expect("compiler returned no STEP");
                log = export_record(&bytes, None);
                Export::parse(bytes)
            } else {
                let error = String::from_utf8_lossy(&result.stderr);
                assert!(
                    result.status.code() == Some(1) && !output.exists(),
                    "PartUp {}: {error}",
                    result.status
                );
                refusal(&recipe, &file, &error)?
            }
        };
        let mut source = Rc::new(recipe);
        if matches!(export, Export::Empty) {
            source = Rc::new(Source::KnownEmpty(source));
        }
        Ok(Solid {
            source,
            export,
            dir,
            log: log.into(),
            logged_mass: false.into(),
        })
    }
    fn pair(&mut self, op: Op, a: &Solid, b: &Solid) -> R<Solid> {
        self.compile(Source::Boolean(op, a.source.clone(), b.source.clone()))
    }
    fn edit(&mut self, act: Act, s: &Solid, points: &[Point], size: f64) -> R<Solid> {
        let f = Feature {
            act,
            points: points.to_vec(),
            size,
            pull: None,
            radii: vec![],
            matrix: None,
        };
        self.compile(Source::Edit(s.source.clone(), f))
    }
}

// Only the compiler's explicit empty-set signal represents an empty result.
// Parser/unsupported diagnostics are never counted as required rejections.
fn refusal(source: &Source, file: &Path, error: &str) -> R<Export> {
    let msg = error
        .trim()
        .strip_prefix(&format!("error: {}:", file.display()))
        .unwrap_or(error)
        .trim();
    // Newer builds identify the actual failing binding. A named empty
    // result is conclusive only when it belongs to the requested final operation.
    if matches!(
        source,
        Source::Boolean(Op::Intersection | Op::Difference, _, _)
    ) && let Ok(name) = source.write(&mut Document::default(), &mut None)
        && msg == format!("kernel: {name}: boolean removed all material")
    {
        return Ok(Export::Empty);
    }
    if msg == "kernel: boolean removed all material"
        && let Source::Boolean(Op::Difference | Op::Intersection, left, right) = source
    {
        // A generic error cannot tell us whether the compiler reached the
        // final Boolean after repeating a known empty intermediate.
        if !matches!(left.as_ref(), Source::KnownEmpty(_))
            && !matches!(right.as_ref(), Source::KnownEmpty(_))
        {
            return Ok(Export::Empty);
        }
    }
    // PartUp distinguishes invalid regions from unsupported ones, even
    // when both messages locate the same type of self-intersection.
    if matches!(
        source,
        Source::Make(Primitive::Extrude { .. } | Primitive::Revolve { .. })
    ) && let Some(point) = msg
        .strip_prefix("invalid input: the region crosses itself near (")
        .and_then(|s| s.strip_suffix(')'))
        && let Some((x, y)) = point.split_once(", ")
        && [x, y]
            .iter()
            .all(|v| v.parse::<f64>().is_ok_and(f64::is_finite))
    {
        return Err(Refusal::invalid(msg));
    }
    // A depth error can include a source line and column. Do not strip
    // coordinates from unrelated diagnostics or accept a parser failure.
    if let Source::Make(Primitive::Extrude { height, .. }) = source
        && *height <= 0.
        && let Some(location) = msg.strip_suffix(": expected positive sweep depth")
        && let Some((line, column)) = location.split_once(':')
        && [line, column]
            .iter()
            .all(|s| s.parse::<usize>().is_ok_and(|x| x > 0))
    {
        return Err(Refusal::invalid(msg));
    }
    // Only a direct two-station cylinder with a matching bad dimension.
    // A tube inside another recipe could have failed for a different reason.
    if let Source::Make(Primitive::Cylinder { radius, height, .. }) = source
        && ((*height == 0. && msg == "kernel: zero length tube segment")
            || (*radius <= 0. && msg == "invalid tube solid0"))
    {
        return Err(Refusal::invalid(msg));
    }
    // The loft_through contract requires rising station heights.
    if msg == "loft sections must advance monotonically"
        && let Source::Loft(_, profiles, heights) = source
        && profiles.len() == heights.len()
        && heights.windows(2).any(|pair| pair[1] < pair[0])
    {
        return Err(Refusal::invalid(msg));
    }
    // PartUp validates finish dimensions before calling the kernel.
    // Match only the exact diagnostic naming the rejected final edit.
    if let Source::Edit(_, edit) = source
        && matches!(edit.act, Act::Chamfer | Act::Fillet)
        && edit.size <= 0.
        && let Ok(name) = source.write(&mut Document::default(), &mut None)
        && msg == format!("invalid edge finish {name}")
    {
        return Err(Refusal::invalid(msg));
    }
    if msg.starts_with("kernel: invalid input:")
        || msg.starts_with("expected positive length")
        || msg.starts_with("expected positive sweep depth")
    {
        return Err(Refusal::invalid(msg));
    }
    if msg.starts_with("kernel:") && !msg.contains("unsupported") {
        return Err(Refusal::failed(msg));
    }
    Err(Refusal::unsupported(format!(
        "PartUp declined source: {msg}"
    )))
}

impl Kernel for Compiler {
    type Solid = Solid;
    fn name(&self) -> String {
        format!(
            "Partdown 2 / PartUp CLI / {}",
            if self.secondary.is_some() {
                "OCCT second opinion"
            } else {
                "Quiddity"
            }
        )
    }
    fn version(&self) -> String {
        format!("{} / {}", self.version, self.reader_name)
    }
    fn tolerance(&self) -> f64 {
        TOLERANCE
    }
    fn configuration(&self) -> String {
        format!(
            "Compiler benchmark, independent STEP measurements. 1e-7 mm is the judge target. PartUp CLI defaults, internal tolerance unknown. STEP input enabled: {}",
            self.step_input
        )
    }
    fn supports(&self) -> Vec<String> {
        let mut ops:Vec<String>="extrude revolve loft loft_through union intersection difference fillet chamfer shell offset_faces volume area check classify centroid inertia bounding_box raycast write_step".split_whitespace().map(str::to_owned).collect();
        if self.cylinder {
            ops.push("cylinder".into());
        }
        if self.curvature {
            ops.push("curvature".into());
        }
        if self.sweep_path {
            ops.push("sweep_path".into());
        }
        if self.sweep {
            ops.push("sweep".into());
        }
        if self.screw {
            ops.push("screw".into());
        }
        if self.interference && self.secondary.is_none() {
            ops.push("interference".into());
        }
        if self.drawings && self.secondary.is_some() {
            ops.extend(["section", "project"].map(String::from));
        }
        if self.drawings && self.secondary.is_none() {
            ops.extend(["section", "project", "display"].map(String::from));
        }
        if self.closest {
            ops.push("closest".into());
        }
        if self.normals {
            ops.push("normal".into());
        }
        if self.step_input {
            ops.push("read_step".into());
            ops.push("transform".into());
            ops.push("split".into());
        }
        ops
    }
    fn make(&mut self, p: &Primitive) -> R<Solid> {
        self.compile(Source::Make(p.clone()))
    }
    fn loft_through(&mut self, f: &Frame, p: &[Profile], h: &[f64]) -> R<Solid> {
        if p.len() != h.len() {
            return Err(Refusal::unsupported("unpaired loft sections"));
        }
        self.compile(Source::Loft(*f, p.to_vec(), h.to_vec()))
    }
    fn union(&mut self, a: &Solid, b: &Solid) -> R<Solid> {
        self.pair(Op::Union, a, b)
    }
    fn interference(&mut self, a: &Solid, b: &Solid) -> R<brep_protocol::Meeting> {
        if !self.interference || self.secondary.is_some() {
            return Err(Refusal::unsupported("interference unavailable"));
        }
        if !a.export.issues().is_empty() || !b.export.issues().is_empty() {
            return Err(Refusal::failed("invalid interference operand"));
        }
        let key = format!("_pair_{}", b.dir.file_name().unwrap().to_str().unwrap());
        if let Some((lower, gap)) = a.export.separation(&b.export) {
            a.record(
                &key,
                serde_json::json!({"projected_lower":lower,"ray_upper":gap}),
            );
            return Ok(brep_protocol::Meeting { volume: 0., gap });
        }
        let common = self.intersection(a, b)?;
        if !common.export.issues().is_empty() {
            return Err(Refusal::failed("invalid common volume"));
        }
        let volume = common.mass()?.0;
        if !volume.is_finite() || volume <= 0. {
            return Err(Refusal::failed("no positive intersection or certified gap"));
        }
        a.record(
            &key,
            serde_json::json!({"intersection":self.call,"volume":volume}),
        );
        Ok(brep_protocol::Meeting { volume, gap: 0. })
    }
    fn intersection(&mut self, a: &Solid, b: &Solid) -> R<Solid> {
        self.pair(Op::Intersection, a, b)
    }
    fn difference(&mut self, a: &Solid, b: &Solid) -> R<Solid> {
        self.pair(Op::Difference, a, b)
    }
    fn fillet(&mut self, s: &Solid, e: &[Point], r: f64) -> R<Solid> {
        self.edit(Act::Fillet, s, e, r)
    }
    fn chamfer(&mut self, s: &Solid, e: &[Point], r: f64) -> R<Solid> {
        self.edit(Act::Chamfer, s, e, r)
    }
    fn offset_faces(&mut self, s: &Solid, f: &[Point], d: f64) -> R<Solid> {
        let edited = self.edit(Act::OffsetFaces, s, f, d)?;
        if let Source::Make(p) = s.source.as_ref()
            && p.frame() != Frame::at([0.; 3])
        {
            return self.transform(&edited, Document::to_world(&p.frame()));
        }
        Ok(edited)
    }
    fn shell(&mut self, s: &Solid, f: &[Point], t: f64) -> R<Solid> {
        self.edit(Act::Shell, s, f, t)
    }
    fn write_step(&mut self, s: &Solid) -> R<String> {
        match &s.export {
            Export::Empty => Err(Refusal::unsupported("no STEP for empty set")),
            Export::Step { text, .. } | Export::Occt { text, .. } => Ok(text.clone()),
        }
    }
    fn split(&mut self, s: &Solid, origin: Point, normal: Point) -> R<(Solid, Solid)> {
        if !self.step_input {
            return Err(Refusal::unsupported("STEP placement disabled"));
        }
        let plane = Frame::along(origin, normal);
        let stock = self.write_step(s)?;
        let mut piece = |positive| {
            let local = self.compile(Source::Split(stock.clone(), plane.clone(), positive))?;
            self.transform(&local, Document::to_world(&plane))
        };
        Ok((piece(true)?, piece(false)?))
    }
    fn transform(&mut self, s: &Solid, matrix: [[f64; 4]; 3]) -> R<Solid> {
        if !self.step_input {
            return Err(Refusal::unsupported("STEP placement disabled"));
        }
        let text = self.write_step(s)?;
        self.compile(Source::Placed(text, matrix))
    }
    fn read_step(&mut self, text: &str) -> R<Solid> {
        if !self.step_input {
            return Err(Refusal::unsupported(
                "STEP import disabled for this compiler",
            ));
        }
        self.compile(Source::Import(text.into()))
    }
    fn volume(&mut self, s: &Solid) -> R<f64> {
        Ok(s.mass()?.0)
    }
    fn area(&mut self, s: &Solid) -> R<f64> {
        Ok(s.mass()?.1)
    }
    fn check(&mut self, s: &Solid) -> R<Vec<String>> {
        let issues = s.export.issues();
        s.record("_issues", serde_json::json!(&issues));
        Ok(issues)
    }
    fn centroid(&mut self, s: &Solid) -> R<Option<Point>> {
        Ok(s.export.moments()?.0)
    }
    fn inertia(&mut self, s: &Solid) -> R<Matrix> {
        Ok(s.export.moments()?.1)
    }
    fn curvature(&mut self, s: &Solid, p: &[Point]) -> R<Vec<Option<[f64; 2]>>> {
        if !self.curvature {
            return Err(Refusal::unsupported("curvature disabled"));
        }
        s.export.curvature(p)
    }
    fn section(&mut self, s: &Solid, o: Point, n: Point, t: f64) -> R<Vec<Vec<Point>>> {
        if self.drawings
            && let Export::Occt { file, .. } = &s.export
        {
            let [x, y, z] = o;
            let [u, v, w] = n;
            return file.query(&format!(
                "section {x} {y} {z} {u} {v} {w} {TOLERANCE} {}",
                t / 10.0
            ));
        }
        let drawing = s.export.drawing(self.drawings, t)?;
        if let Some((line, audit)) = drawing.radial_section(o, n, t) {
            s.record("_radial_section", audit);
            return Ok(vec![line]);
        }
        if let Export::Step { part, .. } = &s.export
            && let Some(lines) = linear_sections::measure(part, o, n)
        {
            s.record(
                "_straight_section",
                serde_json::json!({"origin":o,"normal":n,"pieces":lines}),
            );
            return Ok(lines);
        }
        drawing.section_lines(o, n)
    }
    fn project(&mut self, s: &Solid, d: Point, t: f64) -> R<brep_protocol::Projection> {
        if self.drawings
            && let Export::Occt { file, .. } = &s.export
        {
            let [x, y, z] = d.map(|v| -v);
            let ([u, v, w], _) = brep_protocol::view_axes(d);
            let (visible, hidden) =
                file.query(&format!("project {x} {y} {z} {u} {v} {w} {}", t / 10.0))?;
            return Ok(brep_protocol::Projection::new(visible, hidden));
        }
        let (projection, audit) = s.export.drawing(self.drawings, t)?.projection_lines(d)?;
        if let Some(data) = audit {
            s.record("_rim_visibility", data);
        }
        Ok(projection)
    }
    fn display(&mut self, s: &Solid, t: f64) -> R<brep_protocol::Display> {
        s.export.drawing(self.drawings, t)?.display_mesh(t)
    }
    fn closest(&mut self, s: &Solid, p: &[Point]) -> R<Vec<Point>> {
        if !self.closest {
            return Err(Refusal::unsupported("closest disabled"));
        }
        s.export.closest(p)
    }
    fn normal(&mut self, s: &Solid, p: &[Point]) -> R<Vec<Option<Point>>> {
        if !self.normals {
            return Err(Refusal::unsupported("normal disabled"));
        }
        s.export.normal(p)
    }
    fn classify(&mut self, s: &Solid, p: &[Point]) -> R<Vec<Side>> {
        s.export.classify(p)
    }
    fn bounding_box(&mut self, s: &Solid) -> R<[Point; 2]> {
        s.export.bounds()
    }
    fn raycast(&mut self, s: &Solid, o: Point, d: Point) -> R<Vec<f64>> {
        Ok(s.export.hits(&[(o, d)])?.pop().unwrap())
    }
    fn raycasts(&mut self, s: &Solid, rays: &[(Point, Point)]) -> R<Vec<Vec<f64>>> {
        s.export.hits(rays)
    }
    fn reset(&mut self) {
        self.case += 1;
        self.call = 0;
    }
}
fn main() -> Result<(), String> {
    brep_protocol::serve(&mut Compiler::new()?).map_err(|e| e.to_string())
}

#[cfg(test)]
mod tests {
    use super::*;
    use brep_protocol::Kind;

    #[test]
    fn no_reconstructed_geometry_or_replacement_operands() {
        let src = Rc::new(Source::Import("opaque".into()));
        let difference = Source::Boolean(Op::Difference, src.clone(), src.clone());
        let mut d = Document::default();
        let mut input = None;
        difference.write(&mut d, &mut input).unwrap();
        assert_eq!(input, Some("opaque"));
        assert_eq!(d.finish().matches("import(").count(), 1);
        assert!(d.finish().contains("difference(solid0, solid0)"));
    }

    #[test]
    fn crossing_requires_an_explicit_invalid_region_on_a_direct_profile() {
        let source = Source::Make(Primitive::Extrude {
            frame: Frame::at([0.; 3]),
            profile: Profile { loops: vec![] },
            height: 1.,
        });
        let file = Path::new("input.part");
        let valid = "invalid input: the region crosses itself near (-1.25, 0.5)";
        let other = Source::Import("input.step".into());
        for (recipe, msg, kind) in [
            (&source, valid, Kind::Invalid),
            (&other, valid, Kind::Unsupported),
            (
                &source,
                "unsupported: the region crosses itself near (-1.25, 0.5)",
                Kind::Unsupported,
            ),
            (
                &source,
                "invalid input: the region crosses itself near (NaN, 1)",
                Kind::Unsupported,
            ),
            (
                &source,
                "invalid input: the region crosses itself near (0, 1) extra",
                Kind::Unsupported,
            ),
        ] {
            let err = refusal(recipe, file, &format!("error: input.part: {msg}"))
                .err()
                .unwrap();
            assert_eq!(err.kind, kind);
        }
    }

    #[test]
    fn located_depth_errors_are_specific_to_nonpositive_extrusions() {
        let signal = "6:29: expected positive sweep depth";
        for (height, msg, invalid) in [
            (0., signal, true),
            (1., signal, false),
            (0., "1:2: unknown sweep", false),
            (0., "line:2: expected positive sweep depth", false),
            (0., "0:3: expected positive sweep depth", false),
            (0., "1:2: expected positive sweep depth here", false),
        ] {
            let src = Source::Make(Primitive::Extrude {
                frame: Frame::at([0.; 3]),
                profile: Profile { loops: vec![] },
                height,
            });
            let error = refusal(&src, Path::new("input.part"), msg).err().unwrap();
            assert_eq!(error.kind == Kind::Invalid, invalid);
        }
    }

    #[test]
    fn tube_diagnostics_require_the_specific_invalid_dimension() {
        let zero = "kernel: zero length tube segment";
        let diameter = "invalid tube solid0";
        for (radius, height, diagnostic, invalid) in [
            (1., 0., zero, true),
            (0., 3., diameter, true),
            (-1., 3., diameter, true),
            (1., 3., zero, false),
            (1., 0., diameter, false),
            (0., 3., zero, false),
            (-1., 3., "invalid tube solid1", false),
            (-1., 3., "unknown tube", false),
        ] {
            let src = Source::Make(Primitive::Cylinder {
                frame: Frame::at([0.; 3]),
                radius,
                height,
            });
            let error = refusal(&src, Path::new("input.part"), diagnostic)
                .err()
                .unwrap();
            assert_eq!(error.kind == Kind::Invalid, invalid);
        }
    }

    #[test]
    fn reversed_loft_needs_both_the_diagnostic_and_a_decrease() {
        let message = "loft sections must advance monotonically";
        for (end, diagnostic, expected) in [
            (1., message, Kind::Invalid),
            (2., message, Kind::Unsupported),
            (3., message, Kind::Unsupported),
            (1., "unknown loft", Kind::Unsupported),
        ] {
            let src = Source::Loft(
                Frame::at([0.; 3]),
                vec![Profile { loops: vec![] }; 3],
                vec![0., 2., end],
            );
            assert_eq!(
                refusal(&src, Path::new("input.part"), diagnostic)
                    .err()
                    .unwrap()
                    .kind,
                expected
            );
        }
    }

    #[test]
    fn invalid_finish_requires_matching_size_edit_and_diagnostic() {
        for (size, act, diagnostic, expected) in [
            (
                -1.,
                Act::Chamfer,
                "invalid edge finish solid1",
                Kind::Invalid,
            ),
            (0., Act::Fillet, "invalid edge finish solid1", Kind::Invalid),
            (
                1.,
                Act::Fillet,
                "invalid edge finish solid1",
                Kind::Unsupported,
            ),
            (
                0.,
                Act::Shell,
                "invalid edge finish solid1",
                Kind::Unsupported,
            ),
            (
                0.,
                Act::Chamfer,
                "invalid edge finish solid0",
                Kind::Unsupported,
            ),
            (0., Act::Chamfer, "parse error", Kind::Unsupported),
        ] {
            let edit = Feature {
                act,
                size,
                points: vec![[1., 0., 0.]],
                pull: None,
                radii: vec![],
                matrix: None,
            };
            let source = Source::Edit(Rc::new(Source::Import("stock".into())), edit);
            let error = refusal(&source, Path::new("input.part"), diagnostic)
                .err()
                .unwrap();
            assert_eq!(error.kind, expected);
        }
    }

    #[test]
    fn exact_empty_signal_only_for_relevant_boolean() {
        let stock = Rc::new(Source::Import("example".into()));
        let file = Path::new("input.part");
        let signal = "error: input.part:kernel: boolean removed all material\n";
        let source = Rc::new(Source::Boolean(
            Op::Intersection,
            stock.clone(),
            stock.clone(),
        ));
        assert!(matches!(refusal(&source, file, signal), Ok(Export::Empty)));
        let named = "kernel: solid1: boolean removed all material";
        assert!(matches!(refusal(&source, file, named), Ok(Export::Empty)));
        assert!(
            refusal(
                &source,
                file,
                "kernel: solid0: boolean removed all material"
            )
            .is_err()
        );
        assert!(refusal(&stock, file, named).is_err());
        assert!(refusal(&stock, file, signal).is_err());
        let empty = Rc::new(Source::KnownEmpty(source.clone()));
        let nested = Source::Boolean(Op::Difference, stock.clone(), empty);
        assert!(matches!(refusal(&nested,file,signal), Err(e) if e.kind==Kind::Failed));
        for message in [
            "expected sibling .part file",
            "unsupported: input",
            "expected parallel independent loft planes",
        ] {
            let e = refusal(&source, file, &format!("error: input.part:{message}"))
                .err()
                .unwrap();
            assert_eq!(e.kind, Kind::Unsupported);
        }
    }
}

#[test]
fn restarted_recordings_require_unique_indices_and_same_configuration() {
    let parent = env::temp_dir().join(format!(
        "partdown-recording-{}-{}",
        std::process::id(),
        SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos()
    ));
    let first = parent.join("one");
    let next = parent.join("two");
    fs::create_dir_all(first.join("00000")).unwrap();
    fs::create_dir_all(next.join("00001")).unwrap();
    for root in [&first, &next] {
        fs::write(root.join("version.txt"), "version").unwrap();
    }
    let recording = Recording::open(&parent).unwrap();
    assert_eq!(recording.cases[&1], next.join("00001"));
    assert_eq!(last_recorded_case(&parent).unwrap(), 1);
    fs::write(next.join("version.txt"), "other").unwrap();
    assert!(Recording::open(&parent).is_err());
    fs::write(next.join("version.txt"), "version").unwrap();
    fs::create_dir(next.join("00000")).unwrap();
    assert!(Recording::open(&parent).is_err());
    fs::remove_dir_all(parent).unwrap();
}
