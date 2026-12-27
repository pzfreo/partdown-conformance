//! Static inputs only. Case routing follows Springcraft 3.1.1 run_case.
//! The upstream runner alone handles scoring, retries at limits and queries.
use crate::partdown::{Document, Result};
use brep_conformance::{
    generate::{CONSTRUCTORS, Case, ReadAs, SEW_TOLERANCE, Step, StepAs},
    model::{Op, Shape},
    step,
};
use serde_json::{Value, json};
use std::{collections::BTreeMap, fs, path::Path};

#[derive(Default)]
pub struct Entry {
    pub files: BTreeMap<String, String>,
    pub request: String,
    pub programs: BTreeMap<String, Vec<String>>,
    pub round_trip: BTreeMap<String, String>,
    pub source: Option<String>,
    sew_tolerance: Option<f64>,
}

impl Entry {
    fn add(&mut self, name: &str, doc: Document) {
        let file = format!("{name}.part");
        assert!(self.files.insert(file.clone(), doc.finish()).is_none());
        self.programs.insert(file, doc.alternatives);
    }

    fn read_step(&mut self, c: &Case) -> Result<()> {
        self.request = "read_step".into();
        let mut doc = Document::default();
        let base = doc.input();
        if let Some(f) = &c.nist {
            self.source = Some(format!("upstream/nist/{}", f.name));
        } else if let Some(f) = &c.exact.fixture {
            self.files.insert("input.step".into(), f.text.into());
            if let ReadAs::Sewn(t) | ReadAs::Unsewn(t) = f.read {
                self.sew_tolerance = Some(t);
                return self.unsupported("sew");
            }
            if let Some(edit) = &f.feature {
                self.add("read", doc.clone());
                self.request.push_str(&format!(" + {}", edit.act.word()));
                doc.edit(&base, edit)?;
                self.add("edit", doc);
                return Ok(());
            }
        } else {
            let Shape::Prim(p) = &c.a else {
                panic!("unexpected STEP input")
            };
            let text = match c.exact.step_as {
                None => step::write(p),
                Some(StepAs::Schema(s)) => step::write(p).map(|t| s.apply(&t)),
                Some(StepAs::Tessellated) => step::tessellated(p),
            }
            .expect("upstream STEP fixture");
            self.files.insert("input.step".into(), text);
        }
        self.add("read", doc);
        Ok(())
    }

    fn unsupported(&mut self, op: &str) -> Result<()> {
        self.request = op.into();
        Err(format!("no direct {op} mapping"))
    }

    fn booleans(&mut self, c: &Case) -> Result<()> {
        self.request = "booleans".into();
        let permit = !CONSTRUCTORS.contains(&c.family);
        if !permit {
            self.request = c.family.into();
        }
        // Springcraft's direct-constructor gate applies to A alone.
        // Archive each available operand even when the other cannot be
        // expressed. Keep the first missing operation as the case gap.
        let mut missing = None;
        for (name, s, allow) in [("a", &c.a, permit), ("b", &c.b, true)] {
            let mut d = Document::default();
            match d.shape(s, allow) {
                Ok(_) => self.add(name, d),
                Err(reason) => {
                    missing.get_or_insert(reason);
                }
            }
        }
        if let Some(reason) = missing {
            return Err(reason);
        }
        for (name, op, x, y) in [
            ("union", Op::Union, &c.a, &c.b),
            ("intersection", Op::Intersection, &c.a, &c.b),
            ("reverse-intersection", Op::Intersection, &c.b, &c.a),
            ("difference", Op::Difference, &c.a, &c.b),
            ("reverse-difference", Op::Difference, &c.b, &c.a),
            (
                "moved-intersection",
                Op::Intersection,
                &c.a.moved(&c.motion),
                &c.b.moved(&c.motion),
            ),
        ] {
            let mut doc = Document::default();
            // Both operands already passed the direct-constructor check.
            let a = doc.shape(x, true)?;
            let b = doc.shape(y, true)?;
            doc.boolean(op, &a, &b);
            self.add(name, doc);
        }
        Ok(())
    }

    // Same primitive fallback as Springcraft mirror_image after a refused reflection.
    fn mirror_join(
        &mut self,
        c: &Case,
        m: &[[f64; 4]; 3],
        d: &mut Document,
        base: &str,
    ) -> Result<String> {
        let Shape::Prim(p) = &c.a else {
            return Err("mirror join".into());
        };
        let image = Shape::Prim(p.mirrored(m).ok_or("mirror join")?);
        let mut image_doc = Document::default();
        image_doc.shape(&image, true)?;
        image_doc
            .alternatives
            .push("Springcraft Primitive::mirrored".into());
        self.add("mirror", image_doc);
        let right = d.shape(&image, true)?;
        d.alternatives
            .push("Springcraft Primitive::mirrored".into());
        Ok(d.boolean(Op::Union, base, &right))
    }

    fn chain(&mut self, c: &Case, steps: &[Step]) -> Result<()> {
        self.request = steps
            .iter()
            .map(|s| match s {
                Step::Act(f) => f.act.word(),
                Step::Cut(_) => "difference",
                Step::Join(_) => "union",
                Step::Move(_) => "transform",
                Step::MirrorJoin(_) => "mirror_join",
                Step::StepRoundTrip => "step_roundtrip",
            })
            .collect::<Vec<_>>()
            .join(" + ");
        if steps.is_empty() {
            self.request = "base".into();
        }
        let mut d = Document::default();
        let mut base = d.shape(&c.a, true)?;
        self.add("base", d.clone());
        for (i, s) in steps.iter().enumerate() {
            base = match s {
                Step::Act(f) => d.edit(&base, f)?,
                Step::Cut(tool) | Step::Join(tool) => {
                    let right = d.shape(tool, true)?;
                    let op = if matches!(s, Step::Cut(_)) {
                        Op::Difference
                    } else {
                        Op::Union
                    };
                    d.boolean(op, &base, &right)
                }
                Step::Move(matrix) => {
                    let before = if i == 0 {
                        "base.part".into()
                    } else {
                        format!("step-{i:02}.part")
                    };
                    d = Document::default();
                    let placed = d.placed_input(*matrix)?;
                    self.round_trip
                        .insert(format!("step-{:02}.part", i + 1), before);
                    placed
                }
                // run_chain -> mirror_image uses Springcraft's own primitive
                // when transform rejects the reflection. Never reflect a STEP.
                Step::MirrorJoin(m) if i == 0 => self.mirror_join(c, m, &mut d, &base)?,
                Step::MirrorJoin(_) => return Err("mirror join".into()),
                Step::StepRoundTrip => {
                    // Only the STEP output of the preceding PartUp call may
                    // be read. Never recreate the stock in this program.
                    if i + 1 != steps.len() {
                        return Err("mid-chain STEP handoff".into());
                    }
                    let before = if i == 0 {
                        "base.part".into()
                    } else {
                        format!("step-{i:02}.part")
                    };
                    self.round_trip
                        .insert(format!("step-{:02}.part", i + 1), before);
                    d = Document::default();
                    d.input()
                }
            };
            self.add(&format!("step-{:02}", i + 1), d.clone());
        }
        Ok(())
    }

    fn render(&mut self, c: &Case) -> Result<()> {
        let x = &c.exact;
        let mut d = Document::default();
        if x.fixture.is_some() {
            return self.read_step(c);
        }
        if x.itself {
            self.request = "self booleans".into();
            let a = d.shape(&c.a, true)?;
            self.add("a", d.clone());
            for op in [Op::Union, Op::Intersection, Op::Difference] {
                let mut one = d.clone();
                one.boolean(op, &a, &a);
                self.add(op.word(), one);
            }
            return Ok(());
        }
        if let Some(sew) = &x.sew {
            let Shape::Prim(p) = &c.a else {
                panic!("expected sewing input")
            };
            let text = step::loose(p, &sew.gaps, &sew.flipped).expect("upstream sewing fixture");
            self.files.insert("input.step".into(), text);
            self.sew_tolerance = Some(SEW_TOLERANCE);
            return self.unsupported("sew");
        }
        // Springcraft builds operand A only, then queries the exported solid.
        // The point list and expected bounds stay exclusively in the judge.
        if x.curvature.is_some() {
            self.request = "curvature".into();
            d.shape(&c.a, true)?;
            self.add("a", d);
            return Ok(());
        }
        if !x.closest.is_empty() || x.bbox.is_some() || !x.sides.is_empty() {
            self.request = if !x.closest.is_empty() {
                "closest"
            } else if x.bbox.is_some() {
                "bounding_box"
            } else {
                "classify"
            }
            .into();
            d.shape(&c.a, true)?;
            self.add("a", d);
            return Ok(());
        }
        // run_section, run_projection and run_display all pass c.a to made().
        // Query support is separate from the outcome of measurement review.
        for (active, query) in [
            (x.section.is_some(), "section"),
            (x.drawing.is_some(), "project"),
            (x.display.is_some(), "display"),
        ] {
            if active {
                self.request = query.into();
                d.shape(&c.a, true)?;
                self.add("a", d);
                return Ok(());
            }
        }
        if let Some((origin, normal)) = x.split {
            self.request = "split".into();
            d.shape(&c.a, true)?;
            self.add("base", d);
            let plane = brep_conformance::model::Frame::along(origin, normal);
            for (side, positive) in [("positive", true), ("negative", false)] {
                let mut local = Document::default();
                local.split_input(&plane, positive);
                self.add(&format!("{side}-local"), local);
                self.round_trip
                    .insert(format!("{side}-local.part"), "base.part".into());
                let mut world = Document::default();
                world.placed_input(Document::to_world(&plane))?;
                self.add(side, world);
                self.round_trip
                    .insert(format!("{side}.part"), format!("{side}-local.part"));
            }
            return Ok(());
        }
        if let Some(a) = &x.assembly {
            self.request = "assembly".into();
            // Match Springcraft run_assembly exactly. It supplies a placed
            // primitive for each occurrence before asking for pairwise gaps.
            let mut operands = Vec::new();
            for (j, &(i, m)) in a.parts.iter().enumerate() {
                let motion = brep_conformance::model::Rigid {
                    r: m.map(|[x, y, z, _]| [x, y, z]),
                    t: m.map(|row| row[3]),
                };
                let mut doc = Document::default();
                let placed = Shape::Prim(a.shapes[i].moved(&motion));
                doc.shape(&placed, true)?;
                self.add(&format!("part-{j:03}"), doc);
                operands.push(placed);
            }
            // Archive only the requests made by the worker. This trace
            // contains operand indices, never distances or expected values.
            // The running worker has no access to this static export path.
            for row in include_str!("../evidence/assembly-intersections.csv")
                .lines()
                .skip(1)
            {
                let mut cols = row.split(',');
                if cols.next() != Some(c.id.as_str()) {
                    continue;
                }
                let i = cols.next().unwrap().parse::<usize>().unwrap();
                let j = cols.next().unwrap().parse::<usize>().unwrap();
                assert!(i < j && cols.next().is_none());
                let mut doc = Document::default();
                let left = doc.shape(&operands[i], true)?;
                let right = doc.shape(&operands[j], true)?;
                doc.boolean(Op::Intersection, &left, &right);
                self.add(&format!("common-{i:03}-{j:03}"), doc);
            }
            return Ok(());
        }
        if let Some(steps) = &x.chain {
            return self.chain(c, steps);
        }
        if let Some(f) = &c.feature {
            self.request = f.act.word().into();
            let base = d.shape(&c.a, true)?;
            self.add("base", d.clone());
            if f.act == brep_conformance::generate::Act::OffsetFaces
                && let Shape::Prim(p) = &c.a
            {
                d = Document::default();
                if let Err(reason) = d.local_offset(p, f) {
                    if !cfg!(feature = "inferred") { return Err(reason); }
                    d = Document::default();
                    let stock = d.shape(&c.a, true)?;
                    d.edit(&stock, f)?;
                    self.add("edit", d);
                    return Ok(());
                }
                if p.frame() != brep_conformance::model::Frame::at([0.; 3]) {
                    self.add("edit-local", d);
                    d = Document::default();
                    d.placed_input(Document::to_world(&p.frame()))?;
                    self.round_trip
                        .insert("edit.part".into(), "edit-local.part".into());
                }
            } else if f.act == brep_conformance::generate::Act::FilletVariable
                && let Shape::Prim(p) = &c.a
            {
                d.variable(p, f)?;
            } else {
                d.edit(&base, f)?;
            }
            self.add("edit", d);
            return Ok(());
        }
        if let Some(m) = &x.many {
            if m.target.is_some() {
                return self.unsupported("difference_all");
            }
            self.request = "union_all".into();
            // Use the same stand-in as Springcraft's construct() for a box.
            let tools: Vec<_> = m
                .tools
                .iter()
                .map(|p| match p {
                    brep_conformance::model::Primitive::Box { .. } => {
                        d.alternatives.push("box -> extrude".into());
                        p.stand_in().unwrap()
                    }
                    _ => p.clone(),
                })
                .collect();
            d.translated_union(&tools)?;
            self.add("all", d);
            let mut each = Document::default();
            let mut acc = each.shape(&Shape::Prim(m.tools[0].clone()), true)?;
            for p in &m.tools[1..] {
                let right = each.shape(&Shape::Prim(p.clone()), true)?;
                acc = each.boolean(Op::Union, &acc, &right);
            }
            self.add("each", each);
            return Ok(());
        }
        if let Some(m) = &x.mirror {
            self.request = "mirror join".into();
            let base = d.shape(&c.a, true)?;
            self.add("base", d.clone());
            self.mirror_join(c, &m.matrix, &mut d, &base)?;
            self.add("union", d);
            return Ok(());
        }
        if let Some(n) = &x.normals {
            self.request = "normal".into();
            let a = d.shape(&c.a, true)?;
            if let Some(op) = n.op {
                self.add("a", d.clone());
                let mut right = Document::default();
                right.shape(&c.b, true)?;
                self.add("b", right);
                let b = d.shape(&c.b, true)?;
                d.boolean(op, &a, &b);
            }
            self.add("solid", d);
            return Ok(());
        }
        if let Some(l) = &x.loft {
            self.request = "loft_through".into();
            assert_eq!(l.profiles.len(), l.heights.len());
            let sections = l
                .profiles
                .iter()
                .zip(l.heights.iter().copied())
                .collect::<Vec<_>>();
            d.loft(&l.frame, &sections)?;
            self.add("loft", d);
            return Ok(());
        }
        if c.nist.is_some() || c.step {
            return self.read_step(c);
        }
        if c.family == "transforms" {
            // B25 applies the supplied matrix to the already built solid.
            // Keep its stock even when a scale or reflection prevents import.
            self.request = "transform".into();
            d.shape(&c.a, true)?;
            self.add("base", d);
            let mut placed = Document::default();
            placed.placed_input(c.matrix.unwrap())?;
            self.round_trip
                .insert("moved.part".into(), "base.part".into());
            self.add("moved", placed);
            return Ok(());
        }
        if c.matrix.is_some() {
            // Both B25 and B32 construct A before applying the matrix.
            // Preserve that input separately even when the edit is missing.
            self.request = if c.family == "stretches" {
                "affine"
            } else {
                "transform"
            }
            .into();
            d.shape(&c.a, true)?;
            self.add("base", d);
            return Err(format!("no direct {} mapping", self.request));
        }
        if c.refuse {
            self.request = "make".into();
            if let Shape::Prim(p) = &c.a {
                crate::partdown::check_raw_profile(p)?;
            }
            d.shape(&c.a, false)?;
            self.add("make", d);
            return Ok(());
        }
        self.booleans(c)
    }

    pub fn make(c: &Case) -> (Self, Value) {
        let mut e = Self::default();
        let error = e.render(c).err();
        assert!(!e.request.is_empty());
        let mut info = json!({"id":c.id,"family":c.family,"test":c.test,"request":e.request,"round_trip":e.round_trip,
            "unsupported":error,"programs_and_springcraft_alternatives":e.programs,"external_input":e.source});
        if let Some((origin, normal)) = c.exact.split {
            info["requested_plane"] = json!({"origin":origin,"normal":normal});
        }
        // A failed placement has no moved.part to retain the original matrix.
        if matches!(c.family, "stretches" | "transform-limits")
            || (c.family == "transforms" && error.is_some())
        {
            info["requested_matrix"] = json!(c.matrix.unwrap());
        }
        // This argument belongs to the sew call, not the STEP file or
        // the judge's measurement settings. Preserve it even on refusal.
        if let Some(t) = e.sew_tolerance {
            info["requested_sew_tolerance_mm"] = json!(t);
        }
        e.files.insert(
            "index.json".into(),
            serde_json::to_string_pretty(&info).unwrap() + "\n",
        );
        (e, info)
    }
}

pub fn export(cases: &[Case], root: &Path) -> std::io::Result<()> {
    fs::create_dir(root)?;
    let manifest = generate(cases, |id, files| {
        let folder = root.join("cases").join(id);
        fs::create_dir_all(&folder)?;
        for (name, text) in files {
            fs::write(folder.join(name), text)?;
        }
        Ok(())
    })?;
    fs::write(root.join("inventory.csv"), manifest)
}

// Regenerate one case at a time without creating a second tree on disk.
// Exact directory sizes plus every required name and type exclude extras.
pub fn check_inputs(cases: &[Case], root: &Path) -> std::io::Result<()> {
    use std::io::Error;
    fn directory(path: &Path, n: usize) -> std::io::Result<()> {
        if !path.symlink_metadata()?.is_dir() || fs::read_dir(path)?.count() != n {
            return Err(Error::other(format!(
                "unexpected directory contents: {}",
                path.display()
            )));
        }
        Ok(())
    }
    fn file(path: &Path, expected: &str) -> std::io::Result<()> {
        if !path.symlink_metadata()?.is_file() || fs::read(path)? != expected.as_bytes() {
            return Err(Error::other(format!("input differs: {}", path.display())));
        }
        Ok(())
    }
    directory(root, 2)?;
    let folders = root.join("cases");
    directory(&folders, cases.len())?;
    let manifest = generate(cases, |id, files| {
        let folder = folders.join(id);
        directory(&folder, files.len())?;
        for (name, text) in files {
            file(&folder.join(name), &text)?;
        }
        Ok(())
    })?;
    file(&root.join("inventory.csv"), &manifest)
}

fn generate(
    cases: &[Case],
    mut emit: impl FnMut(&str, BTreeMap<String, String>) -> std::io::Result<()>,
) -> std::io::Result<String> {
    let mut manifest = String::from("id,family,request,programs,unsupported\n");
    let mut covered = 0;
    let mut programs = 0;
    let mut reasons = BTreeMap::new();
    for c in cases {
        let (entry, meta) = Entry::make(c);
        let reason = meta["unsupported"].as_str().unwrap_or("");
        if reason.is_empty() {
            assert!(!entry.programs.is_empty());
            covered += 1;
        } else {
            *reasons.entry(reason.to_owned()).or_insert(0usize) += 1;
        }
        programs += entry.programs.len();
        emit(&c.id, entry.files)?;
        let row = format!(
            "{},{},{},{},{}\n",
            c.id,
            c.family,
            entry.request,
            entry.programs.len(),
            reason
        );
        assert_eq!(row.matches(',').count(), 4);
        manifest.push_str(&row);
    }
    println!(
        "{} IDs, {covered} with primary programs, {programs} files including partial inputs",
        cases.len()
    );
    for (reason, count) in reasons {
        println!("{count:4} {reason}");
    }
    Ok(manifest)
}
