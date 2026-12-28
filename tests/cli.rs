//! Original analytic control. Run explicitly with PARTUP pointing to a CLI.
use brep_protocol::{
    Kernel, Kind, Remote,
    model::{Frame, Primitive, Side},
    profile::{Profile, circle},
};
use std::{
    fs,
    time::{Duration, SystemTime, UNIX_EPOCH},
};

#[test]
#[ignore = "requires a supplied PartUp executable"]
fn normal_cli_and_independent_reader() {
    let archive = std::path::PathBuf::from("target").join(format!(
        "control-{}",
        SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos()
    ));
    let mut k = Remote::new(
        vec![
            env!("CARGO_BIN_EXE_partup-springcraft").to_owned(),
            "--archive".into(),
            archive.display().to_string(),
            "--step-input".into(),
            "--normals".into(),
            "--closest".into(),
            "--curvature".into(),
        ],
        Duration::from_secs(60),
    )
    .unwrap();
    assert!(k.name().contains("Quiddity"));
    let frame = Frame::at([0.; 3]);
    let native = Primitive::Cylinder {
        frame,
        radius: 2.,
        height: 3.,
    };
    assert!(!k.supports().contains(&"cylinder".to_owned()));
    assert_eq!(k.make(&native).unwrap_err().kind, Kind::Unsupported);
    let p = Primitive::Extrude {
        frame,
        profile: Profile {
            loops: vec![circle([0., 0.], 2., true)],
        },
        height: 3.,
    };
    let s = k.make(&p).unwrap();
    assert!(k.supports().contains(&"normal".to_owned()));
    check_closest(&mut k, &s);
    check_curvature(&mut k, &s);
    let normals = k
        .normal(
            &s,
            &[
                [2., 0., 1.],
                [0., 0., 3.],
                [0., 0., 0.],
                [2., 0., 3.],
                [0., 0., 1.],
                [4., 0., 1.],
            ],
        )
        .unwrap();
    for (actual, expected) in normals[..3]
        .iter()
        .zip([[1., 0., 0.], [0., 0., 1.], [0., 0., -1.]])
    {
        assert!(quiddity::kernel::geom::dist(actual.unwrap(), expected) < 1e-12);
    }
    assert_eq!(normals[3..], [None; 3]);
    assert!(k.check(&s).unwrap().is_empty());
    assert!((k.volume(&s).unwrap() - 12. * std::f64::consts::PI).abs() < 1e-7);
    assert!((k.area(&s).unwrap() - 20. * std::f64::consts::PI).abs() < 1e-7);
    assert_eq!(
        k.classify(&s, &[[0., 0., 1.], [2., 0., 1.], [4., 0., 1.]])
            .unwrap(),
        [Side::In, Side::On, Side::Out]
    );
    let center = k.centroid(&s).unwrap().unwrap();
    for (x, y) in center.into_iter().zip([0., 0., 1.5]) {
        assert!((x - y).abs() < 1e-7);
    }
    assert_eq!(k.offset(&s, 1.).unwrap_err().kind, Kind::Unsupported);
    let root = fs::read_dir(&archive)
        .unwrap()
        .next()
        .unwrap()
        .unwrap()
        .path();
    let doc = root.join("00000/0002");
    assert!(
        fs::read_to_string(doc.join("input.part"))
            .unwrap()
            .contains("extrude(")
    );
    assert_eq!(
        fs::read_to_string(doc.join("output.step")).unwrap(),
        k.write_step(&s).unwrap()
    );
    // Older releases can decline imports. Pin the 0.2.5 regression check
    // to this export, including its dimensions and position.
    let text = k.write_step(&s).unwrap();
    match k.read_step(&text) {
        Ok(loaded) => {
            assert!((k.volume(&loaded).unwrap() - 12. * std::f64::consts::PI).abs() < 1e-7);
            assert!((k.area(&loaded).unwrap() - 20. * std::f64::consts::PI).abs() < 1e-7);
            let center = k.centroid(&loaded).unwrap().unwrap();
            for (x, y) in center.into_iter().zip([0., 0., 1.5]) {
                assert!((x - y).abs() < 1e-7);
            }
            assert!(k.check(&loaded).unwrap().is_empty());
        }
        Err(e) => {
            assert!(
                !k.version().starts_with("partup 0.2.5 /"),
                "0.2.5 import failed: {e}"
            );
            assert_eq!(e.kind, Kind::Unsupported);
        }
    }
    let imported = root.join("00000/0003");
    assert_eq!(
        fs::read_to_string(imported.join("input.step")).unwrap(),
        text
    );
    assert!(
        fs::read_to_string(imported.join("input.part"))
            .unwrap()
            .contains("import(\"input.step\")")
    );
    k.reset();
    assert!(k.volume(&s).is_err());
}

#[test]
#[ignore = "requires PartUp and the optional OCCT helper"]
fn independent_occt_measurements_of_same_cylinder() {
    let dir = std::path::PathBuf::from("target").join(format!(
        "occt-control-{}",
        SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos()
    ));
    fs::create_dir(&dir).unwrap();
    let original = dir.join("original");
    let map = dir.join("positions");
    fs::write(&map, "0\n0\n0\n").unwrap();
    let shape = Primitive::Extrude {
        frame: Frame::at([0.; 3]),
        profile: Profile {
            loops: vec![circle([0., 0.], 2., true)],
        },
        height: 3.,
    };
    let mut primary = Remote::new(
        vec![
            env!("CARGO_BIN_EXE_partup-springcraft").into(),
            "--archive".into(),
            original.display().to_string(),
            "--normals".into(),
            "--closest".into(),
            "--curvature".into(),
        ],
        Duration::from_secs(60),
    )
    .unwrap();
    let s = primary.make(&shape).unwrap();
    let step = primary.write_step(&s).unwrap();
    let qvolume = primary.volume(&s).unwrap();
    let open_reader = || {
        Remote::new(
            vec![
                env!("CARGO_BIN_EXE_partup-springcraft").into(),
                "--archive".into(),
                dir.join("secondary").display().to_string(),
                "--replay".into(),
                original.display().to_string(),
                "--occt-recording".into(),
                map.display().to_string(),
            ],
            Duration::from_secs(60),
        )
        .unwrap()
    };
    let mut other = open_reader();
    assert!(other.name().contains("OCCT"));
    let t = other.make(&shape).unwrap();
    assert_eq!(other.write_step(&t).unwrap(), step);
    let file = fs::read_dir(dir.join("secondary"))
        .unwrap()
        .next()
        .unwrap()
        .unwrap()
        .path()
        .join("00000/0001/measurements.json");
    let logged = || serde_json::from_slice::<serde_json::Value>(&fs::read(&file).unwrap()).unwrap();
    // Before the first OCCT query only the original reader has a value.
    let before = logged();
    assert_eq!(before["quiddity"][0].as_f64(), Some(qvolume));
    assert_eq!(before.get("occt"), Some(&serde_json::Value::Null));
    assert!(before.get("occt_issues").is_none());
    assert!(other.check(&t).unwrap().is_empty());
    check_closest(&mut other, &t);
    check_curvature(&mut primary, &s);
    check_curvature(&mut other, &t);
    let probes = [[2., 0., 1.], [0., 0., 3.], [2., 0., 3.], [0., 0., 1.]];
    assert_eq!(
        other.normal(&t, &probes).unwrap(),
        primary.normal(&s, &probes).unwrap()
    );
    let pi = std::f64::consts::PI;
    let close = |a: f64, b: f64| assert!((a - b).abs() < 1e-7, "{a} vs {b}");
    close(other.volume(&t).unwrap(), 12. * pi);
    close(other.area(&t).unwrap(), 20. * pi);
    let after = logged();
    assert_eq!(before["sha256"], after["sha256"]);
    assert_eq!(before["quiddity"], after["quiddity"]);
    close(after["occt"][0].as_f64().unwrap(), 12. * pi);
    assert_eq!(after["occt_issues"], serde_json::json!([]));
    for (a, b) in other
        .centroid(&t)
        .unwrap()
        .unwrap()
        .into_iter()
        .zip([0., 0., 1.5])
    {
        close(a, b)
    }
    for (i, row) in other.inertia(&t).unwrap().iter().enumerate() {
        for (j, &x) in row.iter().enumerate() {
            close(x, if i == j { [21., 21., 24.][i] * pi } else { 0. });
        }
    }
    for (a, b) in other
        .bounding_box(&t)
        .unwrap()
        .into_iter()
        .flatten()
        .zip([-2., -2., 0., 2., 2., 3.])
    {
        close(a, b)
    }
    assert_eq!(
        other
            .classify(&t, &[[0., 0., 1.], [2., 0., 1.], [3., 0., 1.]])
            .unwrap(),
        [Side::In, Side::On, Side::Out]
    );
    let mut hits = other.raycast(&t, [0., -4., 1.], [0., 1., 0.]).unwrap();
    hits.sort_by(f64::total_cmp);
    assert_eq!(hits.len(), 2);
    close(hits[0], 2.);
    close(hits[1], 6.);
    // Remote sends reset to the new process after losing its predecessor.
    // Reuse the same recorded cylinder at three consecutive indices.
    other.reset();
    other.make(&shape).unwrap();
    drop(other);
    let mut replacement = open_reader();
    replacement.reset();
    let next = replacement.make(&shape).unwrap();
    close(replacement.volume(&next).unwrap(), 12. * pi);
    let mut indices = vec![];
    for worker in fs::read_dir(dir.join("secondary")).unwrap() {
        for case in fs::read_dir(worker.unwrap().path()).unwrap() {
            let case = case.unwrap();
            if case.path().is_dir() {
                indices.push(case.file_name().to_string_lossy().into_owned());
            }
        }
    }
    indices.sort();
    assert_eq!(indices, ["00000", "00001", "00002"]);
}

// Exact projections to the within-solid point, wall, cap and finite rim.
fn check_closest<K: Kernel>(k: &mut K, s: &K::Solid) {
    let points = [[0., 0., 1.], [3., 4., 1.], [1., 0., 8.], [3., 4., 8.]];
    let expected = [[0., 0., 1.], [1.2, 1.6, 1.], [1., 0., 3.], [1.2, 1.6, 3.]];
    let got = k.closest(s, &points).unwrap();
    assert_eq!(got.len(), expected.len());
    for (q, want) in got.into_iter().zip(expected) {
        assert!(
            quiddity::kernel::geom::dist(q, want) < 1e-12,
            "{q:?} versus {want:?}"
        );
    }
}

// Side probes from inside and outside, a planar cap, and a sharp rim.
fn check_curvature<K: Kernel>(k: &mut K, s: &K::Solid) {
    let values = k
        .curvature(
            s,
            &[[0., 1.8, 1.], [0., 2.3, 1.], [0.5, 0., 2.9], [0., 2., 3.]],
        )
        .unwrap();
    assert_eq!(values.len(), 4);
    for (value, want) in values[..3].iter().zip([[0.5, 0.], [0.5, 0.], [0., 0.]]) {
        for (x, y) in value.unwrap().into_iter().zip(want) {
            assert!((x - y).abs() < 1e-12);
        }
    }
    assert_eq!(values[3], None);
}

#[test]
fn replay_checks_profile_mode_before_touching_the_compiler_or_output() {
    use partdown_corpus::recording::Recording;
    use std::process::Command;

    let root = std::env::temp_dir().join(format!(
        "profile-replay-{}-{}",
        std::process::id(),
        SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos()
    ));
    let output = root.join("new");
    let calibration = root.join("calibration");
    let session = root.join("session-1");
    for path in [&calibration, &session] {
        fs::create_dir_all(path.join("worker")).unwrap();
    }
    let write = |path: &std::path::Path, extra: &str| {
        fs::write(
            path.join("worker/version.txt"),
            format!("partup 0.2.6\nQuiddity 0.7.5\nSTEP input enabled: true\nNormals enabled: true\n{extra}"),
        ).unwrap();
    };
    let raw = "Raw profiles: true\n";
    let reject = |mut cmd: Command, requested: bool, expected: &str| {
        if requested {
            cmd.arg("--raw-profiles");
        }
        let result = cmd
            .env("PARTUP", root.join("missing-compiler"))
            .output()
            .unwrap();
        let error = String::from_utf8(result.stderr).unwrap();
        assert!(
            !result.status.success() && error.contains(expected),
            "{error}"
        );
        assert!(!output.exists());
    };
    for requested in [false, true] {
        let matching = if requested { raw } else { "" };
        let mismatched = if requested { "" } else { raw };
        write(&calibration, matching);
        write(&session, mismatched);
        Recording::open(&calibration)
            .unwrap()
            .check_profile_mode(requested)
            .unwrap();
        let runner = || {
            let mut cmd = Command::new(env!("CARGO_BIN_EXE_partdown-corpus"));
            cmd.args(["run", "pilot.ids"])
                .arg(&output)
                .arg("--replay")
                .arg(&root);
            cmd
        };
        reject(
            runner(),
            requested,
            "session-1: replay setting for --raw-profiles",
        );
        let mut worker = Command::new(env!("CARGO_BIN_EXE_partup-springcraft"));
        worker
            .arg("--archive")
            .arg(&output)
            .arg("--replay")
            .arg(&session);
        reject(worker, requested, "replay setting for --raw-profiles");
        write(&calibration, mismatched);
        reject(
            runner(),
            requested,
            "calibration: replay setting for --raw-profiles",
        );
    }
    for bad in [
        "Raw profiles: maybe\n",
        "Raw profiles: true\nRaw profiles: true\n",
    ] {
        write(&session, bad);
        assert!(Recording::open(&session).unwrap().raw_profiles().is_err());
    }
    fs::remove_dir_all(root).unwrap();
}

#[test]
#[ignore = "requires a supplied PartUp executable"]
fn nested_polyhedra_have_a_positive_gap_in_both_orders() {
    let mut k = Remote::new(
        vec![env!("CARGO_BIN_EXE_partup-springcraft").into(), "--interference".into()],
        Duration::from_secs(60),
    ).unwrap();
    let block = |origin, size| Primitive::Box { frame: Frame::at(origin), size }.stand_in().unwrap();
    let outside = k.make(&block([0.; 3], [16., 14., 12.])).unwrap();
    let void = k.make(&block([2.; 3], [12., 10., 8.])).unwrap();
    let shell = k.difference(&outside, &void).unwrap();
    let inner = k.make(&block([4., 4., 3.25], [8., 6., 4.])).unwrap();
    // Bottom clearance 3.25 - 2, top 10 - 7.25, all lateral gaps 2.
    for (a, b) in [(&shell, &inner), (&inner, &shell)] {
        let m = k.interference(a, b).unwrap();
        assert_eq!(m.volume, 0.);
        assert!((m.gap - 1.25).abs() < 1e-9, "gap {}", m.gap);
    }
}
