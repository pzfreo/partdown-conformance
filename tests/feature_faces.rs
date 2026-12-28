//! Standalone observations on the pinned PartUp build, outside the Springcraft judge.
//! See PROVENANCE.md for the separate public evidence and limits of inference.
use quiddity::kernel::{
    classify::{Classifier, State},
    read_step,
};
use std::{env, fs, path::PathBuf, process::Command, time::SystemTime};

type OffsetCheck = (&'static str, [i32; 3], Option<(f64, [f64; 3])>);

struct Controls {
    dir: PathBuf,
    cli: PathBuf,
}

impl Controls {
    fn build(&self, name: &str, body: &str, rejected: Option<&str>) -> Vec<u8> {
        let input = self.dir.join(format!("{name}.part"));
        let step = input.with_extension("step");
        fs::write(&input, body).unwrap();
        let out = Command::new(&self.cli)
            .arg("build")
            .arg(&input)
            .arg("-o")
            .arg(&step)
            .output()
            .unwrap();
        let err = String::from_utf8_lossy(&out.stderr);
        if let Some(owner) = rejected {
            assert!(
                !out.status.success()
                    && err
                        .lines()
                        .next()
                        .is_some_and(|s| s.ends_with(&format!("does not belong to {owner}"))),
                "{name}: {err}"
            );
            return vec![];
        }
        assert!(out.status.success(), "{name}: {err}");
        fs::read(step).unwrap()
    }

    // A one mm move adds a rectangular prism. Recover its centre by
    // subtracting the first moments, distinguishing equal-area fragments.
    fn offsets(&self, name: &str, edits: &str, checks: &[OffsetCheck]) {
        let body = format!(
            "partdown 2\npart \"Face\" {{\n  sketch p on xy {{ outline = rect(30,20) }}\n  stock = extrude(p,6)\n  {edits}\n"
        );
        let measure = |bytes: Vec<u8>| {
            let part = read_step(&bytes).unwrap();
            assert_eq!(part.solids.len(), 1);
            part.volume_centroid().unwrap()
        };
        let (v, c) = measure(self.build(name, &format!("{body}}}\n"), None));
        for (i, (owner, point, change)) in checks.iter().enumerate() {
            let id = format!("{name}-{i}-{owner}");
            let source = format!("{body}  lift = offset({owner}.near({point:?}), by: 1)\n}}\n");
            let bytes = self.build(&id, &source, change.is_none().then_some(*owner));
            if let Some((area, center)) = change {
                let (w, d) = measure(bytes);
                // Same world point after the translator's combined-stock boundary.
                let staged = format!(
                    "partdown 2\npart \"Staged\" {{\n  full = import(\"{name}.part\")\n  lift = offset(full.near({point:?}), by: 1)\n}}\n"
                );
                let (sv, sc) = measure(self.build(&format!("{id}-import"), &staged, None));
                assert!(
                    (sv - w).abs() < 1e-7 && (0..3).all(|j| (sc[j] - d[j]).abs() < 1e-7),
                    "{id}: import changed moments"
                );
                assert!((w - v - area).abs() < 1e-7, "{id}: volume change {}", w - v);
                let actual = [0, 1, 2].map(|j| (w * d[j] - v * c[j]) / area);
                assert!(
                    (0..3).all(|j| (actual[j] - center[j]).abs() < 1e-7),
                    "{id}: {actual:?}"
                );
            }
        }
    }
}

#[test]
#[ignore = "requires the pinned PARTUP executable"]
fn named_faces() {
    let ctl = Controls::new();
    let stud = "sketch q on xy(6) { island = rect(6,6,center:[-7,0]) }\n  stud = extrude(q,4)";
    let left = Some((36., [-7., 0., 10.5]));
    let right = Some((36., [7., 0., 10.5]));
    let deck = Some((564., [252. / 564., 0., 6.5]));
    ctl.offsets(
        "boss",
        stud,
        &[
            ("stock", [-7, 0, 10], None),
            ("stud", [-7, 0, 10], left),
            ("stock", [0, 0, 6], deck),
            ("stud", [0, 0, 6], deck),
        ],
    );
    // A disjoint second cut leaves the witness on the same stock plane.
    let later = format!(
        "{stud}\n  sketch t on xy(6) {{ tool = rect(4,4,center:[7,0]) }}\n  mark = cut(t,depth:2)"
    );
    let after = Some((548., [140. / 548., 0., 6.5]));
    ctl.offsets(
        "later",
        &later,
        &[
            ("stock", [0, 0, 6], after),
            ("stud", [0, 0, 6], None),
            ("mark", [0, 0, 6], after),
            ("stud", [-7, 0, 10], left),
        ],
    );
    for (name, copy) in [
        ("repeat", "repeat(stud,count:2,by:[14,0,0])"),
        ("mirror", "mirror(stud,across:yz)"),
    ] {
        ctl.offsets(
            name,
            &format!("{stud}\n  copies = {copy}"),
            &[
                ("stud", [-7, 0, 10], left),
                ("stud", [7, 0, 10], None),
                ("copies", [-7, 0, 10], left),
                ("copies", [7, 0, 10], right),
                ("copies", [0, 0, 6], Some((528., [0., 0., 6.5]))),
            ],
        );
    }
    ctl.offsets(
        "split",
        "sketch q on xy(6) { slot = rect(4,24) }\n  groove = cut(q,depth:3)",
        &[
            ("stock", [-7, 0, 6], Some((260., [-8.5, 0., 6.5]))),
            ("stock", [7, 0, 6], Some((260., [8.5, 0., 6.5]))),
            ("stock", [0, 0, 3], None),
            ("groove", [0, 0, 3], Some((80., [0., 0., 3.5]))),
        ],
    );
    ctl.offsets(
        "pocket",
        "sketch q on xy(6) { well = rect(8,8) }\n  groove = cut(q,depth:3)",
        &[
            ("stock", [4, 0, 4], None),
            ("groove", [4, 0, 4], Some((24., [3.5, 0., 4.5]))),
            ("groove", [0, 0, 3], Some((64., [0., 0., 3.5]))),
        ],
    );
    let underside = Some((600., [0., 0., -0.5]));
    ctl.offsets(
        "rounded",
        "soft = fillet(edges(stock.top,stock.sides),1)",
        &[
            ("stock", [0, 0, 0], underside),
            ("soft", [0, 0, 0], underside),
        ],
    );

    // The quarter cylinder is new. A later hole keeps the finish from
    // being the most recent feature. Removing the round restores the corner.
    let corner = "partdown 2\npart \"Corner\" {\n  sketch p on xy { outline = rect(30,20) }\n  stock = extrude(p,6)\n  soft = fillet(edges(near:[15,10,3]),1)\n  tail = hole(stock.top,at:[0,0],d:4)\n";
    let before = ctl.build("corner", &format!("{corner}}}\n"), None);
    let full = 3600. - 24. * std::f64::consts::PI;
    let missing = 6. * (1. - std::f64::consts::FRAC_PI_4);
    assert!(
        (read_step(&before).unwrap().volume_centroid().unwrap().0 - full + missing).abs() < 1e-7
    );
    for owner in ["stock", "soft"] {
        let a = std::f64::consts::FRAC_1_SQRT_2;
        let source = format!(
            "{corner}  heal = delete({owner}.near([{},{},3]))\n}}\n",
            14. + a,
            9. + a
        );
        let bytes = ctl.build(
            &format!("heal-{owner}"),
            &source,
            (owner == "stock").then_some(owner),
        );
        if owner == "soft" {
            let healed = read_step(&bytes).unwrap();
            assert!((healed.volume_centroid().unwrap().0 - full).abs() < 1e-7);
            let c = Classifier::new(&healed);
            assert_eq!(c.classify([14.9, 9.9, 3.]), State::In);
            assert_eq!(c.classify([0., 0., 3.]), State::Out);
        }
    }

    // Only the concave root or floor should gain material.
    for (id, selector, root, lip) in [
        (
            "boss",
            "stock,stud,concave",
            [-3.9, 0., 6.1],
            [-3.9, 0., 9.9],
        ),
        (
            "pocket",
            "groove.floor,groove.walls",
            [3.9, 0., 3.1],
            [3.9, 0., 5.9],
        ),
    ] {
        let part = fs::read_to_string(ctl.dir.join(format!("{id}.part"))).unwrap();
        let source = format!(
            "{}  round = fillet(edges({selector}),1)\n}}\n",
            part.trim_end().strip_suffix('}').unwrap()
        );
        let model = read_step(&ctl.build(&format!("pair-{id}"), &source, None)).unwrap();
        let c = Classifier::new(&model);
        assert_eq!(c.classify(root), State::In, "{id} root");
        assert_eq!(c.classify(lip), State::Out, "{id} lip");
    }
    for plane in ["xy", "yz"] {
        for finish in ["fillet", "chamfer"] {
            for (kind, profile, tool) in [
                ("annular", "circle(d:20) - circle(d:6)", ""),
                (
                    "drilled",
                    "circle(d:20)",
                    "bore = hole(hub.end,at:[0,0],d:6)",
                ),
                (
                    "cut",
                    "circle(d:20)",
                    "sketch q on xy(6) { tool = circle(d:6) }\n  bore = cut(q)",
                ),
            ] {
                if plane == "yz" && kind != "annular" {
                    continue;
                }
                let id = format!("{plane}-{finish}-{kind}");
                let src = format!(
                    "partdown 3\npart \"Rim\" {{\n  sketch p on {plane} {{ ring = {profile} }}\n  hub = extrude(p,6)\n  {tool}\n  finish = {finish}(edges(hub.end,hub.sides),1)\n}}\n"
                );
                let bytes = ctl.build(&id, &src, None);
                let model = read_step(&bytes).unwrap();
                let classifier = Classifier::new(&model);
                // At 0.1 from each wall a unit round or bevel removes the corner.
                for (r, z, inside) in [
                    (9.9, 5.9, false),
                    (3.1, 5.9, kind != "annular"),
                    (3.1, 0.1, true),
                    (9.9, 0.1, true),
                    (6., 5.9, true),
                    (2.9, 3., false),
                ] {
                    let p = if plane == "xy" {
                        [r, 0., z]
                    } else {
                        [z, r, 0.]
                    };
                    assert_eq!(
                        classifier.classify(p),
                        if inside { State::In } else { State::Out },
                        "{id} {p:?}"
                    );
                }
            }
        }
    }
}

#[test]
#[ignore = "requires the pinned PARTUP executable"]
fn whole_face_and_projected_patch() {
    let ctl = Controls::new();
    let stock = r#"partdown 2
part "Mask" {
  sketch p on xy { outline = path([-10,-6],line([10,-6]),line([10,6]),line([-10,6])) }
  stock = extrude(p,6)
  sketch zone on xy(3) { patch = rect(4,4,center:[10,0]) }
"#;
    for (id, operation, full) in [
        ("whole", "offset(stock.near([10,0,3]), by: 1)", true),
        ("vector", "move(stock.near([10,0,3]), by: [1,0,0])", true),
        (
            "side",
            "offset(stock.side(outline.seg[1]), by: 1, within: zone)",
            false,
        ),
        (
            "qualified",
            "offset(stock.side(outline.seg[1]).near([10,0,3]), by: 1, within: zone)",
            false,
        ),
    ] {
        let src = format!("{stock}  tab = {operation}\n}}\n");
        let model = read_step(&ctl.build(id, &src, None)).unwrap();
        let (v, c) = model.volume_centroid().unwrap();
        let delta = if full { 72. } else { 12. };
        assert!((v - 1440. - delta).abs() < 1e-7, "{id}");
        let expected = [10.5, 0., if full { 3. } else { 4.5 }];
        for j in 0..3 {
            let coordinate = (c[j] * v - 1440. * [0., 0., 3.][j]) / delta;
            assert!((coordinate - expected[j]).abs() < 1e-7, "{id}: axis {j}");
        }
    }
}

impl Controls {
    fn new() -> Self {
        let stamp = SystemTime::now()
            .duration_since(SystemTime::UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let ctl = Controls {
            dir: PathBuf::from(format!("target/ownership-{stamp}")),
            cli: env::var_os("PARTUP").unwrap().into(),
        };
        fs::create_dir(&ctl.dir).unwrap();
        eprintln!("Controls in {}", ctl.dir.display());
        ctl
    }
}

// Check the frozen run against the original requests without using our
// serializer as an oracle. This tests fidelity, not language provenance.
#[test]
#[ignore = "requires the archived PartUp 0.2.20 full run"]
fn simultaneous_offset_recordings() {
    use brep_conformance::generate::{Act, cases};
    use std::collections::BTreeMap;
    let mut requests = BTreeMap::new();
    for case in cases(1) {
        if let Some(f) = case.feature
            && f.act == Act::OffsetFaces
            && f.points.len() > 1
        {
            let moved = f.moved(&case.motion);
            requests.insert(case.id, (f, moved));
        }
    }
    assert_eq!(requests.len(), 27);
    let mut calls = 0;
    let mut points = 0;
    for lane in 0..4 {
        for batch in 0..22 {
            let path = PathBuf::from(format!("target/r20/full20-{lane}-{batch:02}"));
            let order = fs::read_to_string(path.join("order.ids")).unwrap();
            // A timed-out case can cause the judge to restart the worker.
            let sessions: Vec<_> = fs::read_dir(path.join("session-1"))
                .unwrap()
                .map(|dir| dir.unwrap().path())
                .collect();
            for (index, id) in order.lines().enumerate() {
                let Some((original, moved)) = requests.remove(id) else {
                    continue;
                };
                let mut transformed = 0;
                let mut original_count = 0;
                let mut dirs = sessions
                    .iter()
                    .map(|s| s.join(format!("{index:05}")))
                    .filter(|d| d.is_dir());
                let root = dirs.next().expect("missing case recording");
                assert!(dirs.next().is_none(), "duplicate case recording for {id}");
                for dir in fs::read_dir(root).unwrap() {
                    let input = dir.unwrap().path().join("input.part");
                    let src = fs::read_to_string(&input).unwrap();
                    for line in src.lines().filter(|s| s.contains(" = offset(")) {
                        let args = line
                            .trim()
                            .strip_prefix("solid1 = offset(")
                            .unwrap()
                            .strip_suffix(')')
                            .unwrap();
                        let (faces, distance) = args.split_once(", by: ").unwrap();
                        assert_eq!(distance.parse::<f64>().unwrap(), original.size, "{id}");
                        let picks: Vec<[f64; 3]> = faces
                            .split(" + ")
                            .map(|term| {
                                let coords = term
                                    .strip_prefix("solid0.near(")
                                    .unwrap()
                                    .strip_suffix(')')
                                    .unwrap();
                                serde_json::from_str(coords).unwrap()
                            })
                            .collect();
                        if picks == original.points {
                            original_count += 1
                        } else {
                            assert_eq!(picks, moved.points, "{}", input.display());
                            transformed += 1;
                        }
                        calls += 1;
                        points += picks.len();
                    }
                }
                assert!(original_count > 0, "{id}");
                assert_eq!(transformed, 1, "{id}");
            }
        }
    }
    assert!(requests.is_empty());
    assert_eq!((calls, points), (159, 740));
}

// Diagnostic only. A nonempty proximity filter need not identify a trimmed
// face, and the returned identifiers are not addresses for Partdown edits.
impl Controls {
    fn candidates(&self, stock: &std::path::Path, point: [f64; 3]) -> (usize, u64) {
        let radius = 10. * brep_conformance::run::TOLERANCE;
        let out = Command::new(&self.cli)
            .arg("inspect")
            .arg(stock)
            .args(["--edges", "--near", &point.map(|v| v.to_string()).join(",")])
            .args(["--radius", &radius.to_string(), "--json"])
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "{}",
            String::from_utf8_lossy(&out.stderr)
        );
        let data: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
        assert_eq!(data["ok"], true);
        assert!(data["errors"].as_array().unwrap().is_empty());
        assert!(data["total_edges"].as_u64().unwrap() > 0);
        assert!(data["total_faces"].as_u64().unwrap() > 0);
        (
            data["edges"].as_array().unwrap().len(),
            data["matched_faces"].as_u64().unwrap(),
        )
    }
}

#[test]
#[ignore = "requires the pinned PARTUP executable"]
fn inspect_point_controls() {
    let ctl = Controls::new();
    let stock = ctl.dir.join("triangle.part");
    fs::write(
        &stock,
        r#"partdown 2
part "Triangle" {
  sketch plan on xy(0) { outline = polygon([[0,0],[10,0],[0,10]]) }
  base = extrude(plan,4)
}
"#,
    )
    .unwrap();
    let eps = brep_conformance::run::TOLERANCE;
    // Non-midpoint on the long horizontal edge, and a point above the cap.
    for (point, counts) in [
        ([1., 0., 4.], (1, 3)),
        ([1., 0., 4. + 9. * eps], (1, 3)),
        ([1., 0., 4. + 11. * eps], (0, 0)),
        ([1., 9. + 13. * eps, 4.], (1, 2)), // distance 13 eps / sqrt(2)
        ([1., 9. + 15. * eps, 4.], (0, 2)),
        ([0., 0., 4.], (3, 4)),
        // x+y <= 10. Neither point is on the diagonal wall. The latter
        // is outside the solid altogether. Pin the 0.2.20 false positives.
        ([1., 1., 4.], (0, 2)),
        ([9., 9., 4.], (0, 2)),
    ] {
        assert_eq!(ctl.candidates(&stock, point), counts, "{point:?}");
    }
}

#[test]
#[ignore = "requires PARTUP and the archived PartUp 0.2.20 full run"]
fn inspect_point_recordings() {
    use brep_conformance::generate::{Act, cases};
    let ctl = Controls::new();
    let mut counts = [0; 3];
    let ledger = fs::read_to_string("results/provisional.csv").unwrap();
    for case in cases(1)
        .into_iter()
        .filter(|case| case.family == "invalid-points")
    {
        let row = ledger
            .lines()
            .find(|row| row.split(',').next() == Some(case.id.as_str()))
            .unwrap();
        let batch = PathBuf::from("target/r20").join(row.split(',').nth(5).unwrap());
        let order = fs::read_to_string(batch.join("order.ids")).unwrap();
        let index = order.lines().position(|id| id == case.id).unwrap();
        let mut stocks = fs::read_dir(batch.join("session-1"))
            .unwrap()
            .map(|entry| entry.unwrap().path().join(format!("{index:05}/0001")))
            .filter(|dir| dir.is_dir());
        let stock = stocks.next().unwrap();
        assert!(stocks.next().is_none());
        let feature = case.feature.unwrap();
        let [point] = feature.points.as_slice() else {
            panic!("expected one witness")
        };
        let group = match feature.act {
            Act::Fillet => 0,
            Act::Chamfer => 1,
            Act::OffsetFaces => 2,
            _ => panic!("unexpected edit"),
        };
        for name in ["input.part", "output.step"] {
            let candidates = ctl.candidates(&stock.join(name), *point);
            assert_eq!(candidates, (0, u64::from(group != 2)), "{} {name}", case.id);
        }
        counts[group] += 1;
    }
    assert_eq!(counts, [5, 6, 7]);
}
