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
    model::{Frame, Op, PathSeg, Primitive, Side, Vec3},
    profile::{Profile, Seg},
};
use measure::Export;
use partdown_corpus::{partdown::Document, recording::Recording};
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
    TranslatedUnion(Vec<Primitive>),
    BatchDrill(Rc<Source>, Vec<Primitive>),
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
    // Retain the input Boolean tree when locating variable fillet stations.
    fn primitive_tree(&self) -> Option<brep_protocol::model::Shape> {
        use brep_protocol::model::Shape;
        match self {
            Self::Make(p) => Some(Shape::Prim(p.clone())),
            Self::Boolean(op, a, b) => Some(Shape::bool(*op, a.primitive_tree()?, b.primitive_tree()?)),
            _ => None,
        }
    }

    fn write<'a>(
        &'a self,
        doc: &mut Document,
        input: &mut Option<&'a str>,
    ) -> Result<String, String> {
        match self {
            Self::KnownEmpty(recipe) => recipe.write(doc, input),
            Self::Make(p) => doc.direct(p),
            Self::TranslatedUnion(tools) => doc.translated_union(tools),
            Self::BatchDrill(stock, tools) => {
                stock.write(doc, input)?;
                doc.batch_drill(tools)
            }
            Self::Loft(frame, profiles, heights) => {
                let sections = profiles
                    .iter()
                    .zip(heights.iter().copied())
                    .collect::<Vec<_>>();
                doc.loft(frame, &sections)
            }
            Self::Boolean(op, a, b) => {
                a.write(doc, input)?;
                let mut right = Document::default();
                let mut sibling_input = None;
                b.write(&mut right, &mut sibling_input)?;
                if let Some(bytes) = sibling_input {
                    if input.is_some_and(|left| left != bytes) {
                        return Err("multiple STEP inputs in a single document".into());
                    }
                    *input = Some(bytes);
                }
                Ok(doc.boolean(*op, right))
            }
            Self::Edit(s, f) => {
                if f.act == Act::OffsetFaces
                    && let Self::Make(p) = s.as_ref()
                {
                    let mut local = Document::default();
                    match local.local_offset(p, f) {
                        Ok(name) => { *doc = local; return Ok(name); }
                        Err(reason) if !cfg!(feature = "inferred") => return Err(reason),
                        Err(_) => {}
                    }
                }
                let stock = s.write(doc, input)?;
                if f.act == Act::FilletVariable
                    && let Self::Make(p) = s.as_ref()
                {
                    return doc.variable(p, f);
                }
                if cfg!(feature = "inferred") && f.act == Act::FilletVariable
                    && let Some(tree) = s.primitive_tree()
                {
                    return doc.crossed_variable(&tree, f);
                }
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
    export: std::cell::OnceCell<Export>,
    dir: PathBuf,
    log: std::cell::RefCell<serde_json::Value>,
    logged_mass: std::cell::Cell<bool>,
}

impl Solid {
    // The protocol retains every handle until reset. Keep the STEP archive as
    // backing storage for long pilot difference chains. Each build still goes
    // through the regular parse on receipt. Verify bytes before any re-read.
    fn export(&self) -> &Export {
        self.export.get_or_init(|| {
            let bytes = fs::read(self.dir.join("output.step")).expect("missing stock export");
            assert_eq!(export_record(&bytes, None)["sha256"], self.log.borrow()["sha256"]);
            Export::parse(bytes)
        })
    }

    // Persist only queries that actually returned. A worker killed by a
    // timeout leaves the previous complete JSON record in place.
    fn record(&self, suffix: &str, value: serde_json::Value) {
        let reader = match self.export() {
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
        let value = self.export().mass();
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
    saved_outputs: bool,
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
    batch_drill: bool,
    curvature: bool,
    raw_profiles: bool,
    sweep_path: bool,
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
        let mut batch_drill = false;
        let mut curvature = false;
        let mut raw_profiles = false;
        let mut sweep_path = false;
        let mut replay: Option<Recording> = None;
        let mut saved_outputs = false;
        let mut secondary = None;
        let mut positions = None;
        let mut args = env::args_os().skip(1);
        while let Some(arg) = args.next() {
            if arg == "--archive" {
                parent = args.next().ok_or("missing archive directory")?.into();
            } else if arg == "--saved-outputs" {
                if replay.is_some() {
                    return Err("multiple recording sources".into());
                }
                let map = args.next().ok_or("missing recording map")?;
                replay = Some(serde_json::from_slice(&fs::read(map).map_err(|e| e.to_string())?)
                    .map_err(|e| format!("invalid recording map: {e}"))?);
                saved_outputs = true;
            } else if arg == "--replay" {
                if replay.is_some() {
                    return Err("multiple recording sources".into());
                }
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
            } else if arg == "--pilot-batch-drill" {
                batch_drill = true;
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
                    "usage: partup-springcraft [--archive DIR] [--replay DIR | --saved-outputs MAP] [--step-input] [--normals] [--closest] [--drawings] [--interference] [--screw] [--sweep] [--sweep-path] [--cylinder] [--pilot-batch-drill] [--curvature] [--raw-profiles]"
                        .into(),
                );
            }
        }
        if saved_outputs && secondary.is_some() {
            return Err("choose one reader for recorded outputs".into());
        }
        let (version, reader_name) = if saved_outputs || secondary.is_some() {
            let recording = replay.as_ref().ok_or("OCCT requires a recording")?;
            raw_profiles = recording.raw_profiles()?;
            let mut lines = recording.metadata.lines();
            let version = lines.next().ok_or("missing compiler version")?.to_owned();
            if lines.next() != Some("Quiddity 0.7.5") {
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
            batch_drill = false;
            curvature = false;
            sweep_path = false;
            for flag in lines {
                match flag {
                    "Normals enabled: true" => normals = true,
                    "Screw enabled: true" => screw = true,
                    "Sweep enabled: true" => sweep = true,
                    "Cylinder enabled: true" => cylinder = true,
                    "Pilot batch drill: true" => batch_drill = true,
                    "Curvature enabled: true" => curvature = true,
                    "Raw profiles: true" => (), // Parsed above, shared with primary replay.
                    "Sweep path enabled: true" => sweep_path = true,
                    "Closest enabled: true" => closest = true,
                    "Drawings enabled: true" => drawings = true,
                    "Interference enabled: true" => interference = true,
                    _ => return Err("unknown recording configuration".into()),
                }
            }
            let reader = match &secondary {
                Some(helper) => format!("{} (Gauss-Kronrod)", helper.borrow().version),
                None => "Quiddity 0.7.5".to_owned(),
            };
            (version, reader)
        } else {
            if let Some(prior) = &replay {
                prior.check_profile_mode(raw_profiles)?;
            }
            let v = Command::new(&cli)
                .arg("--version")
                .stdin(Stdio::null())
                .output()
                .map_err(|e| format!("cannot run {cli:?}: {e}"))?;
            let version = String::from_utf8_lossy(&v.stdout).trim().to_string();
            if !v.status.success() || version.is_empty() {
                return Err("PartUp --version failed".into());
            }
            (version, "Quiddity 0.7.5".to_owned())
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
                if batch_drill && cylinder {
                    "Cylinder enabled: true\nPilot batch drill: true\n"
                } else if cylinder {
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
            saved_outputs,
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
            batch_drill,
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
        for (name, text) in &doc.siblings {
            if let Some(record) = &prior {
                assert_eq!(fs::read(record.join(name)).unwrap(), text.as_bytes(), "replay sibling mismatch");
            }
            fs::write(dir.join(name), text).unwrap();
        }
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
        let export = if self.saved_outputs || self.secondary.is_some() {
            let record = prior.unwrap();
            let old = record.join("output.step");
            if old.is_file() {
                let bytes = fs::read(&old).unwrap();
                fs::write(&output, &bytes).unwrap();
                if let Some(reader) = &self.secondary {
                    let file = occt::File {
                        path: output,
                        reader: reader.clone(),
                        props: Default::default(),
                    };
                    // OCCT must never time a second Quiddity read.
                    log = export_record(&bytes, Some(&record));
                    fs::write(
                        dir.join("measurements.json"),
                        serde_json::to_vec(&log).unwrap(),
                    ).unwrap();
                    Export::Occt {
                        text: String::from_utf8(bytes).unwrap(),
                        file: Box::new(file),
                    }
                } else {
                    // Recompute primary measurements, never inherit prior answers.
                    log = export_record(&bytes, None);
                    let measurements = record.join("measurements.json");
                    if measurements.is_file() {
                        let original: serde_json::Value =
                            serde_json::from_slice(&fs::read(measurements).unwrap()).unwrap();
                        assert_eq!(log["sha256"], original["sha256"], "recorded STEP changed");
                    }
                    fs::write(dir.join("measurements.json"), serde_json::to_vec(&log).unwrap())
                        .unwrap();
                    Export::parse(bytes)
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
        let archived = self.batch_drill && matches!(&*source, Source::Boolean(Op::Difference, _, _))
            && matches!(&export, Export::Step { .. });
        Ok(Solid {
            source,
            export: if archived { std::cell::OnceCell::new() } else { export.into() },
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
// Only accept the reported pair and separation when the stock supplies
// that distance. A different radius or a different binding is a miss.
fn fillet_limit(stock: &Source, radius: f64, msg: &str) -> bool {
    match stock {
        Source::Make(Primitive::Extrude { height, profile, .. }) => {
            let gap = |faces: &str, width: f64| {
                width > 0. && 2. * radius > width
                    && msg == format!("kernel: invalid input: a fillet of radius {radius} whose ball does not fit between faces {faces}, parallel and {width} apart")
            };
            if gap("solid0.end and solid0.start", *height) {
                return true;
            }
            use brep_protocol::profile::Seg::Line;
            let [outline] = profile.loops.as_slice() else { return false };
            let [Line { a, b }, Line { a: c, b: d }, Line { a: e, b: f }, Line { a: g, b: h }] =
                outline.as_slice() else { return false };
            a == h && b == c && d == e && f == g
                && a[1] == b[1] && c[0] == d[0] && e[1] == f[1] && g[0] == h[0]
                && gap("solid0.edge_0_1 and solid0.edge_0_3", (a[0] - b[0]).abs())
        }
        Source::Boolean(Op::Difference, ball, cutter)
            if matches!(ball.as_ref(), Source::Make(Primitive::Revolve { .. }))
                && matches!(cutter.as_ref(), Source::Make(Primitive::Extrude { .. })) =>
        {
            msg == format!("kernel: invalid input: a fillet of radius {radius} whose ball cannot reach the corner of the hole")
                || msg == "kernel: invalid input: a blend on a circle whose section runs on round it under the face it ends on"
        }
        _ => false,
    }
}

// A located STEP reader rejection is a failed import. Leave the decision
// about whether that refusal is allowed entirely to Springcraft.
fn rejected_step(msg: &str) -> bool {
    let Some((entity, reason)) = msg.strip_prefix("kernel: invalid result: #")
        .and_then(|s| s.split_once(": invalid input: ")) else { return false };
    let id = |s: &str| s.bytes().all(|b| b.is_ascii_digit())
        && s.parse::<u64>().is_ok_and(|n| n > 0);
    if !id(entity) {
        return false;
    }
    if let Some((parent, child)) = reason.strip_prefix("STEP #")
        .and_then(|s| s.split_once(": missing child #"))
    {
        return parent == entity && id(child);
    }
    reason.strip_prefix("void shell #")
        .and_then(|s| s.strip_suffix(" lies outside the outer shell, so the solid's shells bound no solid"))
        .is_some_and(id)
}

// A located profile rejection has the same meaning as its unlocated
// counterpart. Accept only a complete diagnostic on the direct constructor.
fn invalid_loop(reason: &str) -> bool {
    if reason == "kernel: invalid input: a profile loop encloses no area" {
        return true;
    }
    let index = |s: &str| s.bytes().all(|b| b.is_ascii_digit()) && s.parse::<usize>().is_ok();
    let Some(body) = reason.strip_prefix("kernel: invalid input: profile ")
        .and_then(|s| s.strip_suffix(')')) else { return false };
    let point = if let Some((segments, point)) = body.strip_prefix("segments curve_")
        .and_then(|s| s.split_once(" meet at ("))
    {
        let Some((a, b)) = segments.split_once(" and curve_") else { return false };
        if !index(a) || !index(b) { return false }
        point
    } else if let Some((a, point)) = body.strip_prefix("segment curve_")
        .and_then(|s| s.split_once(" meets itself at ("))
    {
        if !index(a) { return false }
        point
    } else {
        return false;
    };
    let Some((x, y)) = point.split_once(", ") else { return false };
    [x, y].iter().all(|v| v.parse::<f64>().is_ok_and(f64::is_finite))
}

// Match the emitted final operation. A stock feature or a sibling can fail
// with the same message, and must not answer for the requested edit.
fn final_binding(source: &Source, msg: &str, reason: &str, operation: &str) -> Option<String> {
    let mut doc = Document::default();
    let name = source.write(&mut doc, &mut None).ok()?;
    let text = doc.finish();
    let prefix = format!("{name} = {operation}(");
    let (index, line) = text.lines().enumerate()
        .find(|(_, line)| line.trim_start().starts_with(&prefix))?;
    let column = line.len() - line.trim_start().len() + 1;
    (msg == format!("{}:{column}: {reason}", index + 1)).then_some(name)
}

// Springcraft doc/api.md "Refusals": invalid input, failed modelling and
// unavailable operations are distinct. The judge decides whether refusal
// is allowed. Never consult a case ID, its expected result or its score.
fn located_edit_refusal(source: &Source, msg: &str, raw: &str) -> Option<Refusal> {
    let Source::Edit(_, edit) = source else { return None };
    let reason = raw.strip_prefix("kernel: ").unwrap_or(raw);
    let operation = match (edit.act, reason) {
        (Act::Draft, "expected a nonzero draft angle below 90 degrees")
            if edit.size.is_finite() && edit.size.abs() > std::f64::consts::FRAC_PI_2 => "draft",
        (Act::OffsetFaces, "invalid input: faces moved through each other: nothing of the solid is left"
            | "invalid input: a face moved past the face it meets") => "offset",
        (Act::ChamferTwo, "invalid input: a blend that takes a whole face") => "chamfer",
        (Act::FilletVariable, "invalid input: a variable blend whose contact lines leave its faces") => "fillet",
        (Act::OffsetFaces, _) if reason.contains(": no trimmed face at [") => {
            let name = final_binding(source, msg, raw, "offset")?;
            return edit.points.iter().any(|p| reason == format!("{name}: no trimmed face at {p:?}"))
                .then(|| Refusal::invalid(msg));
        }
        (Act::MoveFaces, "invalid result: a moved edge runs backwards: a face turns inside out") => {
            final_binding(source, msg, raw, "move")?;
            return Some(Refusal::failed(msg));
        }
        (Act::Fillet, "fillet consumes support") => {
            final_binding(source, msg, raw, "fillet")?;
            return Some(Refusal::failed(msg));
        }
        _ => return None,
    };
    final_binding(source, msg, raw, operation)?;
    Some(Refusal::invalid(msg))
}

fn refusal(source: &Source, file: &Path, error: &str) -> R<Export> {
    // PartUp 0.2.20 appends nearest-edge details and hints. Keep all stderr
    // in the recording, but only the first line can classify the result.
    let error = error.lines().next().unwrap_or_default();
    let msg = error
        .trim()
        .strip_prefix(&format!("error: {}:", file.display()))
        .unwrap_or(error)
        .trim();
    // PartUp 0.2.7 locates E_MODEL diagnostics. Strip a position only
    // on the named input file for exact, operation-specific matches.
    // Fallback rules still see the original diagnostic.
    let specific = error
        .trim()
        .strip_prefix(&format!("error: {}:", file.display()))
        .and_then(|tail| tail.split_once(':'))
        .and_then(|(line, rest)| {
            let (column, body) = rest.split_once(": ")?;
            [line, column].iter().all(|s| {
                s.bytes().all(|b| b.is_ascii_digit()) && s.parse::<usize>().is_ok_and(|v| v > 0)
            }).then_some(body)
        })
        .unwrap_or(msg);
    // Newer builds identify the actual failing binding. A named empty
    // result is conclusive only when it belongs to the requested final operation.
    if let Source::Boolean(Op::Intersection | Op::Difference, _, _) = source
        && specific.ends_with(": boolean removed all material")
    {
        let mut doc = Document::default();
        if let Ok(name) = source.write(&mut doc, &mut None) {
            if specific == format!("kernel: {name}: boolean removed all material") {
                return Ok(Export::Empty);
            }
            // PartUp 0.2.8 omits "kernel:" on the located signal. Require
            // the exact file, line and column of the final Boolean binding.
            let prefix = format!("{name} = cut(import: ");
            if specific == format!("{name}: boolean removed all material")
                && let Some((index, line)) = doc.finish().lines().enumerate()
                    .find(|(_, line)| line.trim_start().starts_with(&prefix))
            {
                let column = 1 + line.len() - line.trim_start().len();
                if error.trim() == format!("error: {}:{}:{column}: {specific}", file.display(), index + 1) {
                    return Ok(Export::Empty);
                }
            }
        }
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
    ) && let Some(point) = specific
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
    // 0.2.9 drops the kernel prefix on located modelling errors.
    // Preserve the original text for location checks and fallbacks.
    let raw_specific = specific;
    let normalized;
    let specific = if specific != msg
        && (specific.starts_with("invalid input: ")
            || specific.starts_with("invalid result: #")
            || matches!(specific, "zero length tube segment" | "fillet consumes support")
            || (specific.starts_with("solid")
                && (specific.contains(": no edge at [") || specific.contains(": ambiguous edge at ["))))
    {
        normalized = format!("kernel: {specific}");
        normalized.as_str()
    } else {
        specific
    };
    // Only a direct two-station cylinder with a matching bad dimension.
    // A tube inside another recipe could have failed for a different reason.
    if let Source::Make(Primitive::Cylinder { radius, height, .. }) = source
        && ((*height == 0. && specific == "kernel: zero length tube segment")
            || (*radius <= 0. && specific == "invalid tube solid0"))
    {
        return Err(Refusal::invalid(msg));
    }
    // The loft_through contract requires rising station heights.
    if specific == "loft sections must advance monotonically"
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
        && specific == format!("invalid edge finish {name}")
    {
        return Err(Refusal::invalid(msg));
    }
    // Recognise located modelling refusals only for the corresponding
    // operation. A selector miss must report the actual final binding
    // and the original witness, including all three coordinates.
    if specific != msg {
        if matches!(source, Source::Make(Primitive::Extrude { .. } | Primitive::Revolve { .. }))
            && invalid_loop(specific)
        {
            return Err(Refusal::invalid(msg));
        }
        if matches!(source, Source::Import(_)) && rejected_step(specific) {
            return Err(Refusal::failed(msg));
        }
        if let Some(rejection) = located_edit_refusal(source, msg, raw_specific) {
            return Err(rejection);
        }
        let invalid = match source {
            Source::Make(Primitive::Revolve { .. }) =>
                specific == "kernel: invalid input: revolve axis crosses the profile",
            // A circular sweep revolves its section about each bend centre.
            // Require the actual section to extend beyond a bend axis.
            Source::Make(Primitive::Sweep { profile, path, .. })
                if let [outline] = profile.loops.as_slice()
                    && let [Seg::Arc { center, radius, sweep, .. }] = outline.as_slice()
                    && *center == [0., 0.] && sweep.abs() == std::f64::consts::TAU
                    && path.iter().any(|seg| matches!(seg,
                        PathSeg::Arc { radius: bend, angle } if *bend > 0. && angle.abs() > 0. && radius > bend)) =>
                specific == "kernel: invalid input: revolve axis crosses the profile",
            Source::Make(Primitive::Screw { .. }) =>
                specific == "kernel: invalid input: a screw sweep's coils meet: its pitch is too short for its profile",
            Source::Edit(_, edit) if edit.act == Act::Shell =>
                specific == "kernel: invalid input: faces moved through each other: nothing of the solid is left",
            Source::Edit(stock, edit) if matches!(edit.act, Act::Chamfer | Act::Fillet) => {
                if let Ok(name) = source.write(&mut Document::default(), &mut None)
                    && edit.points.iter().any(|point| {
                        specific == format!("kernel: {name}: no edge at {point:?}")
                            || specific == format!("kernel: {name}: ambiguous edge at {point:?}")
                    })
                {
                    return Err(Refusal::failed(msg));
                }
                specific == "kernel: invalid input: a blend that takes a whole face"
                    || (edit.act == Act::Chamfer
                        && specific == "kernel: invalid input: a chamfer along a curved edge whose sections fold back past the chain's centre of curvature")
                    || (edit.act == Act::Fillet && edit.radii.is_empty() && edit.size > 0.
                        && (fillet_limit(stock, edit.size, specific)
                            || specific == "kernel: invalid input: a fillet that touches neither face"
                            || specific == format!("kernel: invalid input: a fillet of radius {} whose ball's centre passes the axis of the circular edge it rolls round", edit.size)))
            }
            _ => false,
        };
        if invalid {
            return Err(Refusal::invalid(msg));
        }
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
            "Partdown {} / PartUp CLI / {}",
            if cfg!(feature = "inferred") { "2+3" } else { "2" },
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
        let mut ops:Vec<String>="extrude revolve loft loft_through union union_all intersection difference fillet fillet_radii fillet_setback chamfer shell offset_faces volume area check classify centroid inertia bounding_box raycast write_step".split_whitespace().map(str::to_owned).collect();
        if cfg!(feature = "inferred") {
            ops.extend(["chamfer_two", "draft", "move_faces", "delete_faces", "full_round"].map(String::from));
        }
        if self.cylinder {
            ops.push("cylinder".into());
            if self.batch_drill { ops.push("difference_all".into()); }
            ops.push("fillet_variable".into());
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
    fn difference_all(&mut self, target: &Solid, solids: &[&Solid]) -> R<Solid> {
        if !self.batch_drill || !self.cylinder
            || !matches!(target.source.as_ref(), Source::Make(Primitive::Extrude { .. }))
        {
            return Err(Refusal::unsupported("pilot batch drill unavailable"));
        }
        let tools = solids.iter().map(|s| match s.source.as_ref() {
            Source::Make(p @ Primitive::Cylinder { .. }) => Ok(p.clone()),
            _ => Err(Refusal::unsupported("expected native cylinder tool")),
        }).collect::<R<Vec<_>>>()?;
        self.compile(Source::BatchDrill(target.source.clone(), tools))
    }
    fn union_all(&mut self, solids: &[&Solid]) -> R<Solid> {
        let tools = solids.iter().map(|s| match s.source.as_ref() {
            Source::Make(p) => Ok(p.clone()),
            _ => Err(Refusal::unsupported("union_all needs translated extrusions or cylinders")),
        }).collect::<R<Vec<_>>>()?;
        self.compile(Source::TranslatedUnion(tools))
    }
    fn union(&mut self, a: &Solid, b: &Solid) -> R<Solid> {
        self.pair(Op::Union, a, b)
    }
    fn interference(&mut self, a: &Solid, b: &Solid) -> R<brep_protocol::Meeting> {
        if !self.interference || self.secondary.is_some() {
            return Err(Refusal::unsupported("interference unavailable"));
        }
        if !a.export().issues().is_empty() || !b.export().issues().is_empty() {
            return Err(Refusal::failed("invalid interference operand"));
        }
        let key = format!("_pair_{}", b.dir.file_name().unwrap().to_str().unwrap());
        if let Some((lower, gap)) = a.export().separation(b.export()) {
            a.record(
                &key,
                serde_json::json!({"projected_lower":lower,"ray_upper":gap}),
            );
            return Ok(brep_protocol::Meeting { volume: 0., gap });
        }
        let common = self.intersection(a, b)?;
        if !common.export().issues().is_empty() {
            return Err(Refusal::failed("invalid common volume"));
        }
        if matches!(common.export(), Export::Empty)
            && let Some((origin, axis, left, right)) = a.export().contact_bound(b.export())
        {
            let gap = (left - right).abs();
            a.record(
                &key,
                serde_json::json!({"intersection":self.call, "origin":origin, "axis":axis,
                    "hits":[left,right], "ray_upper":gap}),
            );
            return Ok(brep_protocol::Meeting { volume: 0., gap });
        }
        if matches!(common.export(), Export::Empty)
            && let Some(gap) = a.export().polyhedral_gap(b.export())
        {
            a.record(
                &key,
                serde_json::json!({"intersection":self.call, "polyhedral_gap":gap}),
            );
            return Ok(brep_protocol::Meeting { volume: 0., gap });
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
    fn fillet_radii(&mut self, s: &Solid, e: &[Point], radii: &[f64]) -> R<Solid> {
        let f = Feature {
            act: Act::FilletRadii,
            points: e.to_vec(),
            size: 0.,
            radii: radii.to_vec(),
            pull: None,
            matrix: None,
        };
        self.compile(Source::Edit(s.source.clone(), f))
    }
    fn fillet_variable(
        &mut self,
        s: &Solid,
        edge: Point,
        from: Point,
        r_from: f64,
        r_to: f64,
    ) -> R<Solid> {
        let f = Feature {
            act: Act::FilletVariable,
            points: vec![edge, from],
            size: r_from,
            radii: vec![r_to],
            pull: None,
            matrix: None,
        };
        self.compile(Source::Edit(s.source.clone(), f))
    }
    fn fillet_setback(&mut self, s: &Solid, e: &[Point], radius: f64, setback: f64) -> R<Solid> {
        let f = Feature {
            act: Act::FilletSetback,
            points: e.to_vec(),
            size: radius,
            radii: vec![setback],
            pull: None,
            matrix: None,
        };
        self.compile(Source::Edit(s.source.clone(), f))
    }
    #[cfg(feature = "inferred")]
    fn chamfer_two(&mut self, s: &Solid, edge: Point, face: Point, d1: f64, d2: f64) -> R<Solid> {
        self.compile(Source::Edit(s.source.clone(), Feature {
            act: Act::ChamferTwo,
            points: vec![edge, face],
            size: d1,
            radii: vec![d2],
            pull: None,
            matrix: None,
        }))
    }
    #[cfg(feature = "inferred")]
    fn draft(&mut self, s: &Solid, faces: &[Point], origin: Point, pull: Point, angle: f64) -> R<Solid> {
        self.compile(Source::Edit(s.source.clone(), Feature {
            act: Act::Draft,
            points: faces.to_vec(),
            size: angle,
            radii: vec![],
            pull: Some((origin, pull)),
            matrix: None,
        }))
    }
    fn chamfer(&mut self, s: &Solid, e: &[Point], r: f64) -> R<Solid> {
        self.edit(Act::Chamfer, s, e, r)
    }
    #[cfg(feature = "inferred")]
    fn full_round(&mut self, s: &Solid, a: Point, middle: Point, b: Point) -> R<Solid> {
        self.edit(Act::FullRound, s, &[a, middle, b], 0.)
    }
    #[cfg(feature = "inferred")]
    fn delete_faces(&mut self, s: &Solid, faces: &[Point]) -> R<Solid> {
        self.edit(Act::DeleteFaces, s, faces, 0.)
    }
    #[cfg(feature = "inferred")]
    fn move_faces(&mut self, s: &Solid, faces: &[Point], matrix: [[f64; 4]; 3]) -> R<Solid> {
        self.compile(Source::Edit(s.source.clone(), Feature {
            act: Act::MoveFaces, points: faces.to_vec(), size: 0.,
            pull: None, radii: vec![], matrix: Some(matrix),
        }))
    }
    fn offset_faces(&mut self, s: &Solid, f: &[Point], d: f64) -> R<Solid> {
        let edited = self.edit(Act::OffsetFaces, s, f, d)?;
        if let Source::Make(p) = s.source.as_ref()
            && p.frame() != Frame::at([0.; 3])
            && let Source::Edit(_, feature) = edited.source.as_ref()
            && Document::default().local_offset(p, feature).is_ok()
        {
            return self.transform(&edited, Document::to_world(&p.frame()));
        }
        Ok(edited)
    }
    fn shell(&mut self, s: &Solid, f: &[Point], t: f64) -> R<Solid> {
        self.edit(Act::Shell, s, f, t)
    }
    fn write_step(&mut self, s: &Solid) -> R<String> {
        match s.export() {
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
        let issues = s.export().issues();
        if let Export::Step { part, .. } = s.export() {
            let flagged: Vec<_> = (0..part.solids.len())
                .filter(|&i| !part.solid_is_geometrically_valid(i))
                .map(|i| (i, part.bad_faces(i)))
                .collect();
            if !flagged.is_empty() {
                s.record("_native_invalid", serde_json::json!(flagged));
            }
        }
        s.record("_issues", serde_json::json!(&issues));
        Ok(issues)
    }
    fn centroid(&mut self, s: &Solid) -> R<Option<Point>> {
        Ok(s.export().moments()?.0)
    }
    fn inertia(&mut self, s: &Solid) -> R<Matrix> {
        Ok(s.export().moments()?.1)
    }
    fn curvature(&mut self, s: &Solid, p: &[Point]) -> R<Vec<Option<[f64; 2]>>> {
        if !self.curvature {
            return Err(Refusal::unsupported("curvature disabled"));
        }
        s.export().curvature(p)
    }
    fn section(&mut self, s: &Solid, o: Point, n: Point, t: f64) -> R<Vec<Vec<Point>>> {
        if self.drawings
            && let Export::Occt { file, .. } = s.export()
        {
            let [x, y, z] = o;
            let [u, v, w] = n;
            return file.query(&format!(
                "section {x} {y} {z} {u} {v} {w} {TOLERANCE} {}",
                t / 10.0
            ));
        }
        let drawing = s.export().drawing(self.drawings, t)?;
        if let Some((line, audit)) = drawing.radial_section(o, n, t) {
            s.record("_radial_section", audit);
            return Ok(vec![line]);
        }
        if let Export::Step { part, .. } = s.export()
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
            && let Export::Occt { file, .. } = s.export()
        {
            let [x, y, z] = d.map(|v| -v);
            let ([u, v, w], _) = brep_protocol::view_axes(d);
            let (visible, hidden) =
                file.query(&format!("project {x} {y} {z} {u} {v} {w} {}", t / 10.0))?;
            return Ok(brep_protocol::Projection::new(visible, hidden));
        }
        let (projection, audit) = s.export().drawing(self.drawings, t)?.projection_lines(d)?;
        if let Some(data) = audit {
            s.record("_rim_visibility", data);
        }
        Ok(projection)
    }
    fn display(&mut self, s: &Solid, t: f64) -> R<brep_protocol::Display> {
        s.export().drawing(self.drawings, t)?.display_mesh(t)
    }
    fn closest(&mut self, s: &Solid, p: &[Point]) -> R<Vec<Point>> {
        if !self.closest {
            return Err(Refusal::unsupported("closest disabled"));
        }
        s.export().closest(p)
    }
    fn normal(&mut self, s: &Solid, p: &[Point]) -> R<Vec<Option<Point>>> {
        if !self.normals {
            return Err(Refusal::unsupported("normal disabled"));
        }
        s.export().normal(p)
    }
    fn classify(&mut self, s: &Solid, p: &[Point]) -> R<Vec<Side>> {
        s.export().classify(p)
    }
    fn bounding_box(&mut self, s: &Solid) -> R<[Point; 2]> {
        s.export().bounds()
    }
    fn raycast(&mut self, s: &Solid, o: Point, d: Point) -> R<Vec<f64>> {
        Ok(s.export().hits(&[(o, d)])?.pop().unwrap())
    }
    fn raycasts(&mut self, s: &Solid, rays: &[(Point, Point)]) -> R<Vec<Vec<f64>>> {
        s.export().hits(rays)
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

    #[cfg(feature = "inferred")]
    #[test]
    fn crossed_variable_preserves_pick_and_orders_the_true_endpoints() {
        use brep_protocol::model::Shape;

        // Translate input trees only. The live worker receives rectangular
        // extrusions where the static exporter sees Springcraft boxes.
        fn recipe(s: &Shape) -> Rc<Source> {
            Rc::new(match s {
                Shape::Bool(op, a, b) => Source::Boolean(*op, recipe(a), recipe(b)),
                Shape::Prim(p @ Primitive::Box { .. }) => Source::Make(p.stand_in().unwrap()),
                Shape::Prim(p) => Source::Make(p.clone()),
            })
        }
        let mut count = 0;
        for c in brep_conformance::generate::cases(1) {
            if c.family != "fillet-variable-dies-out-where-its-faces-touch" {
                continue;
            }
            let Some([brep_conformance::generate::Step::Act(f)]) = c.exact.chain.as_deref()
            else { panic!("{}", c.id) };
            let stock = recipe(&c.a);
            let mut live = Document::default();
            Source::Edit(stock.clone(), f.clone()).write(&mut live, &mut None).unwrap();
            let mut offline = Document::default();
            offline.shape(&c.a, true).unwrap();
            offline.crossed_variable(&c.a, f).unwrap();
            assert_eq!(live.bundle("input.part", ""), offline.bundle("input.part", ""));
            let Shape::Bool(_, blank, _) = &c.a else { panic!() };
            let Shape::Prim(Primitive::Box { frame, size }) = blank.as_ref() else { panic!() };
            let far = if frame.origin[0] + size[0] == 5. { [5., -5., 5.] } else { [10., 0., 0.] };
            let [pick, from] = f.points[..] else { panic!() };
            assert!(from == [0.; 3] || from == far);
            let to = if from == far { [0.; 3] } else { far };
            let point = |[x, y, z]: Point| format!("[{x}, {y}, {z}]");
            let call = format!("fillet(edges(near: {}), [{}, {}], at: [{}, {}])",
                point(pick), f.size, f.radii[0], point(from), point(to));
            assert!(live.finish().contains(&call), "{}", c.id);

            for i in 0..2 {
                let mut changed = f.clone();
                changed.points[i][1] += 0.1;
                assert!(Source::Edit(stock.clone(), changed)
                    .write(&mut Document::default(), &mut None).is_err());
            }
            count += 1;
        }
        assert_eq!(count, 8);
    }

    #[test]
    fn no_reconstructed_geometry_or_replacement_operands() {
        let src = Rc::new(Source::Import("opaque".into()));
        let difference = Source::Boolean(Op::Difference, src.clone(), src.clone());
        let mut d = Document::default();
        let mut input = None;
        difference.write(&mut d, &mut input).unwrap();
        assert_eq!(input, Some("opaque"));
        assert_eq!(d.finish().matches("import(").count(), 1);
        assert!(d.finish().contains(r#"cut(import: "b.part")"#));
        assert!(d.siblings["b.part"].contains(r#"import("input.step")"#));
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
            assert_eq!(located_kind(recipe, msg), kind);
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

    fn located_kind(source: &Source, diagnostic: &str) -> Kind {
        refusal(
            source,
            Path::new("input.part"),
            &format!("error: input.part:7:3: {diagnostic}\n"),
        )
        .err()
        .unwrap()
        .kind
    }

    #[test]
    fn located_profile_diagnostic_requires_direct_input_and_complete_reason() {
        let src = Source::Make(Primitive::Extrude {
            frame: Frame::at([0.; 3]),
            profile: Profile { loops: vec![] },
            height: 3.,
        });
        let meeting = "kernel: invalid input: profile segments curve_0 and curve_12 meet at (1, -0.5)";
        let crossing = "invalid input: profile segment curve_0 meets itself at (-0.000000, 3.25)";
        for message in [meeting, crossing, "kernel: invalid input: a profile loop encloses no area"] {
            assert_eq!(located_kind(&src, message), Kind::Invalid);
            assert_eq!(located_kind(&Source::Import("input.step".into()), message), Kind::Unsupported);
            assert_eq!(located_kind(&src, &message.replace("invalid input", "unsupported")), Kind::Unsupported);
            assert_eq!(located_kind(&src, &format!("{message} extra")), Kind::Unsupported);
        }
        assert_eq!(located_kind(&src, &crossing.replace("3.25", "inf")), Kind::Unsupported);
        assert_eq!(located_kind(&src, &crossing.replace("curve_0", "curve_-1")), Kind::Unsupported);
        assert_eq!(located_kind(&src, &meeting.replace("-0.5", "NaN")), Kind::Unsupported);
        assert_eq!(located_kind(&src, &meeting.replace("curve_0", "line_0")), Kind::Unsupported);
    }

    #[test]
    fn step_refusal_requires_import_and_valid_entity_diagnostic() {
        let input = Source::Import("opaque".into());
        let box_stock = Source::Make(Primitive::Box {
            frame: Frame::at([0.; 3]),
            size: [1.; 3],
        });
        let missing = "kernel: invalid result: #42: invalid input: STEP #42: missing child #63";
        let outside = "kernel: invalid result: #42: invalid input: void shell #63 lies outside the outer shell, so the solid's shells bound no solid";
        for msg in [missing, outside] {
            assert_eq!(located_kind(&input, msg), Kind::Failed);
            assert_eq!(located_kind(&box_stock, msg), Kind::Unsupported);
            for wrong in ["#0", "#-1", "#", "#+1", "#4a"] {
                assert_eq!(located_kind(&input, &msg.replace("#63", wrong)), Kind::Unsupported);
            }
            assert_eq!(located_kind(&input, &format!("{msg} extra")), Kind::Unsupported);
        }
        assert_eq!(located_kind(&input, &missing.replace("STEP #42", "STEP #45")), Kind::Unsupported);
    }

    #[test]
    fn sweep_axis_diagnostic_requires_a_crossed_bend() {
        let msg = "kernel: invalid input: revolve axis crosses the profile";
        for (r, center, sweep, angle, kind) in [
            (5.1, [0., 0.], std::f64::consts::TAU, 1., Kind::Invalid),
            (5., [0., 0.], std::f64::consts::TAU, 1., Kind::Unsupported),
            (4., [0., 0.], std::f64::consts::TAU, 1., Kind::Unsupported),
            (6., [1., 0.], std::f64::consts::TAU, 1., Kind::Unsupported),
            (6., [0., 0.], 1., 1., Kind::Unsupported),
            (6., [0., 0.], std::f64::consts::TAU, 0., Kind::Unsupported),
        ] {
            let src = Source::Make(Primitive::Sweep {
                frame: Frame::at([0.; 3]),
                profile: Profile { loops: vec![vec![Seg::Arc {
                    center, radius: r, start: 0., sweep,
                }]] },
                path: vec![PathSeg::Arc { radius: 5., angle }],
            });
            assert_eq!(located_kind(&src, msg), kind);
            assert_eq!(located_kind(&src, &format!("{msg} extra")), Kind::Unsupported);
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
            assert_eq!(located_kind(&src, diagnostic) == Kind::Invalid, invalid);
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
            assert_eq!(located_kind(&src, diagnostic), expected);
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
            assert_eq!(located_kind(&source, diagnostic), expected);
            let error = refusal(&source, Path::new("input.part"), diagnostic)
                .err()
                .unwrap();
            assert_eq!(error.kind, expected);
        }
    }

    #[cfg(feature = "adapter-v2")]
    #[test]
    fn located_edit_errors_require_the_final_operation_and_its_arguments() {
        let stock = Primitive::Box {
            frame: Frame::at([0.; 3]),
            size: [4., 5., 6.],
        }.stand_in().unwrap();
        let edit = |act, size| {
            let mut f = Feature {
                act, size, points: vec![[2., 2., 6.]], radii: vec![], pull: None, matrix: None,
            };
            match act {
                Act::Draft => f.pull = Some(([0.; 3], [0., 0., 1.])),
                Act::MoveFaces => f.matrix = Some([
                    [1., 0., 0., 0.], [0., 1., 0., 0.], [0., 0., 1., -7.],
                ]),
                Act::FilletVariable | Act::ChamferTwo => {
                    f.points = vec![[4., 5., 3.], [4., 5., 0.]];
                    f.radii = vec![7.];
                }
                _ => {}
            }
            Source::Edit(Rc::new(Source::Make(stock.clone())), f)
        };
        let kind = |source: &Source, message: &str| {
            refusal(source, Path::new("input.part"), message).err().unwrap().kind
        };
        let draft = "expected a nonzero draft angle below 90 degrees";
        let miss = "solid1: no trimmed face at [2.0, 2.0, 6.0]";
        for (act, size, reason, expected) in [
            (Act::Draft, 1.7, draft, Kind::Invalid),
            (Act::MoveFaces, 0., "invalid result: a moved edge runs backwards: a face turns inside out", Kind::Failed),
            (Act::OffsetFaces, -7., "invalid input: faces moved through each other: nothing of the solid is left", Kind::Invalid),
            (Act::OffsetFaces, 7., "invalid input: a face moved past the face it meets", Kind::Invalid),
            (Act::OffsetFaces, 1., miss, Kind::Invalid),
            (Act::ChamferTwo, 1., "invalid input: a blend that takes a whole face", Kind::Invalid),
            (Act::FilletVariable, 1., "invalid input: a variable blend whose contact lines leave its faces", Kind::Invalid),
        ] {
            let source = edit(act, size);
            let line = if act == Act::Draft { 8 } else { 7 };
            let message = format!("error: input.part:{line}:3: {reason}");
            assert_eq!(kind(&source, &message), expected, "{message}");
            for wrong in [
                message.replace("input.part", "other.part"),
                message.replace(":3:", ":4:"),
                message.replace(&format!(":{line}:"), ":6:"),
                format!("{message} extra"),
                format!("error: input.part:{line}:3: unsupported: {reason}"),
            ] {
                assert_eq!(kind(&source, &wrong), Kind::Unsupported, "{wrong}");
            }
        }
        let offset = edit(Act::OffsetFaces, 1.);
        for wrong in [miss.replace("solid1", "solid0"), miss.replace("6.0", "6.5")] {
            assert_eq!(located_kind(&offset, &wrong), Kind::Unsupported);
        }
        assert_eq!(located_kind(&edit(Act::MoveFaces, 0.), miss), Kind::Unsupported);
        let angle = format!("error: input.part:8:3: {draft}");
        assert_eq!(kind(&edit(Act::Draft, 0.5), &angle), Kind::Unsupported);
    }

    #[test]
    fn consumed_support_requires_the_final_fillet_location() {
        let edit = |act| Source::Edit(Rc::new(Source::Import("stock".into())), Feature {
            act,
            size: 2.,
            points: vec![[1., 0., 0.], [1., 0., 3.]],
            pull: None,
            radii: vec![],
            matrix: None,
        });
        let fillet = edit(Act::Fillet);
        let chamfer = edit(Act::Chamfer);
        let kind = |source: &Source, message: &str| {
            refusal(source, Path::new("input.part"), message).err().unwrap().kind
        };
        let diagnostic = "error: input.part:4:3: kernel: fillet consumes support";
        assert_eq!(kind(&fillet, diagnostic), Kind::Failed);
        let current = diagnostic.replace("kernel: ", "");
        assert_eq!(kind(&fillet, &current), Kind::Failed);
        assert_eq!(kind(&fillet, &current.replace("4:3", "3:3")), Kind::Unsupported);
        assert_eq!(kind(&chamfer, &current), Kind::Unsupported);
        // The older, unlocated kernel form already uses the same protocol kind.
        assert_eq!(kind(&fillet, &diagnostic.replace("4:3: ", "")), Kind::Failed);
        assert_eq!(kind(&chamfer, diagnostic), Kind::Unsupported);
        for wrong in [
            diagnostic.replace("input.part", "other.part"),
            diagnostic.replace("4:3", "3:3"),
            diagnostic.replace("4:3", "4:4"),
            diagnostic.replace("4:3: ", "bad location: "),
            diagnostic.replace("kernel:", "unsupported:"),
            format!("{diagnostic} extra"),
        ] {
            assert_eq!(kind(&fillet, &wrong), Kind::Unsupported, "{wrong}");
        }
    }

    #[test]
    fn frozen_plate_refusals_match_the_direct_final_fillet() {
        use brep_protocol::model::Shape;
        let mut count = 0;
        for c in brep_conformance::generate::cases(1) {
            if c.family != "fillet-plate-past-half-thickness" {
                continue;
            }
            let Shape::Prim(stock) = c.a else { panic!("{}", c.id) };
            let edit = c.feature.unwrap();
            let Primitive::Extrude { height, .. } = &stock else { panic!("{}", c.id) };
            assert!(edit.size - height / 2. > 10. * TOLERANCE);
            let source = Source::Edit(Rc::new(Source::Make(stock)), edit);
            let mut doc = Document::default();
            source.write(&mut doc, &mut None).unwrap();
            let path = format!("suite/cases/{}/edit.part", c.id);
            assert_eq!(doc.finish(), fs::read_to_string(path).unwrap());
            assert_eq!(located_kind(&source, "kernel: fillet consumes support"), Kind::Failed);
            count += 1;
        }
        assert_eq!(count, 8);
    }

    #[test]
    fn parallel_fillet_checks_stock_radius_and_face_names() {
        let stock = Source::Make(Primitive::Extrude {
            frame: Frame::at([0.; 3]),
            profile: Profile { loops: vec![] },
            height: 4.,
        });
        let msg = "kernel: invalid input: a fillet of radius 3 whose ball does not fit between faces solid0.end and solid0.start, parallel and 4 apart";
        assert!(fillet_limit(&stock, 3., msg));
        assert!(!fillet_limit(&stock, 2., msg));
        assert!(!fillet_limit(&stock, 2., &msg.replace("radius 3", "radius 2")));
        assert!(!fillet_limit(&stock, 3., &msg.replace("solid0", "solid1")));
        assert!(!fillet_limit(&stock, 3., &msg.replace("4 apart", "5 apart")));
        assert!(!fillet_limit(&Source::Import("stock".into()), 3., msg));
    }

    #[test]
    fn located_refusals_require_matching_operations_and_witnesses() {
        let edit = |act| Source::Edit(Rc::new(Source::Import("stock".into())), Feature {
            act,
            size: 1.,
            points: vec![[2.5, 3.5, 4.5]],
            pull: None,
            radii: vec![],
            matrix: None,
        });
        let blend = edit(Act::Fillet);
        let shell = edit(Act::Shell);
        let chamfer = edit(Act::Chamfer);
        let fold = "kernel: invalid input: a chamfer along a curved edge whose sections fold back past the chain's centre of curvature";
        let axis = "kernel: invalid input: a fillet of radius 1 whose ball's centre passes the axis of the circular edge it rolls round";
        let detached = "kernel: invalid input: a fillet that touches neither face";
        for (msg, right, wrong) in [(fold, &chamfer, &blend), (axis, &blend, &chamfer), (detached, &blend, &chamfer)] {
            assert_eq!(located_kind(right, msg), Kind::Invalid);
            assert_eq!(located_kind(wrong, msg), Kind::Unsupported);
            assert_eq!(located_kind(right, &format!("{msg} extra")), Kind::Unsupported);
        }
        assert_eq!(located_kind(&blend, &axis.replace("radius 1", "radius 2")), Kind::Unsupported);
        let miss = "kernel: solid1: no edge at [2.5, 3.5, 4.5]";
        let whole = "kernel: invalid input: a blend that takes a whole face";
        let hollow = "kernel: invalid input: faces moved through each other: nothing of the solid is left";
        assert_eq!(located_kind(&blend, miss), Kind::Failed);
        let notes = "\r\nnearest edge at [1, 2, 3]\r\nhint: check the selection";
        assert_eq!(located_kind(&blend, &format!("{miss}{notes}")), Kind::Failed);
        assert_eq!(located_kind(&blend, &format!("{detached}{notes}")), Kind::Invalid);
        assert_eq!(located_kind(&blend, &format!("unknown\n{detached}")), Kind::Unsupported);
        assert_eq!(located_kind(&shell, &format!("{detached}{notes}")), Kind::Unsupported);
        let mut pair = edit(Act::Chamfer);
        if let Source::Edit(_, feature) = &mut pair {
            feature.points.push([2.5, 3.5, 5.5]);
        }
        assert_eq!(located_kind(&pair, miss), Kind::Failed);
        assert_eq!(located_kind(&pair, &miss.replace("4.5", "5.5")), Kind::Failed);
        assert_eq!(located_kind(&pair, &miss.replace("4.5", "6.5")), Kind::Unsupported);
        assert_eq!(located_kind(&pair, &miss.replace("solid1", "solid0")), Kind::Unsupported);
        let ambiguous = miss.replace("no edge", "ambiguous edge");
        assert_eq!(located_kind(&blend, &ambiguous), Kind::Failed);
        assert_eq!(located_kind(&shell, &ambiguous), Kind::Unsupported);
        assert_eq!(located_kind(&blend, &ambiguous.replace("4.5", "5.5")), Kind::Unsupported);
        assert_eq!(located_kind(&blend, whole), Kind::Invalid);
        assert_eq!(located_kind(&shell, hollow), Kind::Invalid);
        for (recipe, msg) in [
            (&shell, miss),
            (&shell, whole),
            (&blend, hollow),
            (&blend, "kernel: unsupported: no edge"),
            (&blend, "kernel: invalid input: unrelated"),
            (&blend, &miss.replace("solid1", "solid0")),
            (&blend, &miss.replace("4.5", "4.6")),
        ] {
            assert_eq!(located_kind(recipe, msg), Kind::Unsupported);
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
        let current = "error: input.part:4:3: solid1: boolean removed all material\n";
        assert!(matches!(refusal(&source, file, current), Ok(Export::Empty)));
        let hinted = format!("{current}hint: examine the cutting tool\n");
        for op in [Op::Difference, Op::Intersection] {
            let boolean = Source::Boolean(op, stock.clone(), stock.clone());
            assert!(matches!(refusal(&boolean, file, &hinted), Ok(Export::Empty)));
        }
        for bad in [
            format!("unknown\n{current}"),
            hinted.replace("solid1", "solid0"),
            current.replace("4:3", "3:3"),
            current.replace("4:3", "4:2"),
            current.replace("solid1", "solid0"),
            current.replace("input.part", "other.part"),
            current.replace("4:3: ", ""),
            format!("{} extra", current.trim_end()),
        ] {
            assert!(refusal(&source, file, &bad).is_err());
        }
        assert!(refusal(&stock, file, current).is_err());
        let union = Source::Boolean(Op::Union, stock.clone(), stock.clone());
        assert!(refusal(&union, file, current).is_err());
        let located = format!("error: input.part:8:3: {named}\n");
        assert!(matches!(refusal(&source, file, &located), Ok(Export::Empty)));
        for bad in [
            located.replace("input.part", "other.part"),
            located.replace("8:3", "0:3"),
            located.replace("8:3", "8:+3"),
            located.replace("solid1", "solid0"),
            located.replace("solid1: ", ""),
            located.replace("kernel:", "parse:"),
            format!("{} extra", located.trim_end()),
        ] {
            assert!(refusal(&source, file, &bad).is_err());
        }
        assert!(refusal(&stock, file, &located).is_err());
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
